import csv
import io
import json
from collections.abc import Iterable, Iterator
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.datasets import FORMULA_PREFIXES
from app.evals.registry import METRICS
from app.models import Run, RunResult, RunSummary

_environment = Environment(
    loader=FileSystemLoader(Path(__file__).parent / "templates"),
    autoescape=select_autoescape(("html",)),
)
# Readable JSON for <pre> blocks: keeps non-ASCII text (Vietnamese) as is.
# Returns a plain str, so autoescape still escapes it.
_environment.filters["pretty_json"] = lambda value: json.dumps(
    value, ensure_ascii=False, indent=2, default=str
)


def _datetime(value):
    return value.isoformat() if value is not None else None


def _json(value):
    return json.dumps(value, ensure_ascii=False) if value is not None else None


def _other_result_details(
    details: dict,
    sample: dict,
    typed_fields: set[str],
    extra_sample: dict | None = None,
) -> dict | None:
    other_details = dict(details)
    other_sample = {
        key: value for key, value in sample.items() if key not in typed_fields
    }
    other_sample.update(extra_sample or {})
    for key in ("metadata", "tags", "source", "expected_outcome"):
        if not other_sample.get(key):
            other_sample.pop(key, None)
    source = other_sample.get("source")
    if isinstance(source, dict) and not (
        source.get("event_id") or source.get("external_id")
    ):
        other_sample.pop("source", None)
    if other_sample:
        other_details["sample"] = other_sample
    else:
        other_details.pop("sample", None)
    return other_details or None


def _result_detail_view(details: dict | None) -> dict:
    sample = details.get("sample") if isinstance(details, dict) else None
    if not isinstance(sample, dict):
        return {
            "trusted_context": None,
            "agent_trace": None,
            "tools_called": None,
            "expected_tools": None,
            "turns": None,
            "chatbot_role": None,
            "conversation_context": None,
            "mcp_events": None,
            "input_blocks": None,
            "output_blocks": None,
            "other_details": details or None,
        }

    trusted_context = sample.get("context")
    if sample.get("kind") == "multimodal":
        typed_fields = {
            "kind",
            "input",
            "actual_output",
            "normalizer_revision",
        }
        return {
            "trusted_context": None,
            "agent_trace": None,
            "tools_called": None,
            "expected_tools": None,
            "turns": None,
            "chatbot_role": None,
            "conversation_context": None,
            "mcp_events": None,
            "input_blocks": sample.get("input"),
            "output_blocks": sample.get("actual_output"),
            "other_details": _other_result_details(
                details, sample, typed_fields
            ),
        }
    if sample.get("kind") == "conversation":
        typed_fields = {
            "kind",
            "turns",
            "chatbot_role",
            "conversation_context",
            "expected_tools",
            "mcp_metadata",
            "mcp_events",
            "normalizer_revision",
        }
        mcp_metadata = sample.get("mcp_metadata")
        extra_sample = (
            {"mcp_metadata": mcp_metadata}
            if isinstance(mcp_metadata, dict) and mcp_metadata.get("servers")
            else None
        )
        return {
            "trusted_context": None,
            "agent_trace": None,
            "tools_called": None,
            "expected_tools": sample.get("expected_tools") or None,
            "turns": sample.get("turns"),
            "chatbot_role": sample.get("chatbot_role"),
            "conversation_context": sample.get("conversation_context") or None,
            "mcp_events": sample.get("mcp_events") or None,
            "input_blocks": None,
            "output_blocks": None,
            "other_details": _other_result_details(
                details,
                sample,
                typed_fields,
                extra_sample,
            ),
        }
    if sample.get("kind") != "agent_trace":
        return {
            "trusted_context": trusted_context,
            "agent_trace": None,
            "tools_called": None,
            "expected_tools": None,
            "turns": None,
            "chatbot_role": None,
            "conversation_context": None,
            "mcp_events": None,
            "input_blocks": None,
            "output_blocks": None,
            "other_details": details,
        }

    typed_fields = {
        "kind",
        "context",
        "agent_trace",
        "tools_called",
        "expected_tools",
        "normalizer_revision",
    }
    return {
        "trusted_context": trusted_context,
        "agent_trace": sample.get("agent_trace"),
        "tools_called": sample.get("tools_called"),
        "expected_tools": sample.get("expected_tools"),
        "turns": None,
        "chatbot_role": None,
        "conversation_context": None,
        "mcp_events": None,
        "input_blocks": None,
        "output_blocks": None,
        "other_details": _other_result_details(details, sample, typed_fields),
    }


def build_payload(
    run: Run,
    summaries: list[RunSummary],
    results: list[RunResult],
) -> dict:
    return {
        "run": {
            "id": run.id,
            "dataset_id": run.dataset_id,
            "artifact_id": run.artifact_id,
            "name": run.name,
            "mode": run.mode,
            "status": run.status,
            "metric_config": run.metric_config,
            "progress_done": run.progress_done,
            "progress_total": run.progress_total,
            "error": run.error,
            "created_at": _datetime(run.created_at),
            "finished_at": _datetime(run.finished_at),
        },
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
            for item in summaries
        ],
        "results": [_result_payload(item) for item in results],
    }


def _result_payload(item: RunResult) -> dict:
    return {
        "row_index": item.row_index,
        "input": item.input,
        "expected": item.expected,
        "actual": item.actual,
        "contexts": item.contexts,
        "scores": item.scores,
        "error": item.error,
        "latency_ms": item.latency_ms,
        "details": item.details,
        "usage": item.usage,
        "estimated_cost": item.estimated_cost,
    }


def csv_safe(value):
    """Prefix text a spreadsheet would run as a formula (OWASP CSV injection),
    also after leading spaces an importer may trim. Numbers, booleans and None
    pass through unchanged."""
    if isinstance(value, str) and (
        value.startswith(FORMULA_PREFIXES)
        or value.lstrip().startswith(FORMULA_PREFIXES)
    ):
        return "'" + value
    return value


def iter_json(
    run: Run,
    summaries: list[RunSummary],
    results: Iterable[RunResult],
) -> Iterator[str]:
    """The build_payload document, written one result at a time."""
    head = build_payload(run, summaries, [])
    yield (
        f'{{"run": {json.dumps(head["run"], ensure_ascii=False)}, '
        f'"summaries": {json.dumps(head["summaries"], ensure_ascii=False)}, '
        '"results": ['
    )
    for index, item in enumerate(results):
        separator = ", " if index else ""
        yield separator + json.dumps(_result_payload(item), ensure_ascii=False)
    yield "]}"


def render_csv(run: Run, results: list[RunResult]) -> str:
    return "".join(iter_csv(run, results))


def iter_csv(run: Run, results: Iterable[RunResult]) -> Iterator[str]:
    """The CSV export, yielded row by row so large runs can stream."""
    metric_keys = [item["key"] for item in run.metric_config["metrics"]]
    base_fields = [
        "row_index",
        "input",
        "expected",
        "actual",
        "contexts",
        "error",
        "latency_ms",
        "details",
        "usage",
        "estimated_cost",
    ]
    metric_fields = [
        f"{key}.{field}"
        for key in metric_keys
        for field in ("score", "passed", "reason", "error")
    ]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=base_fields + metric_fields)
    writer.writeheader()
    yield output.getvalue()
    output.seek(0)
    output.truncate()
    for result in results:
        row = {
            "row_index": result.row_index,
            "input": result.input,
            "expected": result.expected,
            "actual": result.actual,
            "contexts": _json(result.contexts),
            "error": result.error,
            "latency_ms": result.latency_ms,
            "details": _json(result.details),
            "usage": _json(result.usage),
            "estimated_cost": result.estimated_cost,
        }
        for key in metric_keys:
            score = result.scores.get(key, {})
            for field in ("score", "passed", "reason", "error"):
                value = score.get(field)
                if isinstance(value, bool):
                    value = str(value).lower()
                row[f"{key}.{field}"] = value
        writer.writerow({field: csv_safe(value) for field, value in row.items()})
        yield output.getvalue()
        output.seek(0)
        output.truncate()


MODE_LABELS = {
    "static": "Dataset answers",
    "endpoint": "Live endpoint",
    "ingestion": "Sample submitted through the API",
}


def render_html(
    run: Run,
    summaries: list[RunSummary],
    results: list[RunResult],
) -> str:
    template = _environment.get_template("report.html")
    metric_keys = [item["key"] for item in run.metric_config["metrics"]]
    # Historical metrics missing from the registry keep their raw key.
    labels = {
        key: METRICS[key].display_name if key in METRICS else key
        for key in metric_keys
    }
    directions = {
        key: METRICS[key].info.get("score_direction") if key in METRICS else None
        for key in metric_keys
    }
    # Same picture as the app's "Comparable quality" chart: higher is better,
    # lower-is-better means shown as 1 - mean, unknown directions left out.
    chart = []
    for item in summaries:
        direction = directions.get(item.metric_key)
        if item.mean is None or direction not in {"higher_is_better", "lower_is_better"}:
            continue
        inverted = direction == "lower_is_better"
        quality = 1 - item.mean if inverted else item.mean
        label = labels.get(item.metric_key, item.metric_key)
        chart.append(
            {
                "label": label + (" (inverted)" if inverted else ""),
                "quality": quality,
                "inverted": inverted,
                "width": max(0, min(100, quality * 100)),
            }
        )
    return template.render(
        run=run,
        mode_label=MODE_LABELS.get(run.mode, run.mode),
        latency_label="Endpoint latency" if run.mode == "endpoint" else "Processing time",
        summaries=summaries,
        results=results,
        detail_views={
            item.id: _result_detail_view(item.details) for item in results
        },
        metric_keys=metric_keys,
        labels=labels,
        directions=directions,
        chart=chart,
    )
