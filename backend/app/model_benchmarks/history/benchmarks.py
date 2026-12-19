"""Legacy (archived) benchmark definitions shared by the history stage modules."""

from datetime import date

from app.model_benchmarks.builders import source
from app.model_benchmarks.types import (
    BenchmarkCategory,
    BenchmarkDefinition,
    BenchmarkInformation,
    BenchmarkTrack,
    ScoreDirection,
    SourceReference,
)

STAGE_DATE = date(2026, 12, 6)

PROVIDER_LIMIT = (
    "Provider-reported numbers use differing shots, prompting and sampling, so they are not strictly "
    "apples-to-apples."
)
CONTAMINATION_LIMIT = "The public test set has been online for years, so training-data contamination is possible."


def _paper(title: str, publisher: str, url: str, published_at: date | None) -> SourceReference:
    return source(title, publisher, None, url, published_at, verified_at=STAGE_DATE)


def _benchmark(
    benchmark_id: str,
    display_name: str,
    category: BenchmarkCategory,
    dataset_edition: str,
    setup_variant: str,
    info: BenchmarkInformation,
    official_source: SourceReference,
    *,
    track: BenchmarkTrack = BenchmarkTrack.TEXT_CODE,
    unit: str = "percent",
    maximum: float = 100,
) -> BenchmarkDefinition:
    return BenchmarkDefinition(
        id=benchmark_id,
        display_name=display_name,
        track=track,
        category=category,
        dataset_edition=dataset_edition,
        unit=unit,
        minimum=0,
        maximum=maximum,
        direction=ScoreDirection.HIGHER_IS_BETTER,
        setup_variant=setup_variant,
        info=info,
        official_source=official_source,
        archived_at=STAGE_DATE,
    )


def _info(
    meaning: str,
    dataset: str,
    scoring: str,
    interpretation: str,
    conditions: tuple[str, ...],
    limitations: tuple[str, ...],
) -> BenchmarkInformation:
    return BenchmarkInformation(
        meaning=meaning,
        dataset_and_edition=dataset,
        scoring_method=scoring,
        interpretation=interpretation,
        standard_conditions=conditions,
        limitations=(*limitations, PROVIDER_LIMIT),
    )


GK = BenchmarkCategory.GENERAL_KNOWLEDGE
REASONING = BenchmarkCategory.REASONING
MATH = BenchmarkCategory.MATHEMATICS
CODING = BenchmarkCategory.CODING
INSTRUCTION = BenchmarkCategory.INSTRUCTION_FOLLOWING
LONG_CONTEXT = BenchmarkCategory.LONG_CONTEXT
MM_UNDERSTANDING = BenchmarkCategory.MULTIMODAL_UNDERSTANDING
MM = BenchmarkTrack.MULTIMODAL
PROVIDER_SETUP = "Provider-reported setup; see score details"

SIMPLEQA_SOURCE = _paper(
    "Measuring short-form factuality in large language models",
    "Wei et al. (OpenAI)",
    "https://arxiv.org/abs/2411.04368",
    date(2024, 11, 7),
)
AIME_2025_SOURCE = _paper(
    "2025 AIME I — Problems & Online Timed Exam",
    "LIVE by Po-Shen Loh (problems used with permission of the MAA)",
    "https://live.poshenloh.com/past-contests/aime/2025I",
    None,
)
AIME_2025_INFO = (
    "Competition mathematics problems requiring exact integer answers.",
    "AIME 2025 problem set from the MAA: AIME I and II, 15 problems each.",
)
AIME_2025_LIMITS = (
    "Only 30 problems, so one problem moves the score by about 3.3 points.",
    "Reasoning-token budgets differ across providers.",
)

BENCHMARKS: tuple[BenchmarkDefinition, ...] = (
    # --- General knowledge -------------------------------------------------------------------
    _benchmark(
        "mmlu",
        "MMLU",
        GK,
        "MMLU (Massive Multitask Language Understanding), 57 subjects",
        PROVIDER_SETUP,
        _info(
            "Broad academic and professional knowledge across 57 subjects such as elementary mathematics, "
            "US history, computer science and law.",
            "MMLU test set, 57 tasks of multiple-choice questions.",
            "Multiple-choice accuracy reported as a percentage, usually averaged over the 57 subjects.",
            "Higher scores indicate broader world knowledge and problem solving; random chance is 25%.",
            ("Commonly reported 5-shot; shot count and chain-of-thought use are recorded per score.",),
            ("Near saturation for frontier models.", CONTAMINATION_LIMIT),
        ),
        _paper(
            "Measuring Massive Multitask Language Understanding",
            "Hendrycks et al.",
            "https://arxiv.org/abs/2009.03300",
            date(2020, 9, 7),
        ),
    ),
    _benchmark(
        "mmlu-pro",
        "MMLU-Pro",
        GK,
        "MMLU-Pro, ten-option multi-task benchmark",
        PROVIDER_SETUP,
        _info(
            "A harder, reasoning-focused extension of MMLU with trivial and noisy questions removed.",
            "MMLU-Pro test set, multiple-choice questions with ten answer options instead of four.",
            "Multiple-choice accuracy reported as a percentage.",
            "Higher scores indicate stronger knowledge-plus-reasoning; random chance is 10%.",
            ("Usually reported with chain-of-thought prompting, which the paper found helps on MMLU-Pro.",),
            ("Scores are not comparable with original MMLU scores.",),
        ),
        _paper(
            "MMLU-Pro: A More Robust and Challenging Multi-Task Language Understanding Benchmark",
            "Wang et al. (TIGER-Lab)",
            "https://arxiv.org/abs/2406.01574",
            date(2024, 6, 3),
        ),
    ),
    _benchmark(
        "mmlu-redux",
        "MMLU-Redux",
        GK,
        "MMLU-Redux, 5,700 re-annotated MMLU questions",
        PROVIDER_SETUP,
        _info(
            "MMLU knowledge testing on a manually re-annotated subset that corrects ground-truth errors.",
            "MMLU-Redux: 5,700 manually re-annotated questions spanning all 57 MMLU subjects.",
            "Multiple-choice accuracy reported as a percentage.",
            "Higher scores indicate broader knowledge, with less noise from mislabelled MMLU questions.",
            ("Shot count and prompting are recorded per score.",),
            ("Covers a subset of MMLU, so scores differ from full-MMLU scores.",),
        ),
        _paper("Are We Done with MMLU?", "Gema et al.", "https://arxiv.org/abs/2406.04127", date(2024, 6, 6)),
    ),
    _benchmark(
        "triviaqa",
        "TriviaQA",
        GK,
        "TriviaQA, trivia question-answer pairs written by trivia enthusiasts",
        PROVIDER_SETUP,
        _info(
            "Open-domain factual recall on trivia questions authored by trivia enthusiasts.",
            "TriviaQA: 95K question-answer pairs with independently gathered evidence documents "
            "(over 650K question-answer-evidence triples).",
            "Exact-match accuracy of the short answer, reported as a percentage.",
            "Higher scores indicate stronger factual recall.",
            ("Language-model reports usually use the closed-book setting without evidence; "
             "shots and split are recorded per score.",),
            ("Reports differ in split (e.g. filtered dev or Wikipedia subset) and answer matching.",
             CONTAMINATION_LIMIT),
        ),
        _paper(
            "TriviaQA: A Large Scale Distantly Supervised Challenge Dataset for Reading Comprehension",
            "Joshi et al.",
            "https://arxiv.org/abs/1705.03551",
            date(2017, 5, 9),
        ),
    ),
    _benchmark(
        "natural-questions",
        "Natural Questions",
        GK,
        "Natural Questions, real Google search queries answered from Wikipedia",
        PROVIDER_SETUP,
        _info(
            "Factual question answering on real, anonymized queries issued to the Google search engine.",
            "Natural Questions: 307,373 training, 7,830 development and 7,842 test examples with long and "
            "short answers annotated on Wikipedia pages.",
            "Short-answer exact-match accuracy reported as a percentage.",
            "Higher scores indicate stronger factual recall on real user questions.",
            ("Language-model reports usually use a closed-book, short-answer setting; shots are recorded per score.",),
            ("Closed-book use differs from the original reading-comprehension task over a Wikipedia page.",),
        ),
        _paper(
            "Natural Questions: A Benchmark for Question Answering Research",
            "Kwiatkowski et al. (Transactions of the ACL)",
            "https://aclanthology.org/Q19-1026/",
            None,
        ),
    ),
    _benchmark(
        "simpleqa",
        "SimpleQA",
        GK,
        "SimpleQA, short fact-seeking questions",
        PROVIDER_SETUP,
        _info(
            "Short-form factuality: whether a model answers fact-seeking questions correctly and abstains when unsure.",
            "SimpleQA: short questions with a single, undisputed answer, collected adversarially against GPT-4.",
            "Each answer is graded correct, incorrect or not attempted; the share answered correctly is "
            "reported as a percentage.",
            "Higher scores indicate more facts recalled correctly without browsing.",
            ("No browsing or retrieval tools unless the score details say otherwise; search-assisted results are in "
             "SimpleQA (Tools).",),
            ("A correct-only percentage does not show how often a model abstains instead of guessing.",),
        ),
        SIMPLEQA_SOURCE,
    ),
    _benchmark(
        "simpleqa-tools",
        "SimpleQA (Tools)",
        GK,
        "SimpleQA, short fact-seeking questions",
        "With search or browsing tools",
        _info(
            "Short-form factuality when the model may search or browse the web for the answer.",
            "SimpleQA: short questions with a single, undisputed answer, collected adversarially against GPT-4.",
            "Each answer is graded correct, incorrect or not attempted; the share answered correctly is "
            "reported as a percentage.",
            "Higher scores indicate more fact-seeking questions answered correctly with search.",
            ("The provider's evaluation gives the model search or browsing tools.",),
            (
                "Not comparable to closed-book SimpleQA results.",
                "Search tools and browsing budgets differ across providers.",
            ),
        ),
        SIMPLEQA_SOURCE,
    ),
    _benchmark(
        "c-eval",
        "C-Eval",
        GK,
        "C-Eval, Chinese multi-level multi-discipline suite",
        PROVIDER_SETUP,
        _info(
            "Chinese-language knowledge and reasoning across 52 disciplines.",
            "C-Eval: multiple-choice questions at four difficulty levels (middle school, high school, college, "
            "professional).",
            "Multiple-choice accuracy reported as a percentage.",
            "Higher scores indicate stronger Chinese-language knowledge.",
            ("Shot count and split (validation or test) are recorded per score.",),
            ("Measures Chinese-language knowledge only.",),
        ),
        _paper(
            "C-Eval: A Multi-Level Multi-Discipline Chinese Evaluation Suite for Foundation Models",
            "Huang et al.",
            "https://arxiv.org/abs/2305.08322",
            date(2023, 5, 15),
        ),
    ),
    _benchmark(
        "cmmlu",
        "CMMLU",
        GK,
        "CMMLU, Chinese massive multitask language understanding",
        PROVIDER_SETUP,
        _info(
            "Chinese-language knowledge across natural science, social sciences, engineering and humanities.",
            "CMMLU multiple-choice benchmark in Chinese.",
            "Multiple-choice accuracy reported as a percentage.",
            "Higher scores indicate stronger Chinese-language knowledge; random chance is 25%.",
            ("Shot count and prompting are recorded per score.",),
            ("Measures Chinese-language knowledge only.",),
        ),
        _paper(
            "CMMLU: Measuring massive multitask language understanding in Chinese",
            "Li et al.",
            "https://arxiv.org/abs/2306.09212",
            date(2023, 6, 15),
        ),
    ),
    _benchmark(
        "agieval",
        "AGIEval",
        GK,
        "AGIEval, human-centric standardized exams",
        PROVIDER_SETUP,
        _info(
            "Performance on human standardized exams such as college entrance exams, the SAT, LSAT, "
            "math competitions and lawyer qualification tests.",
            "AGIEval questions drawn from official, public standardized exams, in English and Chinese.",
            "Accuracy reported as a percentage, averaged over the included exam tasks.",
            "Higher scores indicate stronger exam-style understanding, knowledge and reasoning.",
            ("Providers often report only the English multiple-choice subset; subset and shots are recorded per score.",),
            ("Reports differ in which exam subsets they include.",),
        ),
        _paper(
            "AGIEval: A Human-Centric Benchmark for Evaluating Foundation Models",
            "Zhong et al.",
            "https://arxiv.org/abs/2304.06364",
            date(2023, 4, 13),
        ),
    ),
    # --- Reasoning ---------------------------------------------------------------------------
    _benchmark(
        "hellaswag",
        "HellaSwag",
        REASONING,
        "HellaSwag, adversarially filtered sentence completion",
        PROVIDER_SETUP,
        _info(
            "Commonsense inference: choosing the most likely follow-up to an event description.",
            "HellaSwag validation set; wrong endings are machine-generated and chosen by Adversarial Filtering.",
            "Multiple-choice accuracy reported as a percentage.",
            "Higher scores indicate stronger commonsense completion; humans exceed 95%.",
            ("Commonly reported 10-shot or zero-shot; shots are recorded per score.",),
            ("Near saturation for modern models.", CONTAMINATION_LIMIT),
        ),
        _paper(
            "HellaSwag: Can a Machine Really Finish Your Sentence?",
            "Zellers et al.",
            "https://arxiv.org/abs/1905.07830",
            date(2019, 5, 19),
        ),
    ),
    _benchmark(
        "arc-challenge",
        "ARC-Challenge",
        REASONING,
        "AI2 Reasoning Challenge, Challenge Set",
        PROVIDER_SETUP,
        _info(
            "Grade-school science questions that need reasoning beyond retrieval.",
            "ARC Challenge Set: questions from the 7,787-question ARC set answered incorrectly by both a "
            "retrieval-based and a word co-occurrence baseline.",
            "Multiple-choice accuracy reported as a percentage.",
            "Higher scores indicate stronger science-question reasoning.",
            ("Shot count (often 25-shot or zero-shot) is recorded per score.",),
            ("Near saturation for modern models.",),
        ),
        _paper(
            "Think you have Solved Question Answering? Try ARC, the AI2 Reasoning Challenge",
            "Clark et al. (Allen Institute for AI)",
            "https://arxiv.org/abs/1803.05457",
            date(2018, 3, 14),
        ),
    ),
    _benchmark(
        "winogrande",
        "WinoGrande",
        REASONING,
        "WinoGrande, adversarial Winograd schema problems",
        PROVIDER_SETUP,
        _info(
            "Commonsense pronoun-resolution reasoning in the style of the Winograd Schema Challenge.",
            "WinoGrande: 44k problems debiased with the AfLite algorithm.",
            "Two-option accuracy reported as a percentage.",
            "Higher scores indicate stronger commonsense reasoning; humans reach 94.0%.",
            ("Shot count (often 5-shot) is recorded per score.",),
            ("Random chance is 50%, so small differences can be noise.",),
        ),
        _paper(
            "WinoGrande: An Adversarial Winograd Schema Challenge at Scale",
            "Sakaguchi et al.",
            "https://arxiv.org/abs/1907.10641",
            date(2019, 7, 24),
        ),
    ),
    _benchmark(
        "piqa",
        "PIQA",
        REASONING,
        "PIQA, Physical Interaction: Question Answering",
        PROVIDER_SETUP,
        _info(
            "Physical commonsense: choosing the more sensible way to achieve an everyday goal.",
            "PIQA (Physical Interaction: Question Answering) validation set.",
            "Two-option accuracy reported as a percentage.",
            "Higher scores indicate stronger physical commonsense; humans score about 95%.",
            ("Usually reported zero-shot; shots are recorded per score.",),
            ("Random chance is 50%, so small differences can be noise.",),
        ),
        _paper(
            "PIQA: Reasoning about Physical Commonsense in Natural Language",
            "Bisk et al.",
            "https://arxiv.org/abs/1911.11641",
            date(2019, 11, 26),
        ),
    ),
    _benchmark(
        "boolq",
        "BoolQ",
        REASONING,
        "BoolQ, naturally occurring yes/no questions",
        PROVIDER_SETUP,
        _info(
            "Reading comprehension on naturally occurring yes/no questions about a passage.",
            "BoolQ validation set of unprompted, naturally occurring yes/no questions.",
            "Yes/no accuracy reported as a percentage.",
            "Higher scores indicate stronger passage-based inference; humans score about 90%.",
            ("Shot count is recorded per score.",),
            ("A majority-class baseline already reaches 62%.",),
        ),
        _paper(
            "BoolQ: Exploring the Surprising Difficulty of Natural Yes/No Questions",
            "Clark et al.",
            "https://arxiv.org/abs/1905.10044",
            date(2019, 5, 24),
        ),
    ),
    _benchmark(
        "drop",
        "DROP",
        REASONING,
        "DROP, discrete reasoning over paragraphs",
        PROVIDER_SETUP,
        _info(
            "Reading comprehension that needs discrete operations such as adding, counting or sorting values "
            "found in a paragraph.",
            "DROP: about 96k questions over paragraphs.",
            "F1 over answer tokens, reported on a 0-100 scale.",
            "Higher scores indicate stronger numerical reading comprehension; expert humans reach 96.0 F1.",
            ("Shot count (often 3-shot) is recorded per score.",),
            ("F1 rewards partial overlap, so it is not an exact-match rate.",),
        ),
        _paper(
            "DROP: A Reading Comprehension Benchmark Requiring Discrete Reasoning Over Paragraphs",
            "Dua et al.",
            "https://arxiv.org/abs/1903.00161",
            date(2019, 3, 1),
        ),
        unit="F1",
    ),
    _benchmark(
        "bbh",
        "BIG-Bench Hard",
        REASONING,
        "BIG-Bench Hard, 23 tasks",
        PROVIDER_SETUP,
        _info(
            "Multi-step reasoning on the BIG-Bench tasks where earlier models did not beat the average human rater.",
            "BIG-Bench Hard (BBH): 23 challenging BIG-Bench tasks.",
            "Exact-match accuracy reported as a percentage, averaged over the tasks.",
            "Higher scores indicate stronger multi-step reasoning.",
            ("Commonly 3-shot with chain-of-thought; shots and CoT are recorded per score.",),
            ("Results depend heavily on whether chain-of-thought prompting is used.",),
        ),
        _paper(
            "Challenging BIG-Bench Tasks and Whether Chain-of-Thought Can Solve Them",
            "Suzgun et al.",
            "https://arxiv.org/abs/2210.09261",
            date(2022, 10, 17),
        ),
    ),
    # --- Mathematics -------------------------------------------------------------------------
    _benchmark(
        "gsm8k",
        "GSM8K",
        MATH,
        "GSM8K, grade school math word problems (test split)",
        PROVIDER_SETUP,
        _info(
            "Multi-step arithmetic reasoning on grade-school math word problems.",
            "GSM8K test split of the 8.5K linguistically diverse grade-school math word problems.",
            "Final-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger multi-step arithmetic reasoning.",
            ("Shot count and chain-of-thought use (e.g. 8-shot CoT) are recorded per score.",),
            ("Near saturation for modern models.", CONTAMINATION_LIMIT),
        ),
        _paper(
            "Training Verifiers to Solve Math Word Problems",
            "Cobbe et al. (OpenAI)",
            "https://arxiv.org/abs/2110.14168",
            date(2021, 10, 27),
        ),
    ),
    _benchmark(
        "math",
        "MATH",
        MATH,
        "MATH dataset, competition mathematics (test split)",
        PROVIDER_SETUP,
        _info(
            "Competition mathematics problem solving.",
            "MATH test split of the 12,500 competition problems, each with a step-by-step solution.",
            "Final-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger competition-math problem solving.",
            ("Shot count and chain-of-thought use (e.g. 4-shot) are recorded per score.",),
            ("Answer-equivalence checking differs between harnesses.",),
        ),
        _paper(
            "Measuring Mathematical Problem Solving With the MATH Dataset",
            "Hendrycks et al.",
            "https://arxiv.org/abs/2103.03874",
            date(2021, 3, 5),
        ),
    ),
    _benchmark(
        "math-500",
        "MATH-500",
        MATH,
        "MATH-500, 500-problem representative subset of the MATH test set",
        PROVIDER_SETUP,
        _info(
            "Competition mathematics problem solving on a fixed 500-problem subset of MATH.",
            "500 MATH test problems selected uniformly at random and held out in Let's Verify Step by Step "
            "(PRM800K release).",
            "Final-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger competition-math problem solving.",
            ("Sampling and reasoning budget are recorded per score.",),
            ("Not comparable with full-MATH scores.", "Near saturation for reasoning models."),
        ),
        _paper("Let's Verify Step by Step", "Lightman et al. (OpenAI)", "https://arxiv.org/abs/2305.20050", date(2023, 5, 31)),
    ),
    _benchmark(
        "mgsm",
        "MGSM",
        MATH,
        "MGSM, Multilingual Grade School Math",
        PROVIDER_SETUP,
        _info(
            "Multilingual arithmetic reasoning on translated grade-school math problems.",
            "MGSM: 250 GSM8K problems manually translated into ten typologically diverse languages.",
            "Final-answer accuracy reported as a percentage, averaged across languages.",
            "Higher scores indicate stronger multilingual math reasoning.",
            ("Shot count and chain-of-thought use are recorded per score.",),
            ("Only 250 problems per language, so small differences can be noise.",),
        ),
        _paper(
            "Language Models are Multilingual Chain-of-Thought Reasoners",
            "Shi et al.",
            "https://arxiv.org/abs/2210.03057",
            date(2022, 10, 6),
        ),
    ),
    _benchmark(
        "aime-2024",
        "AIME 2024",
        MATH,
        "American Invitational Mathematics Examination 2024 (AIME I and II, 30 problems)",
        "Provider-reported answer accuracy",
        _info(
            "Competition mathematics problems requiring exact integer answers.",
            "AIME 2024 problem set from the MAA: AIME I and II, 15 problems each.",
            "Exact final-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger contest-math problem solving.",
            ("Sampling (pass@1, majority vote, number of samples) is recorded per score.",),
            ("Only 30 problems, so one problem moves the score by about 3.3 points.",
             "Reasoning-token budgets differ across providers."),
        ),
        _paper(
            "2024 AIME I — Problems & Online Timed Exam",
            "LIVE by Po-Shen Loh (problems used with permission of the MAA)",
            "https://live.poshenloh.com/past-contests/aime/2024I",
            None,
        ),
    ),
    _benchmark(
        "aime-2025",
        "AIME 2025",
        MATH,
        "American Invitational Mathematics Examination 2025 (AIME I and II, 30 problems)",
        "Provider-reported answer accuracy",
        _info(
            *AIME_2025_INFO,
            "Exact final-answer accuracy reported as a percentage.",
            "Higher scores indicate stronger contest-math problem solving.",
            ("Sampling (pass@1, majority vote, number of samples) is recorded per score.",
             "Tool-assisted headline results are in AIME 2025 (Tools)."),
            AIME_2025_LIMITS,
        ),
        AIME_2025_SOURCE,
    ),
    _benchmark(
        "aime-2025-tools",
        "AIME 2025 (Tools)",
        MATH,
        "American Invitational Mathematics Examination 2025 (AIME I and II, 30 problems)",
        "With tools",
        _info(
            *AIME_2025_INFO,
            "Exact final-answer accuracy with a code interpreter, reported as a percentage.",
            "Higher scores indicate stronger contest-math problem solving with tools.",
            ("The provider's evaluation gives the model a code interpreter such as Python.",),
            ("Not comparable to results without tools.", *AIME_2025_LIMITS),
        ),
        AIME_2025_SOURCE,
    ),
    # --- Coding ------------------------------------------------------------------------------
    _benchmark(
        "humaneval",
        "HumanEval",
        CODING,
        "HumanEval, 164 hand-written Python problems",
        "pass@1",
        _info(
            "Functional correctness of Python functions synthesized from docstrings.",
            "HumanEval: 164 hand-written programming problems with unit tests.",
            "pass@1: share of problems whose generated solution passes all unit tests, as a percentage.",
            "Higher scores indicate stronger basic code generation.",
            ("pass@1; sampling temperature and prompting are recorded per score.",),
            ("Near saturation for modern models.", CONTAMINATION_LIMIT),
        ),
        _paper(
            "Evaluating Large Language Models Trained on Code",
            "Chen et al. (OpenAI)",
            "https://arxiv.org/abs/2107.03374",
            date(2021, 7, 7),
        ),
    ),
    _benchmark(
        "humaneval-plus",
        "HumanEval+",
        CODING,
        "HumanEval+ (EvalPlus), HumanEval with 80x more tests",
        "pass@1",
        _info(
            "HumanEval code generation checked against far more rigorous tests.",
            "HumanEval+ from EvalPlus: HumanEval problems with test cases extended 80x by LLM- and "
            "mutation-based input generation.",
            "pass@1 against the extended tests, as a percentage.",
            "Higher scores indicate code that is correct beyond the original HumanEval tests.",
            ("pass@1; sampling settings are recorded per score.",),
            ("Lower than HumanEval for the same model by design; the two are not comparable.",),
        ),
        _paper(
            "Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large Language Models "
            "for Code Generation",
            "Liu et al. (EvalPlus)",
            "https://arxiv.org/abs/2305.01210",
            date(2023, 5, 2),
        ),
    ),
    _benchmark(
        "mbpp",
        "MBPP",
        CODING,
        "MBPP, Mostly Basic Python Problems",
        PROVIDER_SETUP,
        _info(
            "Synthesis of short Python programs from natural-language descriptions.",
            "MBPP: 974 programming tasks designed to be solvable by entry-level programmers.",
            "Share of problems whose generated program passes the unit tests, as a percentage.",
            "Higher scores indicate stronger basic code generation.",
            ("Shot count and pass@k are recorded per score.",),
            ("Reports differ in which split or sanitized subset they use.", CONTAMINATION_LIMIT),
        ),
        _paper(
            "Program Synthesis with Large Language Models",
            "Austin et al. (Google)",
            "https://arxiv.org/abs/2108.07732",
            date(2021, 8, 16),
        ),
    ),
    _benchmark(
        "mbpp-plus",
        "MBPP+",
        CODING,
        "MBPP+ (EvalPlus), MBPP with extended tests",
        "pass@1",
        _info(
            "MBPP code generation checked against more rigorous tests.",
            "MBPP+ from the EvalPlus project, which augments benchmark tests with automatically generated inputs.",
            "pass@1 against the extended tests, as a percentage.",
            "Higher scores indicate code that is correct beyond the original MBPP tests.",
            ("pass@1; sampling settings are recorded per score.",),
            ("Not comparable with original MBPP scores.",),
        ),
        _paper(
            "Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large Language Models "
            "for Code Generation",
            "Liu et al. (EvalPlus)",
            "https://arxiv.org/abs/2305.01210",
            date(2023, 5, 2),
        ),
    ),
    _benchmark(
        "livecodebench",
        "LiveCodeBench",
        CODING,
        "LiveCodeBench, continuously collected contest problems",
        "Provider-reported problem window; see score details",
        _info(
            "Contamination-aware code generation on recent competitive-programming problems.",
            "LiveCodeBench problems collected over time from LeetCode, AtCoder and CodeForces; the problem "
            "window varies by release.",
            "pass@1 on the code-generation scenario, as a percentage.",
            "Higher scores indicate stronger competitive-programming code generation.",
            ("The problem date window and version are recorded per score.",),
            ("Scores from different problem windows are not directly comparable.",),
        ),
        _paper(
            "LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code",
            "Jain et al.",
            "https://arxiv.org/abs/2403.07974",
            date(2024, 3, 12),
        ),
    ),
    _benchmark(
        "codeforces",
        "Codeforces rating",
        CODING,
        "Codeforces contest problems, Elo-style rating",
        PROVIDER_SETUP,
        _info(
            "Competitive-programming strength expressed as a rating comparable to human Codeforces participants.",
            "Codeforces contest problems; providers simulate or replay contests and convert results to a rating.",
            "Elo-style rating computed from contest performance.",
            "Higher ratings indicate stronger competitive programming relative to human contestants.",
            ("The contest set, attempts per problem and rating method are recorded per score.",),
            ("Providers use different contest sets and rating calculations; ratings are not on a fixed test set.",),
        ),
        _paper(
            "CodeElo: Benchmarking Competition-level Code Generation of LLMs with Human-comparable Elo Ratings",
            "Quan et al. (Qwen Team)",
            "https://arxiv.org/abs/2501.01257",
            date(2025, 1, 2),
        ),
        unit="rating",
        maximum=4000,
    ),
    _benchmark(
        "aider-polyglot",
        "Aider Polyglot",
        CODING,
        "Aider polyglot benchmark, 225 Exercism exercises",
        PROVIDER_SETUP,
        _info(
            "Code editing across six programming languages inside the aider coding assistant.",
            "225 of the hardest Exercism exercises in C++, Go, Java, JavaScript, Python and Rust.",
            "Percentage of exercises completed correctly.",
            "Higher scores indicate stronger multi-language code editing.",
            ("Edit format (e.g. diff or whole) is recorded per score.",),
            ("Results depend on aider's edit format and harness version.",),
        ),
        _paper(
            "o1 tops aider's new polyglot leaderboard",
            "Aider",
            "https://aider.chat/2024/12/21/polyglot.html",
            date(2024, 12, 21),
        ),
    ),
    # --- Instruction following ---------------------------------------------------------------
    _benchmark(
        "ifeval",
        "IFEval",
        INSTRUCTION,
        "IFEval, verifiable instructions",
        PROVIDER_SETUP,
        _info(
            "Following explicit, objectively verifiable instructions such as length or format constraints.",
            "IFEval: about 500 prompts covering 25 types of verifiable instructions.",
            "Share of instructions or prompts followed, as a percentage (strict or loose).",
            "Higher scores indicate more reliable instruction following.",
            ("The variant (prompt- or instruction-level, strict or loose) is recorded per score.",),
            ("Only verifiable format constraints are tested, not answer quality.",),
        ),
        _paper(
            "Instruction-Following Evaluation for Large Language Models",
            "Zhou et al. (Google)",
            "https://arxiv.org/abs/2311.07911",
            date(2023, 11, 14),
        ),
    ),
    _benchmark(
        "mt-bench",
        "MT-Bench",
        INSTRUCTION,
        "MT-Bench, multi-turn question set judged by an LLM",
        "LLM-as-a-judge score",
        _info(
            "Multi-turn conversational ability on open-ended questions.",
            "MT-Bench multi-turn question set.",
            "A strong LLM judge (typically GPT-4) grades each answer; the average score is on a 0-10 scale.",
            "Higher scores indicate better multi-turn chat responses as judged by the LLM.",
            ("The judge model is recorded per score.",),
            ("LLM judges carry their own biases.", "Small question set; scores of strong models cluster."),
        ),
        _paper(
            "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena",
            "Zheng et al. (LMSYS)",
            "https://arxiv.org/abs/2306.05685",
            date(2023, 6, 9),
        ),
        unit="score",
        maximum=10,
    ),
    _benchmark(
        "arena-hard",
        "Arena-Hard",
        INSTRUCTION,
        "Arena-Hard-Auto, 500 challenging prompts",
        "LLM-as-a-judge win rate",
        _info(
            "Quality of answers to hard, real-user prompts compared against a baseline model.",
            "Arena-Hard-Auto: 500 challenging prompts curated by the BenchBuilder pipeline from crowdsourced data.",
            "An LLM judge compares each answer with a baseline answer; the win rate is reported as a percentage.",
            "Higher scores indicate answers preferred over the baseline more often.",
            ("Version, judge and baseline model are recorded per score.",),
            ("Versions differ in baseline and judge, so scores across versions are not comparable.",
             "LLM judges carry their own biases."),
        ),
        _paper(
            "From Crowdsourced Data to High-Quality Benchmarks: Arena-Hard and BenchBuilder Pipeline",
            "Li et al. (LMSYS)",
            "https://arxiv.org/abs/2406.11939",
            date(2024, 6, 17),
        ),
    ),
    _benchmark(
        "alpacaeval-2",
        "AlpacaEval 2.0 (LC)",
        INSTRUCTION,
        "AlpacaEval 2.0, length-controlled win rate",
        "Length-controlled win rate",
        _info(
            "Instruction-following quality judged by an automatic annotator against a baseline, with length bias removed.",
            "AlpacaEval 2.0 with length control.",
            "Length-controlled win rate: a regression on the annotator's preferences predicts the win rate with "
            "the length difference set to zero, reported as a percentage.",
            "Higher scores indicate outputs preferred over the baseline regardless of length.",
            ("The length-controlled win rate is used, not the raw win rate.",),
            ("Automatic annotators carry their own biases.",),
        ),
        # The repository shipped length-controlled win rates on 2024-03-12, before the arXiv paper
        # (2024-04-06) that providers such as Qwen1.5 (2024-04-02) were already citing.
        source(
            "tatsu-lab/alpaca_eval: An automatic evaluator for instruction-following language models",
            "Dubois et al. (Tatsu Lab, Stanford)",
            None,
            "https://github.com/tatsu-lab/alpaca_eval",
            date(2024, 3, 12),
            verified_at=date(2026, 12, 19),
        ),
    ),
    # --- Long context ------------------------------------------------------------------------
    _benchmark(
        "ruler",
        "RULER",
        LONG_CONTEXT,
        "RULER, synthetic long-context tasks",
        "Provider-reported context length; see score details",
        _info(
            "Effective long-context use beyond simple needle-in-a-haystack retrieval.",
            "RULER synthetic tasks: varied needle retrieval, multi-hop tracing and aggregation, with configurable "
            "sequence length.",
            "Task accuracy reported as a percentage, averaged over tasks at the stated context length(s).",
            "Higher scores indicate more reliable use of long inputs.",
            ("The context length(s) averaged are recorded per score.",),
            ("Synthetic tasks may not reflect real long-document work.",
             "Scores at different context lengths are not comparable."),
        ),
        _paper(
            "RULER: What's the Real Context Size of Your Long-Context Language Models?",
            "Hsieh et al. (NVIDIA)",
            "https://arxiv.org/abs/2404.06654",
            date(2024, 4, 9),
        ),
    ),
    # --- Multimodal understanding ------------------------------------------------------------
    _benchmark(
        "mmmu",
        "MMMU",
        MM_UNDERSTANDING,
        "MMMU, college-level multimodal questions",
        PROVIDER_SETUP,
        _info(
            "Expert-level multimodal understanding and reasoning across disciplines.",
            "MMMU: 11.5K college-level questions from exams, quizzes and textbooks, across six disciplines, "
            "30 subjects and 30 image types.",
            "Accuracy reported as a percentage.",
            "Higher scores indicate stronger expert multimodal reasoning.",
            ("Split (validation or test) and prompting are recorded per score.",),
            ("Not comparable with MMMU-Pro.",),
        ),
        _paper(
            "MMMU: A Massive Multi-discipline Multimodal Understanding and Reasoning Benchmark for Expert AGI",
            "Yue et al.",
            "https://arxiv.org/abs/2311.16502",
            date(2023, 11, 27),
        ),
        track=MM,
    ),
    _benchmark(
        "mathvista",
        "MathVista",
        MM_UNDERSTANDING,
        "MathVista, mathematical reasoning in visual contexts",
        PROVIDER_SETUP,
        _info(
            "Mathematical reasoning over images such as charts, figures and diagrams.",
            "MathVista: 6,141 examples from 28 existing multimodal datasets plus IQTest, FunctionQA and PaperQA.",
            "Accuracy reported as a percentage.",
            "Higher scores indicate stronger visual math reasoning.",
            ("Split (usually testmini) is recorded per score.",),
            ("Answer extraction differs between harnesses.",),
        ),
        _paper(
            "MathVista: Evaluating Mathematical Reasoning of Foundation Models in Visual Contexts",
            "Lu et al.",
            "https://arxiv.org/abs/2310.02255",
            date(2023, 10, 3),
        ),
        track=MM,
    ),
    _benchmark(
        "ai2d",
        "AI2D",
        MM_UNDERSTANDING,
        "AI2D, AI2 Diagrams question answering",
        PROVIDER_SETUP,
        _info(
            "Understanding of science diagrams and answering questions about them.",
            "AI2D: over 5,000 annotated diagrams and 15,000 questions and answers.",
            "Multiple-choice accuracy reported as a percentage.",
            "Higher scores indicate stronger diagram understanding.",
            ("Test split and prompting are recorded per score.",),
            ("Near saturation for modern models.",),
        ),
        _paper("A Diagram Is Worth A Dozen Images", "Kembhavi et al. (Allen Institute for AI)", "https://arxiv.org/abs/1603.07396", date(2016, 3, 24)),
        track=MM,
    ),
    _benchmark(
        "chartqa",
        "ChartQA",
        MM_UNDERSTANDING,
        "ChartQA, question answering about charts",
        PROVIDER_SETUP,
        _info(
            "Visual and logical reasoning over charts.",
            "ChartQA: 9.6K human-written questions and 23.1K questions generated from chart summaries.",
            "Relaxed accuracy reported as a percentage.",
            "Higher scores indicate stronger chart reading and arithmetic over chart data.",
            ("Split and prompting are recorded per score.",),
            ("Near saturation for modern models.",),
        ),
        _paper(
            "ChartQA: A Benchmark for Question Answering about Charts with Visual and Logical Reasoning",
            "Masry et al.",
            "https://arxiv.org/abs/2203.10244",
            date(2022, 3, 19),
        ),
        track=MM,
    ),
    _benchmark(
        "docvqa",
        "DocVQA",
        MM_UNDERSTANDING,
        "DocVQA, visual question answering on document images",
        PROVIDER_SETUP,
        _info(
            "Reading and answering questions about scanned document images.",
            "DocVQA: 50,000 questions on more than 12,000 document images.",
            "ANLS (Average Normalized Levenshtein Similarity) on a 0-100 scale.",
            "Higher scores indicate stronger document understanding; human accuracy is 94.36%.",
            ("Test split is recorded per score.",),
            ("ANLS gives partial credit for near-miss strings, so it is not an exact-match rate.",),
        ),
        _paper("DocVQA: A Dataset for VQA on Document Images", "Mathew et al.", "https://arxiv.org/abs/2007.00398", date(2020, 7, 1)),
        track=MM,
        unit="ANLS",
    ),
    _benchmark(
        "textvqa",
        "TextVQA",
        MM_UNDERSTANDING,
        "TextVQA, questions that require reading text in images",
        PROVIDER_SETUP,
        _info(
            "Reading text in natural images and reasoning about it to answer questions.",
            "TextVQA: 45,336 questions on 28,408 images.",
            "VQA accuracy reported as a percentage.",
            "Higher scores indicate stronger scene-text reading and reasoning.",
            ("Split (usually validation) is recorded per score.",),
            ("Reports differ in whether OCR tokens are supplied to the model.",),
        ),
        _paper("Towards VQA Models That Can Read", "Singh et al.", "https://arxiv.org/abs/1904.08920", date(2019, 4, 18)),
        track=MM,
    ),
    _benchmark(
        "mmbench",
        "MMBench",
        MM_UNDERSTANDING,
        "MMBench, multiple-choice multimodal ability benchmark",
        PROVIDER_SETUP,
        _info(
            "All-round multimodal perception and reasoning across many ability dimensions.",
            "MMBench multiple-choice questions in English and Chinese versions.",
            "CircularEval accuracy, where an LLM maps free-form predictions to choices, reported as a percentage.",
            "Higher scores indicate broader multimodal ability.",
            ("Version, language and split are recorded per score.",),
            ("Versions (e.g. v1.0, v1.1) and languages are not directly comparable.",),
        ),
        _paper(
            "MMBench: Is Your Multi-modal Model an All-around Player?",
            "Liu et al.",
            "https://arxiv.org/abs/2307.06281",
            date(2023, 7, 12),
        ),
        track=MM,
    ),
    _benchmark(
        "video-mme",
        "Video-MME",
        MM_UNDERSTANDING,
        "Video-MME, multimodal video analysis benchmark",
        PROVIDER_SETUP,
        _info(
            "Understanding of short, medium and long videos.",
            "Video-MME: 900 videos (about 254 hours, 11 seconds to 1 hour) with 2,700 question-answer pairs, "
            "plus subtitles and audio.",
            "Multiple-choice accuracy reported as a percentage.",
            "Higher scores indicate stronger video understanding.",
            ("Whether subtitles are used is recorded per score.",),
            ("Scores with and without subtitles are not comparable.", "Frame sampling differs across providers."),
        ),
        _paper(
            "Video-MME: The First-Ever Comprehensive Evaluation Benchmark of Multi-modal LLMs in Video Analysis",
            "Fu et al.",
            "https://arxiv.org/abs/2405.21075",
            date(2024, 5, 31),
        ),
        track=MM,
    ),
)
