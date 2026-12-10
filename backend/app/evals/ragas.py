from app.evals.base import EvalRow, JudgeConfig, MetricScore
from app.evals.judges import ragas_embeddings, ragas_llm, usage_snapshot

# Scored without an LLM, so they need no judge.
_DETERMINISTIC = {"tool_call_f1"}


def _make_metric(name: str, judge: JudgeConfig | None, config: dict | None = None):
    from ragas.metrics.collections import (
        AnswerRelevancy,
        ContextPrecisionWithReference,
        ContextRelevance,
        ContextRecall,
        FactualCorrectness,
        Faithfulness,
        ToolCallF1,
    )

    if name in _DETERMINISTIC:
        return ToolCallF1()
    if judge is None:
        raise ValueError(f"Ragas metric '{name}' requires a judge")
    llm = ragas_llm(judge)
    metrics = {
        "faithfulness": lambda: Faithfulness(llm),
        "answer_relevancy": lambda: AnswerRelevancy(llm, ragas_embeddings(judge)),
        "context_relevance": lambda: ContextRelevance(llm),
        "context_precision": lambda: ContextPrecisionWithReference(llm),
        "context_recall": lambda: ContextRecall(llm),
        "factual_correctness": lambda: FactualCorrectness(
            llm, mode=(config or {}).get("mode", "f1")
        ),
    }
    try:
        return metrics[name]()
    except KeyError as exc:
        raise ValueError(f"Unknown Ragas metric: {name}") from exc


def _tool_call_inputs(row) -> dict:
    from ragas.messages import AIMessage, HumanMessage, ToolCall

    if not row.expected_tools:
        raise ValueError("Tool Call F1 needs at least one expected tool")
    # An expected tool given by name only (no arguments) means "any arguments":
    # borrow them from a call of that name so the exact-match comparison holds.
    called_args = {}
    for tool in row.tools_called:
        called_args.setdefault(tool.name, tool.arguments)
    return {
        "user_input": [
            HumanMessage(content=row.input),
            AIMessage(
                content=row.actual_output,
                tool_calls=[
                    ToolCall(name=tool.name, args=tool.arguments)
                    for tool in row.tools_called
                ],
            ),
        ],
        "reference_tool_calls": [
            ToolCall(
                name=tool.name,
                args=tool.arguments or called_args.get(tool.name, {}),
            )
            for tool in row.expected_tools
        ],
    }


def _factual_correctness_inputs(row) -> dict:
    if row.expected_output is None:
        raise ValueError("Factual correctness needs an expected output")
    return {"response": row.actual_output, "reference": row.expected_output}


# Built per metric: each reads only the fields its own sample kind has.
_INPUTS = {
    "faithfulness": lambda row: {
        "user_input": row.input,
        "response": row.actual_output,
        "retrieved_contexts": row.retrieval_contexts,
    },
    "answer_relevancy": lambda row: {
        "user_input": row.input,
        "response": row.actual_output,
    },
    "context_relevance": lambda row: {
        "user_input": row.input,
        "retrieved_contexts": row.retrieval_contexts,
    },
    "context_precision": lambda row: {
        "user_input": row.input,
        "reference": row.expected_output,
        "retrieved_contexts": row.retrieval_contexts,
    },
    "context_recall": lambda row: {
        "user_input": row.input,
        "reference": row.expected_output,
        "retrieved_contexts": row.retrieval_contexts,
    },
    "factual_correctness": _factual_correctness_inputs,
    "tool_call_f1": _tool_call_inputs,
}


def score_metric(
    name: str,
    row: EvalRow,
    judge: JudgeConfig | None,
    config: dict | None = None,
) -> MetricScore:
    if name not in _INPUTS:
        raise ValueError(f"Unknown Ragas metric: {name}")
    # Inputs first: a sample missing its data fails before a judge client is built.
    inputs = _INPUTS[name](row)
    metric = _make_metric(name, judge, config)
    result = metric.score(**inputs)
    threshold = (config or {}).get("threshold")
    value = float(result.value)
    usage, estimated_cost = usage_snapshot(getattr(metric, "llm", None))
    return MetricScore(
        metric=f"ragas.{name}",
        score=value,
        reason=result.reason,
        passed=value >= threshold if threshold is not None else None,
        usage=usage,
        estimated_cost=estimated_cost,
    )
