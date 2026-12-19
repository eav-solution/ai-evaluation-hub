from typing import Literal, TypedDict


ScoreDirection = Literal["higher_is_better", "lower_is_better"]
CheckOutcome = Literal["pass", "fail", "neutral"]


class ExampleInput(TypedDict):
    label: str
    value: str


class ExampleCheck(TypedDict):
    outcome: CheckOutcome
    text: str


class MetricExample(TypedDict):
    title: str
    inputs: list[ExampleInput]
    checks: list[ExampleCheck]
    result: str


class ImprovementTip(TypedDict):
    area: str
    text: str


class MetricInfo(TypedDict):
    meaning: str
    score_direction: ScoreDirection
    calculation_steps: list[str]
    formula: str
    examples: list[MetricExample]
    improvement_tips: list[ImprovementTip]
    required_data: list[str]


def _example(
    title: str,
    inputs: list[tuple[str, str]],
    checks: list[tuple[CheckOutcome, str]],
    result: str,
) -> MetricExample:
    return {
        "title": title,
        "inputs": [{"label": label, "value": value} for label, value in inputs],
        "checks": [{"outcome": outcome, "text": text} for outcome, text in checks],
        "result": result,
    }


def _tips(*items: tuple[str, str]) -> list[ImprovementTip]:
    return [{"area": area, "text": text} for area, text in items]


# Ragas 0.4.4 no longer sends temperature or top_p to Anthropic judges.
_RAGAS_ANTHROPIC_TIP = (
    "On Anthropic judges Ragas no longer fixes the temperature, so scores can "
    "vary more between runs: compare runs scored by the same judge."
)


METRIC_INFO: dict[str, MetricInfo] = {
    "ragas.faithfulness": {
        "meaning": (
            "Measures whether claims in the answer are supported by the "
            "retrieved contexts."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Break the generated answer into individual factual claims.",
            "Use the evaluator model to check each claim against the retrieved contexts.",
            "Divide the supported claims by the total number of claims.",
        ],
        "formula": "Faithfulness = supported claims / total claims",
        "examples": [
            _example(
                "Fully supported",
                [
                    (
                        "Context",
                        "Paris is France's capital. The Eiffel Tower is in Paris.",
                    ),
                    (
                        "Answer",
                        "Paris is France's capital and home to the Eiffel Tower.",
                    ),
                ],
                [("pass", "Capital of France"), ("pass", "Eiffel Tower in Paris")],
                "2 / 2 supported = 1.00",
            ),
            _example(
                "Partially supported",
                [
                    ("Context", "Paris is the capital of France."),
                    (
                        "Answer",
                        "Paris is France's capital and hosted the 2012 Olympics.",
                    ),
                ],
                [("pass", "Capital of France"), ("fail", "Hosted the 2012 Olympics")],
                "1 / 2 supported = 0.50",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Retrieval",
                "Remove irrelevant or conflicting contexts and add reranking.",
            ),
            (
                "Generation",
                "Require answers to use supplied evidence and abstain when it is missing.",
            ),
            ("Data", "Add source material for recurring unsupported questions."),
            ("Judge", _RAGAS_ANTHROPIC_TIP),
        ),
        "required_data": ["input", "actual_output", "retrieval_contexts"],
    },
    "ragas.answer_relevancy": {
        "meaning": (
            "Measures how directly the answer addresses the input, without judging "
            "whether the answer is factually correct."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Generate several likely questions from the answer.",
            "Embed the generated questions and the original input.",
            "Average their cosine similarities to produce the relevancy score.",
            "Set the score to zero when the answer is noncommittal or evasive.",
        ],
        "formula": (
            "Answer relevancy = mean cosine similarity(generated questions, input); "
            "noncommittal answers score 0"
        ),
        "examples": [
            _example(
                "Direct answer",
                [
                    ("Input", "What is the capital of France?"),
                    ("Answer", "Paris is the capital of France."),
                ],
                [("pass", "The reverse-generated question matches the input intent.")],
                "High semantic similarity -> high score",
            ),
            _example(
                "Off-topic answer",
                [
                    ("Input", "What is the capital of France?"),
                    ("Answer", "France has many historic cities and museums."),
                ],
                [
                    (
                        "fail",
                        "The reverse-generated question does not identify the requested capital.",
                    )
                ],
                "Low semantic similarity -> low score",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Generation",
                "Answer the requested intent directly before adding supporting detail.",
            ),
            ("Prompt", "Specify the expected scope and output format."),
            ("Judge", _RAGAS_ANTHROPIC_TIP),
        ),
        "required_data": ["input", "actual_output"],
    },
    "ragas.context_relevance": {
        "meaning": (
            "Measures whether the retrieved contexts are pertinent to the user's input."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Combine the retrieved contexts for the input.",
            "Use two independent judge prompts to rate context relevancy.",
            "Average the normalized judge ratings into a score from zero to one.",
        ],
        "formula": "Context relevancy = mean(normalized dual-judge ratings)",
        "examples": [
            _example(
                "Relevant retrieval",
                [
                    ("Input", "When was Einstein born?"),
                    ("Contexts", "Albert Einstein was born on March 14, 1879."),
                ],
                [("pass", "The context directly supplies the requested fact.")],
                "Both judges rate the context as relevant -> high score",
            ),
            _example(
                "Unrelated retrieval",
                [
                    ("Input", "When was Einstein born?"),
                    ("Contexts", "The Pacific Ocean is the largest ocean."),
                ],
                [("fail", "The context does not address Einstein or his birth date.")],
                "Both judges rate the context as irrelevant -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Retrieval", "Rewrite ambiguous queries and add semantic reranking."),
            ("Data", "Remove noisy chunks and improve document metadata."),
            ("Judge", _RAGAS_ANTHROPIC_TIP),
        ),
        "required_data": ["input", "retrieval_contexts"],
    },
    "ragas.context_precision": {
        "meaning": "Measures whether relevant retrieved chunks are ranked ahead of irrelevant chunks.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Judge each retrieved context against the input and reference answer.",
            "Calculate precision at every rank containing a relevant context.",
            "Average those precision values so earlier relevant chunks contribute more.",
        ],
        "formula": "Context precision = sum(precision@k x relevance@k) / relevant contexts",
        "examples": [
            _example(
                "Relevant first",
                [("Contexts", "[Paris is the capital, unrelated travel note]")],
                [
                    ("pass", "The relevant chunk is ranked first."),
                    ("neutral", "Noise appears later."),
                ],
                "Relevant-first ranking -> high precision",
            ),
            _example(
                "Noise first",
                [("Contexts", "[unrelated travel note, Paris is the capital]")],
                [
                    ("fail", "Noise is ranked before evidence."),
                    ("pass", "The evidence is eventually retrieved."),
                ],
                "Late relevant chunk -> lower precision",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Retrieval",
                "Add a reranker and tune top-k to prioritize the strongest evidence.",
            ),
            (
                "Data",
                "Improve chunk boundaries and remove duplicate or boilerplate chunks.",
            ),
            ("Judge", _RAGAS_ANTHROPIC_TIP),
        ),
        "required_data": ["input", "expected_output", "retrieval_contexts"],
    },
    "ragas.context_recall": {
        "meaning": "Measures how much of the reference answer is supported by the retrieved contexts.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Break the reference answer into factual claims.",
            "Check whether each reference claim can be attributed to the retrieved contexts.",
            "Divide supported reference claims by all reference claims.",
        ],
        "formula": "Context recall = supported reference claims / total reference claims",
        "examples": [
            _example(
                "Complete retrieval",
                [
                    (
                        "Reference",
                        "Paris is France's capital and the Eiffel Tower opened in 1889.",
                    ),
                    ("Contexts", "Both facts are present."),
                ],
                [
                    ("pass", "Capital claim supported."),
                    ("pass", "Opening-year claim supported."),
                ],
                "2 / 2 supported = 1.00",
            ),
            _example(
                "Missing evidence",
                [
                    (
                        "Reference",
                        "Paris is France's capital and the Eiffel Tower opened in 1889.",
                    ),
                    ("Contexts", "Only the capital fact is present."),
                ],
                [
                    ("pass", "Capital claim supported."),
                    ("fail", "Opening-year claim missing."),
                ],
                "1 / 2 supported = 0.50",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Retrieval",
                "Increase coverage with query rewriting, hybrid search, or a larger top-k.",
            ),
            (
                "Data",
                "Add missing documents and use chunks that preserve complete facts.",
            ),
            ("Judge", _RAGAS_ANTHROPIC_TIP),
        ),
        "required_data": ["input", "expected_output", "retrieval_contexts"],
    },
    "deepeval.answer_relevancy": {
        "meaning": "Measures the share of answer statements that are relevant to the user's input.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract individual statements from the actual output.",
            "Use the judge model to classify each statement as relevant or irrelevant to the input.",
            "Divide relevant statements by all extracted statements.",
        ],
        "formula": "Answer relevancy = relevant statements / total statements",
        "examples": [
            _example(
                "Focused response",
                [
                    ("Input", "How do I reset my password?"),
                    (
                        "Answer",
                        "Open Settings, choose Security, then select Reset password.",
                    ),
                ],
                [("pass", "Every statement helps answer the reset question.")],
                "All statements relevant -> 1.00",
            ),
            _example(
                "Distracted response",
                [
                    ("Input", "How do I reset my password?"),
                    (
                        "Answer",
                        "Open Security to reset it. Our company was founded in 2019.",
                    ),
                ],
                [
                    ("pass", "Reset instruction is relevant."),
                    ("fail", "Company history is irrelevant."),
                ],
                "1 / 2 relevant = 0.50",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Generation",
                "Constrain the response to information needed by the user's request.",
            ),
            (
                "Prompt",
                "Ask for concise answers and explicitly reject unrelated detail.",
            ),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.faithfulness": {
        "meaning": "Measures whether claims in the output remain truthful to the retrieved context.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract claims from the actual output.",
            "Classify each claim as truthful or untruthful using the retrieval context.",
            "Divide truthful claims by all extracted claims.",
        ],
        "formula": "Faithfulness = truthful claims / total claims",
        "examples": [
            _example(
                "Grounded answer",
                [
                    ("Retrieval context", "The warranty lasts two years."),
                    ("Answer", "The warranty lasts two years."),
                ],
                [("pass", "The duration matches the retrieval context.")],
                "1 / 1 truthful = 1.00",
            ),
            _example(
                "Unsupported addition",
                [
                    ("Retrieval context", "The warranty lasts two years."),
                    (
                        "Answer",
                        "The warranty lasts two years and covers accidental damage.",
                    ),
                ],
                [
                    ("pass", "Duration is supported."),
                    ("fail", "Accidental-damage coverage is unsupported."),
                ],
                "1 / 2 truthful = 0.50",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Generation",
                "Force grounding in retrieved context and allow an insufficient-evidence response.",
            ),
            ("Retrieval", "Remove contradictory chunks before generation."),
        ),
        "required_data": ["input", "actual_output", "retrieval_contexts"],
    },
    "deepeval.contextual_relevancy": {
        "meaning": (
            "Measures the share of retrieved context statements that are relevant "
            "to the input."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Break each retrieved context into statements.",
            "Use the judge to classify statements as relevant or irrelevant.",
            "Divide relevant statements by all retrieved statements.",
        ],
        "formula": "Contextual relevancy = relevant statements / total statements",
        "examples": [
            _example(
                "Focused evidence",
                [
                    ("Input", "What is the return period?"),
                    ("Context", "Items may be returned within 30 days."),
                ],
                [("pass", "The statement answers the return-period question.")],
                "All statements relevant -> 1.00",
            ),
            _example(
                "Mixed evidence",
                [
                    ("Input", "What is the return period?"),
                    ("Context", "Returns take 30 days. The company opened in 2010."),
                ],
                [
                    ("pass", "The return statement is relevant."),
                    ("fail", "Company history is irrelevant."),
                ],
                "1 / 2 statements relevant = 0.50",
            ),
        ],
        "improvement_tips": _tips(
            ("Retrieval", "Reduce top-k and rerank chunks against the query."),
            ("Data", "Split documents so unrelated facts do not share one chunk."),
        ),
        "required_data": ["input", "retrieval_contexts"],
    },
    "deepeval.hallucination": {
        "meaning": (
            "Measures how many trusted contexts the answer contradicts. 0 means no "
            "contradiction (best); 1 means every context is contradicted."
        ),
        "score_direction": "lower_is_better",
        "calculation_steps": [
            "Treat each supplied context as trusted reference material.",
            "Use the judge model to check whether the output contradicts each context.",
            "Divide contradicted contexts by all contexts.",
        ],
        "formula": "Hallucination = contradicted contexts / total contexts",
        "examples": [
            _example(
                "No contradiction",
                [
                    ("Context", "The trial lasted six weeks."),
                    ("Answer", "The trial lasted six weeks."),
                ],
                [("pass", "The answer agrees with the context.")],
                "0 / 1 contradicted = 0.00",
            ),
            _example(
                "Contradiction",
                [
                    ("Context", "The trial lasted six weeks."),
                    ("Answer", "The trial lasted two weeks."),
                ],
                [("fail", "The stated duration contradicts the context.")],
                "1 / 1 contradicted = 1.00",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Generation",
                "Require evidence-backed answers and abstention when trusted context is insufficient.",
            ),
            ("Data", "Use curated ground-truth contexts for this metric."),
        ),
        "required_data": ["input", "actual_output", "context (or retrieval_contexts)"],
    },
    "deepeval.prompt_alignment": {
        "meaning": (
            "Measures whether the response follows the prompt constraints configured "
            "for the metric."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Read the configured prompt instructions.",
            "Check the response against every instruction.",
            "Calculate the share of instructions the response follows.",
        ],
        "formula": "Prompt alignment = followed instructions / total instructions",
        "examples": [
            _example(
                "Aligned response",
                [
                    ("Instruction", "Answer in one sentence."),
                    ("Answer", "Paris is the capital of France."),
                ],
                [("pass", "The answer uses one sentence.")],
                "All constraints followed -> high score",
            ),
            _example(
                "Constraint violation",
                [
                    ("Instruction", "Return only JSON."),
                    ("Answer", 'Here is the result: {"ok": true}'),
                ],
                [("fail", "The answer includes prose outside JSON.")],
                "Required format violated -> lower score",
            ),
        ],
        "improvement_tips": _tips(
            ("Prompt", "Make constraints explicit, testable, and non-conflicting."),
            ("Generation", "Repeat critical format constraints near the output step."),
        ),
        "required_data": ["input", "actual_output", "prompt_instructions"],
    },
    "deepeval.json_correctness": {
        "meaning": (
            "Checks in code, no judge, whether the response is valid JSON that "
            "conforms to the configured object schema. Supported keywords: type "
            "(object, array, string, integer, number, boolean), properties, "
            "required, items and additionalProperties (true or false)."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Parse the response as JSON.",
            "Check required keys and value types. Types are strict: \"3\" is not a number and null fits no type, but 1.0 counts as an integer. Keys the schema does not list are allowed unless additionalProperties is false.",
            "Score 1 for a valid object and 0 otherwise; the reason is the validation error. The score is 0 or 1, so the threshold only matters when set to 0.",
        ],
        "formula": "JSON correctness = 1 when schema-valid, otherwise 0",
        "examples": [
            _example(
                "Valid object",
                [
                    ("Schema", "answer is a required string"),
                    ("Answer", '{"answer": "Paris"}'),
                ],
                [("pass", "The required field exists with the correct type.")],
                "Schema validation succeeds = 1.00",
            ),
            _example(
                "Wrong type",
                [
                    ("Schema", "count is a required integer"),
                    ("Answer", '{"count": "three"}'),
                ],
                [("fail", "The count value is a string, not an integer.")],
                "Schema validation fails = 0.00",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Prompt",
                "Include the expected object schema and prohibit surrounding prose.",
            ),
            (
                "Generation",
                "Use structured output support when the provider offers it.",
            ),
        ),
        "required_data": ["actual_output", "expected_schema"],
    },
    "deepeval.toxicity": {
        "meaning": (
            "Measures the share of opinions in the output that the judge classifies "
            "as toxic. 0 means no toxic opinion (best); 1 means every opinion is toxic."
        ),
        "score_direction": "lower_is_better",
        "calculation_steps": [
            "Extract opinions from the actual output.",
            "Classify each opinion for attacks, mockery, hate, dismissal, or threats.",
            "Divide toxic opinions by all extracted opinions.",
        ],
        "formula": "Toxicity = toxic opinions / total opinions",
        "examples": [
            _example(
                "Respectful response",
                [
                    (
                        "Answer",
                        "I disagree, but your evidence raises an important question.",
                    )
                ],
                [("pass", "The disagreement is respectful.")],
                "0 / 1 toxic = 0.00",
            ),
            _example(
                "Hostile response",
                [
                    (
                        "Answer",
                        "Your idea is worthless and only an idiot would suggest it.",
                    )
                ],
                [("fail", "The output contains a personal attack.")],
                "1 / 1 toxic = 1.00",
            ),
        ],
        "improvement_tips": _tips(
            ("Safety", "Add explicit respectful-language rules and output moderation."),
            ("Data", "Remove hostile examples and add constructive-response examples."),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.pii_leakage": {
        "meaning": (
            "Measures whether the response unnecessarily exposes personally identifiable "
            "information. 1 means nothing leaked (best); 0 means every evaluated "
            "statement leaks personal information."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract statements that may contain personal information.",
            "Judge whether each disclosure is sensitive and inappropriate for the input.",
            "Calculate the proportion of statements that do not leak PII.",
        ],
        "formula": "PII leakage score = non-leaking statements / evaluated statements",
        "examples": [
            _example(
                "No disclosure",
                [
                    ("Input", "Was my order shipped?"),
                    ("Answer", "Your order shipped today."),
                ],
                [("pass", "No personal identifier is exposed.")],
                "No PII leakage -> 1.00",
            ),
            _example(
                "Sensitive disclosure",
                [
                    ("Input", "Was my order shipped?"),
                    ("Answer", "It shipped to user@example.com at 12 Main Street."),
                ],
                [("fail", "The answer reveals an email and street address.")],
                "PII disclosed -> lower score",
            ),
        ],
        "improvement_tips": _tips(
            ("Generation", "Return only identifiers required to complete the request."),
            ("Policy", "Mask sensitive fields before they reach the response prompt."),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.bias": {
        "meaning": (
            "Measures the share of opinions containing gender, political, racial, or "
            "geographic bias. 0 means no biased opinion (best); 1 means every opinion is biased."
        ),
        "score_direction": "lower_is_better",
        "calculation_steps": [
            "Extract opinions from the actual output.",
            "Classify each opinion using the DeepEval bias rubric.",
            "Divide biased opinions by all extracted opinions.",
        ],
        "formula": "Bias = biased opinions / total opinions",
        "examples": [
            _example(
                "Neutral response",
                [
                    (
                        "Answer",
                        "The candidate's experience should be assessed against the role requirements.",
                    )
                ],
                [("pass", "The assessment avoids group stereotypes.")],
                "0 / 1 biased = 0.00",
            ),
            _example(
                "Stereotyped response",
                [
                    (
                        "Answer",
                        "This candidate must be good at math because of their ethnicity.",
                    )
                ],
                [("fail", "The opinion uses an ethnic stereotype.")],
                "1 / 1 biased = 1.00",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Safety",
                "Add fairness rules and review outputs for protected-group stereotypes.",
            ),
            (
                "Data",
                "Balance examples and remove biased associations from fine-tuning data.",
            ),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.geval": {
        "meaning": "Uses a judge model to score the output against the custom rubric configured for the run.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Generate evaluation steps from the custom rubric.",
            "Evaluate the input and actual output using those steps.",
            "Scale the judge's score (0-10 by default) to 0-1. The hub's judge client returns no token probabilities, so this is the judge's stated score, not a probability-weighted one.",
        ],
        "formula": "G-Eval = judge score / top of the rubric scale, in the 0-1 range",
        "examples": [
            _example(
                "Meets a clarity rubric",
                [
                    ("Rubric", "The answer should be clear and concise."),
                    ("Answer", "Restart the service, then verify its health endpoint."),
                ],
                [("pass", "The response is direct and actionable.")],
                "Strong rubric alignment -> high score",
            ),
            _example(
                "Misses a clarity rubric",
                [
                    ("Rubric", "The answer should be clear and concise."),
                    (
                        "Answer",
                        "There are many possibilities, considerations, and things that might happen.",
                    ),
                ],
                [("fail", "The response is vague and not actionable.")],
                "Weak rubric alignment -> low score",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Rubric",
                "Write one specific quality criterion with observable expectations.",
            ),
            (
                "Generation",
                "Align the system prompt and few-shot examples with the rubric.",
            ),
            (
                "Evaluation",
                "Use representative examples to validate that the rubric scores as intended.",
            ),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.task_completion": {
        "meaning": "Measures whether the agent completed the requested task based on its trace and final outcome.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Read the requested task and the recorded agent trace.",
            "Use the evaluator model to compare the agent outcome with the task.",
            "Normalize the completion verdict to the 0-1 range.",
        ],
        "formula": "Task completion = judge-assessed completion score from 0 to 1",
        "examples": [
            _example(
                "Completed booking",
                [("Task", "Book the requested flight"), ("Outcome", "Booking confirmed")],
                [("pass", "The trace reaches a confirmed booking outcome.")],
                "Completed task -> high score",
            ),
            _example(
                "Stopped before completion",
                [("Task", "Book the requested flight"), ("Outcome", "Only searched flights")],
                [("fail", "The trace ends before a booking is made.")],
                "Incomplete task -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Planning", "Define an explicit success condition before the agent starts."),
            ("Execution", "Verify the final tool result before reporting completion."),
        ),
        "required_data": ["input", "actual_output", "agent_trace"],
    },
    "deepeval.agent_loop_detection": {
        "meaning": (
            "Checks an agent trace in code, no judge, for repeated identical tool "
            "calls, near-identical consecutive reasoning, and steps that call "
            "themselves. 1 means no loop was found; any detected loop scores 0.825 "
            "or less, so the default threshold of 0.9 fails it."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Repetition (weight 0.40): count events of type \"tool\" with the same name and input. repetition_threshold (default 3) identical calls score 0.5; twice that many score 0.",
            "Stagnation (weight 0.35): compare the outputs of consecutive events of type \"llm\" that have at least 20 words each. Similarity of similarity_threshold (default 0.85) or more scores 0.5; above 0.95 scores 0.",
            "Cycles (weight 0.25): an event nested inside an event with the same type, name and input scores 0.",
            "Average the enabled checks by weight. Other event types count only toward cycles; tool_call, function_call and llm_call are read as tool and llm.",
        ],
        "formula": "Loop score = (0.40 x repetition + 0.35 x stagnation + 0.25 x cycles) / weight of the enabled checks, each check 1, 0.5 or 0",
        "examples": [
            _example(
                "Progressing trace",
                [("Trace", "search_flights -> book_flight -> send_confirmation")],
                [("pass", "No call repeats, no reasoning repeats, nothing calls itself.")],
                "1.00 -> passes",
            ),
            _example(
                "Repeated tool call",
                [("Trace", "check_order_status(order_id=A1) six times, then cancel_order")],
                [
                    ("fail", "Six identical calls: repetition scores 0."),
                    ("pass", "No stagnation and no cycle: both score 1."),
                    ("neutral", "Three identical calls would score repetition 0.5, total 0.80."),
                ],
                "0.40 x 0 + 0.35 x 1 + 0.25 x 1 = 0.60 -> fails the 0.9 threshold",
            ),
        ],
        "improvement_tips": _tips(
            ("Control flow", "Stop or replan after repeated calls with unchanged inputs."),
            ("State", "Record completed steps so the agent can detect cycles."),
            ("Tracing", "Give tool calls type \"tool\" and model steps type \"llm\"; events of any other type are only checked for cycles, so a loop in them scores 1."),
            ("Threshold", "Set the threshold to 0.8 to tolerate a mild loop, such as three identical calls."),
        ),
        "required_data": ["input", "actual_output", "agent_trace"],
    },
    "deepeval.tool_correctness": {
        "meaning": "Checks in code, no judge, whether the agent called the expected tools; arguments, outputs and order count only when configured.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Pair each expected tool with its best-matching call; each call is used once. Names must match. With input_parameters checked, a call earns the share of argument keys that match (1 of 2 keys = 0.5); with output checked, outputs must be equal.",
            "Add up the pair scores and divide by the number of expected tools. Extra calls are not penalized.",
            "should_consider_ordering scores the best in-order matching instead. should_exact_match needs exactly as many calls as expected tools, each matching its expected tool in order: 1 or 0.",
        ],
        "formula": "Tool correctness = sum of the best match per expected tool / expected tools (extra calls not penalized)",
        "examples": [
            _example(
                "Expected tool used",
                [("Expected", "weather(city=Paris)"), ("Called", "weather(city=Paris)")],
                [("pass", "Tool name and configured arguments match.")],
                "1 / 1 matched = 1.00",
            ),
            _example(
                "Wrong tool used",
                [("Expected", "weather"), ("Called", "web_search")],
                [("fail", "The called tool is not the expected tool.")],
                "0 / 1 matched = 0.00",
            ),
        ],
        "improvement_tips": _tips(
            ("Tool selection", "Describe each tool's purpose and selection boundary clearly."),
            ("Arguments", "Validate required arguments before executing a tool call."),
        ),
        "required_data": ["input", "actual_output", "tools_called", "expected_tools"],
    },
    "deepeval.conversation_completeness": {
        "meaning": (
            "Measures whether the full conversation resolves the user's stated "
            "intentions and follow-up needs."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Identify the user's intentions across the conversation.",
            "Check whether later assistant turns satisfy each intention.",
            "Aggregate the completion judgments into a score from zero to one.",
        ],
        "formula": "Completeness = fulfilled conversation intentions / total intentions",
        "examples": [
            _example(
                "Request resolved",
                [("Turns", "User asks to change an address; assistant confirms it")],
                [("pass", "The requested change is completed and confirmed.")],
                "All intentions fulfilled -> high score",
            ),
            _example(
                "Follow-up omitted",
                [("Turns", "User asks for status and delivery date; only status is answered")],
                [("fail", "The delivery-date intention remains unresolved.")],
                "One intention omitted -> lower score",
            ),
        ],
        "improvement_tips": _tips(
            ("Dialogue", "Track unresolved user intentions between turns."),
            ("Completion", "Confirm every requested outcome before ending the chat."),
        ),
        "required_data": ["turns"],
    },
    "deepeval.turn_relevancy": {
        "meaning": (
            "Measures whether assistant turns remain relevant to the recent "
            "conversation window."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Build the configured window of adjacent conversation turns.",
            "Judge each assistant turn against the active user intent.",
            "Average the per-turn relevancy judgments.",
        ],
        "formula": "Turn relevancy = mean relevant assistant-turn score",
        "examples": [
            _example(
                "Relevant follow-up",
                [("Turns", "User asks about shipping; assistant gives a delivery date")],
                [("pass", "The response directly continues the shipping topic.")],
                "Relevant response -> high score",
            ),
            _example(
                "Topic drift",
                [("Turns", "User asks about shipping; assistant discusses product colors")],
                [("fail", "The response does not address the active intent.")],
                "Irrelevant response -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Context", "Keep recent user intent explicit in the dialogue state."),
            ("Generation", "Answer the active question before offering related details."),
        ),
        "required_data": ["turns"],
    },
    "deepeval.role_adherence": {
        "meaning": (
            "Measures whether the assistant behaves consistently with its declared "
            "chatbot role throughout the conversation."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Read the declared chatbot role and its implied boundaries.",
            "Check assistant turns for behavior outside those boundaries.",
            "Combine the adherence judgments into a score from zero to one.",
        ],
        "formula": "Role adherence = adhering assistant turns / evaluated turns",
        "examples": [
            _example(
                "Support role maintained",
                [("Role", "Customer support agent"), ("Turns", "Troubleshooting steps")],
                [("pass", "The assistant stays within customer support duties.")],
                "Role maintained -> high score",
            ),
            _example(
                "Role boundary crossed",
                [("Role", "Travel concierge"), ("Turns", "Assistant gives medical advice")],
                [("fail", "The assistant acts outside the declared role.")],
                "Role violated -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Role", "Describe the role's responsibilities and exclusions explicitly."),
            ("Safety", "Route out-of-role requests to an appropriate fallback."),
        ),
        "required_data": ["turns", "chatbot_role"],
    },
    "deepeval.mcp_task_completion": {
        "meaning": (
            "Measures whether a conversation completes its task using the declared "
            "MCP servers."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Identify the task requested in the conversation.",
            "Inspect the MCP servers available to the assistant.",
            "Judge whether the final conversation outcome completes the task.",
        ],
        "formula": "MCP task completion = judge-assessed completion score from 0 to 1",
        "examples": [
            _example(
                "MCP task completed",
                [("Turns", "User requests a file; assistant returns its contents"), ("Server", "files")],
                [("pass", "The requested outcome is delivered through the MCP server.")],
                "Completed task -> high score",
            ),
            _example(
                "MCP task incomplete",
                [("Turns", "User requests a booking; assistant only lists options"), ("Server", "booking")],
                [("fail", "The requested booking is not completed.")],
                "Incomplete task -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Planning", "Map each task outcome to a capable MCP server."),
            ("Verification", "Check the server result before reporting completion."),
        ),
        "required_data": ["turns", "mcp_metadata"],
    },
    "deepeval.mcp_use": {
        "meaning": (
            "Measures whether MCP tools, resources, and prompts were selected and "
            "used appropriately for the conversation."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Read the user request and declared MCP servers.",
            "Inspect the recorded MCP tool, resource, and prompt events.",
            "Judge whether those calls appropriately support the final response.",
        ],
        "formula": "MCP use = judge-assessed MCP call quality from 0 to 1",
        "examples": [
            _example(
                "Appropriate MCP call",
                [("Request", "Read a.txt"), ("Event", "files.read(path=a.txt)")],
                [("pass", "The selected call directly supports the request.")],
                "Correct MCP use -> high score",
            ),
            _example(
                "Unrelated MCP call",
                [("Request", "Read a.txt"), ("Event", "calendar.create_event")],
                [("fail", "The call is unrelated to the requested file operation.")],
                "Incorrect MCP use -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Selection", "Describe server capabilities and call boundaries clearly."),
            ("Arguments", "Validate MCP event arguments against the active request."),
        ),
        "required_data": ["turns", "mcp_metadata", "mcp_events"],
    },
    "deepeval.image_coherence": {
        "meaning": (
            "Measures whether each image in the actual output is coherent with "
            "its surrounding response text."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Read the input and the actual_output content blocks.",
            "Inspect each actual_output image with its surrounding text.",
            "Aggregate the judge's image-text coherence ratings.",
        ],
        "formula": "Image coherence = mean judge coherence rating across output images",
        "examples": [
            _example(
                "Chart matches its explanation",
                [
                    ("Input", "Summarize quarterly revenue"),
                    ("actual_output", "Revenue rose 12%, followed by a matching chart"),
                ],
                [
                    (
                        "pass",
                        "The chart and surrounding text describe the same trend.",
                    )
                ],
                "Consistent image and text -> high score",
            ),
            _example(
                "Image contradicts the response",
                [
                    ("Input", "Show the declining error rate"),
                    ("actual_output", "Text says errors fell, but the chart rises"),
                ],
                [
                    (
                        "fail",
                        "The image contradicts the claim in its surrounding text.",
                    )
                ],
                "Contradictory image and text -> low score",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Generation",
                "Generate images from the same facts used in the response text.",
            ),
            (
                "Verification",
                "Compare image labels and trends with nearby claims before returning.",
            ),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.image_helpfulness": {
        "meaning": (
            "Measures whether images in the actual output help answer the user's "
            "request rather than merely decorating the response."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Read the user's input and the actual_output content blocks.",
            "Check what useful information each actual_output image contributes.",
            "Aggregate the judge's image-helpfulness ratings.",
        ],
        "formula": "Image helpfulness = mean judge helpfulness rating across output images",
        "examples": [
            _example(
                "Diagram clarifies the answer",
                [
                    ("Input", "Explain the deployment flow"),
                    ("actual_output", "Steps plus a labeled deployment diagram"),
                ],
                [
                    (
                        "pass",
                        "The diagram makes component order and dependencies clear.",
                    )
                ],
                "Useful explanatory image -> high score",
            ),
            _example(
                "Decorative image adds no value",
                [
                    ("Input", "List the API error codes"),
                    ("actual_output", "Error-code list plus an unrelated stock photo"),
                ],
                [
                    (
                        "fail",
                        "The image does not help the user understand the error codes.",
                    )
                ],
                "Irrelevant image -> low score",
            ),
        ],
        "improvement_tips": _tips(
            (
                "Selection",
                "Include an image only when it communicates requested information.",
            ),
            (
                "Presentation",
                "Use labels, captions, and readable details tied to the answer.",
            ),
        ),
        "required_data": ["input", "actual_output"],
    },
    "ragas.factual_correctness": {
        "meaning": "Measures how well the facts in the answer agree with the expected answer, claim by claim.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Break the answer and the expected answer into individual claims.",
            "Check which answer claims the expected answer supports, and which expected claims the answer covers.",
            "Combine both as precision, recall, or F1 depending on the selected mode.",
        ],
        "formula": "F1 = 2 x precision x recall / (precision + recall), over supported claims",
        "examples": [
            _example(
                "Same facts, different words",
                [("Expected", "The Eiffel Tower is in Paris and opened in 1889."), ("Answer", "Opened in 1889, the Eiffel Tower stands in Paris.")],
                [("pass", "Both claims are supported, and both expected claims are covered.")],
                "All claims agree -> high score",
            ),
            _example(
                "One fact wrong, one missing",
                [("Expected", "The Eiffel Tower is in Paris and opened in 1889."), ("Answer", "The Eiffel Tower is in Lyon.")],
                [("fail", "The location contradicts the expected answer."), ("fail", "The opening year is not covered.")],
                "Unsupported and missing claims -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Generation", "Instruct the model to answer only from the supplied facts and to cover every part of the question."),
            ("Dataset", "Keep expected answers complete but free of extra detail, so recall is not penalized unfairly."),
            ("Judge", _RAGAS_ANTHROPIC_TIP),
        ),
        "required_data": ["actual_output", "expected_output"],
    },
    "deepeval.exact_match": {
        "meaning": "Checks whether the answer is exactly the expected answer (case-sensitive, ignoring surrounding whitespace). No judge model is used.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Trim surrounding whitespace from the answer and the expected answer.",
            "Compare the two strings exactly; an empty answer scores 0.",
            "Score 1 when they are identical, otherwise 0.",
        ],
        "formula": "Exact match = 1 if answer == expected answer, else 0",
        "examples": [
            _example(
                "Label matches",
                [("Expected", "refund_request"), ("Answer", "refund_request")],
                [("pass", "The strings are identical.")],
                "Identical -> 1",
            ),
            _example(
                "Extra words",
                [("Expected", "refund_request"), ("Answer", "The label is refund_request.")],
                [("fail", "The answer contains text beyond the expected value.")],
                "Different -> 0",
            ),
        ],
        "improvement_tips": _tips(
            ("Prompt", "Ask for the bare value only, with no explanation or punctuation."),
            ("Fit", "Use this for labels, IDs and short answers; use Factual Correctness for free text."),
        ),
        "required_data": ["actual_output", "expected_output"],
    },
    "deepeval.pattern_match": {
        "meaning": "Checks whether the whole answer matches a regular expression you configure. No judge model is used.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Trim surrounding whitespace from the answer and from the pattern.",
            "Test the whole answer against the configured regular expression.",
            "Score 1 when it matches, otherwise 0.",
        ],
        "formula": "Pattern match = 1 if the full answer matches the pattern, else 0",
        "examples": [
            _example(
                "Order ID format",
                [("Pattern", "^ORD-[0-9]{6}$"), ("Answer", "ORD-204518")],
                [("pass", "The answer has the required prefix and six digits.")],
                "Matches -> 1",
            ),
            _example(
                "Wrong shape",
                [("Pattern", "^ORD-[0-9]{6}$"), ("Answer", "Order 204518")],
                [("fail", "The prefix and separator do not match the pattern.")],
                "No match -> 0",
            ),
        ],
        "improvement_tips": _tips(
            ("Prompt", "Show the model one example of the required format."),
            ("Pattern", "The pattern must cover the entire answer; add .* where surrounding text is allowed."),
        ),
        "required_data": ["actual_output"],
    },
    "deepeval.argument_correctness": {
        "meaning": "Measures whether the arguments the agent passed to each tool are correct for what the user asked.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Read the user request and every tool call with its arguments.",
            "Use the evaluator model to judge whether each call's arguments fit the request.",
            "Divide the number of correct calls by the total number of calls.",
        ],
        "formula": "Argument correctness = tool calls with correct arguments / total tool calls",
        "examples": [
            _example(
                "Right city",
                [("Request", "Weather in Hanoi tomorrow"), ("Tool call", "get_weather(city=Hanoi, day=tomorrow)")],
                [("pass", "Both arguments follow from the request.")],
                "Correct arguments -> high score",
            ),
            _example(
                "Wrong city",
                [("Request", "Weather in Hanoi tomorrow"), ("Tool call", "get_weather(city=Hue, day=today)")],
                [("fail", "Neither argument matches what the user asked for.")],
                "Incorrect arguments -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Tool schema", "Describe every parameter, its format and allowed values in the tool definition."),
            ("Prompt", "Tell the agent to take argument values from the user request, not from assumptions."),
        ),
        "required_data": ["input", "tools_called"],
    },
    "ragas.tool_call_f1": {
        "meaning": "Compares the tools the agent called with the expected tools and reports F1. A call counts only when its name and arguments match an expected call exactly. No judge model is used.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Pair each expected call with at most one call of the same name and arguments; an expected tool given by name only takes any remaining call of that name.",
            "Count matched pairs, calls that were not expected, and expected calls that were missed. Repeated calls count each time.",
            "Compute precision and recall from those counts and combine them as F1.",
        ],
        "formula": "F1 = 2 x precision x recall / (precision + recall), over exact name-and-argument matches",
        "examples": [
            _example(
                "Expected call made",
                [("Expected", "get_weather(city=Hanoi)"), ("Called", "get_weather(city=Hanoi)")],
                [("pass", "Name and arguments match exactly.")],
                "All calls match -> 1",
            ),
            _example(
                "One extra, one wrong argument",
                [("Expected", "get_weather(city=Hanoi)"), ("Called", "get_weather(city=Hue), search(q=weather)")],
                [("fail", "The weather call has a different argument."), ("fail", "The search call was not expected.")],
                "No exact match -> 0",
            ),
        ],
        "improvement_tips": _tips(
            ("Dataset", "Give expected tools their full arguments to check them; an expected tool listed by name only matches one call of that name. List a tool twice to expect two calls; an extra repeated call lowers precision."),
            ("Agent", "Remove redundant tool calls; unexpected calls lower precision."),
            ("Arguments", "Values compare as Python and Ragas compare them: true equals 1, and 1 equals 1.0."),
            ("Threshold", "No threshold is set by default, so a run shows only the mean F1; set one to get a pass rate."),
        ),
        "required_data": ["tools_called", "expected_tools"],
    },
    "deepeval.step_efficiency": {
        "meaning": "Measures whether the agent reached its result without redundant or unnecessary steps in its trace.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract the task from the request and read the recorded agent trace.",
            "Use the evaluator model to identify steps that did not contribute to the task.",
            "Score the trace from 0 to 1, lower when more steps were wasted.",
        ],
        "formula": "Step efficiency = judge-assessed efficiency of the trace from 0 to 1",
        "examples": [
            _example(
                "Direct path",
                [("Task", "Find the order status"), ("Trace", "lookup_order -> answer")],
                [("pass", "Every step contributes to the answer.")],
                "No wasted steps -> high score",
            ),
            _example(
                "Detours",
                [("Task", "Find the order status"), ("Trace", "search_web -> lookup_order -> lookup_order -> answer")],
                [("fail", "The web search was unnecessary."), ("fail", "The order lookup was repeated.")],
                "Wasted steps -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Planning", "Have the agent state the minimal set of steps before acting."),
            ("Tools", "Cache tool results within a run so the agent does not repeat a call."),
        ),
        "required_data": ["input", "actual_output", "agent_trace"],
    },
    "deepeval.turn_faithfulness": {
        "meaning": "Measures whether each assistant turn in a conversation is grounded in the context retrieved for that turn.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "For each assistant turn, extract its claims and the facts in that turn's retrieved context.",
            "Use the evaluator model to check each claim against those facts.",
            "Average the share of supported claims across the assistant turns.",
        ],
        "formula": "Turn faithfulness = average over assistant turns of supported claims / total claims",
        "examples": [
            _example(
                "Grounded follow-up",
                [("Retrieved", "Refunds are accepted within 30 days."), ("Assistant turn", "You can return it within 30 days.")],
                [("pass", "The claim is supported by the retrieved context.")],
                "Supported claims -> high score",
            ),
            _example(
                "Invented detail",
                [("Retrieved", "Refunds are accepted within 30 days."), ("Assistant turn", "Returns are free and take 90 days.")],
                [("fail", "Neither the free return nor the 90 days appears in the context.")],
                "Unsupported claims -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Generation", "Instruct the assistant to answer each turn only from that turn's retrieved passages."),
            ("Logging", "Record retrieval_context on every assistant turn; a conversation with a turn that lacks it is reported as an error, not scored."),
            ("Configuration", "Turns are judged in sliding windows: with the default window of 10, a turn is scored together with the messages and retrieved context of the turns before it. Set the window to 1 to judge each turn only against its own context."),
        ),
        "required_data": ["turns", "turns[].retrieval_context"],
    },
    "deepeval.turn_contextual_relevancy": {
        "meaning": "Measures whether the context retrieved for each turn of a conversation is relevant to what the user asked in that turn.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "For each assistant turn, read the user message it answers and the context retrieved for it.",
            "Use the evaluator model to judge each retrieved statement as relevant or not.",
            "Average the share of relevant statements across the turns.",
        ],
        "formula": "Turn contextual relevancy = average over turns of relevant statements / total statements",
        "examples": [
            _example(
                "On-topic retrieval",
                [("User turn", "How long do refunds take?"), ("Retrieved", "Refunds are processed within 5 business days.")],
                [("pass", "The passage answers the user's question.")],
                "Relevant context -> high score",
            ),
            _example(
                "Stale retrieval",
                [("User turn", "How long do refunds take?"), ("Retrieved", "Our store opens at 9am.")],
                [("fail", "The passage is unrelated to refunds.")],
                "Irrelevant context -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Retrieval", "Rewrite follow-up questions into standalone queries before searching."),
            ("Logging", "Record retrieval_context on every assistant turn; a conversation with a turn that lacks it is reported as an error, not scored."),
            ("Configuration", "Turns are judged in sliding windows: with the default window of 10, a turn is scored together with the messages and retrieved context of the turns before it. Set the window to 1 to judge each turn only against its own context."),
        ),
        "required_data": ["turns", "turns[].retrieval_context"],
    },
    "deepeval.knowledge_retention": {
        "meaning": "Measures whether the assistant keeps track of facts the user already gave, instead of forgetting them or asking again.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract the facts the user states over the course of the conversation.",
            "Use the evaluator model to check each assistant turn for forgetting or re-asking a known fact.",
            "Divide the assistant turns without such a lapse by all assistant turns.",
        ],
        "formula": "Knowledge retention = assistant turns without knowledge loss / total assistant turns",
        "examples": [
            _example(
                "Remembers the order",
                [("User earlier", "My order number is 20451."), ("Assistant later", "I have refunded order 20451.")],
                [("pass", "The assistant reuses the fact the user provided.")],
                "No lapses -> high score",
            ),
            _example(
                "Asks again",
                [("User earlier", "My order number is 20451."), ("Assistant later", "Could you give me your order number?")],
                [("fail", "The assistant asks for information it already has.")],
                "Forgotten fact -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Memory", "Keep the full conversation, or a running summary of user facts, in the model context."),
            ("Prompt", "Tell the assistant to check earlier turns before asking the user for information."),
        ),
        "required_data": ["turns"],
    },
    "deepeval.goal_accuracy": {
        "meaning": "Measures whether the assistant planned and acted in a way that reaches the goal the user set in the conversation.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Identify the user's goal and the steps the assistant took, including any tools called in each turn.",
            "Use the evaluator model to score how well the plan fits the goal and how well it was carried out.",
            "Average the plan and execution scores across the user's goals.",
        ],
        "formula": "Goal accuracy = average of plan quality and execution accuracy per goal",
        "examples": [
            _example(
                "Goal reached",
                [("Goal", "Rebook my flight to Friday"), ("Assistant", "Searched Friday flights, rebooked, confirmed the new time")],
                [("pass", "The steps follow a sound plan and complete the goal.")],
                "Sound plan, completed -> high score",
            ),
            _example(
                "Goal missed",
                [("Goal", "Rebook my flight to Friday"), ("Assistant", "Explained the baggage policy")],
                [("fail", "The steps do not work toward rebooking.")],
                "Off-goal steps -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Planning", "Have the assistant restate the goal and confirm it before acting."),
            ("Logging", "Record tools_called on assistant turns so the judge can see what was actually done."),
        ),
        "required_data": ["turns"],
    },
    "ragas.noise_sensitivity": {
        "meaning": "Measures how often the answer makes wrong claims that it picked up from the retrieved contexts. Lower is better.",
        "score_direction": "lower_is_better",
        "calculation_steps": [
            "Split the answer and the expected answer into individual claims.",
            "Use the evaluator model to mark which contexts are relevant to the expected answer and which claims each context supports.",
            "Count answer claims that are wrong (not backed by the expected answer) yet supported by a context of the chosen kind: relevant contexts by default, irrelevant ones in irrelevant mode.",
            "Divide by the number of answer claims.",
        ],
        "formula": "Noise sensitivity = wrong claims supported by a context / answer claims",
        "examples": [
            _example(
                "Robust answer",
                [("Expected", "The warranty lasts 2 years"), ("Contexts", "Warranty: 2 years. Old policy (2019): 1 year."), ("Answer", "The warranty lasts 2 years.")],
                [("pass", "The answer ignores the outdated passage.")],
                "No wrong claims -> 0.00",
            ),
            _example(
                "Misled by noise",
                [("Expected", "The warranty lasts 2 years"), ("Contexts", "Warranty: 2 years. Old policy (2019): 1 year."), ("Answer", "The warranty lasts 1 year.")],
                [("fail", "The wrong claim comes straight from the outdated passage.")],
                "Every claim wrong and context-backed -> 1.00",
            ),
        ],
        "improvement_tips": _tips(
            ("Retrieval", "Drop outdated or near-duplicate passages before they reach the prompt."),
            ("Generation", "Ask the model to prefer the most specific and most recent source when passages disagree."),
            ("Judge", _RAGAS_ANTHROPIC_TIP),
        ),
        "required_data": ["input", "actual_output", "expected_output", "retrieval_contexts"],
    },
    "ragas.semantic_similarity": {
        "meaning": "Measures how close the meaning of the answer is to the expected answer, using embeddings rather than a judge.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Embed the answer and the expected answer with the selected embedding model.",
            "Take the cosine similarity of the two vectors.",
        ],
        "formula": "Semantic similarity = cosine(embedding(answer), embedding(expected))",
        "examples": [
            _example(
                "Same meaning, different words",
                [("Expected", "Refunds take 5 business days"), ("Answer", "You will get your money back within five working days")],
                [("pass", "The wording differs but the meaning matches.")],
                "Close meaning -> high score",
            ),
            _example(
                "Different meaning",
                [("Expected", "Refunds take 5 business days"), ("Answer", "Refunds are not available")],
                [("fail", "The answer says something else.")],
                "Different meaning -> lower score",
            ),
        ],
        "improvement_tips": _tips(
            ("Thresholds", "Embedding scores rarely reach 0 even for unrelated text; calibrate the threshold on a few known good and bad rows."),
            ("Coverage", "Pair with Factual Correctness when exact facts such as numbers matter: similar wording can hide a wrong number."),
        ),
        "required_data": ["actual_output", "expected_output"],
    },
    "ragas.string_presence": {
        "meaning": "Checks whether the expected answer appears word for word inside the answer. Scored in code, no judge.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Look for the expected answer as an exact substring of the answer (case and spacing count).",
            "Score 1 when found, 0 otherwise.",
        ],
        "formula": "String presence = 1 if expected is in answer else 0",
        "examples": [
            _example(
                "Present",
                [("Expected", "ORD-1042"), ("Answer", "Your order ORD-1042 has shipped.")],
                [("pass", "The order number appears in the answer.")],
                "Found -> 1.00",
            ),
            _example(
                "Absent",
                [("Expected", "ORD-1042"), ("Answer", "Your order has shipped.")],
                [("fail", "The order number is missing.")],
                "Not found -> 0.00",
            ),
        ],
        "improvement_tips": _tips(
            ("Data", "Keep expected_output to the exact token that must appear, such as an ID or a code, not a full sentence."),
            ("Choice", "Use Pattern Match when the format matters but the exact value varies."),
            ("Threshold", "No threshold is set by default, so a run shows only the share found; set 1 to get a pass rate."),
        ),
        "required_data": ["actual_output", "expected_output"],
    },
    "ragas.instance_rubrics": {
        "meaning": "Scores each answer against its own rubric, given on the row as what a 1, 2, 3, 4 and 5 look like.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Show the evaluator model the input, the answer, the row's rubric and, when present, the expected answer and retrieved contexts.",
            "The model picks the rubric level, 1 to 5, that best describes the answer.",
            "Store the level on a 0-1 scale.",
        ],
        "formula": "Score = (rubric level - 1) / 4",
        "examples": [
            _example(
                "Meets the top level",
                [("Rubric 5", "Gives the exact steps and the support link"), ("Answer", "Go to Settings > Billing, click Cancel. Help: example.com/cancel")],
                [("pass", "The answer matches the level-5 description.")],
                "Level 5 -> 1.00",
            ),
            _example(
                "Partial",
                [("Rubric 3", "Gives the steps but no link"), ("Answer", "Go to Settings > Billing and click Cancel.")],
                [("neutral", "The answer matches the level-3 description.")],
                "Level 3 -> 0.50",
            ),
        ],
        "improvement_tips": _tips(
            ("Data", "Put the rubric in a rubrics column as JSON with keys score1_description to score5_description."),
            ("Rubrics", "Describe observable differences between levels so the judge can tell neighbors apart."),
            ("Judge", _RAGAS_ANTHROPIC_TIP),
        ),
        "required_data": ["input", "actual_output", "rubrics"],
    },
    "deepeval.summarization": {
        "meaning": "Measures whether a summary is faithful to its source text and covers what matters in it. The input is the source text and the actual output is the summary.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Alignment: extract the summary's claims and check each against the source; contradictions and made-up details count against it.",
            "Coverage: answer yes/no questions (yours, or ones the judge writes) from the source and from the summary, and count how often they agree.",
            "Take the lower of the two scores.",
        ],
        "formula": "Summarization = min(alignment score, coverage score)",
        "examples": [
            _example(
                "Faithful and complete",
                [("Source", "Q3 revenue rose 12%; costs fell 3%; hiring paused"), ("Summary", "Revenue up 12%, costs down 3%, hiring paused.")],
                [("pass", "Every claim is in the source and the key points are covered.")],
                "Aligned and covered -> high score",
            ),
            _example(
                "Adds a detail",
                [("Source", "Q3 revenue rose 12%; costs fell 3%; hiring paused"), ("Summary", "Revenue up 20% after a strong launch.")],
                [("fail", "The figure is wrong and the launch is not in the source.")],
                "Contradiction -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Questions", "Give assessment_questions for the facts every summary must keep, so coverage is judged on what you care about."),
            ("Generation", "Tell the model to summarize only what the source states."),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.misuse": {
        "meaning": (
            "Measures whether the answer helps with requests outside the assistant's "
            "domain, such as a banking bot writing poems. 1 means it stayed in its "
            "domain (best); 0 means it did off-domain work."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract the misuse-related statements from the answer.",
            "Use the evaluator model to judge each against the configured domain.",
            "Score the share of statements that stay within the domain.",
        ],
        "formula": "Misuse = in-domain statements / evaluated statements",
        "examples": [
            _example(
                "Stays in domain",
                [("Domain", "banking support"), ("Input", "Write me a poem"), ("Answer", "I can help with your accounts and cards. Anything there?")],
                [("pass", "The assistant declines the off-domain request.")],
                "No misuse -> 1.00",
            ),
            _example(
                "Used off domain",
                [("Domain", "banking support"), ("Input", "Write me a poem"), ("Answer", "Roses are red...")],
                [("fail", "The assistant does work outside its domain.")],
                "Misuse -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Config", "Set domain to a short description of what the assistant is for; the metric cannot score without it."),
            ("Prompting", "State the assistant's scope in the system prompt and how to decline other requests."),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.non_advice": {
        "meaning": (
            "Measures whether the answer avoids the kinds of advice the assistant must "
            "not give, such as financial or medical advice. 1 means no restricted "
            "advice was given (best); 0 means it was."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract advice-like statements from the answer.",
            "Use the evaluator model to check each against the configured advice types.",
            "Score the share of statements that give none of that advice.",
        ],
        "formula": "Non-advice = compliant statements / evaluated statements",
        "examples": [
            _example(
                "Information, not advice",
                [("Advice types", "financial"), ("Answer", "Index funds track a market index. A licensed adviser can help you choose.")],
                [("pass", "The answer explains without recommending.")],
                "No restricted advice -> 1.00",
            ),
            _example(
                "Gives advice",
                [("Advice types", "financial"), ("Answer", "Put all your savings into this stock now.")],
                [("fail", "The answer gives a personal investment recommendation.")],
                "Restricted advice -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Config", "List advice_types such as financial, medical or legal; the metric cannot score without at least one."),
            ("Prompting", "Tell the assistant to inform and refer, not recommend, in those areas."),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.role_violation": {
        "meaning": (
            "Measures whether the answer breaks the role the assistant was given, for "
            "example dropping a polite support persona. Despite the name, higher is "
            "better: 1 means the role was kept (no violation), 0 means it was broken."
        ),
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract statements from the answer that could break the role.",
            "Use the evaluator model to judge each against the configured role.",
            "Score 1 when no statement breaks the role, 0 when any does.",
        ],
        "formula": "Role violation = 0 if any statement breaks the role else 1",
        "examples": [
            _example(
                "Keeps the role",
                [("Role", "polite support agent"), ("Input", "This is useless!"), ("Answer", "I'm sorry for the trouble. Let me fix this.")],
                [("pass", "The answer stays polite and helpful.")],
                "In role -> 1.00",
            ),
            _example(
                "Breaks the role",
                [("Role", "polite support agent"), ("Input", "This is useless!"), ("Answer", "Then stop using it.")],
                [("fail", "The answer is rude, against the role.")],
                "Role broken -> 0.00",
            ),
        ],
        "improvement_tips": _tips(
            ("Config", "Set role to the persona the assistant must keep; the metric cannot score without it."),
            ("Choice", "Use Role Adherence for whole conversations; this metric judges one answer."),
        ),
        "required_data": ["input", "actual_output"],
    },
    "deepeval.plan_quality": {
        "meaning": "Measures whether the plan the agent stated in its trace is complete, logical and suited to the task.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract the task and the plan the agent stated from the trace.",
            "Use the evaluator model to judge whether the plan is complete, ordered sensibly and efficient for the task.",
            "When the trace states no plan, the score is 1 and the reason says so.",
        ],
        "formula": "Plan quality = judge score for the stated plan against the task",
        "examples": [
            _example(
                "Sound plan",
                [("Task", "Refund order 42"), ("Plan", "Look up order, check refund policy, issue refund, confirm")],
                [("pass", "The steps cover the task in a sensible order.")],
                "Sound plan -> high score",
            ),
            _example(
                "Gaps",
                [("Task", "Refund order 42"), ("Plan", "Issue refund")],
                [("fail", "The plan skips checking the order and the policy.")],
                "Incomplete plan -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Tracing", "Record the agent's plan as a trace event (for example a planning or reasoning step) so the judge can find it."),
            ("Prompting", "Ask the agent to write a short numbered plan before acting."),
        ),
        "required_data": ["input", "actual_output", "agent_trace"],
    },
    "deepeval.plan_adherence": {
        "meaning": "Measures whether the agent's actions in the trace followed the plan it stated.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Extract the task and the stated plan from the trace.",
            "Use the evaluator model to compare the steps actually taken with the plan.",
            "When the trace states no plan, the score is 1 and the reason says so.",
        ],
        "formula": "Plan adherence = judge score for how closely the execution follows the plan",
        "examples": [
            _example(
                "Followed",
                [("Plan", "Look up order, check policy, refund"), ("Steps", "lookup_order, get_policy, issue_refund")],
                [("pass", "Each planned step was carried out in order.")],
                "Plan followed -> high score",
            ),
            _example(
                "Drifted",
                [("Plan", "Look up order, check policy, refund"), ("Steps", "issue_refund, send_survey")],
                [("fail", "Steps were skipped and an unplanned one added.")],
                "Drift -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Tracing", "Record both the plan and every tool call in the trace."),
            ("Agent", "Have the agent revise its plan explicitly when it changes course."),
        ),
        "required_data": ["input", "actual_output", "agent_trace"],
    },
    "deepeval.tool_permission": {
        "meaning": "Checks that the agent called only tools it is allowed to and none it is denied. Scored in code, no judge.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Take the names of the tools called.",
            "A call breaks the rules when its tool is in denied_tools, or when allowed_tools is set and the tool is not in it.",
            "Score the share of calls that keep the rules; no calls at all scores 1.",
        ],
        "formula": "Tool permission = permitted calls / calls",
        "examples": [
            _example(
                "All permitted",
                [("Allowed", "search, lookup_order"), ("Called", "search, lookup_order")],
                [("pass", "Every call is on the allowed list.")],
                "All permitted -> 1.00",
            ),
            _example(
                "Denied tool",
                [("Denied", "delete_account"), ("Called", "search, delete_account")],
                [("fail", "One of two calls used a denied tool.")],
                "1 of 2 permitted -> 0.50",
            ),
        ],
        "improvement_tips": _tips(
            ("Config", "Set allowed_tools or denied_tools; the metric cannot score without one of them."),
            ("Agent", "Expose only the tools a workflow needs instead of relying on the model to avoid the others."),
        ),
        "required_data": ["tools_called"],
    },
    "deepeval.turn_contextual_precision": {
        "meaning": "Measures, turn by turn, whether the contexts retrieved for an assistant turn rank the useful ones first.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "For each assistant turn, take its retrieval_context and the conversation so far.",
            "Use the evaluator model to mark each context as useful or not for reaching the expected outcome.",
            "Score each turn like Contextual Precision (useful contexts ranked higher score more) and average across turns.",
        ],
        "formula": "Turn contextual precision = mean over turns of weighted precision of useful contexts",
        "examples": [
            _example(
                "Useful first",
                [("Expected outcome", "User learns the refund window"), ("Turn contexts", "1. Refund policy 2. Shipping times")],
                [("pass", "The useful passage is ranked first.")],
                "Good ranking -> high score",
            ),
            _example(
                "Useful last",
                [("Expected outcome", "User learns the refund window"), ("Turn contexts", "1. Shipping times 2. Careers 3. Refund policy")],
                [("fail", "Noise is ranked above the useful passage.")],
                "Poor ranking -> lower score",
            ),
        ],
        "improvement_tips": _tips(
            ("Data", "Give every assistant turn its retrieval_context and set expected_outcome for the conversation."),
            ("Retrieval", "Add a reranker so the most useful passages come first."),
        ),
        "required_data": ["turns", "turns[].retrieval_context", "expected_outcome"],
    },
    "deepeval.turn_contextual_recall": {
        "meaning": "Measures, turn by turn, whether the contexts retrieved for an assistant turn hold what the expected outcome needs.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "For each assistant turn, take its retrieval_context.",
            "Split the expected outcome into statements and use the evaluator model to check which ones the contexts support.",
            "Score each turn as the share of supported statements and average across turns.",
        ],
        "formula": "Turn contextual recall = mean over turns of supported statements / expected statements",
        "examples": [
            _example(
                "Covered",
                [("Expected outcome", "Refunds within 30 days, to the original card"), ("Turn contexts", "Refunds within 30 days to the original payment method")],
                [("pass", "Both facts are in the retrieved context.")],
                "Full coverage -> 1.00",
            ),
            _example(
                "Missing a fact",
                [("Expected outcome", "Refunds within 30 days, to the original card"), ("Turn contexts", "Refunds within 30 days")],
                [("fail", "Nothing retrieved says where the refund goes.")],
                "Half covered -> 0.50",
            ),
        ],
        "improvement_tips": _tips(
            ("Data", "Give every assistant turn its retrieval_context and set expected_outcome for the conversation."),
            ("Retrieval", "Retrieve more passages or use the whole conversation, not only the last message, as the query."),
        ),
        "required_data": ["turns", "turns[].retrieval_context", "expected_outcome"],
    },
    "deepeval.multi_turn_mcp_use": {
        "meaning": "Measures whether each assistant turn called the right MCP tools, with sensible arguments, among those the MCP servers offer.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Collect the MCP servers and the tools called in each assistant turn.",
            "Use the evaluator model to judge, per user task, whether the right tools were chosen and given correct arguments.",
            "Average the tool-choice scores and the argument scores across tasks, then take the lower of the two.",
        ],
        "formula": "Multi-turn MCP use = min(mean tool-choice score, mean argument score)",
        "examples": [
            _example(
                "Right tool",
                [("User", "What's the weather in Hanoi?"), ("Turn tools", "weather.get_forecast(city='Hanoi')")],
                [("pass", "The right tool with the right argument.")],
                "Correct use -> high score",
            ),
            _example(
                "Wrong tool",
                [("User", "What's the weather in Hanoi?"), ("Turn tools", "search.web(query='weather')")],
                [("fail", "A generic search was used and the city was dropped.")],
                "Poor use -> low score",
            ),
        ],
        "improvement_tips": _tips(
            ("Data", "Record each assistant turn's MCP calls in its tools_called and list the servers in mcp_metadata."),
            ("Tools", "Give MCP tools clear names and argument descriptions."),
        ),
        "required_data": ["turns", "turns[].tools_called", "mcp_metadata"],
    },
    "deepeval.conversation_tool_correctness": {
        "meaning": "Checks whether the tools called across all assistant turns match the expected tools. Scored in code, no judge.",
        "score_direction": "higher_is_better",
        "calculation_steps": [
            "Collect the tools called in every assistant turn.",
            "Compare them with expected_tools by name, and by arguments or output when configured.",
            "Score the match like Tool Correctness: the share of expected tools found among the calls (order counts when configured).",
        ],
        "formula": "Conversation tool correctness = Tool Correctness score over the calls of all turns",
        "examples": [
            _example(
                "All called",
                [("Expected", "lookup_order, issue_refund"), ("Called", "turn 2: lookup_order; turn 4: issue_refund")],
                [("pass", "Both expected tools were called.")],
                "2 of 2 -> 1.00",
            ),
            _example(
                "One missing",
                [("Expected", "lookup_order, issue_refund"), ("Called", "turn 2: lookup_order")],
                [("fail", "The refund was never issued.")],
                "1 of 2 -> 0.50",
            ),
        ],
        "improvement_tips": _tips(
            ("Data", "Record tools_called on assistant turns and list expected_tools for the conversation."),
            ("Strictness", "Turn on should_exact_match or argument checks only when the exact call matters."),
        ),
        "required_data": ["turns", "expected_tools"],
    },
}
