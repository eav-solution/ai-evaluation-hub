import json
from typing import Any

from app.evals.base import SampleKind
from app.evals.samples import (
    AgentTraceSample,
    ConversationSample,
    ConversationTurn,
    EvaluationSample,
    MultimodalSample,
    SampleSource,
    SingleTurnSample,
)


_MISSING = object()
_AGENT_STRUCTURED_FIELDS = ("agent_trace", "tools_called", "expected_tools")
_CONVERSATION_STRUCTURED_FIELDS = (
    "turns",
    "mcp_metadata",
    "mcp_events",
    "expected_tools",
)


def _mapped_value(
    source: dict[str, Any],
    schema_map: dict[str, str],
    field: str,
    overrides: dict[str, Any],
):
    if field in overrides:
        return overrides[field]
    column = schema_map.get(field)
    if column is None:
        return _MISSING
    return source.get(column, _MISSING)


def _structured_value(value: Any, field: str, column: str) -> Any:
    if not isinstance(value, str):
        return value
    try:
        return json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid {field} in column '{column}': expected valid JSON") from exc


def _content_blocks(value: Any, field: str, column: str) -> Any:
    decoded = value
    if isinstance(value, str) and value.lstrip().startswith(("[", "{", '"')):
        decoded = _structured_value(value, field, column)
    if isinstance(decoded, str):
        return [{"type": "text", "text": decoded}]
    return decoded


def text_value(value: Any) -> str:
    """Strings as they are; anything else (a JSON answer) as JSON text."""
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def _optional_text(value: Any) -> str | None:
    return None if value is _MISSING or value is None else text_value(value)


def _contexts(value: Any) -> list[str] | None:
    if value is _MISSING or value is None:
        return None
    if isinstance(value, str):
        if not value.strip():
            return None  # a blank cell is no context, not one empty context
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            parsed = value
        value = parsed
    if isinstance(value, list):
        return [text_value(item) for item in value]
    return [text_value(value)]


def _sample_source(source_ref: SampleSource | dict[str, Any] | None) -> SampleSource | None:
    if source_ref is None or isinstance(source_ref, SampleSource):
        return source_ref
    return SampleSource.model_validate(source_ref)


def _conversation_sample(
    source: dict[str, Any],
    schema_map: dict[str, str],
    response_fields: dict[str, Any],
    source_ref: SampleSource | dict[str, Any] | None,
) -> ConversationSample:
    structured: dict[str, Any] = {}
    for field in _CONVERSATION_STRUCTURED_FIELDS:
        value = _mapped_value(source, schema_map, field, response_fields)
        if value is _MISSING or value is None:
            if field == "turns":
                raise ValueError("Mapped turns value is missing")
            continue
        column = schema_map.get(field, field)
        structured[field] = _structured_value(value, field, column)

    chatbot_role = _mapped_value(
        source, schema_map, "chatbot_role", response_fields
    )
    conversation_context = _mapped_value(
        source, schema_map, "conversation_context", response_fields
    )
    expected_outcome = _mapped_value(
        source, schema_map, "expected_outcome", response_fields
    )
    metadata = _mapped_value(source, schema_map, "metadata", response_fields)
    tags = _mapped_value(source, schema_map, "tags", response_fields)
    sample = ConversationSample(
        **structured,
        chatbot_role=_optional_text(chatbot_role),
        conversation_context=_contexts(conversation_context) or [],
        expected_outcome=_optional_text(expected_outcome),
        metadata={} if metadata is _MISSING or metadata is None else metadata,
        tags=[] if tags is _MISSING or tags is None else tags,
        source=_sample_source(source_ref),
    )
    if "actual_output" in response_fields and "turns" not in response_fields:
        # A live answer without returned turns is the reply being evaluated:
        # it replaces the dataset's last assistant reply, or follows a
        # conversation that ends with the user.
        turns = list(sample.turns)
        reply = ConversationTurn(
            role="assistant", content=text_value(response_fields["actual_output"])
        )
        last = next(
            (i for i in reversed(range(len(turns))) if turns[i].role == "assistant"),
            None,
        )
        if last is None or turns[-1].role == "user":
            turns.append(reply)
        else:
            turns[last] = reply
        sample.turns = turns
    return sample


def normalize_sample(
    sample_kind: SampleKind,
    source: dict[str, Any],
    schema_map: dict[str, str],
    overrides: dict[str, Any] | None = None,
    source_ref: SampleSource | dict[str, Any] | None = None,
) -> EvaluationSample:
    response_fields = overrides or {}
    if "retrieval_contexts" not in schema_map and "contexts" in schema_map:
        # Legacy name for retrieval contexts; an explicit mapping wins.
        schema_map = {**schema_map, "retrieval_contexts": schema_map["contexts"]}
    if sample_kind == "conversation":
        return _conversation_sample(
            source,
            schema_map,
            response_fields,
            source_ref,
        )
    input_value = _mapped_value(source, schema_map, "input", response_fields)
    actual_output = _mapped_value(source, schema_map, "actual_output", response_fields)
    if input_value is _MISSING or input_value is None:
        raise ValueError("Mapped input value is missing")
    if actual_output is _MISSING or actual_output is None:
        raise ValueError("Mapped actual_output value is missing")

    if sample_kind == "multimodal":
        metadata = _mapped_value(source, schema_map, "metadata", response_fields)
        tags = _mapped_value(source, schema_map, "tags", response_fields)
        return MultimodalSample(
            input=_content_blocks(
                input_value,
                "input",
                schema_map.get("input", "input"),
            ),
            actual_output=_content_blocks(
                actual_output,
                "actual_output",
                schema_map.get("actual_output", "actual_output"),
            ),
            metadata=({} if metadata is _MISSING or metadata is None else metadata),
            tags=[] if tags is _MISSING or tags is None else tags,
            source=_sample_source(source_ref),
        )

    common = {
        "input": text_value(input_value),
        "actual_output": text_value(actual_output),
        "source": _sample_source(source_ref),
    }
    if sample_kind == "single_turn":
        expected_output = _mapped_value(
            source, schema_map, "expected_output", response_fields
        )
        rubrics = _mapped_value(source, schema_map, "rubrics", response_fields)
        return SingleTurnSample(
            rubrics=(
                None
                if rubrics is _MISSING or rubrics is None or rubrics == ""
                else _structured_value(
                    rubrics, "rubrics", schema_map.get("rubrics", "rubrics")
                )
            ),
            **common,
            expected_output=_optional_text(expected_output),
            context=_contexts(
                _mapped_value(source, schema_map, "context", response_fields)
            ),
            retrieval_contexts=_contexts(
                _mapped_value(
                    source,
                    schema_map,
                    "retrieval_contexts",
                    response_fields,
                )
            ),
        )

    if sample_kind == "agent_trace":
        structured: dict[str, Any] = {}
        for field in _AGENT_STRUCTURED_FIELDS:
            value = _mapped_value(source, schema_map, field, response_fields)
            if value is _MISSING or value is None:
                if field == "agent_trace":
                    raise ValueError("Mapped agent_trace value is missing")
                # Left unset (None): a missing tool list is not an empty one.
                continue
            column = schema_map.get(field, field)
            structured[field] = _structured_value(value, field, column)
        metadata = _mapped_value(source, schema_map, "metadata", response_fields)
        tags = _mapped_value(source, schema_map, "tags", response_fields)
        return AgentTraceSample(
            **common,
            **structured,
            metadata={} if metadata is _MISSING or metadata is None else metadata,
            tags=[] if tags is _MISSING or tags is None else tags,
        )

    raise ValueError(f"Sample kind '{sample_kind}' is not supported by this normalizer")
