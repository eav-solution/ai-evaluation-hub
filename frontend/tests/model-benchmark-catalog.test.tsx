import {readFileSync} from "node:fs";
import {resolve} from "node:path";

import {StrictMode} from "react";
import {fireEvent, render, screen, within} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {afterEach, beforeEach, describe, expect, it, vi} from "vitest";

import {ModelBenchmarkCatalog} from "@/components/ModelBenchmarkCatalog";
import {api} from "@/lib/api";
import type {ModelBenchmarkCatalogPayload} from "@/lib/model-benchmarks";
import {archivedCatalog, catalog, historyCatalog, reportedPrice} from "./model-benchmark-fixture";

vi.mock("@/lib/api", () => ({api: vi.fn()}));

beforeEach(() => {
  vi.mocked(api).mockResolvedValue(catalog);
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

function staleCatalog(): ModelBenchmarkCatalogPayload {
  return {
    ...catalog,
    last_verified_at: "2026-04-01",
    models: [{...catalog.models[0], verified_at: "2026-04-01"}, ...catalog.models.slice(1)],
  };
}

describe("ModelBenchmarkCatalog", () => {
  it("keeps dense benchmark matrices usable on desktop and narrow screens", () => {
    // jsdom does not compute sticky layout or media queries, so this verifies
    // the stylesheet source with whitespace-tolerant patterns.
    const css = readFileSync(resolve(process.cwd(), "app/globals.css"), "utf8");

    expect(css).toMatch(/\.leaderboard-label\s*>\s*:first-child\s*\{[^}]*min-width:\s*0[^}]*text-overflow:\s*ellipsis/);
    expect(css).toMatch(/\.leaderboard-label\s*>\s*:not\(:first-child\)\s*\{[^}]*flex-shrink:\s*0/);
    expect(css).toMatch(/\.model-benchmark-matrix\s*\{[^}]*max-width:\s*100%[^}]*overflow-x:\s*auto/);
    expect(css).not.toMatch(/\.model-benchmark-matrix\s*\{[^}]*max-height:/);
    expect(css).not.toMatch(/\.model-benchmark-matrix\s*\{[^}]*overflow:\s*auto/);
    expect(css).toMatch(/\.model-benchmark-matrix\s+thead\s+th[^}]*position:\s*sticky[^}]*top:\s*0/);
    expect(css).toMatch(/\.model-benchmark-matrix\s+th:first-child[^}]*position:\s*sticky[^}]*left:\s*0/);
    expect(css).toMatch(/\.model-benchmark-matrix\s+thead\s+th:first-child[^}]*z-index:\s*[4-9]/);
    expect(css).not.toMatch(/\.benchmark-table-wrap|\.benchmark-model-column/);
    expect(css).toMatch(/\.benchmark-info-trigger\s*\{[^}]*min-height:\s*26px[^}]*margin:\s*5px\s+4px\s+0\s+0[^}]*border-color:\s*transparent[^}]*background:\s*transparent[^}]*box-shadow:\s*none[^}]*font-size:\s*10\.5px[^}]*padding:\s*3px\s+0/);
    expect(css).toMatch(/\.model-benchmark-score-button:focus-visible[\s\S]*?\.benchmark-info-trigger:focus-visible[\s\S]*?\.model-benchmark-view-tabs\s+button:focus-visible[\s\S]*?\.benchmark-details-close:focus-visible/);
    expect(css).toMatch(/@media \(max-width:\s*760px\)[\s\S]*?\.sidebar nav\s*\{[^}]*grid-template-columns:\s*repeat\(2,\s*minmax\(0,\s*1fr\)\)/);
    expect(css).toMatch(/dialog\.benchmark-info-modal\s*\{[^}]*max-height:\s*90dvh/);
    expect(css).toMatch(/@media \(max-width:\s*760px\)[\s\S]*?\.model-benchmark-controls\s*\{[^}]*grid-template-columns:\s*1fr/);
  });

  it("shows loading until its one catalog request resolves, then renders full model names", async () => {
    let resolveCatalog: (value: ModelBenchmarkCatalogPayload) => void;
    vi.mocked(api).mockImplementationOnce(() => new Promise<ModelBenchmarkCatalogPayload>((resolve) => {
      resolveCatalog = resolve;
    }));

    render(<ModelBenchmarkCatalog />);

    expect(screen.getByText("Loading public benchmarks…")).toBeInTheDocument();
    expect(api).toHaveBeenCalledOnce();
    expect(api).toHaveBeenCalledWith("/api/model-benchmarks");

    resolveCatalog!(catalog);

    expect(await screen.findByRole("button", {name: "View details for GPT Test Frontier"})).toBeInTheDocument();
  });

  it("does not duplicate its initial request when effects are replayed", async () => {
    render(<StrictMode><ModelBenchmarkCatalog /></StrictMode>);

    await screen.findAllByText("GPT Test Frontier");

    expect(api).toHaveBeenCalledOnce();
  });

  it("keeps filters intact when benchmark information opens and closes", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findAllByText("GPT Test Frontier");

    await user.selectOptions(screen.getByLabelText("Provider"), "openai");
    await user.click(screen.getAllByRole("button", {name: "About MMLU-Pro"})[0]);
    expect(screen.getByRole("dialog", {name: "MMLU-Pro"})).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", {name: "Close MMLU-Pro benchmark information"}));

    expect(screen.getByLabelText("Provider")).toHaveValue("openai");
    expect(screen.queryByRole("button", {name: "View details for Claude Test Frontier"})).not.toBeInTheDocument();
  });

  it("opens score provenance and model detail selections without changing the current view", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findAllByText("GPT Test Frontier");

    await user.click(screen.getByRole("button", {name: "View MMLU-Pro score for GPT Test Frontier"}));
    const scoreDetails = screen.getByRole("dialog", {name: "Benchmark details"});
    expect(within(scoreDetails).getByText("Source provenance")).toBeInTheDocument();
    expect(within(scoreDetails).getByText("GPT Test Frontier")).toBeInTheDocument();
    await user.click(within(scoreDetails).getByRole("button", {name: "Close benchmark details"}));

    await user.click(screen.getByRole("button", {name: "View details for GPT Test Frontier"}));
    const modelDetails = screen.getByRole("dialog", {name: "Model details"});
    expect(within(modelDetails).getByText("Model specification")).toBeInTheDocument();
    expect(screen.getByRole("button", {name: "Text & Code"})).toHaveAttribute("aria-pressed", "true");
  });

  it("shows a dash in model details for a context window the provider never disclosed", async () => {
    const user = userEvent.setup();
    vi.mocked(api).mockResolvedValue({
      ...catalog,
      models: [{...catalog.models[0], context_window_tokens: null}, ...catalog.models.slice(1)],
    });
    render(<ModelBenchmarkCatalog />);
    await screen.findAllByText("GPT Test Frontier");

    await user.click(screen.getByRole("button", {name: "View details for GPT Test Frontier"}));
    const modelDetails = screen.getByRole("dialog", {name: "Model details"});
    expect(within(modelDetails).getByText("—")).toBeInTheDocument();
    expect(within(modelDetails).queryByText(/null/)).not.toBeInTheDocument();
  });

  it("marks stale catalog and selected model entries as needing review", async () => {
    vi.mocked(api).mockResolvedValueOnce(staleCatalog());
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findAllByText("GPT Test Frontier");

    expect(screen.getAllByText("Review needed").length).toBeGreaterThan(0);
    await user.click(screen.getByRole("button", {name: "View details for GPT Test Frontier"}));
    expect(within(screen.getByRole("dialog", {name: "Model details"})).getAllByText("Review needed").length).toBeGreaterThan(0);
  });

  it("retries a failed catalog request and renders the recovered catalog without an overall score or rank", async () => {
    vi.mocked(api)
      .mockRejectedValueOnce(new Error("Catalog unavailable"))
      .mockResolvedValueOnce(catalog);
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);

    expect(await screen.findByText("Catalog unavailable")).toBeInTheDocument();
    await user.click(screen.getByRole("button", {name: "Retry"}));

    expect((await screen.findAllByText("GPT Test Frontier")).length).toBeGreaterThan(0);
    expect(api).toHaveBeenCalledTimes(2);
    expect(screen.queryByText(/overall (score|rank)/i)).not.toBeInTheDocument();
  });
});

function modelOrder(region: HTMLElement): string[] {
  return within(region).getAllByRole("button", {name: /^View details for /}).map((button) => button.textContent ?? "");
}

const card = (name: string) => screen.getByRole("article", {name: new RegExp(`^${name}`)});
const modelsIn = (region: HTMLElement) =>
  within(region).queryAllByRole("button", {name: /^View details for /}).map((button) => button.textContent ?? "");
const modelOptions = () => within(screen.getByLabelText("Models")).getAllByRole("option").map((option) => option.textContent);

async function renderCatalog(payload = catalog) {
  vi.mocked(api).mockResolvedValue(payload);
  const user = userEvent.setup();
  render(<ModelBenchmarkCatalog />);
  await screen.findAllByText("GPT Test Frontier");
  return user;
}

describe("Leaderboard views", () => {
  it("shows category sections with one card per current benchmark, and switches track", async () => {
    const user = await renderCatalog();

    expect(screen.getAllByRole("heading", {level: 2}).map((h) => h.textContent)).toEqual(["Coding · 2", "General knowledge · 1"]);
    expect(screen.getAllByRole("article")).toHaveLength(3);
    expect(screen.queryByRole("table")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", {name: "Multimodal"}));
    expect(screen.getAllByRole("heading", {level: 2}).map((h) => h.textContent)).toEqual(["Multimodal understanding · 3"]);
  });

  it("lists only scored models, best first, with ties sharing a rank", async () => {
    await renderCatalog();

    expect(modelsIn(card("MMLU-Pro"))).toEqual(["Claude Test Frontier", "GPT Test Frontier", "GPT Test Lite"]);
    expect(within(card("MMLU-Pro")).getAllByRole("listitem").map((li) => li.querySelector(".leaderboard-rank")?.textContent)).toEqual(["1", "1", "3"]);
    const lite = within(card("MMLU-Pro")).getByText("GPT Test Lite");
    expect(lite.closest("button")).not.toHaveAttribute("title");
    expect(lite.closest(".leaderboard-label")).toHaveAttribute("data-tip", "GPT Test Lite");
  });

  it("opens a chart popup for one benchmark with the listed models, and closes it", async () => {
    const user = await renderCatalog();

    await user.click(screen.getByRole("button", {name: "Chart MMLU-Pro"}));
    const chart = screen.getByRole("dialog", {name: "MMLU-Pro"});
    expect(within(chart).getByText(/^3 shown/)).toBeInTheDocument();

    await user.click(within(chart).getByRole("button", {name: "Close chart"}));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(screen.getByRole("button", {name: "Chart MMLU-Pro"})).toHaveFocus();
  });

  it("offers a Price vs score view that names the Pareto frontier and leaves out unpriced models", async () => {
    const user = await renderCatalog();

    await user.click(screen.getByRole("button", {name: "Chart MMLU-Pro"}));
    const chart = screen.getByRole("dialog", {name: "MMLU-Pro"});
    expect(within(chart).getByRole("button", {name: "Ranking"})).toHaveAttribute("aria-pressed", "true");

    await user.click(within(chart).getByRole("button", {name: "Price vs score"}));

    // Only GPT Test Frontier has a reported price among the three scored models.
    expect(within(chart).getByText(/GPT Test Frontier\. No other listed model/)).toBeInTheDocument();
    expect(within(chart).getByText(/2 without a reported price left out/)).toBeInTheDocument();
  });

  it("names a $0 model as free in the Price vs score view instead of calling it unpriced", async () => {
    const free = {...reportedPrice, usd_per_million: 0};
    const freeBand = {...catalog.models[0].pricing.bands[0], input: free, cached_input: free, output: free};
    const user = await renderCatalog({
      ...catalog,
      models: catalog.models.map((model) => (model.id === "gpt-test-lite"
        ? {...model, pricing: {...model.pricing, status: "reported", bands: [freeBand]}}
        : model)),
    });

    await user.click(screen.getByRole("button", {name: "Chart MMLU-Pro"}));
    const chart = screen.getByRole("dialog", {name: "MMLU-Pro"});
    await user.click(within(chart).getByRole("button", {name: "Price vs score"}));

    expect(within(chart).getByText(/Free \(\$0, not drawn on the log scale\): GPT Test Lite\./)).toBeInTheDocument();
    expect(within(chart).getByText(/Pareto frontier:/).parentElement).toHaveTextContent("Pareto frontier: GPT Test Lite, GPT Test Frontier.");
    expect(within(chart).getByText(/1 without a reported price left out/)).toBeInTheDocument();
  });

  it("ranks the lowest value first on a lower-is-better benchmark", async () => {
    await renderCatalog({
      ...catalog,
      benchmarks: [{...catalog.benchmarks[0], direction: "lower_is_better"}, ...catalog.benchmarks.slice(1)],
    });

    expect(modelsIn(card("MMLU-Pro"))[0]).toBe("GPT Test Lite");
  });

  it("filters rows by tier, provider and search", async () => {
    const user = await renderCatalog();

    await user.selectOptions(screen.getByLabelText("Tier"), "Lite");
    expect(modelsIn(card("MMLU-Pro"))).toEqual(["GPT Test Lite"]);
    expect(screen.queryByRole("button", {name: "View details for GPT Test Frontier"})).not.toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Tier"), "All tiers");
    await user.selectOptions(screen.getByLabelText("Provider"), "openai");
    expect(modelsIn(card("MMLU-Pro"))).toEqual(["GPT Test Frontier", "GPT Test Lite"]);

    await user.type(screen.getByLabelText("Search full model name"), "lite");
    expect(modelsIn(card("MMLU-Pro"))).toEqual(["GPT Test Lite"]);
  });

  it("keeps a card with no matching scores and says so inside it", async () => {
    const user = await renderCatalog();

    expect(within(card("SWE-bench Pro")).getByText("No scores match these filters")).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Tier"), "Mid-range");
    expect(modelsIn(card("MMLU-Pro"))).toEqual([]);
    expect(within(card("MMLU-Pro")).getByText("No scores match these filters")).toBeInTheDocument();
  });

  it("shows a whole-view empty state when no model matches", async () => {
    const user = await renderCatalog();

    await user.type(screen.getByLabelText("Search full model name"), "does not exist");

    expect(screen.getByRole("status")).toHaveTextContent("No models match these filters");
    expect(screen.queryByRole("article")).not.toBeInTheDocument();
  });

  it("renders Specs & Pricing as one table: current models by name, then older models under year rows", async () => {
    const user = await renderCatalog(archivedCatalog);
    await user.click(screen.getByRole("button", {name: "Specs & Pricing"}));
    expect(modelsIn(screen.getByRole("table"))).toEqual([
      "Claude Test Frontier", "Claude Test Mid-range", "GPT Test Frontier", "GPT Test Lite",
    ]);
    expect(screen.queryByRole("rowheader", {name: "2025"})).not.toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Models"), "all");

    expect(screen.getAllByRole("table")).toHaveLength(1);
    expect(screen.getByRole("rowheader", {name: "2025"})).toBeInTheDocument();
    expect(modelsIn(screen.getByRole("table"))).toEqual([
      "Claude Test Frontier", "Claude Test Mid-range", "GPT Test Frontier", "GPT Test Lite", "GPT Old Frontier", "GPT Old Lite",
    ]);
  });

  it("applies the tier and provider filters to Specs & Pricing", async () => {
    const user = await renderCatalog();
    await user.click(screen.getByRole("button", {name: "Specs & Pricing"}));

    await user.selectOptions(screen.getByLabelText("Tier"), "Frontier");
    expect(modelsIn(screen.getByRole("table"))).toEqual(["Claude Test Frontier", "GPT Test Frontier"]);

    await user.selectOptions(screen.getByLabelText("Provider"), "openai");
    expect(modelsIn(screen.getByRole("table"))).toEqual(["GPT Test Frontier"]);
  });
});

describe("Models selector", () => {
  it("shows current models by default, and adds older models and archived benchmarks with Current + older", async () => {
    const user = await renderCatalog(archivedCatalog);

    expect(modelOptions()).toEqual(["Current (4)", "Current + older (6)", "2025 (2)"]);
    expect(screen.getByLabelText("Models")).toHaveValue("current");
    expect(screen.queryByText(/GPT Old/)).not.toBeInTheDocument();
    expect(screen.queryByRole("article", {name: /Old Bench/})).not.toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Models"), "all");

    expect(modelsIn(card("MMLU-Pro"))).toContain("GPT Old Frontier");
    expect(modelsIn(card("MMLU-Pro"))).toContain("GPT Test Frontier");
    expect(within(card("MMLU-Pro")).getAllByText("Older · 2025").length).toBe(2);
    expect(within(card("Old Bench")).getByText("Archived")).toBeInTheDocument();
    expect(modelsIn(card("Old Bench"))).toEqual(["GPT Old Frontier"]);
  });

  it("adds a chosen year's older models to the current ones, falling back to the newest year left", async () => {
    const user = await renderCatalog(historyCatalog);

    expect(modelOptions()).toEqual(["Current (4)", "Current + older (9)", "2025 (2)", "2024 (1)", "2023 (2)"]);
    await user.selectOptions(screen.getByLabelText("Models"), "2023");
    expect(modelsIn(card("MMLU-Pro"))).toContain("Mistral 2023");
    expect(modelsIn(card("MMLU-Pro"))).toContain("GPT Test Frontier");
    expect(modelsIn(card("Old Bench"))).toEqual(["GPT 2023 A"]);
    expect(screen.queryByRole("button", {name: "View details for GPT Old Frontier"})).not.toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Models"), "2025");
    expect(modelsIn(card("MMLU-Pro"))).toContain("GPT Old Frontier");

    // Mistral has no 2025 models: the selector falls back to its newest year, 2023.
    await user.selectOptions(screen.getByLabelText("Provider"), "mistral");
    expect(screen.getByLabelText("Models")).toHaveValue("2023");
    expect(modelOptions()).toEqual(["Current (0)", "Current + older (1)", "2023 (1)"]);
    expect(modelsIn(card("MMLU-Pro"))).toEqual(["Mistral 2023"]);
  });

  it("hints when a provider has only older models, and Show older models reveals them", async () => {
    const user = await renderCatalog(historyCatalog);

    await user.selectOptions(screen.getByLabelText("Provider"), "mistral");
    expect(screen.getByText("This provider has only older models.")).toBeInTheDocument();
    expect(screen.queryByText("No models match these filters")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", {name: "Show older models"}));

    expect(screen.getByLabelText("Models")).toHaveValue("all");
    expect(modelsIn(card("MMLU-Pro"))).toEqual(["Mistral 2023"]);
    expect(screen.queryByText("This provider has only older models.")).not.toBeInTheDocument();
  });
});
