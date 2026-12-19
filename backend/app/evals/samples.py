from typing import Annotated, Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

NORMALIZER_REVISION = "1"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SampleSource(StrictModel):
    row_index: int | None = Field(default=None, ge=0)
    event_id: str | None = None
    external_id: str | None = None


class SampleMetadata(StrictModel):
    source: SampleSource | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)
    normalizer_revision: str = NORMALIZER_REVISION


class ToolCall(StrictModel):
    name: str = Field(min_length=1)
    # None only on an expected tool given by name alone: any arguments match.
    arguments: dict[str, Any] | None = Field(default_factory=dict)
    output: Any = None
    error: str | None = None


def _tool_name_shorthand(value):
    if not isinstance(value, list):
        return value  # None stays unset; anything else is left for validation
    # An expected tool named without arguments matches a call with any.
    return [
        {"name": item, "arguments": None}
        if isinstance(item, str)
        else {"arguments": None, **item}
        if isinstance(item, dict)
        else item
        for item in value
    ]


RUBRIC_KEYS = tuple(f"score{n}_description" for n in range(1, 6))


class AgentTraceEvent(StrictModel):
    type: str = Field(min_length=1)
    name: str | None = None
    input: Any = None
    output: Any = None
    details: dict[str, Any] = Field(default_factory=dict)
    children: list["AgentTraceEvent"] = Field(default_factory=list)


class ConversationTurn(StrictModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    # What was retrieved for, and which tools were called in, this assistant turn.
    retrieval_context: list[str] | None = None
    tools_called: list[ToolCall] = Field(default_factory=list)

    @model_validator(mode="after")
    def turn_data_belongs_to_assistant(self):
        if self.role != "assistant" and (self.retrieval_context or self.tools_called):
            raise ValueError(
                "Only assistant turns may carry retrieval_context or tools_called"
            )
        return self


class MCPEvent(StrictModel):
    type: str = Field(min_length=1)
    name: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class MCPServerInfo(StrictModel):
    server_name: str = Field(min_length=1)
    transport: str | None = None


class MCPMetadata(StrictModel):
    servers: list[MCPServerInfo] = Field(default_factory=list)


class TextBlock(StrictModel):
    type: Literal["text"] = "text"
    text: str


class ImageBlock(StrictModel):
    type: Literal["image"] = "image"
    asset_id: str | None = Field(default=None, min_length=1)
    url: str | None = Field(default=None, min_length=1)
    mime_type: str | None = None
    data_base64: str | None = Field(default=None, exclude=True)

    @model_validator(mode="after")
    def exactly_one_source(self):
        if bool(self.asset_id) == bool(self.url):
            raise ValueError("Image blocks need exactly one of asset_id or url")
        return self


ContentBlock = Annotated[TextBlock | ImageBlock, Field(discriminator="type")]


class SingleTurnSample(SampleMetadata):
    kind: Literal["single_turn"] = "single_turn"
    input: str
    actual_output: str
    expected_output: str | None = None
    context: list[str] | None = None
    retrieval_contexts: list[str] | None = None
    # Per-row rubric: what a 1, 2, 3, 4 and 5 look like for this answer.
    rubrics: dict[str, str] | None = None

    @field_validator("rubrics")
    @classmethod
    def five_point_rubric(cls, value):
        if value is None:
            return value
        if set(value) != set(RUBRIC_KEYS):
            raise ValueError(
                "rubrics must have exactly the keys " + ", ".join(RUBRIC_KEYS)
            )
        if any(not text.strip() for text in value.values()):
            raise ValueError("rubrics must not contain blank descriptions")
        return {key: value[key] for key in RUBRIC_KEYS}

    @property
    def contexts(self) -> list[str] | None:
        return self.retrieval_contexts


class AgentTraceSample(SampleMetadata):
    kind: Literal["agent_trace"] = "agent_trace"
    input: str
    actual_output: str
    agent_trace: list[AgentTraceEvent] = Field(min_length=1)
    # None when the record has no such list; [] when it says there were none.
    tools_called: list[ToolCall] | None = None
    expected_tools: list[ToolCall] | None = None

    @field_validator("expected_tools", mode="before")
    @classmethod
    def tool_name_shorthand(cls, value):
        return _tool_name_shorthand(value)


class ConversationSample(SampleMetadata):
    kind: Literal["conversation"] = "conversation"
    turns: list[ConversationTurn] = Field(min_length=1)
    chatbot_role: str | None = None
    conversation_context: list[str] = Field(default_factory=list)
    mcp_metadata: MCPMetadata = Field(default_factory=MCPMetadata)
    mcp_events: list[MCPEvent] = Field(default_factory=list)
    # What a successful conversation should end with.
    expected_outcome: str | None = None
    expected_tools: list[ToolCall] = Field(default_factory=list)

    @field_validator("expected_tools", mode="before")
    @classmethod
    def tool_name_shorthand(cls, value):
        return _tool_name_shorthand([] if value is None else value)


def conversation_input_preview(sample: "ConversationSample") -> str:
    return next(
        (turn.content for turn in sample.turns if turn.role == "user"), ""
    )


def conversation_actual_preview(sample: "ConversationSample") -> str:
    return next(
        (
            turn.content
            for turn in reversed(sample.turns)
            if turn.role == "assistant"
        ),
        "",
    )


class MultimodalSample(SampleMetadata):
    kind: Literal["multimodal"] = "multimodal"
    input: list[ContentBlock] = Field(min_length=1)
    actual_output: list[ContentBlock] = Field(min_length=1)
    expected_output: list[ContentBlock] | None = None


def multimodal_input_preview(sample: "MultimodalSample") -> str:
    return " ".join(
        block.text for block in sample.input if block.type == "text"
    ).strip()


def multimodal_actual_preview(sample: "MultimodalSample") -> str:
    return " ".join(
        block.text for block in sample.actual_output if block.type == "text"
    ).strip()


EvaluationSample = Annotated[
    SingleTurnSample | AgentTraceSample | ConversationSample | MultimodalSample,
    Field(discriminator="kind"),
]
