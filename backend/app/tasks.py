import base64
import dataclasses
import hashlib
import json
import logging
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from statistics import fmean, median

from pydantic import ValidationError
from sqlalchemy import update
from sqlalchemy.orm import defer

from app import generation, storage
from app.assets import asset_storage_path, fetch_remote_image, store_image_asset
from app.celery_app import celery_app
from app.config import settings
from app.datasets import parse_dataset
from app.db import SessionLocal
from app.documents import text_storage_key
from app.endpoints import call_endpoint, extract_response_fields, redact_urls
from app.evals.base import EvalRow, JudgeConfig, MetricScoringError, SampleKind
from app.evals.deepeval import effective_threshold
from app.evals.normalizers import normalize_sample, text_value
from app.evals.registry import METRICS
from app.evals.snapshots import library_versions
from app.evals.samples import (
    AgentTraceSample,
    ConversationSample,
    EvaluationSample,
    MultimodalSample,
    SingleTurnSample,
    conversation_actual_preview,
    conversation_input_preview,
    multimodal_actual_preview,
    multimodal_input_preview,
)
from app.models import (
    Dataset,
    Document,
    EvaluationAsset,
    EvaluationArtifact,
    GenerationJob,
    GenerationRecord,
    OutboxEvent,
    Run,
    RunResult,
    RunSummary,
)
from app.connections import resolve_connection


logger = logging.getLogger(__name__)


def dispatch_outbox_event(event_id: str) -> bool:
    db = SessionLocal()
    try:
        event = (
            db.query(OutboxEvent)
            .filter_by(id=event_id)
            .with_for_update(skip_locked=True)
            .one_or_none()
        )
        if event is None:
            db.rollback()
            return True
        try:
            if event.kind == "generate_dataset":
                generate_dataset.apply_async(
                    args=[event.payload["job_id"]],
                    task_id=f"generation-{event.id}",
                )
            elif event.kind == "evaluate_run":
                evaluate_run.apply_async(
                    args=[event.payload["run_id"]],
                    task_id=f"evaluation-{event.id}",
                )
            elif event.kind == "delete_object":
                storage.delete_object(event.payload["key"])
            else:
                raise ValueError(f"Unknown outbox event kind: {event.kind}")
        except Exception as exc:
            if event.kind == "delete_object" and isinstance(exc, KeyError):
                db.delete(event)
                db.commit()
                return True
            event.attempts += 1
            event.error = str(exc)
            retry_seconds = min(30 * (2 ** (event.attempts - 1)), 3600)
            event.next_attempt_at = datetime.now(timezone.utc) + timedelta(
                seconds=retry_seconds
            )
            event.created_at = datetime.now(timezone.utc)
            db.commit()
            return False
        db.delete(event)
        db.commit()
        return True
    finally:
        db.close()


@celery_app.task(name="app.tasks.dispatch_outbox_events")
def dispatch_outbox_events(limit: int = 100) -> None:
    db = SessionLocal()
    try:
        event_ids = [
            row[0]
            for row in db.query(OutboxEvent.id)
            .filter(OutboxEvent.next_attempt_at <= datetime.now(timezone.utc))
            .order_by(OutboxEvent.created_at)
            .limit(limit)
            .all()
        ]
    finally:
        db.close()
    for event_id in event_ids:
        dispatch_outbox_event(event_id)


def _source_input(source: dict, schema_map: dict) -> str:
    value = source.get(schema_map.get("input"))
    return "" if value is None else text_value(value)


def _run_schema_map(run: Run, dataset: Dataset) -> dict[str, str]:
    mapping = (run.definition_snapshot or {}).get("schema_map")
    return (
        dict(mapping)
        if isinstance(mapping, dict) and mapping
        else dict(dataset.schema_map)
    )


def _run_dataset_source(run: Run, dataset: Dataset) -> tuple[str, str]:
    snapshot = (run.definition_snapshot or {}).get("dataset")
    if isinstance(snapshot, dict):
        storage_path = snapshot.get("storage_path")
        dataset_format = snapshot.get("format")
        if isinstance(storage_path, str) and isinstance(dataset_format, str):
            return storage_path, dataset_format
    return dataset.storage_path, dataset.format


def _load_run_source(db, run: Run) -> tuple[list[dict], dict[str, str]]:
    if run.dataset_id is not None:
        dataset = db.get(Dataset, run.dataset_id)
        if dataset is None:
            raise ValueError("Dataset not found")
        schema_map = _run_schema_map(run, dataset)
        storage_path, dataset_format = _run_dataset_source(run, dataset)
        return (
            parse_dataset(
                storage.get_object(storage_path),
                dataset_format,
                settings.max_dataset_rows,
            ),
            schema_map,
        )

    if run.artifact_id is None:
        raise ValueError("Run source is missing")
    artifact = db.get(EvaluationArtifact, run.artifact_id)
    if artifact is None:
        raise ValueError("Evaluation artifact not found")
    try:
        source = json.loads(storage.get_object(artifact.storage_path))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError("Evaluation artifact is not valid JSON") from exc
    if not isinstance(source, dict):
        raise ValueError("Evaluation artifact must contain one sample object")
    return [source], {field: field for field in source}


def _run_sample_kind(run: Run, metric_configs: list[dict]) -> SampleKind:
    sample = (run.definition_snapshot or {}).get("sample")
    snapshot_kind = sample.get("kind") if isinstance(sample, dict) else None
    if snapshot_kind in {"single_turn", "agent_trace", "conversation", "multimodal"}:
        return snapshot_kind
    kinds = {METRICS[config["key"]].sample_kind for config in metric_configs}
    if len(kinds) != 1:
        raise ValueError("Run metrics do not share one sample kind")
    return next(iter(kinds))


def _resolve_run_judge(db, run: Run) -> JudgeConfig | None:
    if not run.judge_config:
        return None
    # Embedding-only runs store no judge connection.
    has_judge = bool(
        run.judge_config.get("connection_id") or run.judge_config.get("provider")
    )
    runtime = (
        resolve_connection(db, run.workspace_id, run.judge_config) if has_judge else None
    )
    embedding_connection_id = run.judge_config.get("embedding_connection_id")
    embedding_runtime = (
        resolve_connection(
            db,
            run.workspace_id,
            {
                "connection_id": embedding_connection_id,
                **(
                    {"base_url": run.judge_config["embedding_base_url"]}
                    if "embedding_base_url" in run.judge_config
                    else {}
                ),
            },
        )
        if embedding_connection_id
        else runtime
    )
    model = run.judge_config.get("model")
    if runtime is not None and not model:
        raise ValueError("Judge model is missing")
    return JudgeConfig(
        provider=runtime.connection_type if runtime else None,
        model=model,
        api_key=runtime.api_key if runtime else None,
        base_url=runtime.base_url if runtime else None,
        embedding_model=run.judge_config.get("embedding_model"),
        embedding_provider=(
            embedding_runtime.connection_type if embedding_runtime else None
        ),
        embedding_base_url=embedding_runtime.base_url if embedding_runtime else None,
        embedding_api_key=embedding_runtime.api_key if embedding_runtime else None,
    )


def _validated_metric_configs(run: Run) -> list[dict]:
    validated = []
    for stored in run.metric_config["metrics"]:
        metric_key = stored["key"]
        adapter = METRICS.get(metric_key)
        if adapter is None:
            raise ValueError(f"Unknown metric: {metric_key}")
        supported_fields = set(adapter.config_schema().get("properties", {}))
        raw = {
            key: value
            for key, value in stored.items()
            if key != "key" and value is not None
            and not (key == "rubric" and key not in supported_fields)
        }
        validated.append({"key": metric_key, **adapter.validate_config(raw)})
    return validated


def _summarize(
    db, run: Run, results: list[RunResult], metric_configs: list[dict]
) -> None:
    """One summary per metric over every stored row, scored or not.

    Rows without a score (row errors, metric errors, interrupted work) count
    as errored, so a mean over 5 of 100 rows says so instead of passing for
    the whole run. Pass rate stays passed / scored."""
    if not results:
        return
    for config in metric_configs:
        key = config["key"]
        scored = [
            score
            for result in results
            if (score := (result.scores or {}).get(key, {})).get("score") is not None
        ]
        values = [score["score"] for score in scored]
        passed = [score["passed"] for score in scored if score.get("passed") is not None]
        db.add(
            RunSummary(
                workspace_id=run.workspace_id,
                run_id=run.id,
                metric_key=key,
                mean=fmean(values) if values else None,
                min=min(values, default=None),
                max=max(values, default=None),
                p50=median(values) if values else None,
                pass_rate=fmean(passed) if passed else None,
                threshold=effective_threshold(key, config),
                scored_count=len(values),
                errored_count=len(results) - len(values),
            )
        )


def write_summaries(
    db, run: Run, metric_configs: list[dict] | None = None
) -> list[RunResult]:
    """Replace the run's summaries with ones over the rows stored so far.

    Completed, failed and cancelled runs all call it, so a partial run keeps
    its numbers. Returns the stored rows."""
    if metric_configs is None:
        try:
            metric_configs = _validated_metric_configs(run)
        except ValueError:
            # A metric left the registry: its rows cannot be summarized.
            logger.warning("Run %s has metrics that no longer validate", run.id)
            metric_configs = []
    db.query(RunSummary).filter_by(run_id=run.id).delete()
    results = (
        db.query(RunResult)
        .options(defer(RunResult.response_snapshot))
        .filter_by(run_id=run.id)
        .all()
    )
    _summarize(db, run, results, metric_configs)
    return results


def _error_text(exc: Exception) -> str:
    """A row or metric error users can act on, without pydantic internals."""
    if isinstance(exc, ValidationError):
        return "; ".join(
            f"{'.'.join(map(str, error['loc'])) or 'value'}: {error['msg']}"
            for error in exc.errors(include_url=False)
        )
    return str(exc) or type(exc).__name__


def _merge_usage(
    current: dict[str, int] | None, added: dict[str, int] | None
) -> dict[str, int] | None:
    if added is None:
        return current
    merged = dict(current or {})
    for key, value in added.items():
        merged[key] = merged.get(key, 0) + value
    return merged


def _claim_work(db, model: type[Run] | type[GenerationJob], item_id: str):
    # The attempt belongs to this UPDATE. Reading it after commit could pick
    # up a replacement worker's lease if we were suspended in between.
    item = db.scalar(
        update(model)
        .where(model.id == item_id, model.status == "pending")
        .values(
            status="running",
            error=None,
            attempt=model.attempt + 1,
            heartbeat_at=datetime.now(timezone.utc),
            finished_at=None,
        )
        .returning(model)
        .execution_options(populate_existing=True, synchronize_session=False)
    )
    if item is None:
        db.rollback()
        return None
    attempt = item.attempt
    db.commit()
    return item, attempt


def _finish_run(db, run_id: str, attempt: int, values: dict) -> bool:
    updated = (
        db.query(Run)
        .filter_by(id=run_id, status="running", attempt=attempt)
        .update(values, synchronize_session=False)
    )
    if updated != 1:
        db.rollback()
        return False
    db.commit()
    return True


def _lock_if_owner(db, run_id: str, attempt: int) -> bool:
    """Row-lock the run while this attempt still owns it; else drop pending work.

    Cancel and recovery lock the same row, so they wait for the caller's
    commit and the owner cannot change between this check and that commit."""
    owned = (
        db.query(Run.id)
        .filter_by(id=run_id, status="running", attempt=attempt)
        .with_for_update()
        .scalar()
    )
    if owned is None:
        db.rollback()
        return False
    return True


def _commit_if_owner(db, run_id: str, attempt: int) -> bool:
    if not _lock_if_owner(db, run_id, attempt):
        return False
    db.commit()
    return True


@contextmanager
def _heartbeat_while_scoring(
    run_id: str,
    attempt: int,
    interval: float,
    model: type[Run] | type[GenerationJob] = Run,
):
    """Keep the lease alive during one long metric or provider call.

    Only touches the row while this attempt owns it, so it never revives a
    cancelled or recovered run or job."""
    stop = threading.Event()

    def beat() -> None:
        db = SessionLocal()
        try:
            while not stop.wait(interval):
                updated = (
                    db.query(model)
                    .filter_by(id=run_id, status="running", attempt=attempt)
                    .update(
                        {model.heartbeat_at: datetime.now(timezone.utc)},
                        synchronize_session=False,
                    )
                )
                db.commit()
                if updated != 1:
                    return
        except Exception:
            logger.exception("Heartbeat failed for run %s", run_id)
        finally:
            db.close()

    thread = threading.Thread(target=beat, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()


def _add_cost(
    result: RunResult, usage: dict[str, int] | None, cost: float | None
) -> None:
    result.usage = _merge_usage(result.usage, usage)
    if cost is not None:
        result.estimated_cost = (result.estimated_cost or 0.0) + cost


_INTERRUPTED_ENDPOINT = "Endpoint request interrupted before its result was persisted"
_INTERRUPTED_METRIC = "Evaluation interrupted before its result was persisted"
_LIBRARY_CHANGED = "Library upgraded mid-run; rerun to score consistently"
_RESPONSE_SNAPSHOT_MAX_BYTES = 64 * 1024


def interrupt_in_flight(result: RunResult) -> bool:
    """Turn in-flight markers into interruption errors; True when any changed.

    Only recovery (a later attempt) and cancellation call this: in-flight work
    of a live attempt is pending, not failed."""
    changed = False
    if result.in_progress:
        result.in_progress = False
        result.error = _INTERRUPTED_ENDPOINT
        changed = True
    scores = result.scores or {}
    if any(score.get("in_progress", False) for score in scores.values()):
        result.scores = {
            key: (
                {**score, "error": _INTERRUPTED_METRIC, "in_progress": False}
                if score.get("in_progress", False)
                else score
            )
            for key, score in scores.items()
        }
        changed = True
    return changed


def _response_snapshot(payload) -> dict:
    """Bounded copy of the raw endpoint response, kept with the row for audit."""
    text = json.dumps(payload, ensure_ascii=False)
    encoded = text.encode()
    truncated = len(encoded) > _RESPONSE_SNAPSHOT_MAX_BYTES
    return {
        "byte_size": len(encoded),
        "truncated": truncated,
        "text": (
            encoded[:_RESPONSE_SNAPSHOT_MAX_BYTES].decode(errors="ignore")
            if truncated
            else text
        ),
    }


def _libraries_changed(run: Run, stored_results: dict) -> bool:
    """True when rows were already scored on other library versions.

    A run nothing was scored for yet just records the installed versions."""
    snapshot = run.definition_snapshot or {}
    recorded = snapshot.get("libraries")
    installed = library_versions()
    if not isinstance(recorded, dict) or recorded == installed:
        return False
    if any(result.scores for result in stored_results.values()):
        return True
    run.definition_snapshot = {**snapshot, "libraries": installed}
    return False


def _result_complete(result: RunResult, metric_keys: list[str]) -> bool:
    if result.error is not None:
        return True
    scores = result.scores or {}
    return all(
        key in scores and not scores[key].get("in_progress", False)
        for key in metric_keys
    )


def _hydrate_image_blocks(
    db,
    workspace_id: str,
    run_id: str,
    attempt: int,
    sample: EvaluationSample,
    url_cache: dict[str, str],
) -> None:
    if not isinstance(sample, MultimodalSample):
        return
    for block in [*sample.input, *sample.actual_output]:
        if block.type != "image":
            continue
        if block.url and not block.asset_id:
            cached = url_cache.get(block.url)
            if cached is None:
                asset = (
                    db.query(EvaluationAsset)
                    .filter_by(
                        workspace_id=workspace_id,
                        run_id=run_id,
                        source_url=block.url,
                    )
                    .first()
                )
                if asset is None:
                    data, mime_type = fetch_remote_image(block.url)
                    asset = store_image_asset(
                        db,
                        workspace_id,
                        data,
                        mime_type,
                        source_url=block.url,
                        run_id=run_id,
                    )
                    snapshot_path = asset_storage_path(workspace_id, asset.id)
                    try:
                        if not _commit_if_owner(db, run_id, attempt):
                            raise RuntimeError("Run is no longer owned by this worker")
                    except Exception:
                        db.rollback()
                        try:
                            storage.delete_object(snapshot_path)
                        except Exception:
                            logger.exception(
                                "Failed to clean up image snapshot %s",
                                snapshot_path,
                            )
                        raise
                cached = asset.id
                url_cache[block.url] = cached
            block.asset_id = cached
            block.url = None
        asset_row = (
            db.query(EvaluationAsset)
            .filter_by(id=block.asset_id, workspace_id=workspace_id)
            .first()
        )
        if asset_row is None or asset_row.run_id not in {None, run_id}:
            raise ValueError("Image asset not found")
        block.data_base64 = base64.b64encode(
            storage.get_object(asset_row.storage_path)
        ).decode()
        block.mime_type = asset_row.mime_type


def _tool_dumps(tools) -> list[dict] | None:
    return None if tools is None else [tool.model_dump(mode="json") for tool in tools]


def _sample_details(sample: EvaluationSample) -> dict | None:
    if isinstance(sample, MultimodalSample):
        return {
            "sample": {
                "kind": "multimodal",
                "input": [
                    block.model_dump(mode="json", exclude_none=True)
                    for block in sample.input
                ],
                "actual_output": [
                    block.model_dump(mode="json", exclude_none=True)
                    for block in sample.actual_output
                ],
                "metadata": sample.metadata,
                "tags": sample.tags,
                "source": (
                    sample.source.model_dump(mode="json") if sample.source else None
                ),
                "normalizer_revision": sample.normalizer_revision,
            }
        }
    if isinstance(sample, ConversationSample):
        return {
            "sample": {
                "kind": "conversation",
                "turns": [
                    turn.model_dump(mode="json") for turn in sample.turns
                ],
                "chatbot_role": sample.chatbot_role,
                "conversation_context": sample.conversation_context,
                "expected_outcome": sample.expected_outcome,
                "expected_tools": [
                    tool.model_dump(mode="json") for tool in sample.expected_tools
                ],
                "mcp_metadata": sample.mcp_metadata.model_dump(mode="json"),
                "mcp_events": [
                    event.model_dump(mode="json") for event in sample.mcp_events
                ],
                "metadata": sample.metadata,
                "tags": sample.tags,
                "source": (
                    sample.source.model_dump(mode="json") if sample.source else None
                ),
                "normalizer_revision": sample.normalizer_revision,
            }
        }
    if isinstance(sample, AgentTraceSample):
        return {
            "sample": {
                "kind": "agent_trace",
                "agent_trace": [
                    event.model_dump(mode="json") for event in sample.agent_trace
                ],
                "tools_called": _tool_dumps(sample.tools_called),
                "expected_tools": _tool_dumps(sample.expected_tools),
                "metadata": sample.metadata,
                "tags": sample.tags,
                "source": (
                    sample.source.model_dump(mode="json") if sample.source else None
                ),
                "normalizer_revision": sample.normalizer_revision,
            }
        }
    stored = {
        key: value
        for key, value in (("context", sample.context), ("rubrics", sample.rubrics))
        if value is not None
    }
    return {"sample": stored} if stored else None


def _write_result_sample(result: RunResult, sample: EvaluationSample) -> None:
    if isinstance(sample, MultimodalSample):
        result.input = multimodal_input_preview(sample)
        result.actual = multimodal_actual_preview(sample)
        result.expected = None
        result.contexts = None
        result.details = _sample_details(sample)
        return
    if isinstance(sample, ConversationSample):
        result.input = conversation_input_preview(sample)
        result.actual = conversation_actual_preview(sample)
        result.expected = None
        result.contexts = None
        result.details = _sample_details(sample)
        return
    result.input = sample.input
    result.actual = sample.actual_output
    if isinstance(sample, SingleTurnSample):
        result.expected = sample.expected_output
        result.contexts = sample.retrieval_contexts
    else:
        result.expected = None
        result.contexts = None
    result.details = _sample_details(sample)


def _stored_sample(result: RunResult, sample_kind: SampleKind) -> EvaluationSample:
    details = result.details if isinstance(result.details, dict) else {}
    sample = details.get("sample") if isinstance(details.get("sample"), dict) else {}
    if sample_kind == "multimodal":
        return MultimodalSample.model_validate(
            {
                "kind": "multimodal",
                "input": sample.get("input"),
                "actual_output": sample.get("actual_output"),
                "metadata": sample.get("metadata", {}),
                "tags": sample.get("tags", []),
                "source": sample.get("source"),
                "normalizer_revision": sample.get("normalizer_revision", "1"),
            }
        )
    if sample_kind == "agent_trace":
        return AgentTraceSample.model_validate(
            {
                "kind": "agent_trace",
                "input": result.input,
                "actual_output": result.actual or "",
                "agent_trace": sample.get("agent_trace"),
                "tools_called": sample.get("tools_called", []),
                "expected_tools": sample.get("expected_tools", []),
                "metadata": sample.get("metadata", {}),
                "tags": sample.get("tags", []),
                "source": sample.get("source"),
                "normalizer_revision": sample.get("normalizer_revision", "1"),
            }
        )
    if sample_kind == "conversation":
        return ConversationSample.model_validate(
            {
                "kind": "conversation",
                "turns": sample.get("turns"),
                "chatbot_role": sample.get("chatbot_role"),
                "conversation_context": sample.get("conversation_context", []),
                "expected_outcome": sample.get("expected_outcome"),
                "expected_tools": sample.get("expected_tools", []),
                "mcp_metadata": sample.get("mcp_metadata", {}),
                "mcp_events": sample.get("mcp_events", []),
                "metadata": sample.get("metadata", {}),
                "tags": sample.get("tags", []),
                "source": sample.get("source"),
                "normalizer_revision": sample.get("normalizer_revision", "1"),
            }
        )
    if sample_kind == "single_turn":
        return EvalRow(
            input=result.input,
            actual_output=result.actual or "",
            expected_output=result.expected,
            context=sample.get("context"),
            retrieval_contexts=result.contexts,
            rubrics=sample.get("rubrics"),
        )
    raise ValueError(f"Stored sample kind '{sample_kind}' is not supported")


@celery_app.task(name="app.tasks.evaluate_run")
def evaluate_run(run_id: str) -> None:
    db = SessionLocal()
    claimed = _claim_work(db, Run, run_id)
    if claimed is None:
        db.close()
        return
    run, attempt = claimed
    url_cache: dict[str, str] = {}
    try:
        source_rows, schema_map = _load_run_source(db, run)
        metric_configs = _validated_metric_configs(run)
        sample_kind = _run_sample_kind(run, metric_configs)
        judge = _resolve_run_judge(db, run)
        metric_keys = [config["key"] for config in metric_configs]
        stored_results = {
            result.row_index: result
            for result in db.query(RunResult)
            .options(defer(RunResult.response_snapshot))
            .filter_by(run_id=run.id)
            .all()
        }
        libraries_changed = _libraries_changed(run, stored_results)
        progress_done = sum(
            _result_complete(result, metric_keys) for result in stored_results.values()
        )
        run.progress_total = len(source_rows)
        run.progress_done = progress_done
        run.heartbeat_at = datetime.now(timezone.utc)
        if not _commit_if_owner(db, run.id, attempt):
            return

        for offset in range(0, len(source_rows), settings.eval_batch_size):
            batch = source_rows[offset : offset + settings.eval_batch_size]
            for index, source in enumerate(batch, start=offset):
                db.refresh(run)
                if run.status != "running" or run.attempt != attempt:
                    return
                started = time.perf_counter()
                row = None
                result = stored_results.get(index)
                counted = result is not None and _result_complete(result, metric_keys)
                if result is not None and interrupt_in_flight(result):
                    # A previous attempt stopped mid-call; never replay it.
                    if not _commit_if_owner(db, run.id, attempt):
                        return
                if result is None:
                    if run.mode == "endpoint":
                        try:
                            if sample_kind == "conversation":
                                request_row = normalize_sample(
                                    "conversation",
                                    source,
                                    schema_map,
                                    source_ref={"row_index": index},
                                )
                                if request_row.turns[-1].role == "assistant":
                                    # The live answer replaces this reply; the
                                    # endpoint must not be sent the old one.
                                    request_row.turns = request_row.turns[:-1]
                            else:
                                request_row = normalize_sample(
                                    "single_turn",
                                    source,
                                    schema_map,
                                    overrides={"actual_output": ""},
                                )
                        except Exception as exc:
                            result = RunResult(
                                workspace_id=run.workspace_id,
                                run_id=run.id,
                                row_index=index,
                                input=_source_input(source, schema_map),
                                scores={},
                                error=_error_text(exc),
                                latency_ms=round(
                                    (time.perf_counter() - started) * 1000
                                ),
                            )
                            db.add(result)
                            if not _commit_if_owner(db, run.id, attempt):
                                return
                        else:
                            result = RunResult(
                                workspace_id=run.workspace_id,
                                run_id=run.id,
                                row_index=index,
                                input="",
                                scores={},
                                error=None,
                                latency_ms=None,
                                in_progress=True,
                            )
                            _write_result_sample(result, request_row)
                            result.actual = None
                            db.add(result)
                            run.heartbeat_at = datetime.now(timezone.utc)
                            if not _commit_if_owner(db, run.id, attempt):
                                return
                            try:
                                if libraries_changed:
                                    # Scoring would refuse it; skip the call.
                                    raise ValueError(_LIBRARY_CHANGED)
                                if run.endpoint_config is None:
                                    raise ValueError(
                                        "Endpoint configuration is missing"
                                    )
                                answer, payload, endpoint_latency = call_endpoint(
                                    run.endpoint_config,
                                    request_row,
                                    encrypted_headers=True,
                                )
                            except Exception as exc:
                                result.in_progress = False
                                result.error = redact_urls(_error_text(exc))
                                result.latency_ms = round(
                                    (time.perf_counter() - started) * 1000
                                )
                                if not _commit_if_owner(db, run.id, attempt):
                                    return
                            else:
                                result.in_progress = False
                                result.actual = answer
                                result.latency_ms = round(endpoint_latency)
                                result.response_snapshot = _response_snapshot(payload)
                                try:
                                    optional_mappings = {
                                        key: path
                                        for key, path in (
                                            run.endpoint_config.get(
                                                "response_mappings"
                                            )
                                            or {}
                                        ).items()
                                        if key != "actual_output"
                                    }
                                    response_fields = {"actual_output": answer}
                                    if optional_mappings:
                                        response_fields.update(
                                            extract_response_fields(
                                                payload,
                                                {
                                                    "response_mappings": optional_mappings
                                                },
                                            )
                                        )
                                    row = normalize_sample(
                                        sample_kind,
                                        source,
                                        schema_map,
                                        overrides=response_fields,
                                        source_ref={"row_index": index},
                                    )
                                except Exception as exc:
                                    result.error = _error_text(exc)
                                else:
                                    _write_result_sample(result, row)
                                    result.error = None
                                if not _commit_if_owner(db, run.id, attempt):
                                    return
                    else:
                        try:
                            row = normalize_sample(
                                sample_kind,
                                source,
                                schema_map,
                                source_ref={"row_index": index},
                            )
                            _hydrate_image_blocks(
                                db,
                                run.workspace_id,
                                run.id,
                                attempt,
                                row,
                                url_cache,
                            )
                        except Exception as exc:
                            result = RunResult(
                                workspace_id=run.workspace_id,
                                run_id=run.id,
                                row_index=index,
                                input=_source_input(source, schema_map),
                                scores={},
                                error=_error_text(exc),
                                latency_ms=round(
                                    (time.perf_counter() - started) * 1000
                                ),
                            )
                            db.add(result)
                            if not _commit_if_owner(db, run.id, attempt):
                                return
                        else:
                            result = RunResult(
                                workspace_id=run.workspace_id,
                                run_id=run.id,
                                row_index=index,
                                input="",
                                scores={},
                                error=None,
                                latency_ms=round(
                                    (time.perf_counter() - started) * 1000
                                ),
                            )
                            _write_result_sample(result, row)
                            db.add(result)
                            run.heartbeat_at = datetime.now(timezone.utc)
                            if not _commit_if_owner(db, run.id, attempt):
                                return
                    stored_results[index] = result
                elif result.error is None and not _result_complete(
                    result, metric_keys
                ):
                    # Only rows with metrics left to score need their sample;
                    # a finished row must not fail on a later storage outage.
                    try:
                        row = _stored_sample(result, sample_kind)
                        _hydrate_image_blocks(
                            db,
                            run.workspace_id,
                            run.id,
                            attempt,
                            row,
                            url_cache,
                        )
                    except Exception as exc:
                        row = None
                        # Committed scores stay; only unscored metrics fail.
                        unscored = {
                            "score": None,
                            "reason": None,
                            "passed": None,
                            "error": _error_text(exc),
                            "in_progress": False,
                        }
                        result.scores = {
                            **{key: unscored for key in metric_keys},
                            **(result.scores or {}),
                        }
                        if not _commit_if_owner(db, run.id, attempt):
                            return

                if result.error is None and row is not None:
                    for config in metric_configs:
                        metric_key = config["key"]
                        if metric_key in (result.scores or {}):
                            continue

                        scores = dict(result.scores or {})
                        scores[metric_key] = {
                            "score": None,
                            "reason": None,
                            "passed": None,
                            "error": None,
                            "in_progress": True,
                        }
                        result.scores = scores
                        run.heartbeat_at = datetime.now(timezone.utc)
                        if not _commit_if_owner(db, run.id, attempt):
                            return
                        try:
                            if libraries_changed:
                                raise ValueError(_LIBRARY_CHANGED)
                            scorer_config = {
                                key: value
                                for key, value in config.items()
                                if key != "key"
                            }
                            with _heartbeat_while_scoring(
                                run.id, attempt, settings.evaluation_lease_seconds / 3
                            ):
                                score = METRICS[metric_key].score(
                                    row, judge, scorer_config
                                )
                            terminal = {
                                "score": score.score,
                                "reason": score.reason,
                                "passed": score.passed,
                                "error": None,
                                "in_progress": False,
                            }
                            _add_cost(result, score.usage, score.estimated_cost)
                        except Exception as exc:
                            terminal = {
                                "score": None,
                                "reason": None,
                                "passed": None,
                                "error": _error_text(exc),
                                "in_progress": False,
                            }
                            if isinstance(exc, MetricScoringError):
                                _add_cost(result, exc.usage, exc.estimated_cost)
                        scores = dict(result.scores or {})
                        scores[metric_key] = terminal
                        result.scores = scores
                        run.heartbeat_at = datetime.now(timezone.utc)
                        if not _commit_if_owner(db, run.id, attempt):
                            return

                if result.error is None and all(
                    (result.scores or {}).get(key, {}).get("score") is None
                    for key in metric_keys
                ):
                    result.error = "All metrics failed"
                if not counted and _result_complete(result, metric_keys):
                    progress_done += 1
                run.progress_done = progress_done
                run.heartbeat_at = datetime.now(timezone.utc)
                if not _commit_if_owner(db, run.id, attempt):
                    return

        if not _lock_if_owner(db, run.id, attempt):
            return
        results = write_summaries(db, run, metric_configs)
        failed_rows = sum(result.error is not None for result in results)
        status = "failed" if failed_rows == len(results) else "completed"
        _finish_run(
            db,
            run.id,
            attempt,
            {
                Run.status: status,
                Run.error: "All rows failed" if status == "failed" else None,
                Run.finished_at: datetime.now(timezone.utc),
                Run.heartbeat_at: None,
            },
        )
    except Exception as exc:
        db.rollback()
        try:
            # Rows scored before the failure keep their summaries; they
            # commit with the status below, or not at all.
            if _lock_if_owner(db, run_id, attempt):
                write_summaries(db, run)
        except Exception:
            db.rollback()
            logger.exception("Could not summarize failed run %s", run_id)
        _finish_run(
            db,
            run_id,
            attempt,
            {
                Run.status: "failed",
                Run.error: _error_text(exc),
                Run.finished_at: datetime.now(timezone.utc),
                Run.heartbeat_at: None,
            },
        )
    finally:
        db.close()


def _requeue_lost_pending(db, model, cutoff, prefix: str, kind: str, payload_key: str) -> list[str]:
    """Outbox events for pending work whose broker message was lost.

    Published events are deleted, so a pending row older than the lease with
    no event left has nothing that will ever start it. A pending row's
    heartbeat_at records its last dispatch, so a long queue is re-sent once
    per lease, not on every recovery tick. A duplicate message is harmless:
    the worker claims only status == "pending"."""
    event_ids: list[str] = []
    not_recently_sent = model.heartbeat_at.is_(None) | (model.heartbeat_at < cutoff)
    candidate_ids = [
        row[0]
        for row in db.query(model.id)
        .filter(model.status == "pending", model.created_at < cutoff, not_recently_sent)
        .all()
    ]
    for item_id in candidate_ids:
        dedupe_key = f"{prefix}:{item_id}"
        item = (
            db.query(model)
            .filter(model.id == item_id, model.status == "pending", not_recently_sent)
            .with_for_update(skip_locked=True)
            .one_or_none()
        )
        if (
            item is None
            or db.query(OutboxEvent.id).filter_by(dedupe_key=dedupe_key).first()
            is not None
        ):
            db.rollback()
            continue
        item.heartbeat_at = datetime.now(timezone.utc)
        event = OutboxEvent(
            kind=kind, dedupe_key=dedupe_key, payload={payload_key: item_id}
        )
        db.add(event)
        db.flush()
        event_ids.append(event.id)
        db.commit()
    return event_ids


@celery_app.task(name="app.tasks.recover_stale_evaluation_runs")
def recover_stale_evaluation_runs() -> None:
    cutoff = datetime.now(timezone.utc) - timedelta(
        seconds=settings.evaluation_lease_seconds
    )
    db = SessionLocal()
    event_ids: list[str] = []
    try:
        candidate_ids = [
            row[0]
            for row in db.query(Run.id)
            .filter(
                Run.status == "running",
                (Run.heartbeat_at.is_(None)) | (Run.heartbeat_at < cutoff),
            )
            .all()
        ]
        for run_id in candidate_ids:
            dedupe_key = f"evaluation:{run_id}"
            event = (
                db.query(OutboxEvent)
                .filter_by(dedupe_key=dedupe_key)
                .with_for_update()
                .one_or_none()
            )
            run = (
                db.query(Run)
                .filter_by(id=run_id, status="running")
                .with_for_update(skip_locked=True)
                .populate_existing()
                .one_or_none()
            )
            if run is None or (
                run.heartbeat_at is not None and run.heartbeat_at >= cutoff
            ):
                db.rollback()
                continue
            run.status = "pending"
            run.heartbeat_at = datetime.now(timezone.utc)  # dispatched now
            if event is None:
                event = OutboxEvent(
                    kind="evaluate_run",
                    dedupe_key=dedupe_key,
                    payload={"run_id": run.id},
                )
                db.add(event)
            db.flush()
            event_ids.append(event.id)
            db.commit()
        event_ids += _requeue_lost_pending(
            db, Run, cutoff, "evaluation", "evaluate_run", "run_id"
        )
    finally:
        db.close()
    for event_id in event_ids:
        dispatch_outbox_event(event_id)


@celery_app.task(name="app.tasks.generate_dataset")
def generate_dataset(job_id: str) -> None:
    db = SessionLocal()
    attempt: int | None = None
    try:
        claimed = _claim_work(db, GenerationJob, job_id)
        if claimed is None:
            return
        job, attempt = claimed

        runtime = resolve_connection(db, job.workspace_id, job.generator_config)
        config = generation.GeneratorConfig(
            provider=runtime.connection_type,
            model=job.generator_config["model"],
            api_key=runtime.api_key,
            base_url=runtime.base_url,
        )

        documents: list[tuple[str, str]] = []
        for document_id in job.document_ids:
            document = (
                db.query(Document)
                .filter_by(id=document_id, workspace_id=job.workspace_id)
                .first()
            )
            if document is None:
                raise ValueError("Document not found")
            text = storage.get_object(
                text_storage_key(job.workspace_id, document.id)
            ).decode("utf-8")
            documents.append((document.id, text))

        options = job.options or {}
        units = generation.build_units(
            documents,
            job.mode,
            job.requested_count,
            chunk_chars=settings.generation_chunk_chars,
            context_chars=settings.generation_context_chars,
            questions_per_chunk=options.get("questions_per_chunk", 3),
        )
        if not units:
            raise ValueError("Documents contain no usable text")
        job = (
            db.query(GenerationJob)
            .filter_by(id=job_id, status="running", attempt=attempt)
            .with_for_update()
            .populate_existing()
            .one_or_none()
        )
        if job is None:
            db.rollback()
            return
        # Units are numbered by build order and each one commits its records,
        # errors and progress_done together, so progress_done is the
        # checkpoint: a recovered attempt resumes after it, paying for no
        # finished unit twice and keeping the records it already made.
        resume_from = job.progress_done
        fingerprint = hashlib.sha256(
            json.dumps([dataclasses.astuple(unit) for unit in units]).encode()
        ).hexdigest()
        # Jobs started before fingerprints existed only have the unit count.
        if resume_from and (
            job.progress_total != len(units)
            or job.units_fingerprint not in {None, fingerprint}
        ):
            raise ValueError(
                "Generation units changed since the job started; start a new job"
            )
        job.units_fingerprint = fingerprint
        job.progress_total = len(units)
        job.heartbeat_at = datetime.now(timezone.utc)
        db.commit()

        existing = (
            db.query(GenerationRecord.record_index, GenerationRecord.question)
            .filter_by(job_id=job_id)
            .all()
        )
        seen = {generation.normalize_question(question) for _, question in existing}
        next_index = max((index for index, _ in existing), default=-1) + 1
        unit_errors: list[dict] = list(job.unit_errors or [])
        # Unit numbers in unit_errors are 1-based: users read them.
        for unit_number, unit in enumerate(units):
            if unit_number < resume_from:
                continue
            db.refresh(job)
            if job.status != "running" or job.attempt != attempt:
                return
            items = None
            unit_error = None
            try:
                with _heartbeat_while_scoring(
                    job_id,
                    attempt,
                    settings.generation_lease_seconds / 3,
                    model=GenerationJob,
                ):
                    items = generation.generate_qa(
                        unit.text, unit.quota, config, options.get("language")
                    )
            except Exception as exc:
                unit_error = str(exc)
            job = (
                db.query(GenerationJob)
                .filter_by(id=job_id, status="running", attempt=attempt)
                .with_for_update()
                .populate_existing()
                .one_or_none()
            )
            if job is None:
                db.rollback()
                return
            if unit_error is not None:
                unit_errors.append({"unit": unit_number + 1, "error": unit_error})
            else:
                usable_items = items[: unit.quota]
                if job.mode == "document":
                    usable_items = [
                        item for item in usable_items if item.context.strip()
                    ]
                if not usable_items:
                    message = (
                        "No generated records had supporting context"
                        if job.mode == "document"
                        else "No records were generated"
                    )
                    unit_errors.append({"unit": unit_number + 1, "error": message})
                for item in usable_items:
                    key = generation.normalize_question(item.question)
                    if key in seen:
                        continue
                    seen.add(key)
                    if job.mode == "chunk":
                        contexts = [unit.text]
                    else:
                        contexts = [item.context]
                    db.add(
                        GenerationRecord(
                            workspace_id=job.workspace_id,
                            job_id=job.id,
                            record_index=next_index,
                            question=item.question,
                            answer=item.answer,
                            contexts=contexts,
                            source={
                                "document_id": unit.document_id,
                                "chunk_index": unit.chunk_index,
                            },
                        )
                    )
                    next_index += 1
            job.unit_errors = list(unit_errors)
            job.progress_done = unit_number + 1
            job.generated_count = next_index
            job.heartbeat_at = datetime.now(timezone.utc)
            db.commit()

        if len(unit_errors) == len(units):
            raise ValueError("All generation units failed")
        (
            db.query(GenerationJob)
            .filter_by(id=job_id, status="running", attempt=attempt)
            .update(
                {
                    GenerationJob.status: "completed",
                    GenerationJob.finished_at: datetime.now(timezone.utc),
                },
                synchronize_session=False,
            )
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        (
            db.query(GenerationJob)
            .filter_by(id=job_id, status="running", attempt=attempt)
            .update(
                {
                    GenerationJob.status: "failed",
                    GenerationJob.error: str(exc),
                    GenerationJob.finished_at: datetime.now(timezone.utc),
                },
                synchronize_session=False,
            )
        )
        db.commit()
    finally:
        db.close()


@celery_app.task(name="app.tasks.recover_stale_generation_jobs")
def recover_stale_generation_jobs() -> None:
    cutoff = datetime.now(timezone.utc) - timedelta(
        seconds=settings.generation_lease_seconds
    )
    db = SessionLocal()
    event_ids: list[str] = []
    try:
        candidate_ids = [
            row[0]
            for row in db.query(GenerationJob.id)
            .filter(
                GenerationJob.status == "running",
                (GenerationJob.heartbeat_at.is_(None))
                | (GenerationJob.heartbeat_at < cutoff),
            )
            .all()
        ]
        for job_id in candidate_ids:
            dedupe_key = f"generation:{job_id}"
            event = (
                db.query(OutboxEvent)
                .filter_by(dedupe_key=dedupe_key)
                .with_for_update()
                .one_or_none()
            )
            job = (
                db.query(GenerationJob)
                .filter_by(id=job_id, status="running")
                .with_for_update(skip_locked=True)
                .populate_existing()
                .one_or_none()
            )
            if job is None or (
                job.heartbeat_at is not None and job.heartbeat_at >= cutoff
            ):
                db.rollback()
                continue
            job.status = "pending"
            job.heartbeat_at = datetime.now(timezone.utc)  # dispatched now
            if event is None:
                event = OutboxEvent(
                    kind="generate_dataset",
                    dedupe_key=dedupe_key,
                    payload={"job_id": job.id},
                )
                db.add(event)
            db.flush()
            event_ids.append(event.id)
            db.commit()
        event_ids += _requeue_lost_pending(
            db, GenerationJob, cutoff, "generation", "generate_dataset", "job_id"
        )
    finally:
        db.close()
    for event_id in event_ids:
        dispatch_outbox_event(event_id)
