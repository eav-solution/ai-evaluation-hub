import type {PrivateBenchmarkCatalogPayload, ModelBenchmarkCatalogPayload} from "@/lib/model-benchmarks";
import {archivedCatalog} from "./model-benchmark-fixture";

const base = archivedCatalog;

/** Public side: archivedCatalog plus a lower-is-better benchmark and a 71.2 public score. */
export const publicCatalog: ModelBenchmarkCatalogPayload = {
  ...base,
  benchmarks: [
    ...base.benchmarks,
    {...base.benchmarks[0], id: "latency-test", display_name: "Latency Test", unit: "s", direction: "lower_is_better"},
  ],
  scores: [
    ...base.scores,
    {...base.scores[0], model_id: "gpt-test-frontier", benchmark_id: "swe-bench-pro", value: 71.2, setup: [{label: "Scaffold", value: "Public agent"}]},
    {...base.scores[0], model_id: "gpt-test-frontier", benchmark_id: "latency-test", value: 10, setup: []},
  ],
};

export const privateCatalog: PrivateBenchmarkCatalogPayload = {
  last_updated_at: "2026-12-05",
  configurations: [
    {id: "frontier-fp8", model_id: "gpt-test-frontier", label: "FP8 vLLM", precision: "FP8", engine: "vLLM 0.9", harness: "lm-eval 0.4", setup: [{label: "GPU", value: "8x H100"}], notes: "Config note"},
    {id: "frontier-bf16", model_id: "gpt-test-frontier", label: "BF16 reference", precision: "BF16", engine: "vLLM 0.9", harness: "lm-eval 0.4", setup: [], notes: null},
    {id: "lite-int4", model_id: "gpt-test-lite", label: "INT4", precision: "INT4", engine: "llama.cpp", harness: "custom", setup: [], notes: null},
    {id: "old-fp16", model_id: "gpt-old-frontier", label: "FP16", precision: "FP16", engine: "vLLM", harness: "custom", setup: [], notes: null},
  ],
  results: [
    {configuration_id: "frontier-fp8", benchmark_id: "swe-bench-pro", value: 70.8, run_at: "2026-12-01", setup: [{label: "Attempts", value: "3"}], notes: "Result note", artifact_url: "https://example.com/run-1"},
    {configuration_id: "frontier-fp8", benchmark_id: "mmlu-pro", value: 90, run_at: "2026-12-01", setup: [], notes: null, artifact_url: null},
    {configuration_id: "frontier-fp8", benchmark_id: "latency-test", value: 8, run_at: "2026-12-01", setup: [], notes: null, artifact_url: null},
    {configuration_id: "frontier-fp8", benchmark_id: "terminal-bench-2-1", value: 55, run_at: "2026-12-01", setup: [], notes: null, artifact_url: null},
    {configuration_id: "frontier-fp8", benchmark_id: "old-bench", value: 45, run_at: "2026-12-01", setup: [], notes: null, artifact_url: null},
    {configuration_id: "frontier-bf16", benchmark_id: "mmlu-pro", value: 90.01, run_at: "2026-12-01", setup: [], notes: null, artifact_url: null},
    {configuration_id: "frontier-bf16", benchmark_id: "mmmu-pro", value: 78, run_at: "2026-12-01", setup: [], notes: null, artifact_url: null},
    {configuration_id: "lite-int4", benchmark_id: "mmlu-pro", value: 65, run_at: "2026-12-01", setup: [], notes: null, artifact_url: null},
    {configuration_id: "old-fp16", benchmark_id: "mmlu-pro", value: 71, run_at: "2026-12-01", setup: [], notes: null, artifact_url: null},
  ],
};
