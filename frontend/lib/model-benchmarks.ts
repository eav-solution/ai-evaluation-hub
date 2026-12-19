export type BenchmarkView = "text_code" | "multimodal" | "specs";
export type SortOrder = "asc" | "desc";
export type ModelTier = "frontier" | "mid_range" | "lite";
export type PriceState = "reported" | "not_reported" | "not_applicable";
export type BenchmarkTrack = "text_code" | "multimodal";
export type BenchmarkCategory =
  | "general_knowledge"
  | "reasoning"
  | "mathematics"
  | "coding"
  | "instruction_following"
  | "long_context"
  | "multimodal_understanding";
export type ScoreDirection = "higher_is_better" | "lower_is_better";
export type WeightsStatus = "open_weight" | "closed";
export type Availability = "official_api" | "official_weights" | "official_api_and_weights";
export type Modality = "text" | "image" | "audio" | "video" | "pdf";

export type SourceReference = {
  title: string;
  publisher: string;
  provider_id: string | null;
  url: string;
  published_at: string | null;
  verified_at: string;
};

export type TokenPrice = {
  status: PriceState;
  usd_per_million: number | null;
  source_amount_per_million: number | null;
  source_currency: string | null;
};

export type PricingBand = {
  band_id: string;
  label: string;
  condition: string;
  is_base: boolean;
  input: TokenPrice;
  cached_input: TokenPrice;
  output: TokenPrice;
};

export type ModelPricing = {
  status: PriceState;
  bands: PricingBand[];
  source: SourceReference;
  exchange_rate_source: SourceReference | null;
  note: string | null;
};

export type ProviderRecord = {
  id: string;
  display_name: string;
  website: string;
};

export type ModelRecord = {
  id: string;
  display_name: string;
  api_model_id: string | null;
  provider_id: string;
  tier: ModelTier;
  tier_reason: string;
  release_date: string;
  context_window_tokens: number | null;
  input_modalities: Modality[];
  output_modalities: Modality[];
  weights_status: WeightsStatus;
  availability: Availability;
  pricing: ModelPricing;
  specification_source: SourceReference;
  verified_at: string;
  archived_at: string | null;
};

export type BenchmarkInformation = {
  meaning: string;
  dataset_and_edition: string;
  scoring_method: string;
  interpretation: string;
  standard_conditions: string[];
  limitations: string[];
};

export type BenchmarkDefinition = {
  id: string;
  display_name: string;
  track: BenchmarkTrack;
  category: BenchmarkCategory;
  dataset_edition: string;
  unit: string;
  minimum: number;
  maximum: number;
  direction: ScoreDirection;
  setup_variant: string;
  info: BenchmarkInformation;
  official_source: SourceReference;
  archived_at: string | null;
};

export type SetupDetail = {
  label: string;
  value: string;
};

export type BenchmarkScore = {
  model_id: string;
  benchmark_id: string;
  value: number;
  setup: SetupDetail[];
  source: SourceReference;
};

export type ModelBenchmarkCatalogPayload = {
  catalog_version: string;
  last_verified_at: string;
  providers: ProviderRecord[];
  models: ModelRecord[];
  benchmarks: BenchmarkDefinition[];
  scores: BenchmarkScore[];
};

export type RunConfiguration = {
  id: string;
  model_id: string;
  label: string;
  precision: string;
  engine: string;
  harness: string;
  setup: SetupDetail[];
  notes: string | null;
};

export type PrivateBenchmarkResult = {
  configuration_id: string;
  benchmark_id: string;
  value: number;
  run_at: string;
  setup: SetupDetail[];
  notes: string | null;
  artifact_url: string | null;
};

export type PrivateBenchmarkCatalogPayload = {
  last_updated_at: string;
  configurations: RunConfiguration[];
  results: PrivateBenchmarkResult[];
};

export type ModelFilters = {
  tier: ModelTier | "all";
  providerId: string;
  query: string;
};

export function filterModels(models: ModelRecord[], filters: ModelFilters): ModelRecord[] {
  const query = filters.query.trim().toLowerCase();

  return models.filter((model) => {
    const matchesProvider = !filters.providerId || filters.providerId === "all" || model.provider_id === filters.providerId;
    const matchesTier = filters.tier === "all" || model.tier === filters.tier;
    const matchesQuery = !query || model.display_name.toLowerCase().includes(query);

    return matchesProvider && matchesTier && matchesQuery;
  });
}

export function sortModelsByScore(
  models: ModelRecord[],
  scores: BenchmarkScore[],
  benchmarkId: string,
  order: SortOrder,
  keepInputOrderForTies = false,
): ModelRecord[] {
  const tieBreak = (left: ModelRecord, right: ModelRecord) => (keepInputOrderForTies ? 0 : compareDisplayNames(left, right));
  const scoreByModelId = new Map<string, number>();
  for (const score of scores) {
    if (score.benchmark_id === benchmarkId) scoreByModelId.set(score.model_id, score.value);
  }

  return [...models].sort((left, right) => {
    const leftScore = scoreByModelId.get(left.id);
    const rightScore = scoreByModelId.get(right.id);

    if (leftScore === undefined && rightScore === undefined) return tieBreak(left, right);
    if (leftScore === undefined) return 1;
    if (rightScore === undefined) return -1;

    const scoreComparison = order === "asc" ? leftScore - rightScore : rightScore - leftScore;
    return scoreComparison || tieBreak(left, right);
  });
}

export function isArchived(record: {archived_at: string | null}): boolean {
  return record.archived_at !== null;
}

export function sortByReleaseDateDesc(models: ModelRecord[]): ModelRecord[] {
  return [...models].sort(
    (left, right) => right.release_date.localeCompare(left.release_date) || compareDisplayNames(left, right),
  );
}

export function releaseYear(model: ModelRecord): string {
  return model.release_date.slice(0, 4);
}

/** Groups by release year, newest year first; models keep their input order inside a year. */
export function groupByReleaseYear(models: ModelRecord[]): Array<{year: string; models: ModelRecord[]}> {
  const byYear = new Map<string, ModelRecord[]>();
  for (const model of models) {
    const year = releaseYear(model);
    byYear.set(year, [...(byYear.get(year) ?? []), model]);
  }
  return [...byYear.entries()]
    .sort(([left], [right]) => right.localeCompare(left))
    .map(([year, yearModels]) => ({year, models: yearModels}));
}

/**
 * The Models selector: "current" = current models, "all" = current + older, a year = current + older
 * models released that year. A year the given models no longer have falls back to the newest year left.
 */
export function selectModelSet(models: ModelRecord[], modelSet: string) {
  const current = models.filter((model) => !isArchived(model));
  const older = sortByReleaseDateDesc(models.filter(isArchived));
  const olderGroups = groupByReleaseYear(older);
  const selection = modelSet === "current" || modelSet === "all" || olderGroups.some((group) => group.year === modelSet)
    ? modelSet
    : olderGroups[0]?.year ?? "current";
  const shownOlder = selection === "current" ? [] : selection === "all" ? older : older.filter((model) => releaseYear(model) === selection);
  return {current, older, olderGroups, selection, included: [...current, ...shownOlder]};
}

/** A private result whose setup has this detail is listed without a rank; the detail's value says why. */
export const NOT_RANKED_LABEL = "Not ranked";

/** Digits after the decimal point, as recorded (0 for whole numbers). */
export function fractionDigits(value: number): number {
  return String(value).split(".")[1]?.length ?? 0;
}

export function benchmarksWithResults(
  benchmarks: BenchmarkDefinition[],
  pairs: Array<{modelId: string; benchmarkId: string}>,
  modelIds: Set<string>,
  track: BenchmarkTrack,
): BenchmarkDefinition[] {
  const withResults = new Set(pairs.filter((pair) => modelIds.has(pair.modelId)).map((pair) => pair.benchmarkId));
  return benchmarks.filter((benchmark) => benchmark.track === track && withResults.has(benchmark.id));
}

export function publicScoreFor(scores: BenchmarkScore[], modelId: string, benchmarkId: string): BenchmarkScore | undefined {
  return scores.find((score) => score.model_id === modelId && score.benchmark_id === benchmarkId);
}

export function scoreDelta(
  privateValue: number,
  publicValue: number,
  direction: ScoreDirection,
): {delta: number; favorable: boolean | null} {
  const delta = privateValue - publicValue;
  if (delta === 0) return {delta, favorable: null};
  return {delta, favorable: direction === "higher_is_better" ? delta > 0 : delta < 0};
}

export function isReviewNeeded(verifiedAt: string, now = new Date()): boolean {
  const verifiedDay = parseUtcCalendarDate(verifiedAt);
  if (verifiedDay === null) return false;

  const nowDay = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
  const ageInDays = (nowDay - verifiedDay) / (24 * 60 * 60 * 1000);
  return ageInDays > 90;
}

export function formatContextWindow(tokens: number | null): string {
  return tokens === null ? "—" : `${tokens.toLocaleString("en-US")} tokens`;
}

export function formatTokenPrice(price: TokenPrice): string {
  if (price.status === "not_applicable") return "Not applicable";
  if (price.status === "not_reported" || price.usd_per_million === null) return "Not reported";

  const amount = price.usd_per_million.toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 6,
  });
  return `$${amount} / 1M tokens`;
}

function compareDisplayNames(left: ModelRecord, right: ModelRecord): number {
  return left.display_name.localeCompare(right.display_name);
}

function parseUtcCalendarDate(value: string): number | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(value);
  if (!match) return null;

  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  const timestamp = Date.UTC(year, month - 1, day);
  const date = new Date(timestamp);
  if (
    date.getUTCFullYear() !== year ||
    date.getUTCMonth() !== month - 1 ||
    date.getUTCDate() !== day
  ) {
    return null;
  }
  return timestamp;
}

export const CATEGORY_ORDER: BenchmarkCategory[] = [
  "coding",
  "reasoning",
  "mathematics",
  "general_knowledge",
  "instruction_following",
  "long_context",
  "multimodal_understanding",
];

const CATEGORY_LABELS: Record<BenchmarkCategory, string> = {
  coding: "Coding",
  reasoning: "Reasoning",
  mathematics: "Mathematics",
  general_knowledge: "General knowledge",
  instruction_following: "Instruction following",
  long_context: "Long context",
  multimodal_understanding: "Multimodal understanding",
};

export function categoryLabel(category: BenchmarkCategory): string {
  return CATEGORY_LABELS[category];
}

export function groupBenchmarksByCategory<T extends {benchmark: BenchmarkDefinition}>(
  items: T[],
): Array<{category: BenchmarkCategory; label: string; items: T[]}> {
  return CATEGORY_ORDER.map((category) => ({
    category,
    label: categoryLabel(category),
    items: items.filter((item) => item.benchmark.category === category),
  })).filter((group) => group.items.length > 0);
}

export function rankRows<T>(
  items: T[],
  value: (item: T) => number,
  label: (item: T) => string,
  direction: ScoreDirection,
): Array<{item: T; rank: number}> {
  const sign = direction === "higher_is_better" ? -1 : 1;
  const sorted = [...items].sort(
    (a, b) => sign * (value(a) - value(b)) || label(a).localeCompare(label(b)),
  );
  return sorted.map((item) => {
    const firstTied = sorted.findIndex((other) => value(other) === value(item));
    return {item, rank: firstTied + 1};
  });
}

export function barPercent(
  value: number,
  benchmark: Pick<BenchmarkDefinition, "minimum" | "maximum" | "direction">,
): number {
  const span = benchmark.maximum - benchmark.minimum;
  if (span <= 0) return 100;
  const fraction = Math.min(1, Math.max(0, (value - benchmark.minimum) / span));
  return (benchmark.direction === "higher_is_better" ? fraction : 1 - fraction) * 100;
}

export function directionLabel(direction: ScoreDirection): "higher is better" | "lower is better" {
  return direction === "higher_is_better" ? "higher is better" : "lower is better";
}

export const TIERS: Record<ModelTier, {letter: string; name: string}> = {
  frontier: {letter: "F", name: "Frontier"},
  mid_range: {letter: "M", name: "Mid-range"},
  lite: {letter: "L", name: "Lite"},
};

/**
 * One comparable price per model: the base band blended 3 input : 1 output, in USD per 1M tokens.
 * Null when either side is not a reported USD price.
 */
export function blendedPrice(model: ModelRecord): number | null {
  const band = model.pricing.bands.find((candidate) => candidate.is_base);
  const input = band?.input.usd_per_million ?? null;
  const output = band?.output.usd_per_million ?? null;
  return input === null || output === null ? null : (3 * input + output) / 4;
}

/** Keys of the points no other point beats on both price (lower) and value (per direction). */
export function paretoFrontier(
  points: Array<{key: string; price: number; value: number}>,
  direction: ScoreDirection,
): Set<string> {
  const better = (a: number, b: number) => (direction === "higher_is_better" ? a > b : a < b);
  const sorted = [...points].sort((a, b) => a.price - b.price || (better(a.value, b.value) ? -1 : 1));
  const frontier = new Set<string>();
  let best: {price: number; value: number} | null = null;
  for (const point of sorted) {
    // An exact tie on both axes is not beaten by its twin, so both stay on the frontier.
    const tied = best !== null && point.price === best.price && point.value === best.value;
    if (best === null || tied || better(point.value, best.value)) {
      frontier.add(point.key);
      best = point;
    }
  }
  return frontier;
}
