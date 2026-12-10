import {describe, expect, it} from "vitest";

import {
  filterModels,
  groupByReleaseYear,
  releaseYear,
  formatContextWindow,
  formatTokenPrice,
  benchmarksWithResults,
  barPercent,
  blendedPrice,
  paretoFrontier,
  categoryLabel,
  directionLabel,
  groupBenchmarksByCategory,
  rankRows,
  isArchived,
  isReviewNeeded,
  publicScoreFor,
  scoreDelta,
  sortByReleaseDateDesc,
  sortModelsByScore,
} from "@/lib/model-benchmarks";
import {catalog, notApplicablePrice, notReportedPrice, reportedPrice} from "./model-benchmark-fixture";

describe("model benchmark utilities", () => {
  it("composes provider, tier, and case-insensitive full-name filters", () => {
    expect(
      filterModels(catalog.models, {
        providerId: "openai",
        tier: "frontier",
        query: "  gPt  ",
      }).map((model) => model.display_name),
    ).toEqual(["GPT Test Frontier"]);
  });

  it("sorts numeric scores and always leaves missing scores last", () => {
    const descending = sortModelsByScore(catalog.models, catalog.scores, "mmlu-pro", "desc");
    const ascending = sortModelsByScore(catalog.models, catalog.scores, "mmlu-pro", "asc");

    expect(descending.map((model) => model.id)).toEqual([
      "claude-test-frontier",
      "gpt-test-frontier",
      "gpt-test-lite",
      "model-without-score",
    ]);
    expect(ascending.map((model) => model.id)).toEqual([
      "gpt-test-lite",
      "claude-test-frontier",
      "gpt-test-frontier",
      "model-without-score",
    ]);
    expect(descending.at(-1)?.id).toBe("model-without-score");
    expect(ascending.at(-1)?.id).toBe("model-without-score");
  });

  it("marks entries only after ninety full days", () => {
    const now = new Date("2026-07-13T12:00:00Z");

    expect(isReviewNeeded("2026-04-13", now)).toBe(true);
    expect(isReviewNeeded("2026-04-14", now)).toBe(false);
  });

  it("formats reported, unavailable, and inapplicable prices distinctly", () => {
    expect(formatTokenPrice(reportedPrice)).toBe("$2.50 / 1M tokens");
    expect(formatTokenPrice(notReportedPrice)).toBe("Not reported");
    expect(formatTokenPrice(notApplicablePrice)).toBe("Not applicable");
  });

  it("detects archived records", () => {
    expect(isArchived({archived_at: "2026-12-05"})).toBe(true);
    expect(isArchived({archived_at: null})).toBe(false);
  });

  it("sorts models newest first with display-name tiebreak", () => {
    const [a, b, c] = catalog.models;
    const older = {...a, id: "o", display_name: "B", release_date: "2026-01-01"};
    const newerB = {...b, id: "nb", display_name: "B", release_date: "2026-05-01"};
    const newerA = {...c, id: "na", display_name: "A", release_date: "2026-05-01"};
    expect(sortByReleaseDateDesc([older, newerB, newerA]).map((m) => m.id)).toEqual(["na", "nb", "o"]);
  });

  it("keeps catalog-order benchmarks of a track that have results for the models", () => {
    const text = catalog.benchmarks.filter((b) => b.track === "text_code");
    const pairs = [
      {modelId: "m1", benchmarkId: text[1].id},
      {modelId: "m1", benchmarkId: text[0].id},
      {modelId: "other", benchmarkId: text[2].id},
      {modelId: "m1", benchmarkId: "mmmu-pro"},
    ];
    expect(
      benchmarksWithResults(catalog.benchmarks, pairs, new Set(["m1"]), "text_code").map((b) => b.id),
    ).toEqual([text[0].id, text[1].id]);
  });

  it("finds a public score or undefined", () => {
    const score = catalog.scores[0];
    expect(publicScoreFor(catalog.scores, score.model_id, score.benchmark_id)).toBe(score);
    expect(publicScoreFor(catalog.scores, score.model_id, "missing")).toBeUndefined();
  });

  it("computes private-minus-public delta and favorability", () => {
    expect(scoreDelta(70, 71.2, "higher_is_better")).toEqual({delta: expect.closeTo(-1.2), favorable: false});
    expect(scoreDelta(3, 5, "lower_is_better").favorable).toBe(true);
    expect(scoreDelta(5, 5, "higher_is_better").favorable).toBeNull();
  });

  it("formats a disclosed context window and shows a dash when it was never disclosed", () => {
    expect(formatContextWindow(128000)).toBe("128,000 tokens");
    expect(formatContextWindow(null)).toBe("—");
  });

  it("reads the release year from the date string", () => {
    expect(releaseYear({...catalog.models[0], release_date: "2023-12-31"})).toBe("2023");
    expect(releaseYear({...catalog.models[0], release_date: "2024-01-01"})).toBe("2024");
  });

  it("groups models by release year, newest year first, keeping order inside a year", () => {
    const model = (id: string, release_date: string) => ({...catalog.models[0], id, release_date});
    const groups = groupByReleaseYear([model("a", "2023-01-01"), model("b", "2025-05-01"), model("c", "2023-09-01")]);

    expect(groups.map((group) => [group.year, group.models.map((m) => m.id)])).toEqual([
      ["2025", ["b"]],
      ["2023", ["a", "c"]],
    ]);
  });
});

describe("price and Pareto helpers", () => {
  it("blends the base band 3 input : 1 output, and has no price when one side is unreported", () => {
    const [priced, unpriced] = catalog.models;
    const band = {...priced.pricing.bands[0], input: {...reportedPrice, usd_per_million: 2}, output: {...reportedPrice, usd_per_million: 10}};

    expect(blendedPrice({...priced, pricing: {...priced.pricing, bands: [band]}})).toBe(4);
    expect(blendedPrice({...priced, pricing: {...priced.pricing, bands: [{...band, is_base: false}]}})).toBeNull();
    expect(blendedPrice({...priced, pricing: {...priced.pricing, bands: [{...band, output: notReportedPrice}]}})).toBeNull();
    expect(blendedPrice(unpriced)).toBeNull();
  });

  it("keeps only points that no other point beats on both price and score", () => {
    const points = [
      {key: "cheap", price: 1, value: 50},
      {key: "dominated", price: 2, value: 40},
      {key: "mid", price: 3, value: 70},
      {key: "twin", price: 3, value: 70},
      {key: "same-score-dearer", price: 4, value: 70},
      {key: "top", price: 9, value: 90},
    ];

    expect([...paretoFrontier(points, "higher_is_better")].sort()).toEqual(["cheap", "mid", "top", "twin"]);
    expect([...paretoFrontier(points, "lower_is_better")].sort()).toEqual(["cheap", "dominated"]);
    expect(paretoFrontier([], "higher_is_better").size).toBe(0);
  });
});

describe("leaderboard helpers", () => {
  const rows = [{n: "b", v: 70}, {n: "a", v: 70}, {n: "c", v: 90}, {n: "d", v: 50}];
  const rank = (direction: "higher_is_better" | "lower_is_better") =>
    rankRows(rows, (x) => x.v, (x) => x.n, direction);

  it("ranks best first with competition ranks and label tie-break", () => {
    expect(rank("higher_is_better").map((r) => r.item.n)).toEqual(["c", "a", "b", "d"]);
    expect(rank("higher_is_better").map((r) => r.rank)).toEqual([1, 2, 2, 4]);
    expect(rank("lower_is_better").map((r) => r.item.n)).toEqual(["d", "a", "b", "c"]);
    expect(rank("lower_is_better").map((r) => r.rank)).toEqual([1, 2, 2, 4]);
  });

  it("computes clamped, direction-aware bar percent", () => {
    const hi = {minimum: 0, maximum: 100, direction: "higher_is_better" as const};
    expect(barPercent(50, {minimum: 0, maximum: 200, direction: "higher_is_better"})).toBe(25);
    expect(barPercent(50, {minimum: 0, maximum: 200, direction: "lower_is_better"})).toBe(75);
    expect(barPercent(250, hi)).toBe(100);
    expect(barPercent(-5, hi)).toBe(0);
    expect(barPercent(3, {minimum: 3, maximum: 3, direction: "higher_is_better"})).toBe(100);
  });

  it("groups benchmarks by category in fixed order", () => {
    const item = (category: "reasoning" | "coding" | "mathematics", id: string) =>
      ({id, benchmark: {category}}) as never;
    const groups = groupBenchmarksByCategory([
      item("reasoning", "r1"), item("coding", "c1"), item("reasoning", "r2"), item("mathematics", "m1"),
    ]);
    expect(groups.map((g) => g.category)).toEqual(["coding", "reasoning", "mathematics"]);
    expect(groups.map((g) => g.label)).toEqual(["Coding", "Reasoning", "Mathematics"]);
    expect(groups[1].items.map((i: {id: string}) => i.id)).toEqual(["r1", "r2"]);
  });

  it("labels categories and directions", () => {
    expect(categoryLabel("general_knowledge")).toBe("General knowledge");
    expect(directionLabel("lower_is_better")).toBe("lower is better");
  });
});
