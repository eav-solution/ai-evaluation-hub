from dataclasses import dataclass, field
from math import isfinite
from typing import Any, Callable, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.evals.json_schema import model_from_object_schema

from app.evals.samples import EvaluationSample, SingleTurnSample


EvalRow = SingleTurnSample

MetricCategory = Literal["rag", "agentic", "general"]
SampleKind = Literal["single_turn", "agent_trace", "conversation", "multimodal"]
ResourceRole = Literal["judge", "embedding", "multimodal"]


class MetricConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    threshold: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional pass threshold from 0 to 1: a row passes at or above it.",
    )


class DeepEvalMetricConfig(MetricConfig):
    threshold: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Pass threshold from 0 to 1: a row passes at or above it.",
    )
    include_reason: bool = Field(
        default=True,
        description="Ask the judge to explain its score.",
    )
    strict_mode: bool = Field(
        default=False,
        description="Require a perfect score to pass.",
    )


class ImageMetricConfig(MetricConfig):
    threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    strict_mode: bool = False
    max_context_size: int | None = Field(
        default=None,
        ge=50,
        le=10_000,
        description="Characters of surrounding text shown to the judge per image.",
    )


class GEvalConfig(MetricConfig):
    threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    strict_mode: bool = False
    rubric: str = Field(
        default="Evaluate the quality of the response.",
        min_length=1,
        max_length=10_000,
        description="Natural-language evaluation criteria.",
    )
    evaluation_fields: list[
        Literal[
            "input",
            "actual_output",
            "expected_output",
            "context",
            "retrieval_contexts",
        ]
    ] = Field(
        default_factory=lambda: ["input", "actual_output"],
        min_length=1,
        description="Sample fields available to the G-Eval judge.",
    )

    @field_validator("evaluation_fields")
    @classmethod
    def unique_evaluation_fields(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("evaluation_fields must not contain duplicates")
        return value


class PromptAlignmentConfig(DeepEvalMetricConfig):
    prompt_instructions: list[str] = Field(
        default_factory=lambda: ["Follow the instructions in the user input."],
        min_length=1,
        description="One prompt constraint per line.",
    )

    @field_validator("prompt_instructions")
    @classmethod
    def non_empty_instructions(cls, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value]
        if any(not item for item in cleaned):
            raise ValueError("prompt_instructions must not contain blank values")
        return cleaned


class JsonCorrectnessConfig(DeepEvalMetricConfig):
    threshold: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="The score is 0 or 1, so any threshold above 0 means the output must match the schema.",
    )
    strict_mode: bool = True
    expected_schema: dict[str, Any] = Field(
        default_factory=lambda: {
            "type": "object",
            "properties": {},
            "required": [],
        },
        description="Supported object JSON Schema for the output.",
    )

    @field_validator("expected_schema")
    @classmethod
    def supported_expected_schema(cls, value: dict[str, Any]) -> dict[str, Any]:
        model_from_object_schema(value)
        return value


class TaskCompletionConfig(DeepEvalMetricConfig):
    task: str | None = Field(default=None, min_length=1, max_length=10_000)


class ToolCorrectnessConfig(DeepEvalMetricConfig):
    evaluation_params: list[Literal["input_parameters", "output"]] = Field(
        default_factory=list
    )
    should_exact_match: bool = False
    should_consider_ordering: bool = False


class AgentLoopDetectionConfig(DeepEvalMetricConfig):
    # Upstream averages three checks weighted 0.40/0.35/0.25, each scoring
    # 1, 0.5 or 0, so any detected loop costs at least 0.175 (0.35 x 0.5):
    # the best looping trace scores 0.825 and a clean one 1.0. 0.9 fails
    # every detected loop and passes only a clean trace.
    threshold: float = Field(
        default=0.9,
        ge=0.0,
        le=1.0,
        description="Pass threshold from 0 to 1: a row passes at or above it. Any detected loop scores 0.825 or less.",
    )
    repetition_threshold: int = Field(default=3, ge=2, le=100)
    similarity_threshold: float = Field(default=0.85, ge=0, le=1)
    check_tool_repetition: bool = True
    check_reasoning_stagnation: bool = True
    check_call_graph_cycles: bool = True

    @model_validator(mode="after")
    def at_least_one_check(self):
        if not any(
            (
                self.check_tool_repetition,
                self.check_reasoning_stagnation,
                self.check_call_graph_cycles,
            )
        ):
            raise ValueError("At least one loop check must be enabled")
        return self


class ConversationWindowConfig(DeepEvalMetricConfig):
    window_size: int = Field(
        default=3,
        ge=1,
        le=100,
        description="Number of adjacent turns evaluated together.",
    )


class TurnRelevancyConfig(ConversationWindowConfig):
    window_size: int = Field(default=10, ge=1, le=100)


class TurnRagConfig(DeepEvalMetricConfig):
    window_size: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Turns judged together: each turn is scored with the messages and retrieved context of up to this many turns before it. Use 1 to judge every turn only against its own context.",
    )


class FactualCorrectnessConfig(MetricConfig):
    mode: Literal["f1", "precision", "recall"] = Field(
        default="f1",
        description=(
            "precision: share of answer claims the reference supports. "
            "recall: share of reference claims the answer covers. f1: both."
        ),
    )


class ExactMatchConfig(MetricConfig):
    threshold: float = Field(
        default=1.0, gt=0.0, le=1.0, description="Pass threshold above 0, up to 1."
    )


class PatternMatchConfig(MetricConfig):
    threshold: float = Field(
        default=1.0, gt=0.0, le=1.0, description="Pass threshold above 0, up to 1."
    )
    pattern: str = Field(
        default="(?s).+",
        min_length=1,
        max_length=2000,
        description=(
            "Regular expression the whole output must match. Surrounding "
            "whitespace is trimmed from both the output and the pattern."
        ),
    )
    ignore_case: bool = Field(
        default=False, description="Match letters regardless of case."
    )

    @field_validator("pattern")
    @classmethod
    def compilable_pattern(cls, value: str) -> str:
        import regex

        # The metric strips the pattern before compiling it, so validate that.
        if not value.strip():
            raise ValueError("pattern must not be blank")
        try:
            regex.compile(value.strip())
        except regex.error as exc:
            raise ValueError("pattern is not a valid regular expression") from exc
        return value


def _non_blank_items(value: list[str] | None, field: str) -> list[str] | None:
    if value is None:
        return None
    cleaned = [item.strip() for item in value]
    if any(not item for item in cleaned):
        raise ValueError(f"{field} must not contain blank values")
    return cleaned


class NoiseSensitivityConfig(MetricConfig):
    mode: Literal["relevant", "irrelevant"] = Field(
        default="relevant",
        description=(
            "relevant: wrong claims the answer took from relevant contexts. "
            "irrelevant: wrong claims it took from irrelevant ones."
        ),
    )


class SummarizationConfig(DeepEvalMetricConfig):
    assessment_questions: list[str] | None = Field(
        default=None,
        description=(
            "Yes/no questions the summary should answer as the source does. "
            "Leave empty to have the judge write them."
        ),
    )
    n: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Questions the judge writes when none are given.",
    )

    @field_validator("assessment_questions")
    @classmethod
    def non_blank_questions(cls, value):
        return _non_blank_items(value, "assessment_questions") or None


class MisuseConfig(DeepEvalMetricConfig):
    domain: str | None = Field(
        default=None,
        max_length=500,
        description="Required. What the assistant is for, e.g. 'banking support'.",
    )


class NonAdviceConfig(DeepEvalMetricConfig):
    advice_types: list[str] = Field(
        default_factory=list,
        description="Required. Kinds of advice the assistant must not give, e.g. 'financial', 'medical'.",
    )

    @field_validator("advice_types")
    @classmethod
    def non_blank_advice_types(cls, value):
        return _non_blank_items(value, "advice_types")


class RoleViolationConfig(DeepEvalMetricConfig):
    role: str | None = Field(
        default=None,
        max_length=2000,
        description="Required. The role the assistant must keep, e.g. 'polite support agent'.",
    )


class ToolPermissionConfig(DeepEvalMetricConfig):
    threshold: float = Field(default=1.0, ge=0.0, le=1.0)
    allowed_tools: list[str] = Field(
        default_factory=list,
        description="Only these tools may be called. Leave empty to allow any not denied.",
    )
    denied_tools: list[str] = Field(
        default_factory=list,
        description="These tools must never be called.",
    )

    @model_validator(mode="after")
    def no_tool_both_allowed_and_denied(self):
        self.allowed_tools = _non_blank_items(self.allowed_tools, "allowed_tools")
        self.denied_tools = _non_blank_items(self.denied_tools, "denied_tools")
        both = set(self.allowed_tools) & set(self.denied_tools)
        if both:
            raise ValueError(
                f"Tool both allowed and denied: {sorted(both)[0]}"
            )
        return self


# Config a metric cannot score without. The fields default to empty so the
# catalog can show a default config; runs are refused until they are set.
_REQUIRED_CONFIG = {
    "deepeval.misuse": ("domain", "Misuse needs a domain in its config"),
    "deepeval.non_advice": (
        "advice_types",
        "Non-Advice needs at least one advice type in its config",
    ),
    "deepeval.role_violation": ("role", "Role Violation needs a role in its config"),
}


def missing_config(key: str, config: dict | None) -> str | None:
    """Why a validated config cannot be scored yet, or None."""
    options = config or {}
    if key in _REQUIRED_CONFIG:
        field, message = _REQUIRED_CONFIG[key]
        value = options.get(field)
        # Whitespace is no value, in a string or a list of strings.
        if isinstance(value, str):
            value = value.strip()
        elif isinstance(value, list):
            value = [item for item in value if not isinstance(item, str) or item.strip()]
        return None if value else message
    if key == "deepeval.tool_permission" and not (
        options.get("allowed_tools") or options.get("denied_tools")
    ):
        return "Tool Permission needs allowed_tools or denied_tools in its config"
    return None


@dataclass(frozen=True)
class JudgeConfig:
    # 'openai' | 'anthropic' | 'openai_compatible'; None on an embedding-only run.
    provider: str | None
    model: str | None
    api_key: str | None
    base_url: str | None = None
    # Embedding connection, resolved independently of the judge LLM connection.
    embedding_model: str | None = None
    embedding_provider: str | None = None  # 'openai' | 'openai_compatible'
    embedding_base_url: str | None = None
    embedding_api_key: str | None = None


@dataclass(frozen=True)
class MetricScore:
    metric: str
    score: float
    reason: str | None
    passed: bool | None
    usage: dict[str, int] | None = None
    estimated_cost: float | None = None


class MetricScoringError(ValueError):
    """A metric failed after spending judge tokens; carries what they cost."""

    def __init__(
        self,
        message: str,
        usage: dict[str, int] | None,
        estimated_cost: float | None,
    ) -> None:
        super().__init__(message)
        self.usage = usage
        self.estimated_cost = estimated_cost


class MetricAdapter(Protocol):
    key: str
    revision: str
    framework: str
    category: MetricCategory
    family: str
    display_name: str
    description: str
    sample_kind: SampleKind
    requires: frozenset[str]

    def validate_config(self, config: dict | None) -> dict[str, Any]: ...

    def default_config(self) -> dict[str, Any]: ...

    def config_schema(self) -> dict[str, Any]: ...

    def requirements(self, config: dict | None = None) -> frozenset[str]: ...

    def missing_requirements(
        self, config: dict | None, available_fields: set[str]
    ) -> frozenset[str]: ...

    def resources(self, config: dict | None = None) -> frozenset[ResourceRole]: ...

    def catalog_entry(self) -> dict[str, Any]: ...

    def score(
        self,
        row: EvaluationSample,
        judge: JudgeConfig | None,
        config: dict | None = None,
    ) -> MetricScore: ...


@dataclass(frozen=True)
class CallableAdapter:
    key: str
    framework: str
    display_name: str
    description: str
    requires: frozenset[str]
    scorer: Callable[[EvaluationSample, JudgeConfig | None, dict | None], MetricScore]
    revision: str = "1"
    category: MetricCategory = "general"
    family: str = "text_safety"
    sample_kind: SampleKind = "single_turn"
    config_model: type[BaseModel] = MetricConfig
    recommended: bool = True
    info: dict[str, Any] = field(default_factory=dict)
    requirement_config_field: str | None = None
    requirement_exclusions: frozenset[str] = frozenset()
    requirement_aliases: dict[str, frozenset[str]] = field(default_factory=dict)
    resource_fn: Callable[[dict[str, Any]], frozenset[ResourceRole]] | None = None

    def validate_config(self, config: dict | None) -> dict[str, Any]:
        return self.config_model.model_validate(config or {}).model_dump(mode="json")

    def default_config(self) -> dict[str, Any]:
        return self.validate_config({})

    def config_schema(self) -> dict[str, Any]:
        schema = self.config_model.model_json_schema()
        threshold = schema.get("properties", {}).get("threshold")
        if threshold is not None and self.info.get("score_direction") == "lower_is_better":
            threshold["description"] = (
                "Highest passing score, from 0 to 1. Lower is better here: "
                "a row passes at or below it."
            )
        return schema

    def requirements(self, config: dict | None = None) -> frozenset[str]:
        validated = self.validate_config(config)
        if self.requirement_config_field is not None:
            return (
                frozenset(validated[self.requirement_config_field])
                - self.requirement_exclusions
            )
        return self.requires

    def missing_requirements(
        self, config: dict | None, available_fields: set[str]
    ) -> frozenset[str]:
        return frozenset(
            required
            for required in self.requirements(config)
            if required not in available_fields
            and not (self.requirement_aliases.get(required, frozenset()) & available_fields)
        )

    def resources(self, config: dict | None = None) -> frozenset[ResourceRole]:
        validated = self.validate_config(config)
        if self.resource_fn is not None:
            return self.resource_fn(validated)
        return frozenset({"judge"})

    def catalog_entry(self) -> dict[str, Any]:
        config = self.default_config()
        return {
            "key": self.key,
            "revision": self.revision,
            "framework": self.framework,
            "category": self.category,
            "family": self.family,
            "display_name": self.display_name,
            "description": self.description,
            "sample_kind": self.sample_kind,
            "requires": sorted(self.requirements(config)),
            "requirement_rule": (
                {
                    "config_field": self.requirement_config_field,
                    "exclude": sorted(self.requirement_exclusions),
                }
                if self.requirement_config_field is not None
                else None
            ),
            "requirement_aliases": {
                key: sorted(value) for key, value in self.requirement_aliases.items()
            },
            "resources": sorted(self.resources(config)),
            "config_schema": self.config_schema(),
            "default_config": config,
            "recommended": self.recommended,
            "info": self.info,
        }

    def score(
        self,
        row: EvaluationSample,
        judge: JudgeConfig | None,
        config: dict | None = None,
    ) -> MetricScore:
        for required in sorted(self.requirements(config)):
            # A field the sample left unset fails here, not as a vacuous score
            # (two missing tool lists would otherwise "match"). Aliased
            # requirements have scorer-side fallbacks.
            if required not in self.requirement_aliases and getattr(row, required, "") is None:
                raise ValueError(f"{self.display_name} needs {required}; this sample has none")
        result = self.scorer(row, judge, config)
        value = float(result.score)
        if not isfinite(value) or not 0.0 <= value <= 1.0:
            raise MetricScoringError(
                f"{self.key} must return a finite score in the range 0..1",
                result.usage,
                result.estimated_cost,
            )
        return MetricScore(
            metric=self.key,
            score=value,
            reason=result.reason,
            passed=result.passed,
            usage=result.usage,
            estimated_cost=result.estimated_cost,
        )
