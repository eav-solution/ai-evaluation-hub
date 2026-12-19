import hashlib
import logging
from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field, ValidationError, model_validator
from sqlalchemy import String, and_, bindparam, func, literal, or_, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONPATH
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, defer

from app.connections import DiscoveryError, discover_models
from app.deps import get_db, get_workspace
from app.endpoints import EndpointConfig
from app.evals.base import MetricAdapter, ResourceRole, SampleKind, missing_config
from app.evals.deepeval import RETURNED_TURN_METRICS
from app.evals.registry import METRICS
from app.evals.snapshots import build_definition_snapshot
from app.models import (
    Dataset,
    EvaluationArtifact,
    EvaluationAsset,
    OutboxEvent,
    ProviderConnection,
    Run,
    RunResult,
    RunSummary,
    Workspace,
)
from app.security import decrypt_secret, encrypt_secret

router = APIRouter(prefix="/api/workspaces/{workspace_id}/runs", tags=["runs"])
logger = logging.getLogger(__name__)

EMBEDDING_CONNECTION_TYPES = {"openai", "openai_compatible"}


def _available_sample_fields(
    schema_map: dict[str, str], endpoint_config: EndpointConfig | None
) -> set[str]:
    fields = set(schema_map)
    if "contexts" in fields:
        fields.add("retrieval_contexts")
    if endpoint_config is not None:
        response_fields = set(endpoint_config.resolved_response_mappings())
        fields.update(response_fields)
    return fields


def _confirm_custom_model(connection: ProviderConnection, model: str) -> None:
    """For a custom connection, confirm the model is present in its live /models."""
    if connection.connection_type != "openai_compatible":
        return
    api_key = (
        decrypt_secret(connection.encrypted_key) if connection.encrypted_key else None
    )
    try:
        models = discover_models(connection.base_url, api_key)
    except DiscoveryError as exc:
        raise HTTPException(status_code=422, detail=exc.message) from exc
    if model not in models:
        raise HTTPException(
            status_code=422,
            detail="The selected model is not available on this connection",
        )


class MetricIn(BaseModel):
    key: str
    config: dict[str, Any] = Field(default_factory=dict)
    threshold: float | None = Field(default=None, ge=0, le=1)
    rubric: str | None = None

    @model_validator(mode="after")
    def merge_legacy_config(self):
        merged = dict(self.config)
        for name in ("threshold", "rubric"):
            legacy_value = getattr(self, name)
            if legacy_value is None:
                continue
            if name in merged and merged[name] != legacy_value:
                raise ValueError(
                    f"Metric config conflict for {name}: nested and legacy values differ"
                )
            merged[name] = legacy_value
        self.config = merged
        return self


class JudgeIn(BaseModel):
    # Optional together: an embedding-only selection sends no judge connection.
    connection_id: str | None = Field(default=None, min_length=1)
    model: str | None = Field(default=None, min_length=1, max_length=255)
    embedding_connection_id: str | None = Field(default=None)
    embedding_model: str | None = Field(default=None, max_length=255)


class RunIn(BaseModel):
    dataset_id: str
    name: str = Field(min_length=1, max_length=255)
    mode: Literal["static", "endpoint"]
    metrics: list[MetricIn] = Field(min_length=1)
    judge: JudgeIn | None = None
    endpoint_config: EndpointConfig | None = None


def _run_out(row: Run, summaries: list[RunSummary] | None = None) -> dict:
    return {
        "id": row.id,
        "dataset_id": row.dataset_id,
        "artifact_id": row.artifact_id,
        "name": row.name,
        "mode": row.mode,
        "metric_config": row.metric_config,
        "judge_config": row.judge_config,
        "status": row.status,
        "progress_done": row.progress_done,
        "progress_total": row.progress_total,
        "error": row.error,
        "created_at": row.created_at,
        "finished_at": row.finished_at,
        "summaries": [
            {
                "metric_key": item.metric_key,
                "mean": item.mean,
                "min": item.min,
                "max": item.max,
                "p50": item.p50,
                "pass_rate": item.pass_rate,
                "threshold": item.threshold,
                "scored_count": item.scored_count,
                "errored_count": item.errored_count,
            }
            for item in summaries or []
        ],
    }


def _get_run(
    run_id: str,
    workspace_id: str,
    db: Session,
    *,
    for_update: bool = False,
) -> Run:
    query = db.query(Run).filter_by(id=run_id, workspace_id=workspace_id)
    if for_update:
        query = query.with_for_update()
    row = query.first()
    if row is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return row


def _a(word: str) -> str:
    return "an" if word[:1] in set("aeiou") else "a"


def _validate_metric_selection(
    metrics: list[MetricIn], available_fields: set[str]
) -> tuple[
    list[tuple[MetricAdapter, dict[str, Any]]],
    frozenset[ResourceRole],
    SampleKind,
]:
    metric_keys = [item.key for item in metrics]
    if len(metric_keys) != len(set(metric_keys)):
        raise HTTPException(status_code=422, detail="Metrics must be unique")

    selected: list[tuple[MetricAdapter, dict[str, Any]]] = []
    for index, item in enumerate(metrics):
        adapter = METRICS.get(item.key)
        if adapter is None:
            raise HTTPException(status_code=422, detail=f"Unknown metric: {item.key}")
        try:
            config = adapter.validate_config(item.config)
        except ValidationError as exc:
            errors = []
            for error in exc.errors(
                include_url=False,
                include_context=False,
                include_input=False,
            ):
                errors.append(
                    {
                        **error,
                        "loc": ["body", "metrics", index, "config", *error["loc"]],
                    }
                )
            raise HTTPException(status_code=422, detail=errors) from exc
        problem = missing_config(adapter.key, config)
        if problem:
            raise HTTPException(status_code=422, detail=problem)
        selected.append((adapter, config))

    sample_kinds = {adapter.sample_kind for adapter, _ in selected}
    if len(sample_kinds) != 1:
        raise HTTPException(
            status_code=422,
            detail="Metrics with different sample kinds need a separate run",
        )
    sample_kind = next(iter(sample_kinds))
    sample_requirements = {
        "agent_trace": {"agent_trace"},
        "conversation": {"turns"},
        "multimodal": {"input", "actual_output"},
    }.get(sample_kind, set())
    missing_sample_fields = sample_requirements - available_fields
    if missing_sample_fields:
        field = sorted(missing_sample_fields)[0]
        raise HTTPException(
            status_code=422,
            detail=f"{sample_kind} samples need {_a(field)} {field} column",
        )

    resource_roles: set[ResourceRole] = set()
    for adapter, config in selected:
        missing = adapter.missing_requirements(config, available_fields)
        if missing:
            field = sorted(missing)[0]
            raise HTTPException(
                status_code=422,
                detail=f"{adapter.display_name} needs {_a(field)} {field} column",
            )
        resource_roles.update(adapter.resources(config))

    return selected, frozenset(resource_roles), sample_kind


@router.post("", status_code=201)
def create_run(
    body: RunIn,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
) -> dict:
    dataset = (
        db.query(Dataset).filter_by(id=body.dataset_id, workspace_id=ws.id).first()
    )
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")

    available_fields = _available_sample_fields(
        dataset.schema_map,
        body.endpoint_config if body.mode == "endpoint" else None,
    )
    selected, resource_roles, sample_kind = _validate_metric_selection(
        body.metrics, available_fields
    )

    if sample_kind == "multimodal" and body.mode == "endpoint":
        raise HTTPException(
            status_code=422,
            detail=(
                "Multimodal metrics cannot call a live endpoint: "
                "use Dataset answers instead"
            ),
        )

    if sample_kind == "conversation":
        # The conversation sent to an endpoint comes from the dataset; the
        # response may return turns but cannot be the only source of them.
        if "turns" not in dataset.schema_map:
            raise HTTPException(
                status_code=422,
                detail="Conversation runs need a turns column mapping",
            )
    else:
        if "input" not in dataset.schema_map:
            raise HTTPException(
                status_code=422,
                detail="Runs need an input column mapping",
            )
        if body.mode == "static" and "actual_output" not in dataset.schema_map:
            raise HTTPException(
                status_code=422,
                detail="Runs on Dataset answers need an actual_output column mapping",
            )
    if body.mode == "endpoint":
        if body.endpoint_config is None:
            raise HTTPException(
                status_code=422,
                detail="Live endpoint runs need the endpoint's URL and request settings",
            )
        per_turn = [
            adapter.display_name
            for adapter, _ in selected
            if adapter.key in RETURNED_TURN_METRICS
        ]
        if per_turn and "turns" not in body.endpoint_config.resolved_response_mappings():
            raise HTTPException(
                status_code=422,
                detail=f"{', '.join(per_turn)} read each assistant turn's "
                "retrieval context or tool calls: live runs need a turns "
                "response mapping that returns them.",
            )

    needs_judge = "judge" in resource_roles
    if needs_judge and (
        body.judge is None or not body.judge.connection_id or not body.judge.model
    ):
        raise HTTPException(
            status_code=422,
            detail="A judge connection is required for the selected metrics",
        )
    connection = None
    if needs_judge:
        assert body.judge is not None
        connection = (
            db.query(ProviderConnection)
            .filter_by(id=body.judge.connection_id, workspace_id=ws.id)
            .first()
        )
        if connection is None:
            raise HTTPException(status_code=422, detail="Provider connection not found")
        _confirm_custom_model(connection, body.judge.model)

    # Embeddings use their own connection, chosen only when a metric needs one.
    needs_embedding = "embedding" in resource_roles
    embedding_connection = None
    if needs_embedding:
        if (
            body.judge is None
            or not body.judge.embedding_connection_id
            or not body.judge.embedding_model
        ):
            raise HTTPException(
                status_code=422,
                detail="An embedding connection and model are required for the selected metrics",
            )
        embedding_connection = (
            db.query(ProviderConnection)
            .filter_by(id=body.judge.embedding_connection_id, workspace_id=ws.id)
            .first()
        )
        if embedding_connection is None:
            raise HTTPException(
                status_code=422, detail="Embedding connection not found"
            )
        if embedding_connection.connection_type not in EMBEDDING_CONNECTION_TYPES:
            raise HTTPException(
                status_code=422,
                detail="The embedding connection must be OpenAI or OpenAI-compatible",
            )
        _confirm_custom_model(embedding_connection, body.judge.embedding_model)

    endpoint_config = None
    if body.endpoint_config is not None:
        endpoint_config = body.endpoint_config.model_dump()
        endpoint_config["headers"] = {
            key: encrypt_secret(value)
            for key, value in endpoint_config["headers"].items()
        }

    judge_config: dict[str, Any] = {}
    if connection is not None or embedding_connection is not None:
        assert body.judge is not None
        judge_config = {
            **(
                {
                    "connection_id": connection.id,
                    "connection_name": connection.name,
                    "connection_type": connection.connection_type,
                    "base_url": connection.base_url,
                    "model": body.judge.model,
                }
                if connection is not None
                else {}
            ),
            "embedding_base_url": (
                embedding_connection.base_url if embedding_connection else None
            ),
            "embedding_connection_id": (
                embedding_connection.id if embedding_connection else None
            ),
            "embedding_connection_name": (
                embedding_connection.name if embedding_connection else None
            ),
            "embedding_connection_type": (
                embedding_connection.connection_type if embedding_connection else None
            ),
            "embedding_model": (
                body.judge.embedding_model if embedding_connection else None
            ),
        }

    row = Run(
        workspace_id=ws.id,
        dataset_id=dataset.id,
        name=body.name,
        mode=body.mode,
        metric_config={
            "metrics": [{"key": adapter.key, **config} for adapter, config in selected]
        },
        endpoint_config=endpoint_config,
        judge_config=judge_config,
        definition_snapshot=build_definition_snapshot(
            dataset=dataset,
            selected=selected,
            judge_connection=connection,
            judge_model=body.judge.model if body.judge is not None else None,
            embedding_connection=embedding_connection,
            embedding_model=(
                body.judge.embedding_model if body.judge is not None else None
            ),
            endpoint_config=body.endpoint_config,
        ),
        status="pending",
        progress_total=dataset.row_count,
    )
    db.add(row)
    try:
        db.flush()
    except IntegrityError as exc:
        # The dataset was deleted after it was read above.
        db.rollback()
        raise HTTPException(
            status_code=409, detail="Dataset was deleted while the run was being created"
        ) from exc
    event = OutboxEvent(
        kind="evaluate_run",
        dedupe_key=f"evaluation:{row.id}",
        payload={"run_id": row.id},
    )
    db.add(event)
    db.commit()
    from app.tasks import dispatch_outbox_event

    try:
        dispatch_outbox_event(event.id)
    except Exception:
        logger.exception(
            "Immediate evaluation dispatch failed for run %s; outbox will retry",
            row.id,
        )
    return _run_out(row)


@router.get("")
def list_runs(
    ws: Workspace = Depends(get_workspace), db: Session = Depends(get_db)
) -> list[dict]:
    rows = (
        db.query(Run)
        .filter_by(workspace_id=ws.id)
        .order_by(Run.created_at.desc())
        .all()
    )
    return [_run_out(row) for row in rows]


@router.get("/{run_id}")
def get_run(
    run_id: str,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
) -> dict:
    row = _get_run(run_id, ws.id, db)
    summaries = db.query(RunSummary).filter_by(run_id=row.id, workspace_id=ws.id).all()
    return _run_out(row, summaries)


def _result_out(item: RunResult) -> dict:
    return {
        "id": item.id,
        "row_index": item.row_index,
        "input": item.input,
        "expected": item.expected,
        "actual": item.actual,
        "contexts": item.contexts,
        "scores": item.scores,
        "error": item.error,
        "latency_ms": item.latency_ms,
        "usage": item.usage,
        "estimated_cost": item.estimated_cost,
        "in_progress": item.in_progress,
    }


# A row fails when it errored or any metric errored or fell below its threshold.
_ROW_FAILED = text(
    "jsonb_path_exists(run_results.scores, '$.* ? (@.error != null || @.passed == false)')"
)
# Histogram of every metric score of the run (rows x metrics), five 0.2-wide
# buckets where higher is better: lower-is-better scores count as 1 - score,
# as the report's quality chart shows them. Numeric, not float, so 1 - 0.8
# lands on the 0.2 edge exactly.
_SCORE_BUCKETS = text(
    """
    SELECT GREATEST(LEAST(FLOOR(
             CASE WHEN s.key = ANY(:lower_is_better)
                  THEN 1 - (s.value->>'score')::numeric
                  ELSE (s.value->>'score')::numeric END * 5
           ), 4), 0)::int, COUNT(*)
    FROM run_results r, jsonb_each(r.scores) AS s
    WHERE r.run_id = :run_id AND r.workspace_id = :workspace_id
      AND jsonb_typeof(s.value->'score') = 'number'
    GROUP BY 1
    """
).bindparams(bindparam("lower_is_better", type_=ARRAY(String)))
_LOWER_IS_BETTER = [
    key
    for key, metric in METRICS.items()
    if metric.info.get("score_direction") == "lower_is_better"
]


@router.get("/{run_id}/results")
def list_results(
    run_id: str,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    failures_only: bool = False,
    sort: str | None = None,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
) -> dict:
    """One page of rows without their heavy details (trace, conversation)."""
    row = _get_run(run_id, ws.id, db)
    run_metric_keys = [item["key"] for item in row.metric_config["metrics"]]
    if sort and sort not in run_metric_keys:
        raise HTTPException(
            status_code=422,
            detail=f"Cannot sort by '{sort}': choose one of this run's metrics "
            f"({', '.join(run_metric_keys)})",
        )
    has_details = and_(
        func.jsonb_typeof(RunResult.details) == "object",
        RunResult.details != {},
    )
    query = db.query(RunResult, has_details).filter(
        RunResult.run_id == row.id, RunResult.workspace_id == ws.id
    )
    if failures_only:
        query = query.filter(or_(RunResult.error.isnot(None), _ROW_FAILED))
    total = query.count()
    order = [RunResult.row_index]
    metric = METRICS.get(sort) if sort else None
    direction = metric.info.get("score_direction") if metric else None
    if direction in {"higher_is_better", "lower_is_better"}:
        score = RunResult.scores[(sort, "score")].as_float()
        score = score.desc() if direction == "higher_is_better" else score.asc()
        order.insert(0, score.nulls_last())
    page = query.options(
        defer(RunResult.details), defer(RunResult.response_snapshot)
    ).order_by(*order).limit(limit).offset(offset)
    buckets = [0] * 5
    for bucket, count in db.execute(
        _SCORE_BUCKETS,
        {
            "run_id": row.id,
            "workspace_id": ws.id,
            "lower_is_better": _LOWER_IS_BETTER,
        },
    ):
        buckets[bucket] = count
    return {
        "results": [
            {**_result_out(item), "has_details": bool(details)} for item, details in page
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
        "score_buckets": buckets,
    }


@router.get("/{run_id}/results/{result_id}")
def get_result(
    run_id: str,
    result_id: str,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
) -> dict:
    """One row with its details, loaded when the report opens its drill-down."""
    item = (
        db.query(RunResult)
        .filter_by(id=result_id, run_id=run_id, workspace_id=ws.id)
        .first()
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Result not found")
    return {**_result_out(item), "details": item.details}


@router.delete("/{run_id}", status_code=204)
def delete_run(
    run_id: str,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
) -> Response:
    row = _get_run(run_id, ws.id, db, for_update=True)
    if row.status == "running":
        raise HTTPException(status_code=409, detail="Running runs cannot be deleted")

    artifact = None
    if row.artifact_id is not None:
        artifact = (
            db.query(EvaluationArtifact)
            .filter_by(id=row.artifact_id, workspace_id=ws.id)
            .one()
        )
    assets = (
        db.query(EvaluationAsset)
        .filter_by(run_id=row.id, workspace_id=ws.id)
        .all()
    )
    keys = [asset.storage_path for asset in assets]
    if artifact is not None:
        keys.append(artifact.storage_path)
    events = [
        OutboxEvent(
            kind="delete_object",
            dedupe_key=f"storage:{hashlib.sha256(key.encode()).hexdigest()}",
            payload={"key": key},
        )
        for key in keys
    ]
    try:
        db.add_all(events)
        db.flush()
        db.query(OutboxEvent).filter_by(
            dedupe_key=f"evaluation:{row.id}"
        ).delete(synchronize_session=False)
        db.query(RunSummary).filter_by(
            run_id=row.id, workspace_id=ws.id
        ).delete(synchronize_session=False)
        db.query(RunResult).filter_by(
            run_id=row.id, workspace_id=ws.id
        ).delete(synchronize_session=False)
        db.query(EvaluationAsset).filter_by(
            run_id=row.id, workspace_id=ws.id
        ).delete(synchronize_session=False)
        db.delete(row)
        db.flush()
        if artifact is not None:
            db.delete(artifact)
        db.commit()
    except Exception:
        db.rollback()
        raise
    from app.tasks import dispatch_outbox_event

    for event in events:
        try:
            dispatch_outbox_event(event.id)
        except Exception:
            logger.exception(
                "Immediate run cleanup dispatch failed for run %s", run_id
            )
    return Response(status_code=204)


@router.post("/{run_id}/cancel")
def cancel_run(
    run_id: str,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
) -> dict:
    from app.tasks import interrupt_in_flight, write_summaries

    # The row lock orders this against the worker's own guarded commits.
    row = _get_run(run_id, ws.id, db, for_update=True)
    if row.status in {"completed", "failed", "cancelled"}:
        raise HTTPException(status_code=409, detail="Run is already finished")
    in_flight = db.query(RunResult).filter(
        RunResult.run_id == row.id,
        or_(
            RunResult.in_progress,
            RunResult.scores.op("@?")(
                literal("$.* ? (@.in_progress == true)", JSONPATH)
            ),
        ),
    )
    for result in in_flight:
        interrupt_in_flight(result)
    # Every stored row is now final: count them all and summarize them.
    row.progress_done = len(write_summaries(db, row))
    row.status = "cancelled"
    row.finished_at = datetime.now(timezone.utc)
    db.commit()
    summaries = db.query(RunSummary).filter_by(run_id=row.id).all()
    return _run_out(row, summaries)
