import {describe, expect, it} from "vitest";

import {
  filterModels,
  formatContextWindow,
  formatTokenPrice,
  benchmarksWithResults,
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
});
