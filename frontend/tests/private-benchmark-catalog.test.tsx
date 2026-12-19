import {render, screen, waitFor, within} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {afterEach, beforeEach, describe, expect, it, vi} from "vitest";

import {PrivateBenchmarkCatalog} from "@/components/PrivateBenchmarkCatalog";
import {api} from "@/lib/api";
import type {PrivateBenchmarkCatalogPayload} from "@/lib/model-benchmarks";
import {privateCatalog, publicCatalog} from "./private-benchmark-fixture";

vi.mock("@/lib/api", () => ({api: vi.fn()}));

function mockApi(priv: PrivateBenchmarkCatalogPayload = privateCatalog) {
  vi.mocked(api).mockImplementation(async (url: string) => (url === "/api/model-benchmarks/private" ? priv : publicCatalog) as never);
}

beforeEach(() => {
  mockApi();
  Object.defineProperty(HTMLDialogElement.prototype, "showModal", {
    configurable: true,
    value: vi.fn(function (this: HTMLDialogElement) {
      this.setAttribute("open", "");
    }),
  });
  Object.defineProperty(HTMLDialogElement.prototype, "close", {
    configurable: true,
    value: vi.fn(function (this: HTMLDialogElement) {
      this.removeAttribute("open");
      this.dispatchEvent(new Event("close"));
    }),
  });
});

afterEach(() => {
  vi.resetAllMocks();
});

async function renderLoaded() {
  render(<PrivateBenchmarkCatalog />);
  return screen.findByRole("article", {name: /MMLU-Pro/});
}

const cell = (name: RegExp | string) => screen.getByRole("button", {name}).closest("li") as HTMLElement;
const modelOptions = () => within(screen.getByLabelText("Models")).getAllByRole("option").map((option) => option.textContent);
const ranks = (card: HTMLElement) => within(card).getAllByRole("listitem").map((row) => row.querySelector(".leaderboard-rank")?.textContent);

describe("PrivateBenchmarkCatalog", () => {
  it("shows loading, then a card per benchmark with one ranked row per current-model configuration", async () => {
    render(<PrivateBenchmarkCatalog />);
    expect(screen.getByText("Loading private benchmarks…")).toBeInTheDocument();
    const card = await screen.findByRole("article", {name: /MMLU-Pro/});
    expect(api).toHaveBeenCalledWith("/api/model-benchmarks");
    expect(api).toHaveBeenCalledWith("/api/model-benchmarks/private");
    expect(screen.getByText("Last updated: 2026-12-05")).toBeInTheDocument();

    const rows = within(card).getAllByRole("listitem");
    expect(rows).toHaveLength(3);
    expect(rows[0]).toHaveTextContent("GPT Test Frontier · BF16 reference");
    expect(rows[1]).toHaveTextContent("GPT Test Frontier · FP8 vLLM");
    expect(rows[2]).toHaveTextContent("GPT Test Lite · INT4");
  });

  it("ranks best first with ties sharing a rank, older-model configurations included with Current + older", async () => {
    const user = userEvent.setup();
    const card = await renderLoaded();
    expect(ranks(card)).toEqual(["1", "1", "3"]);

    await user.selectOptions(screen.getByLabelText("Models"), "all");
    const allCard = screen.getByRole("article", {name: /MMLU-Pro/});
    expect(ranks(allCard)).toEqual(["1", "1", "3", "4"]);
    expect(within(allCard).getAllByRole("listitem")[2]).toHaveTextContent("GPT Old Frontier · FP16");
  });

  it("counts only models with private results and lists only their providers", async () => {
    await renderLoaded();
    expect(modelOptions()).toEqual(["Current (2)", "Current + older (3)", "2025 (1)"]);
    expect(within(screen.getByLabelText("Provider")).getAllByRole("option").map((option) => option.textContent)).toEqual(["All providers", "OpenAI"]);
  });

  it("puts the full label in a data-tip tooltip", async () => {
    const card = await renderLoaded();
    expect(within(card).getByText("GPT Test Lite · INT4").closest(".leaderboard-label")).toHaveAttribute("data-tip", "GPT Test Lite · INT4");
    expect(card.querySelector(".leaderboard-rows [title]")).toBeNull();
  });

  it("shows the private value, the public score and signed delta, or Public —", async () => {
    await renderLoaded();
    expect(cell(/SWE-bench Pro result for GPT Test Frontier FP8 vLLM/)).toHaveTextContent("Public 71.2 (−0.4)");
    expect(cell(/Terminal-Bench 2.1 result for GPT Test Frontier FP8 vLLM/)).toHaveTextContent("Public —");
  });

  it("marks the smaller private value favourable on a lower-is-better benchmark", async () => {
    await renderLoaded();
    const delta = within(cell(/Latency Test result for GPT Test Frontier FP8/)).getByText(/Public 10/);
    expect(delta).toHaveClass("favorable");
    expect(delta).toHaveTextContent("(−2.0)");
    expect(within(cell(/MMLU-Pro result for GPT Test Lite/)).getByText(/Public 60/)).toHaveClass("favorable");
  });

  it("colours an unfavourable delta", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    await user.click(screen.getByRole("button", {name: "Multimodal"}));
    expect(within(cell(/MMMU-Pro result/)).getByText(/Public 80/)).toHaveClass("unfavorable");
  });

  it("treats equal and rounds-to-zero deltas as neutral", async () => {
    await renderLoaded();
    for (const el of [
      within(cell(/MMLU-Pro result for GPT Test Frontier FP8/)).getByText(/Public 90/),
      within(cell(/MMLU-Pro result for GPT Test Frontier BF16/)).getByText(/Public 90/),
    ]) {
      expect(el).not.toHaveClass("favorable");
      expect(el).not.toHaveClass("unfavorable");
    }
  });

  it("shows deltas at the score precision and colours a sub-tenth difference", async () => {
    vi.mocked(api).mockImplementation(async (url: string) => (url === "/api/model-benchmarks/private"
      ? {...privateCatalog, results: [{...privateCatalog.results[1], configuration_id: "frontier-bf16", value: 88.3}]}
      : {...publicCatalog, scores: publicCatalog.scores.map((s) => (s.model_id === "gpt-test-frontier" && s.benchmark_id === "mmlu-pro" ? {...s, value: 88.34} : s))}) as never);
    await renderLoaded();
    const delta = within(cell(/MMLU-Pro result for GPT Test Frontier BF16/)).getByText(/Public 88.34/);
    expect(delta).toHaveTextContent("(−0.04)");
    expect(delta).toHaveClass("unfavorable");
  });

  it("adds a chosen year's older-model configurations to the current ones, with their public delta", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    expect(screen.queryByText(/GPT Old Frontier/)).toBeNull();

    await user.selectOptions(screen.getByLabelText("Models"), "2025");
    const card = screen.getByRole("article", {name: /MMLU-Pro/});
    expect(within(card).getAllByRole("listitem")).toHaveLength(4);
    const row = within(card).getByText(/GPT Old Frontier/).closest("li") as HTMLElement;
    expect(within(row).getByText(/Public 70/)).toHaveTextContent("(+1.0)");
  });

  it("lists a Not ranked result after the ranked rows, without a rank and with its reason", async () => {
    mockApi({
      ...privateCatalog,
      results: privateCatalog.results.map((r) => (r.configuration_id === "lite-int4" && r.benchmark_id === "mmlu-pro"
        ? {...r, value: 99, setup: [{label: "Not ranked", value: "Subset, different scoring"}]}
        : r)),
    });
    const card = await renderLoaded();
    const rows = within(card).getAllByRole("listitem");
    expect(ranks(card)).toEqual(["1", "1", "—Not ranked"]);
    expect(within(rows[2].querySelector(".leaderboard-rank") as HTMLElement).getByText("Not ranked")).toHaveClass("sr-only");
    expect(rows[2]).toHaveTextContent("GPT Test Lite · INT4");
    expect(rows[2]).toHaveTextContent("Not ranked: Subset, different scoring");
  });

  it("marks an archived benchmark card with Archived", async () => {
    await renderLoaded();
    const card = screen.getByRole("article", {name: /Old Bench/});
    expect(within(card).getByText("Archived")).toBeInTheDocument();
  });

  it("limits cards to benchmarks with results on the track and switches with the view", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    expect(screen.queryByRole("article", {name: /CharXiv/})).toBeNull();
    expect(screen.queryByRole("article", {name: /MMMU-Pro/})).toBeNull();
    await user.click(screen.getByRole("button", {name: "Multimodal"}));
    expect(screen.getByRole("article", {name: /MMMU-Pro/})).toBeInTheDocument();
    expect(screen.queryByRole("article", {name: /MMLU-Pro/})).toBeNull();
  });

  it("searches the model name and the configuration label", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    await user.type(screen.getByLabelText("Search model or configuration"), "lite");
    expect(screen.queryByText(/FP8 vLLM/)).toBeNull();
    expect(screen.getAllByText(/GPT Test Lite · INT4/).length).toBeGreaterThan(0);

    await user.clear(screen.getByLabelText("Search model or configuration"));
    await user.type(screen.getByLabelText("Search model or configuration"), "fp8");
    const card = screen.getByRole("article", {name: /MMLU-Pro/});
    expect(within(card).getAllByRole("listitem").map((row) => row.querySelector(".leaderboard-label")?.textContent)).toEqual(["GPT Test Frontier · FP8 vLLM"]);
    expect(modelOptions()[0]).toBe("Current (1)");
  });

  it("shows the whole-view empty state when no configuration matches the filters", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    await user.type(screen.getByLabelText("Search model or configuration"), "zzzz");
    expect(screen.getByRole("status")).toHaveTextContent("No private results for these filters");
  });

  it("shows the empty state when there are no results", async () => {
    mockApi({...privateCatalog, configurations: [], results: []});
    render(<PrivateBenchmarkCatalog />);
    const empty = await screen.findByRole("status");
    expect(empty.textContent).toBe("No private results yet.");
  });

  it("shows the empty state for a track without results", async () => {
    const user = userEvent.setup();
    mockApi({...privateCatalog, results: privateCatalog.results.filter((r) => r.benchmark_id !== "mmmu-pro")});
    await renderLoaded();
    await user.click(screen.getByRole("button", {name: "Multimodal"}));
    expect(screen.getByRole("status")).toHaveTextContent("No private results yet.");
  });

  it("shows an error when either request fails and Retry refetches both", async () => {
    const user = userEvent.setup();
    vi.mocked(api).mockImplementation(async (url: string) => {
      if (url === "/api/model-benchmarks/private") throw new Error("private down");
      return publicCatalog as never;
    });
    render(<PrivateBenchmarkCatalog />);
    expect(await screen.findByText("private down")).toBeInTheDocument();
    vi.mocked(api).mockClear();
    mockApi();
    await user.click(screen.getByRole("button", {name: "Retry"}));
    expect(await screen.findByRole("article", {name: /MMLU-Pro/})).toBeInTheDocument();
    expect(api).toHaveBeenCalledTimes(2);
  });

  it("opens details with configuration, result setup, notes, artifact and public provenance", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    await user.click(screen.getByRole("button", {name: /SWE-bench Pro result for GPT Test Frontier FP8 vLLM/}));
    const panel = await screen.findByRole("dialog", {name: "Benchmark details"});
    for (const text of ["FP8 vLLM", "vLLM 0.9", "lm-eval 0.4", "GPU", "8x H100", "Config note", "Attempts", "Result note", "Scaffold", "Public agent", "Provider model documentation", "Setup variant"]) {
      expect(within(panel).getByText(text)).toBeInTheDocument();
    }
    expect(within(panel).getByRole("link", {name: /artifact/i})).toHaveAttribute("href", "https://example.com/run-1");
    await waitFor(() => expect(within(panel).getByRole("button", {name: "Close benchmark details"})).toBeInTheDocument());
  });

  it("moves focus to the details heading on open and back to the clicked cell on Close", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    const opener = screen.getByRole("button", {name: /SWE-bench Pro result for GPT Test Frontier FP8 vLLM/});
    await user.click(opener);
    expect(screen.getByRole("heading", {name: "Benchmark details"})).toHaveFocus();
    await user.click(screen.getByRole("button", {name: "Close benchmark details"}));
    expect(opener).toHaveFocus();
  });

  it("opens the benchmark info modal", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    await user.click(screen.getAllByRole("button", {name: "About MMLU-Pro"})[0]);
    expect(document.querySelector("dialog")).toHaveAttribute("open");
  });
});
