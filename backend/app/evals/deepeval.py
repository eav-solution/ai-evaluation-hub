from typing import Any

from app.evals.base import JudgeConfig, MetricScore, MetricScoringError, missing_config
from app.evals.json_schema import model_from_object_schema
from app.evals.judges import (
    deepeval_llm,
    deterministic_deepeval_llm,
    usage_snapshot,
)
from app.evals.samples import (
    AgentTraceEvent,
    AgentTraceSample,
    ConversationSample,
    EvaluationSample,
    MultimodalSample,
    ToolCall,
    conversation_actual_preview,
    conversation_input_preview,
    multimodal_input_preview,
)


_MCP_SINGLE_TURN_METRICS = {"mcp_use"}
# DeepEval 4.2 turned these into higher-is-better scores. The hub keeps their
# original direction (share of problems, lower is better) so stored runs and
# thresholds keep their meaning: threshold and score are inverted here.
_INVERTED_METRICS = {"hallucination", "toxicity", "bias"}
# Metrics that read the tools called in each assistant turn.
_TURN_TOOL_METRICS = {
    "goal_accuracy",
    "conversation_tool_correctness",
}
# Conversation MCP metrics: upstream only scores a request whose answer spans
# more than one assistant step, so tool calls become their own step.
_MCP_CONVERSATION_METRICS = {"mcp_task_completion", "multi_turn_mcp_use"}
# Scored without a judge model: built with no judge client at all.
DETERMINISTIC_METRICS = {
    "json_correctness",
    "tool_correctness",
    "agent_loop_detection",
    "exact_match",
    "pattern_match",
    "conversation_tool_correctness",
    "tool_permission",
}
# Upstream pairs each assistant turn with the user turns before it; anything
# ahead of the first user turn (a greeting) would hide the user's message.
_EXCHANGE_METRICS = {
    "turn_faithfulness",
    "turn_contextual_relevancy",
    "knowledge_retention",
    "goal_accuracy",
    "turn_contextual_precision",
    "turn_contextual_recall",
    "mcp_task_completion",
    "multi_turn_mcp_use",
}


def effective_threshold(key: str, config: dict) -> float | None:
    """The threshold rows are really judged against. DeepEval strict mode
    replaces the configured one with a perfect score (0 on the inverted,
    lower-is-better metrics)."""
    framework, name = key.split(".", 1)
    if framework == "deepeval" and config.get("strict_mode"):
        return 0.0 if name in _INVERTED_METRICS else 1.0
    return config.get("threshold")


def _from_first_user_turn(row: ConversationSample) -> ConversationSample:
    turns = row.turns
    start = next((i for i, turn in enumerate(turns) if turn.role == "user"), len(turns))
    turns = turns[start:]
    if not any(turn.role == "assistant" for turn in turns):
        raise ValueError("Conversation needs an assistant turn after a user turn")
    return row.model_copy(update={"turns": turns})


# A user's regex runs in the worker; a catastrophic one must not hang it.
PATTERN_TIMEOUT_SECONDS = 1.0


def _pattern_match(row, options: dict) -> MetricScore:
    """Same rules as DeepEval's PatternMatchMetric (both sides stripped, whole
    answer must match), on an engine that can time out."""
    import regex

    pattern = options.get("pattern", "(?s).+").strip()
    flags = regex.IGNORECASE if options.get("ignore_case") else 0
    try:
        matched = regex.fullmatch(
            pattern,
            row.actual_output.strip(),
            flags,
            timeout=PATTERN_TIMEOUT_SECONDS,
        )
    except TimeoutError as exc:
        raise ValueError(
            "Pattern took too long to match; simplify the regular expression"
        ) from exc
    score = 1.0 if matched else 0.0
    return MetricScore(
        metric="deepeval.pattern_match",
        score=score,
        reason=(
            f"The output matches the pattern {pattern!r}."
            if matched
            else f"The output does not match the pattern {pattern!r}."
        ),
        passed=score >= options.get("threshold", 1.0),
    )


_TURN_RAG_METRICS = {
    "turn_faithfulness": "Turn faithfulness",
    "turn_contextual_relevancy": "Turn contextual relevancy",
    "turn_contextual_precision": "Turn contextual precision",
    "turn_contextual_recall": "Turn contextual recall",
}
_EXPECTED_OUTCOME_METRICS = {"turn_contextual_precision", "turn_contextual_recall"}
# Conversation metrics that read per-turn retrieval context or tool calls. A
# live run must score the turns its endpoint returned, not the dataset's.
RETURNED_TURN_METRICS = frozenset(
    f"deepeval.{name}"
    for name in (*_TURN_RAG_METRICS, *_TURN_TOOL_METRICS, *_MCP_CONVERSATION_METRICS)
)


def _make_metric(name: str, judge: JudgeConfig | None, config: dict | None):
    from deepeval.metrics import (
        AgentLoopDetectionMetric,
        AnswerRelevancyMetric,
        ArgumentCorrectnessMetric,
        BiasMetric,
        ContextualRelevancyMetric,
        ConversationCompletenessMetric,
        ConversationToolCorrectnessMetric,
        ExactMatchMetric,
        FaithfulnessMetric,
        GEval,
        GoalAccuracyMetric,
        HallucinationMetric,
        ImageCoherenceMetric,
        ImageHelpfulnessMetric,
        JsonCorrectnessMetric,
        KnowledgeRetentionMetric,
        MCPTaskCompletionMetric,
        MCPUseMetric,
        MisuseMetric,
        MultiTurnMCPUseMetric,
        NonAdviceMetric,
        PIILeakageMetric,
        PlanAdherenceMetric,
        PlanQualityMetric,
        PromptAlignmentMetric,
        RoleAdherenceMetric,
        RoleViolationMetric,
        StepEfficiencyMetric,
        SummarizationMetric,
        ToxicityMetric,
        TaskCompletionMetric,
        ToolCorrectnessMetric,
        ToolPermissionMetric,
        TurnContextualPrecisionMetric,
        TurnContextualRecallMetric,
        TurnContextualRelevancyMetric,
        TurnFaithfulnessMetric,
        TurnRelevancyMetric,
    )
    from deepeval.test_case import SingleTurnParams, ToolCallParams

    options = config or {}
    # Runs are refused without it; this guards stored configs and ingestion.
    problem = missing_config(f"deepeval.{name}", options)
    if problem:
        raise ValueError(problem)
    judge_model = None
    if name not in DETERMINISTIC_METRICS:
        if judge is None:
            raise ValueError(f"DeepEval metric '{name}' requires a judge")
        judge_model = deepeval_llm(judge)
    threshold = options.get("threshold", 0.5)
    if name in _INVERTED_METRICS:
        # Rounded: 1 - 0.7 is 0.30000000000000004, which would fail a row
        # scored exactly at the threshold.
        threshold = round(1 - threshold, 9)
    common = {
        "threshold": threshold,
        "model": judge_model,
        "async_mode": False,
    }
    reasoned = {
        **common,
        # Pinned so a DEEPEVAL_EVAL_MODE setting cannot route scoring to
        # another model.
        "eval_mode": "llm",
        "include_reason": options.get("include_reason", True),
        "strict_mode": options.get("strict_mode", False),
    }
    tool_correctness = {
        "threshold": options.get("threshold", 0.5),
        "evaluation_params": [
            ToolCallParams(value) for value in options.get("evaluation_params", [])
        ],
        "include_reason": options.get("include_reason", True),
        "async_mode": False,
        "strict_mode": options.get("strict_mode", False),
        "should_exact_match": options.get("should_exact_match", False),
        "should_consider_ordering": options.get("should_consider_ordering", False),
    }
    evaluation_params = {
        "input": SingleTurnParams.INPUT,
        "actual_output": SingleTurnParams.ACTUAL_OUTPUT,
        "expected_output": SingleTurnParams.EXPECTED_OUTPUT,
        "context": SingleTurnParams.CONTEXT,
        "retrieval_contexts": SingleTurnParams.RETRIEVAL_CONTEXT,
    }
    metrics = {
        "answer_relevancy": lambda: AnswerRelevancyMetric(**reasoned),
        "faithfulness": lambda: FaithfulnessMetric(**reasoned),
        "contextual_relevancy": lambda: ContextualRelevancyMetric(**reasoned),
        "hallucination": lambda: HallucinationMetric(**reasoned),
        "prompt_alignment": lambda: PromptAlignmentMetric(
            prompt_instructions=options["prompt_instructions"],
            **reasoned,
        ),
        # Scored in code; deterministic mode also writes the reason in code
        # (the validation error) instead of a paid judge call per invalid row.
        "json_correctness": lambda: JsonCorrectnessMetric(
            expected_schema=model_from_object_schema(options["expected_schema"]),
            **{**reasoned, "eval_mode": "deterministic"},
        ),
        "toxicity": lambda: ToxicityMetric(**reasoned),
        "pii_leakage": lambda: PIILeakageMetric(**reasoned),
        "bias": lambda: BiasMetric(**reasoned),
        "geval": lambda: GEval(
            name="G-Eval",
            criteria=options.get("rubric") or "Evaluate the quality of the response.",
            evaluation_params=[
                evaluation_params[field]
                for field in options.get(
                    "evaluation_fields", ["input", "actual_output"]
                )
            ],
            strict_mode=options.get("strict_mode", False),
            **common,
        ),
        "task_completion": lambda: TaskCompletionMetric(
            task=options.get("task"),
            **reasoned,
        ),
        "tool_correctness": lambda: ToolCorrectnessMetric(
            model=deterministic_deepeval_llm(),
            eval_mode="llm",
            **tool_correctness,
        ),
        "conversation_tool_correctness": lambda: ConversationToolCorrectnessMetric(
            **tool_correctness
        ),
        "tool_permission": lambda: ToolPermissionMetric(
            allowed_tools=options.get("allowed_tools") or None,
            denied_tools=options.get("denied_tools") or None,
            threshold=options.get("threshold", 1.0),
            include_reason=options.get("include_reason", True),
            strict_mode=options.get("strict_mode", False),
        ),
        "agent_loop_detection": lambda: AgentLoopDetectionMetric(
            threshold=options.get("threshold", 0.9),
            repetition_threshold=options.get("repetition_threshold", 3),
            similarity_threshold=options.get("similarity_threshold", 0.85),
            check_tool_repetition=options.get("check_tool_repetition", True),
            check_reasoning_stagnation=options.get(
                "check_reasoning_stagnation", True
            ),
            check_call_graph_cycles=options.get("check_call_graph_cycles", True),
            include_reason=options.get("include_reason", True),
            async_mode=False,
            strict_mode=options.get("strict_mode", False),
        ),
        "conversation_completeness": lambda: ConversationCompletenessMetric(
            window_size=options.get("window_size", 3),
            **reasoned,
        ),
        "turn_relevancy": lambda: TurnRelevancyMetric(
            window_size=options.get("window_size", 10),
            **reasoned,
        ),
        "role_adherence": lambda: RoleAdherenceMetric(**reasoned),
        "mcp_task_completion": lambda: MCPTaskCompletionMetric(**reasoned),
        "mcp_use": lambda: MCPUseMetric(**reasoned),
        "exact_match": lambda: ExactMatchMetric(
            threshold=options.get("threshold", 1.0)
        ),
        "argument_correctness": lambda: ArgumentCorrectnessMetric(**reasoned),
        "step_efficiency": lambda: StepEfficiencyMetric(**reasoned),
        "turn_faithfulness": lambda: TurnFaithfulnessMetric(
            window_size=options.get("window_size", 10),
            **reasoned,
        ),
        "turn_contextual_relevancy": lambda: TurnContextualRelevancyMetric(
            window_size=options.get("window_size", 10),
            **reasoned,
        ),
        "knowledge_retention": lambda: KnowledgeRetentionMetric(**reasoned),
        "goal_accuracy": lambda: GoalAccuracyMetric(**reasoned),
        "turn_contextual_precision": lambda: TurnContextualPrecisionMetric(
            window_size=options.get("window_size", 10),
            **reasoned,
        ),
        "turn_contextual_recall": lambda: TurnContextualRecallMetric(
            window_size=options.get("window_size", 10),
            **reasoned,
        ),
        "multi_turn_mcp_use": lambda: MultiTurnMCPUseMetric(**reasoned),
        "plan_quality": lambda: PlanQualityMetric(**reasoned),
        "plan_adherence": lambda: PlanAdherenceMetric(**reasoned),
        "summarization": lambda: SummarizationMetric(
            assessment_questions=options.get("assessment_questions") or None,
            n=options.get("n", 5),
            **reasoned,
        ),
        "misuse": lambda: MisuseMetric(domain=options["domain"], **reasoned),
        "non_advice": lambda: NonAdviceMetric(
            advice_types=options["advice_types"], **reasoned
        ),
        # Upstream sets a strict threshold of 0, which passes a violation
        # (score 0); on this 0/1 metric strict means a threshold of 1.
        "role_violation": lambda: RoleViolationMetric(
            role=options["role"],
            **{
                **reasoned,
                "threshold": 1.0 if options.get("strict_mode") else threshold,
                "strict_mode": False,
            },
        ),
        "image_coherence": lambda: ImageCoherenceMetric(
            max_context_size=options.get("max_context_size"),
            threshold=options.get("threshold", 0.5),
            strict_mode=options.get("strict_mode", False),
            model=judge_model,
            async_mode=False,
        ),
        "image_helpfulness": lambda: ImageHelpfulnessMetric(
            max_context_size=options.get("max_context_size"),
            threshold=options.get("threshold", 0.5),
            strict_mode=options.get("strict_mode", False),
            model=judge_model,
            async_mode=False,
        ),
    }
    try:
        return metrics[name]()
    except KeyError as exc:
        raise ValueError(f"Unknown DeepEval metric: {name}") from exc


def _deepeval_tool_call(tool: ToolCall, mcp: bool = False):
    from deepeval.test_case import ToolCall as DeepEvalToolCall
    from deepeval.test_case.llm_test_case import ToolCallType

    # MCP-typed calls reach the MCP metrics without the optional `mcp` package
    # that Turn.mcp_tools_called would import.
    extra = {"type": ToolCallType.MCP} if mcp else {}
    return DeepEvalToolCall(
        name=tool.name,
        # DeepEval treats None as a wildcard and {} as explicitly no arguments.
        input_parameters=tool.arguments,
        output=tool.output,
        **extra,
    )


# Loop Detection only checks events typed exactly "tool" (repetition) and
# "llm" (stagnation); accept the common spellings of those two.
_EVENT_TYPE_ALIASES = {"tool_call": "tool", "function_call": "tool", "llm_call": "llm"}


def _trace_event(event: AgentTraceEvent) -> dict[str, Any]:
    event_type = event.type.strip().lower()
    return {
        "type": _EVENT_TYPE_ALIASES.get(event_type, event_type),
        "name": event.name,
        "input": event.input,
        "output": event.output,
        "details": event.details,
        "children": [_trace_event(child) for child in event.children],
    }


def _trace_dict(sample: AgentTraceSample) -> dict[str, Any]:
    return {
        "type": "agent",
        "name": "evalhub-agent-trace",
        "input": sample.input,
        "output": sample.actual_output,
        "children": [_trace_event(event) for event in sample.agent_trace],
    }


def _deepeval_turns(
    sample: ConversationSample, with_tools: bool = False, mcp: bool = False
):
    from deepeval.test_case import Turn

    turns = [
        Turn(
            role=turn.role,
            content=turn.content,
            retrieval_context=turn.retrieval_context,
            # Only metrics that read per-turn tool calls get them: DeepEval's
            # verbose log cannot serialize them.
            tools_called=(
                [_deepeval_tool_call(tool, mcp) for tool in turn.tools_called]
                or None
                if with_tools
                else None
            ),
        )
        for turn in sample.turns
        if turn.role in ("user", "assistant")
    ]
    if not any(turn.role == "user" for turn in turns) or not any(
        turn.role == "assistant" for turn in turns
    ):
        raise ValueError(
            "Conversation needs at least one user and one assistant turn"
        )
    return turns


def _mcp_steps(turns):
    """Keep a step and a reply for both MCP metrics. Upstream skips a
    two-turn interaction even when the missing tool call is the mistake."""
    from deepeval.test_case import Turn

    steps = []
    for turn in turns:
        if turn.role == "user" and steps and steps[-1].role == "user":
            # Upstream renders every turn after the first as an agent step,
            # so a second user message would pass as the agent's reply.
            steps[-1] = Turn(role="user", content=f"{steps[-1].content}\n{turn.content}")
            continue
        if turn.role == "assistant" and turn.tools_called:
            steps.append(
                Turn(
                    role="assistant",
                    content="Called MCP tools.",
                    tools_called=turn.tools_called,
                )
            )
            steps.append(Turn(role="assistant", content=turn.content))
            continue
        if turn.role == "assistant" and steps and steps[-1].role == "user":
            steps.append(
                # Upstream shows it as the agent's response: word it as a
                # note from the hub, not something the agent said.
                Turn(
                    role="assistant",
                    content="[EvalHub note: no MCP tool calls were recorded for this request]",
                )
            )
        steps.append(turn)
    return steps


def _mcp_servers(sample: ConversationSample):
    from deepeval.test_case.mcp import MCPServer

    return [
        MCPServer(server_name=server.server_name, transport=server.transport)
        for server in sample.mcp_metadata.servers
    ] or None


def _conversational_test_case(sample: ConversationSample, name: str):
    from deepeval.test_case import ConversationalTestCase

    mcp = name in _MCP_CONVERSATION_METRICS
    turns = _deepeval_turns(sample, with_tools=mcp or name in _TURN_TOOL_METRICS, mcp=mcp)
    if mcp:
        turns = _mcp_steps(turns)
    return ConversationalTestCase(
        turns=turns,
        chatbot_role=sample.chatbot_role,
        context=sample.conversation_context or None,
        expected_outcome=sample.expected_outcome,
        expected_tools=(
            [_deepeval_tool_call(tool) for tool in sample.expected_tools] or None
        ),
        mcp_servers=_mcp_servers(sample),
        metadata=sample.metadata,
        tags=sample.tags,
    )


def _mcp_llm_test_case(sample: ConversationSample):
    from deepeval.test_case import LLMTestCase
    from deepeval.test_case.mcp import (
        MCPPromptCall,
        MCPResourceCall,
        MCPToolCall,
    )

    _deepeval_turns(sample)
    tools, resources, prompts = [], [], []
    for event in sample.mcp_events:
        payload = event.payload
        if event.type == "tool":
            tools.append(
                MCPToolCall(
                    name=event.name or "",
                    args=payload.get("args", {}),
                    result=payload.get("result"),
                )
            )
        elif event.type == "resource":
            resources.append(
                MCPResourceCall(
                    uri=payload["uri"], result=payload.get("result")
                )
            )
        elif event.type == "prompt":
            prompts.append(
                MCPPromptCall(
                    name=event.name or "", result=payload.get("result")
                )
            )
        else:
            raise ValueError(f"Unsupported MCP event type: {event.type}")
    test_case = LLMTestCase(
        input=conversation_input_preview(sample),
        actual_output=conversation_actual_preview(sample),
        mcp_servers=_mcp_servers(sample),
        metadata=sample.metadata,
        tags=sample.tags,
    )
    # DeepEval imports the optional `mcp` package when these fields are
    # passed to LLMTestCase.__init__. Our typed models are sufficient for the
    # MCPUseMetric, so assign them after the base test case is validated.
    test_case.mcp_tools_called = tools or None
    test_case.mcp_resources_called = resources or None
    test_case.mcp_prompts_called = prompts or None
    return test_case


def _marker_text(
    blocks, created_ids: list[str], image_context: str | None = None
) -> str:
    from deepeval.test_case import MLLMImage

    parts = []
    for block in blocks:
        if block.type == "text":
            parts.append(block.text)
            continue
        if not block.data_base64 or not block.mime_type:
            raise ValueError("Image block was not hydrated before scoring")
        image = MLLMImage(
            dataBase64=block.data_base64,
            mimeType=block.mime_type,
        )
        created_ids.append(image._id)
        if image_context:
            parts.append(image_context)
        parts.append(str(image))
    return " ".join(parts)


def _multimodal_test_case(
    sample: MultimodalSample,
    name: str,
) -> tuple[Any, list[str]]:
    from deepeval.test_case import LLMTestCase

    if not any(block.type == "image" for block in sample.actual_output):
        # DeepEval requires an image in actual_output, even when input
        # already contains one.
        raise ValueError(
            "Multimodal sample needs at least one image block in actual_output"
        )
    created_ids: list[str] = []
    try:
        request = multimodal_input_preview(sample)
        test_case = LLMTestCase(
            input=_marker_text(sample.input, created_ids),
            actual_output=_marker_text(
                sample.actual_output,
                created_ids,
                (
                    f"User request: {request}"
                    if name == "image_helpfulness" and request
                    else None
                ),
            ),
            metadata=sample.metadata,
            tags=sample.tags,
        )
    except Exception:
        _release_marker_images(created_ids)
        raise
    return test_case, created_ids


def _release_marker_images(image_ids: list[str]) -> None:
    # DeepEval keeps strong references in a module-level registry. Release
    # only the marker images created by this score call.
    from deepeval.test_case.llm_test_case import _MLLM_IMAGE_REGISTRY

    for image_id in image_ids:
        _MLLM_IMAGE_REGISTRY.pop(image_id, None)


# Upstream refuses an empty input or answer, but these metrics can score it:
# an empty answer is simply not the expected one (Exact Match strips both
# sides), and Loop Detection reads only the trace. A space passes the check.
_SCORES_EMPTY_TEXT = {"exact_match", "agent_loop_detection"}


def _text(value: str, name: str) -> str:
    return (value or " ") if name in _SCORES_EMPTY_TEXT else value


def _test_case(row: EvaluationSample, name: str):
    from deepeval.test_case import LLMTestCase

    if isinstance(row, ConversationSample):
        if name == "role_adherence" and not row.chatbot_role:
            raise ValueError("Role adherence needs a chatbot role")
        if name in {
            "mcp_task_completion",
            "mcp_use",
            "multi_turn_mcp_use",
        } and not (row.mcp_metadata.servers):
            raise ValueError("MCP metadata needs at least one server")
        if name == "mcp_use" and not row.mcp_events:
            raise ValueError("MCP use needs at least one event")
        if name in _EXPECTED_OUTCOME_METRICS and not (
            row.expected_outcome and row.expected_outcome.strip()
        ):
            raise ValueError(f"{_TURN_RAG_METRICS[name]} needs an expected outcome")
        if name == "conversation_tool_correctness" and not row.expected_tools:
            raise ValueError(
                "Conversation tool correctness needs at least one expected tool"
            )
        if name == "multi_turn_mcp_use" and not any(
            turn.tools_called for turn in row.turns
        ):
            raise ValueError(
                "Multi-turn MCP use needs tools_called on at least one assistant turn"
            )
        if name in _EXCHANGE_METRICS:
            row = _from_first_user_turn(row)
        if name in _TURN_RAG_METRICS:
            # Upstream scores a turn without context as perfect, so one bare
            # turn would silently lift the score.
            assistant = [turn for turn in row.turns if turn.role == "assistant"]
            for number, turn in enumerate(assistant, start=1):
                if not any(chunk.strip() for chunk in turn.retrieval_context or []):
                    raise ValueError(
                        f"{_TURN_RAG_METRICS[name]} needs retrieval_context on "
                        f"every assistant turn; assistant turn {number} has none"
                    )
        if name in _MCP_SINGLE_TURN_METRICS:
            return _mcp_llm_test_case(row)
        return _conversational_test_case(row, name)

    if isinstance(row, AgentTraceSample):
        if name == "argument_correctness" and not row.tools_called:
            raise ValueError("Argument correctness needs at least one called tool")
        test_case = LLMTestCase(
            input=_text(row.input, name),
            actual_output=_text(row.actual_output, name),
            tools_called=[_deepeval_tool_call(tool) for tool in row.tools_called or []],
            expected_tools=[
                _deepeval_tool_call(tool) for tool in row.expected_tools or []
            ],
            metadata=row.metadata,
            tags=row.tags,
        )
        test_case._trace_dict = _trace_dict(row)
        return test_case

    if name == "exact_match" and not (row.expected_output or "").strip():
        raise ValueError("Exact match needs an expected output")
    return LLMTestCase(
        input=_text(row.input, name),
        actual_output=_text(row.actual_output, name),
        expected_output=row.expected_output,
        context=(
            row.context or row.retrieval_contexts
            if name == "hallucination"
            else row.context
        ),
        retrieval_context=row.retrieval_contexts,
        metadata=row.metadata,
        tags=row.tags,
    )


def score_metric(
    name: str,
    row: EvaluationSample,
    judge: JudgeConfig | None,
    config: dict | None = None,
) -> MetricScore:
    if name == "pattern_match":
        return _pattern_match(row, config or {})
    metric = _make_metric(name, judge, config)
    created_image_ids: list[str] = []
    if isinstance(row, MultimodalSample):
        test_case, created_image_ids = _multimodal_test_case(row, name)
    else:
        test_case = _test_case(row, name)
    try:
        value = float(metric.measure(test_case, _show_indicator=False))
        if name in _INVERTED_METRICS:
            value = 1 - value
        usage, estimated_cost = usage_snapshot(getattr(metric, "model", None))
        return MetricScore(
            metric=f"deepeval.{name}",
            score=value,
            reason=metric.reason,
            passed=bool(metric.is_successful()),
            usage=usage,
            estimated_cost=estimated_cost,
        )
    except Exception as exc:
        raise MetricScoringError(
            str(exc), *usage_snapshot(getattr(metric, "model", None))
        ) from exc
    finally:
        _release_marker_images(created_image_ids)
