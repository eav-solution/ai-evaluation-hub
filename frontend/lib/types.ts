export type Dataset = {
  id: string;
  name: string;
  format: string;
  row_count: number;
  storage_path: string;
  schema_map: Record<string, string>;
  preview?: Record<string, unknown>[];
};

export type ConnectionType = "openai" | "anthropic" | "openai_compatible";

export type ProviderConnection = {
  id: string;
  name: string;
  connection_type: ConnectionType;
  base_url: string | null;
  has_key: boolean;
  key_hint: string | null;
};

export type ConnectionSnapshot = {
  connection_id?: string;
  connection_name?: string;
  connection_type?: ConnectionType;
  model: string;
  embedding_connection_id?: string | null;
  embedding_connection_name?: string | null;
  embedding_connection_type?: ConnectionType | null;
  embedding_model?: string | null;
};

export type MetricExample = {
  title: string;
  inputs: {label: string; value: string}[];
  checks: {outcome: "pass" | "fail" | "neutral"; text: string}[];
  result: string;
};

export type MetricInfo = {
  meaning: string;
  score_direction: "higher_is_better" | "lower_is_better";
  calculation_steps: string[];
  formula: string;
  examples: [MetricExample, MetricExample];
  improvement_tips: {area: string; text: string}[];
  required_data: string[];
};

export type Metric = {
  key: string;
  revision: string;
  framework: string;
  category: "rag" | "agentic" | "general";
  family: string;
  display_name: string;
  description: string;
  sample_kind: "single_turn" | "agent_trace" | "conversation" | "multimodal";
  requires: string[];
  requirement_rule?: {config_field: string; exclude: string[]} | null;
  requirement_aliases?: Record<string, string[]>;
  resources: ("judge" | "embedding" | "multimodal")[];
  config_schema: Record<string, unknown>;
  default_config: Record<string, unknown>;
  recommended: boolean;
  // Reads per-turn retrieval context or tool calls: a live run needs returned turns.
  needs_returned_turns?: boolean;
  info: MetricInfo;
};

export type MetricPreset = {
  id: string;
  display_name: string;
  description: string;
  category: "rag" | "agentic" | "general";
  mode_hint: "static" | "endpoint";
  metric_keys: string[];
};

export type Summary = {
  metric_key: string;
  // Null when no row was scored for the metric.
  mean: number | null;
  min: number | null;
  max: number | null;
  p50: number | null;
  // Passed / scored rows.
  pass_rate: number | null;
  threshold: number | null;
  // Rows with a score, and stored rows without one; null on older runs.
  scored_count: number | null;
  errored_count: number | null;
};

export type RunMode = "static" | "endpoint" | "ingestion";

// The run wizard's names for each mode.
export const RUN_MODE_LABELS: Record<RunMode, string> = {
  static: "Dataset answers",
  endpoint: "Live endpoint",
  ingestion: "Sample submitted through the API",
};

export type Run = {
  id: string;
  dataset_id: string | null;
  artifact_id: string | null;
  name: string;
  mode: RunMode;
  metric_config: { metrics: { key: string; threshold?: number; rubric?: string }[] };
  judge_config: Partial<ConnectionSnapshot> & { provider?: string };
  status: "pending" | "running" | "completed" | "failed" | "cancelled";
  progress_done: number;
  progress_total: number;
  error: string | null;
  created_at: string;
  finished_at: string | null;
  summaries: Summary[];
};

export type Score = {
  score: number | null;
  reason: string | null;
  passed: boolean | null;
  error: string | null;
  /** Being scored right now; error is set only if recovery or cancel interrupts it. */
  in_progress?: boolean;
};

export type RunResult = {
  id: string;
  row_index: number;
  input: string;
  expected: string | null;
  actual: string | null;
  contexts: string[] | null;
  scores: Record<string, Score>;
  error: string | null;
  latency_ms: number | null;
  has_details: boolean;
  usage: Record<string, unknown> | null;
  estimated_cost: number | null;
  /** The endpoint request for this row is still in flight. */
  in_progress?: boolean;
};

// One row with its heavy details (trace, conversation), fetched on demand.
export type RunResultDetail = Omit<RunResult, "has_details"> & {
  details: Record<string, unknown> | null;
};

export type RunResultPage = {
  results: RunResult[];
  total: number;
  limit: number;
  offset: number;
  // Counts of every metric score (rows x metrics) over the whole run in
  // [0, .2), [.2, .4), [.4, .6), [.6, .8), [.8, 1]; lower-is-better scores
  // count as 1 - score, so higher is always better.
  score_buckets: number[];
};

export type DocumentFile = {
  id: string;
  filename: string;
  format: string;
  size_bytes: number;
  char_count: number;
  chunk_count: number;
  created_at: string;
};

export type GenerationJob = {
  id: string;
  name: string;
  document_ids: string[];
  mode: "chunk" | "document";
  requested_count: number;
  max_count: number;
  generator_config: ConnectionSnapshot & { provider?: string };
  options: { questions_per_chunk: number; language: string | null };
  status: "pending" | "running" | "completed" | "failed" | "cancelled";
  progress_done: number;
  progress_total: number;
  generated_count: number;
  error: string | null;
  unit_errors: { unit: number; error: string }[];
  dataset_id: string | null;
  dataset_created: boolean;
  created_at: string;
  finished_at: string | null;
};

export type GenerationRecord = {
  id: string;
  record_index: number;
  question: string;
  answer: string;
  contexts: string[];
  source: { document_id: string; chunk_index: number | null };
  deleted: boolean;
};

export type GenerationRecordPage = {
  records: GenerationRecord[];
  page: number;
  page_size: number;
  total: number;
};
