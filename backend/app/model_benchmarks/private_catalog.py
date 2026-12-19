"""Benchmark results run outside the hub, recorded by run configuration.

A static catalog checked into this repository and shown to every signed-in user; it is not
anyone's run history.

To record a result:
1. Add a RunConfiguration if this model/precision/engine/harness combination is new.
2. Add a PrivateBenchmarkResult for (configuration, benchmark).
3. Bump `last_updated_at` (no result may have run_at after it).
Never delete records: results of archived models stay and show under Older models.
A result whose setup has a "Not ranked" detail is listed without a rank; the detail says why.
"""

from datetime import date

from app.model_benchmarks.catalog import CATALOG
from app.model_benchmarks.types import (
    PrivateBenchmarkCatalog,
    PrivateBenchmarkResult,
    RunConfiguration,
    SetupDetail,
)
from app.model_benchmarks.validation import validate_private_catalog

_HQ_QUANT = "W4A16 (4-bit weights / 16-bit activations), AutoRound-fast + DFlash2 spec-decode"

CONFIGURATIONS = (
    RunConfiguration(
        id="qwen38-27b-hq-vllm-med",
        model_id="qwen3-8-27b",
        label="W4A16 · vLLM · effort medium",
        precision=_HQ_QUANT,
        engine="vLLM (HyperQwen stack, /v1/chat/completions)",
        harness="custom chat_bench/chat_suite2 + lm_eval (M2, raw-data logging)",
        setup=(
            SetupDetail(label="reasoning_effort", value="medium (template level, thinking ON, no nudge)"),
            SetupDetail(label="max_tokens", value="8192"),
            SetupDetail(label="context", value="200k, kv int8_per_token_head, max-num-seqs 4"),
        ),
        notes="M2 rerun (03-04/12) replacing the 01-02/12 runs flagged in qc_report.md "
        "(truncation artifacts at max_tokens 4096/2048/1280). Raw data: ~/llmbench/qwen4_ab/rerun38-on*/.",
    ),
    RunConfiguration(
        id="qwen38-27b-hq-vllm-off",
        model_id="qwen3-8-27b",
        label="W4A16 · vLLM · thinking off",
        precision=_HQ_QUANT,
        engine="vLLM (HyperQwen stack, /v1/completions — no chat template)",
        harness="lm_eval 0.4.12 (loglikelihood multiple-choice)",
        setup=(
            SetupDetail(label="enable_thinking", value="false"),
            SetupDetail(label="num_fewshot", value="5"),
            SetupDetail(label="max_length", value="4096"),
        ),
        notes="QC 03/12: only the MMLU arm is TRUSTED (logprob-MC, no extraction). "
        "GSM8K/MBPP/IFEval/HumanEval arms of this run had truncation + extraction "
        "artifacts (qc_report.md) and are deliberately NOT recorded.",
    ),
    RunConfiguration(
        id="qwen4-35b-a3b-llamacpp-high",
        model_id="qwen4-35b-a3b",
        label="UD-Q4_K_S · llama.cpp · effort high",
        precision="UD-Q4_K_S GGUF (~4.5-bit effective, unsloth/Qwen4-35B-A3B-GGUF)",
        engine="llama.cpp server (:8021)",
        harness="custom raw-snapshot runner (chat completions, 8192 max_tokens)",
        setup=(
            SetupDetail(label="reasoning_effort", value="high"),
            SetupDetail(label="max_tokens", value="8192"),
        ),
        notes="MMLU-high run (39.88%) discarded: error_rate 34.2% (serving failures). "
        "Off-arm GSM8K incomplete (791/1319). toolcall 97.5% (n=40) and vi 93.3% (n=45) "
        "measured but are not catalog benchmarks. Raw data: ~/llmbench/qwen4_ab/qwen4-35b-uds4ks-*/.",
    ),
    RunConfiguration(
        id="qwen4-35b-a3b-ninfer-high",
        model_id="qwen4-35b-a3b",
        label="IQ4_XS · NInfer · effort high",
        precision="NInfer balanced build (IQ4_XS ~22.18 GB) + DFlash2 spec-decode",
        engine="NInfer (:8080, /v1/chat/completions)",
        harness="engine-quality orchestrator / rerun_v2 (temp 0, 8192, sequential)",
        setup=(
            SetupDetail(label="reasoning_effort", value="high"),
            SetupDetail(label="temperature", value="0.0"),
            SetupDetail(label="max_tokens", value="8192"),
        ),
        notes="Engine A/B 11/12 (~/llmbench/qwen4_engine_quality/comparison-high.md): Strata twin "
        "scored MMLU-4K 89.00 / HumanEval 96.95 — Strata retired, not cataloged. MMLU-4K re-scored with the "
        "fixed answer-first extractor: 90.13% (the doc's 88.92% used the old last-letter extractor). "
        "MathVista + DocVQA added 13/12. MMMU first run (12/12) INVALIDATED: dataset options field is "
        "JSON-encoded string — enumerate() yielded char-garbage choices (46.22% meaningless); v2 "
        "recorded 13/12 (78.56). AIME-24/25 + GPQA 16k re-runs completed 13/12 but truncated 12.6-16.7% "
        "— superseded by the 32k configuration, which holds the reasoning benchmarks. LiveCodeBench v6 "
        "@16k effort high finished 19/12 (pass@1 62.56) but truncation 16.3% > 10% — NOT recorded, "
        "pending owner budget decision (accept lower bound vs 32k rerun); raw data "
        "~/llmbench/qwen4_ab/ninfer-q4-lcb16k-high/.",
    ),
    RunConfiguration(
        id="qwen4-35b-a3b-ninfer-32k-high",
        model_id="qwen4-35b-a3b",
        label="IQ4_XS · NInfer · effort high · 32k (+64k recheck of truncated-wrong items)",
        precision="NInfer balanced build (IQ4_XS ~22.18 GB) + DFlash2 spec-decode",
        engine="NInfer (:8080, /v1/chat/completions)",
        harness="reasoning_bench.py (temp 0, 32768, sequential)",
        setup=(
            SetupDetail(label="reasoning_effort", value="high"),
            SetupDetail(label="temperature", value="0.0"),
            SetupDetail(label="max_tokens", value="32768; items truncated and wrong at 32k re-run at 64k"),
        ),
        notes="Reasoning-budget escalation: 8k runs truncated 33%/19% (discarded), 16k re-runs (13/12) "
        "still truncated 12.6-16.7% and are deliberately NOT recorded. 32k truncation: AIME-24 6.7% "
        "(2/30), AIME-25 3.3% (1/30), GPQA 4.5% (9/198), AIME-26 (added 19/12) 10% (3/30). "
        "MIXED BUDGET (owner directive 19/12): only the items that were both truncated and wrong at "
        "32k were re-run at 64k (AIME-24 2, AIME-25 1, AIME-26 2, GPQA 5) and their 64k outcomes "
        "recorded — net flips AIME-24 +1 (76.67), AIME-25 +0 (86.67), AIME-26 +1 (93.33), GPQA +4 "
        "(83.84). The recheck can only raise a score (truncated-correct and untruncated items were "
        "not re-run), so these values sit above a uniform 32k run and are not a uniform 64k run. "
        "Still at the token cap after the recheck: AIME-24 0/30, AIME-25 1/30, AIME-26 3/30, "
        "GPQA 4/198. "
        "Raw data: ~/llmbench/qwen4_ab/reasoning32k-ninfer-high/, "
        "reasoning32k-aime26-ninfer-high/, aime26-64k-recheck-ninfer-high/, "
        "reasoning64k-recheck-ninfer-high/.",
    ),
    RunConfiguration(
        id="qwen4-35b-a3b-ninfer-med",
        model_id="qwen4-35b-a3b",
        label="IQ4_XS · NInfer · effort medium",
        precision="NInfer balanced build (IQ4_XS ~22.18 GB) + DFlash2 spec-decode",
        engine="NInfer (:8080, /v1/chat/completions)",
        harness="mmlu_full.py / addon_bench.py (temp 0, 8192, WORKERS=4)",
        setup=(
            SetupDetail(label="reasoning_effort", value="medium (chat_template_kwargs, verified live)"),
            SetupDetail(label="temperature", value="0.0"),
            SetupDetail(label="max_tokens", value="8192"),
        ),
        notes="Medium-effort chain 18/12 (W16). Fair-compare baseline: 3.8-27B medium rescored with the "
        "answer-first parser = 87.73 (the earlier 79.33 for 3.8 used the old last-letter extractor). "
        "Toolcall40 (97.5%) and vi-MCQ45 (95.56%) measured, not catalog benchmarks. Raw data: "
        "~/llmbench/qwen4_ab/ninfer-q4-{mmlu14k,toolcall40,vnmcq45}-med/.",
    ),
)

RESULTS = (
    # --- Qwen3.8-27B @ HQ vLLM, thinking medium (M2 rerun) ---
    PrivateBenchmarkResult(
        configuration_id="qwen38-27b-hq-vllm-med",
        benchmark_id="gsm8k",
        value=97.57,
        run_at=date(2026, 12, 3),
        setup=(
            SetupDetail(label="n", value="1319 (test)"),
            SetupDetail(label="shots", value="5"),
            SetupDetail(label="scoring", value="strict exact-match (#### final answer)"),
        ),
        notes="flex-extract 97.50; truncation 0%; error 0%; avg 122 answer + 186 reasoning tokens.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen38-27b-hq-vllm-med",
        benchmark_id="humaneval",
        value=85.98,
        run_at=date(2026, 12, 3),
        setup=(
            SetupDetail(label="n", value="164 problems"),
            SetupDetail(label="scoring", value="pass@1, 0-shot chat"),
        ),
        notes="truncation 0.61%; avg 418 answer + 607 reasoning tokens.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen38-27b-hq-vllm-med",
        benchmark_id="mbpp",
        value=93.2,
        run_at=date(2026, 12, 3),
        setup=(
            SetupDetail(label="n", value="500 (full test split)"),
            SetupDetail(label="scoring", value="pass@1, temp 0.2, [BEGIN]/[DONE] extract"),
        ),
        notes="extract-fail 3.4%; truncation 3.2%; avg 247 answer + 1002 reasoning tokens.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen38-27b-hq-vllm-med",
        benchmark_id="mmlu",
        value=87.73,
        run_at=date(2026, 12, 4),
        setup=(
            SetupDetail(label="n", value="14042 (full MMLU, 57 subjects)"),
            SetupDetail(label="shots", value="5"),
            SetupDetail(label="scoring", value="generative chat, answer-first extraction (rescored 18/12)"),
        ),
        notes="RESCORED 18/12 with the fixed answer-first parser: 87.73 (original recorded 79.33 used "
        "the old last-letter extractor — parser-biased; 1,525/14,042 preds differ). subset-4k run "
        "(n=3990, 12-03) gave 78.02; truncation 0.09%; error 0%. Script: mmlu_fair_compare.py.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen38-27b-hq-vllm-med",
        benchmark_id="ifeval",
        value=84.84,
        run_at=date(2026, 12, 4),
        setup=(
            SetupDetail(label="n", value="541 prompts"),
            SetupDetail(label="scoring", value="prompt-level strict (lm_eval IFEval)"),
        ),
        notes="instruction-level strict 87.53; loose 87.25/89.09; truncation 2.03% at 8192 tokens.",
    ),
    # --- Qwen3.8-27B @ HQ vLLM, thinking off (QC-trusted suite only) ---
    PrivateBenchmarkResult(
        configuration_id="qwen38-27b-hq-vllm-off",
        benchmark_id="mmlu",
        value=83.03,
        run_at=date(2026, 12, 1),
        setup=(
            SetupDetail(label="n", value="3990 (mmlu_sub4k)"),
            SetupDetail(label="shots", value="5"),
            SetupDetail(label="scoring", value="loglikelihood multiple-choice (no extraction)"),
            SetupDetail(
                label="Not ranked",
                value="3,990-item subset with log-likelihood scoring; not comparable with full "
                "14,042-item generative runs",
            ),
        ),
        notes="stderr ±0.59; QC 03/12 verdict TRUSTED. Thinking-OFF costs ~5 MMLU pts vs medium generative run — different measurement mode, compare within config only.",
    ),
    # --- Qwen4-35B-A3B @ llama.cpp, effort high ---
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-llamacpp-high",
        benchmark_id="gsm8k",
        value=97.04,
        run_at=date(2026, 12, 5),
        setup=(
            SetupDetail(label="n", value="1319 (test)"),
            SetupDetail(label="scoring", value="strict exact-match"),
        ),
        notes="flex-extract 96.97; truncation 0%; error 0%; avg 202 answer tokens, 2.18s latency.",
    ),
    # --- Qwen4-35B-A3B @ NInfer, effort high (engine A/B 11/12) ---
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="gsm8k",
        value=97.04,
        run_at=date(2026, 12, 11),
        setup=(
            SetupDetail(label="n", value="1319 (full test)"),
            SetupDetail(label="scoring", value="5-shot, strict #### exact-match, temp 0 sequential"),
        ),
        notes="1280/1319; identical to the Strata twin run and to the llama.cpp UD-Q4_K_S row above.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="humaneval",
        value=93.9,
        run_at=date(2026, 12, 11),
        setup=(
            SetupDetail(label="n", value="164 problems"),
            SetupDetail(label="scoring", value="pass@1 official unit tests (Docker sandbox), temp 0"),
        ),
        notes="154/164; repeat run reproduced 164/164 identical outcomes; Strata twin scored 96.95 (paired p=0.18, not decisive).",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="mbpp",
        value=78.8,
        run_at=date(2026, 12, 11),
        setup=(
            SetupDetail(label="n", value="500 (full test split)"),
            SetupDetail(label="scoring", value="pass@1, [BEGIN]/[DONE] extract"),
            SetupDetail(
                label="temperature",
                value="0.2 (recorded for this MBPP run; the configuration default is 0.0)",
            ),
        ),
        notes="394/500; extract-fail 5.8%, truncation 5.4% (27 items hit 8192); error 0; 35-min run. "
        "Below 3.8-27B's 93.2 while HumanEval is above it (93.9 vs 86.0) — MoE 3B-active profile.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="ifeval",
        value=81.89,
        run_at=date(2026, 12, 11),
        setup=(
            SetupDetail(label="n", value="541 prompts"),
            SetupDetail(label="scoring", value="prompt-level strict (same metric as 3.8 row)"),
        ),
        notes="instruction-level strict 87.77; loose 87.25/91.25; truncation 3.1% (17 hit 8192); error 0; 69-min run. "
        "3.8-27B medium twin: 84.84 prompt-strict.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="mmlu",
        value=88.95,
        run_at=date(2026, 12, 12),
        setup=(
            SetupDetail(label="n", value="14042 (full MMLU, 57 subjects)"),
            SetupDetail(label="shots", value="5 (canonical dev-split few-shot)"),
            SetupDetail(label="scoring", value="generative, answer-first extraction (fixed cascade)"),
        ),
        notes="Run spanned 12/11-12; first 7776 records re-scored offline after extractor fix "
        "(old extractor took the LAST standalone letter — 3090 mislabels on answer-first content; "
        "backup mmlu14k.jsonl.bak-extract-v1). truncation 0.42%, error 0, no-pred 55 counted wrong. "
        "3.8-27B medium full-14k twin: 87.73 (rescored 18/12 with the answer-first parser).",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="mathvista",
        value=58.3,
        run_at=date(2026, 12, 12),
        setup=(
            SetupDetail(label="n", value="1000 (testmini)"),
            SetupDetail(label="scoring", value="numeric-first + expression/string fallback (re-scored offline)"),
        ),
        notes="Overnight run 12/12; re-scored 55.9→58.3 (numeric-only extractor missed non-numeric "
        "golds like 'quarter'/'yes'). NEEDS RE-CHECK: an earlier note said testmini has 0 MCQ rows; "
        "it has about 540 multiple-choice items of 1000, so the option-parsing failure that voided "
        "the first MMMU run was not ruled out for this score. truncation 0.5%, error 0.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="docvqa",
        value=95.6,
        run_at=date(2026, 12, 12),
        setup=(
            SetupDetail(label="n", value="1000 (nielsr/docvqa_1200_examples mirror subset)"),
            SetupDetail(label="scoring", value="ANLS character-level, threshold 0.5, max over references"),
        ),
        notes="Mirror subset, not the official full val (5,349 questions) — short-answer bias possible. "
        "truncation 0%, error 0; 44 fails are honest near-misses.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="math-500",
        value=65.4,
        run_at=date(2026, 12, 13),
        setup=(
            SetupDetail(label="n", value="500 (MATH-500 test)"),
            SetupDetail(label="scoring", value="numeric-first + sympy expression/string fallback"),
        ),
        notes="truncation 0.8%, error 0, avg 17.3s. AIME-24/25 + GPQA-Diamond 8k runs had 33%/19% "
        "truncation (high-effort reasoning exceeds 8192) — NOT recorded; those benchmarks are in the "
        "32k configuration.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-high",
        benchmark_id="mmmu",
        value=78.56,
        run_at=date(2026, 12, 13),
        setup=(
            SetupDetail(label="n", value="900 (full validation: 847 MCQ + 53 open-ended)"),
            SetupDetail(label="shots", value="0-shot, options rendered from parsed lists"),
            SetupDetail(label="scoring", value="MCQ: answer-first letter cascade; open: normalized exact-match"),
        ),
        notes="v2 — first run invalidated (dataset options field is a JSON string; enumerate() produced "
        "char-garbage choices in all 900 prompts). MCQ 82.1% (695/847), open 12/53 strict. "
        "truncation 1%, error 0, no-pred 12 counted wrong, 2 items no-gold auto-fail.",
    ),
    # --- Qwen4-35B-A3B @ NInfer, effort high, 32k budget (reasoning escalation) ---
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-32k-high",
        benchmark_id="aime-2024",
        value=76.67,
        run_at=date(2026, 12, 19),
        setup=(
            SetupDetail(label="n", value="30 (AIME 2024 I+II)"),
            SetupDetail(label="scoring", value="exact integer final answer"),
        ),
        notes="23/30 (76.67). Mixed budget per owner directive 19/12: 28 items @32k + the 2 "
        "items truncated and wrong @32k re-run @64k — _13 flipped CORRECT (197✓); _3 still wrong "
        "at 64k with a finished answer (pred 384 vs gold 385, off-by-one). Upward-only: no "
        "other item was re-run. Post-recheck truncation 0/30; error 0. Original run 13/12: 22/30 @32k (trunc 6.7%); 16k arm "
        "66.67 (trunc 16.7%) not recorded.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-32k-high",
        benchmark_id="aime-2025",
        value=86.67,
        run_at=date(2026, 12, 19),
        setup=(
            SetupDetail(label="n", value="30 (AIME 2025)"),
            SetupDetail(label="scoring", value="exact integer final answer"),
        ),
        notes="26/30 — UNCHANGED after recheck. Owner directive 19/12: the single item truncated "
        "and wrong @32k (_14) re-run @64k — still WRONG (pred 123 vs gold 735): it used the full "
        "64k budget (hit the cap), so this miss is still budget-truncated (1/30 at the cap). "
        "Original run 13/12: 26/30 "
        "@32k (trunc 3.3%); 16k arm 73.33 not recorded.",
    ),
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-32k-high",
        benchmark_id="gpqa-diamond",
        value=83.84,
        run_at=date(2026, 12, 19),
        setup=(
            SetupDetail(label="n", value="198 (GPQA Diamond, hendrydong mirror)"),
            SetupDetail(label="scoring", value="boxed \\boxed{X} first, answer-first letter cascade fallback"),
        ),
        notes="166/198 (83.84). Mixed budget per owner directive 19/12: 193 items @32k + the "
        "5 items truncated and wrong @32k re-run @64k — 4 flipped CORRECT (_8 B, _12 B, _15 B, "
        "_64 C: corrected its 32k answer B); _10 still wrong at 64k (C vs D). Upward-only: no "
        "other item was re-run. Remaining truncation 4/198 = 32k-truncated items that were "
        "already correct (kept as-is). error 0. "
        "Original 17/12: 162/198 @32k (trunc 4.5%, resumed from 32/198 checkpoint); 16k arm "
        "80.30 not recorded; 8k discarded (trunc 19%).",
    ),
    # --- Qwen4-35B-A3B @ NInfer, effort medium (chain 18/12) ---
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-med",
        benchmark_id="mmlu",
        value=89.1,
        run_at=date(2026, 12, 18),
        setup=(
            SetupDetail(label="n", value="14042 (full MMLU, 57 subjects)"),
            SetupDetail(label="shots", value="5 (canonical dev-split few-shot)"),
            SetupDetail(label="scoring", value="generative, answer-first extraction (fixed cascade)"),
        ),
        notes="12512/14042; truncation 0.02%; error 0%; rescore = 0 mismatch. "
        "Fair-compare vs 3.8-27B medium rescored 87.73 (+1.37pp). Cross-check: high-effort arm "
        "recorded 88.95 (12/12) — MMLU is knowledge-bound, effort barely moves it.",
    ),
    # --- Qwen4-35B-A3B @ NInfer 32k-high: AIME 2026 (added 19/12) ---
    PrivateBenchmarkResult(
        configuration_id="qwen4-35b-a3b-ninfer-32k-high",
        benchmark_id="aime-2026",
        value=93.33,
        run_at=date(2026, 12, 19),
        setup=(
            SetupDetail(label="n", value="30 (AIME 2026, MathArena/aime_2026)"),
            SetupDetail(label="scoring", value="integer equality (extract_number, answer-first prompt)"),
        ),
        notes="28/30 (93.33). Mixed budget per owner directive 19/12: 28 items @32k + the 2 "
        "items truncated and wrong @32k re-run @64k. _28 flipped CORRECT at 64k although it "
        "hit the 64k cap (answer extracted before the cut); _29 still wrong (pred 4374 vs gold "
        "393): it hit the 64k cap without a final answer. _10 truncated @32k but correct (not "
        "re-run). Still at the token cap after the recheck: 3/30 (_10, _28, _29). Upward-only: "
        "no other item was re-run. _14 wrong @32k with a finished answer (pred 1024 vs gold 83, "
        "finish=stop). error 0; avg 44.4s/item. "
        "Same protocol as AIME-24 76.67 / AIME-25 86.67. "
        "Raw: ~/llmbench/qwen4_ab/reasoning32k-aime26-ninfer-high/ + aime26-64k-recheck-ninfer-high/.",
    ),
)

PRIVATE_CATALOG = PrivateBenchmarkCatalog(
    last_updated_at=date(2026, 12, 19),
    configurations=CONFIGURATIONS,
    results=RESULTS,
)

validate_private_catalog(PRIVATE_CATALOG, CATALOG)