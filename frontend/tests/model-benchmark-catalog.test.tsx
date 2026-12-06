import {readFileSync} from "node:fs";
import {resolve} from "node:path";

import {StrictMode} from "react";
import {fireEvent, render, screen, within} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {afterEach, beforeEach, describe, expect, it, vi} from "vitest";

import {ModelBenchmarkCatalog} from "@/components/ModelBenchmarkCatalog";
import {api} from "@/lib/api";
import type {ModelBenchmarkCatalogPayload} from "@/lib/model-benchmarks";
import {archivedCatalog, catalog, historyCatalog} from "./model-benchmark-fixture";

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

    expect(css).toMatch(/\.model-benchmark-tier-sections\s*\{[^}]*display:\s*grid[^}]*gap:\s*24px/);
    expect(css).toMatch(/\.model-benchmark-tier-section\s*\{[^}]*display:\s*grid[^}]*gap:\s*10px/);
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

    expect(screen.getByText("Loading model benchmarks…")).toBeInTheDocument();
    expect(api).toHaveBeenCalledOnce();
    expect(api).toHaveBeenCalledWith("/api/model-benchmarks");

    resolveCatalog!(catalog);

    expect(await screen.findByRole("button", {name: "View details for GPT Test Frontier"})).toBeInTheDocument();
  });

  it("does not duplicate its initial request when effects are replayed", async () => {
    render(<StrictMode><ModelBenchmarkCatalog /></StrictMode>);

    await screen.findByText("GPT Test Frontier");

    expect(api).toHaveBeenCalledOnce();
  });

  it("renders permanent ordered tier tables and applies provider/search filters to all of them", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    expect(screen.getAllByRole("heading", {level: 2}).map((heading) => heading.textContent)).toEqual([
      "Frontier",
      "Mid-range",
      "Lite",
    ]);
    expect(screen.queryByLabelText("Tier")).not.toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Provider"), "openai");
    await user.type(screen.getByLabelText("Search full model name"), "gpt");

    expect(within(screen.getByRole("region", {name: "Frontier models"})).getByText("GPT Test Frontier")).toBeInTheDocument();
    expect(within(screen.getByRole("region", {name: "Lite models"})).getByText("GPT Test Lite")).toBeInTheDocument();
    expect(screen.getByText("No Mid-range models match these filters")).toBeInTheDocument();
  });

  it("renders each canonical benchmark column once in every tier table", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    for (const tier of ["Frontier", "Mid-range", "Lite"]) {
      const region = within(screen.getByRole("region", {name: `${tier} models`}));
      for (const benchmark of ["SWE-bench Pro", "Terminal-Bench 2.1"]) {
        expect(region.getAllByRole("button", {name: `Sort by ${benchmark}`})).toHaveLength(1);
      }
    }

    await user.click(screen.getByRole("button", {name: "Multimodal"}));

    for (const tier of ["Frontier", "Mid-range", "Lite"]) {
      const region = within(screen.getByRole("region", {name: `${tier} models`}));
      for (const benchmark of ["CharXiv", "MMMU-Pro", "MMMU-Pro (Tools)"]) {
        expect(region.getAllByRole("button", {name: `Sort by ${benchmark}`})).toHaveLength(1);
      }
    }
  });

  it("shares score sorting across tier tables and keeps Specs & Pricing alphabetized within each tier", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    const sort = screen.getAllByRole("button", {name: "Sort by MMLU-Pro"})[0];
    await user.click(sort);
    for (const tier of ["Frontier", "Mid-range", "Lite"]) {
      expect(within(screen.getByRole("region", {name: `${tier} models`})).getByRole("columnheader", {name: /MMLU-Pro/}))
        .toHaveAttribute("aria-sort", "descending");
    }

    await user.click(screen.getByRole("button", {name: "Specs & Pricing"}));
    expect(modelOrder(screen.getByRole("region", {name: "Frontier models"}))).toEqual([
      "Claude Test Frontier",
      "GPT Test Frontier",
    ]);
  });

  it("starts a lower-is-better benchmark in ascending order", async () => {
    vi.mocked(api).mockResolvedValueOnce({
      ...catalog,
      benchmarks: [{...catalog.benchmarks[0], direction: "lower_is_better"}, ...catalog.benchmarks.slice(1)],
    });
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.click(screen.getAllByRole("button", {name: "Sort by MMLU-Pro"})[0]);

    for (const header of screen.getAllByRole("columnheader", {name: /MMLU-Pro/})) {
      expect(header).toHaveAttribute("aria-sort", "ascending");
    }
  });

  it("clears a score sort outside its track and keeps specs in full-name order", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.click(screen.getAllByRole("button", {name: "Sort by MMLU-Pro"})[0]);
    await user.click(screen.getByRole("button", {name: "Multimodal"}));
    await user.click(screen.getByRole("button", {name: "Text & Code"}));
    for (const header of screen.getAllByRole("columnheader", {name: /MMLU-Pro/})) {
      expect(header).not.toHaveAttribute("aria-sort");
    }

    await user.click(screen.getByRole("button", {name: "Specs & Pricing"}));
    expect(modelOrder(screen.getByRole("region", {name: "Frontier models"}))).toEqual([
      "Claude Test Frontier",
      "GPT Test Frontier",
    ]);
  });

  it("keeps filters and sorting intact when benchmark information opens and closes", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.selectOptions(screen.getByLabelText("Provider"), "openai");
    await user.click(screen.getAllByRole("button", {name: "Sort by MMLU-Pro"})[0]);
    await user.click(screen.getAllByRole("button", {name: "About MMLU-Pro"})[0]);
    expect(screen.getByRole("dialog", {name: "MMLU-Pro"})).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", {name: "Close MMLU-Pro benchmark information"}));

    expect(screen.getByLabelText("Provider")).toHaveValue("openai");
    for (const tier of ["Frontier", "Lite"]) {
      expect(within(screen.getByRole("region", {name: `${tier} models`})).getByRole("columnheader", {name: /MMLU-Pro/}))
        .toHaveAttribute("aria-sort", "descending");
    }
    expect(screen.queryByRole("button", {name: "View details for Claude Test Frontier"})).not.toBeInTheDocument();
  });

  it("opens score provenance and model detail selections without changing the current view", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.click(screen.getByRole("button", {name: "View MMLU-Pro score for GPT Test Frontier"}));
    const scoreDetails = screen.getByRole("complementary", {name: "Benchmark details"});
    expect(within(scoreDetails).getByText("Source provenance")).toBeInTheDocument();
    expect(within(scoreDetails).getByText("GPT Test Frontier")).toBeInTheDocument();
    await user.click(within(scoreDetails).getByRole("button", {name: "Close benchmark details"}));

    await user.click(screen.getByRole("button", {name: "View details for GPT Test Frontier"}));
    const modelDetails = screen.getByRole("complementary", {name: "Benchmark details"});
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
    await screen.findByText("GPT Test Frontier");

    await user.click(screen.getByRole("button", {name: "View details for GPT Test Frontier"}));
    const modelDetails = screen.getByRole("complementary", {name: "Benchmark details"});
    expect(within(modelDetails).getByText("—")).toBeInTheDocument();
    expect(within(modelDetails).queryByText(/null/)).not.toBeInTheDocument();
  });

  it("marks stale catalog and selected model entries as needing review", async () => {
    vi.mocked(api).mockResolvedValueOnce(staleCatalog());
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    expect(screen.getAllByText("Review needed").length).toBeGreaterThan(0);
    await user.click(screen.getByRole("button", {name: "View details for GPT Test Frontier"}));
    expect(within(screen.getByRole("complementary", {name: "Benchmark details"})).getAllByText("Review needed").length).toBeGreaterThan(0);
  });

  it("shows a descriptive empty state for each tier with no model matches", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.type(screen.getByLabelText("Search full model name"), "does not exist");

    expect(screen.getByText("No Frontier models match these filters")).toBeInTheDocument();
    expect(screen.getByText("No Mid-range models match these filters")).toBeInTheDocument();
    expect(screen.getByText("No Lite models match these filters")).toBeInTheDocument();
    expect(screen.queryByRole("table")).not.toBeInTheDocument();
  });

  it("retries a failed catalog request and renders the recovered catalog without an overall score or rank", async () => {
    vi.mocked(api)
      .mockRejectedValueOnce(new Error("Catalog unavailable"))
      .mockResolvedValueOnce(catalog);
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);

    expect(await screen.findByText("Catalog unavailable")).toBeInTheDocument();
    await user.click(screen.getByRole("button", {name: "Retry"}));

    expect(await screen.findByText("GPT Test Frontier")).toBeInTheDocument();
    expect(api).toHaveBeenCalledTimes(2);
    expect(screen.queryByText(/overall (score|rank)/i)).not.toBeInTheDocument();
  });
});

describe("Older models card", () => {
  beforeEach(() => {
    vi.mocked(api).mockResolvedValue(archivedCatalog);
  });

  const older = () => screen.getByRole("region", {name: "Older models"});

  it("moves archived models out of the tier cards into a card that follows them, newest release first", async () => {
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    for (const tier of ["Frontier", "Mid-range", "Lite"]) {
      const region = screen.getByRole("region", {name: `${tier} models`});
      expect(within(region).queryByText(/GPT Old/)).not.toBeInTheDocument();
      expect(region.compareDocumentPosition(older()) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    }
    expect(modelOrder(older())).toEqual(["GPT Old Frontier", "GPT Old Lite"]);
    expect(within(older()).getByText("Released 2025-09-01")).toBeInTheDocument();
    expect(within(older()).getByText("Frontier")).toBeInTheDocument();
  });

  it("shows the archived benchmark only in the older card, and only benchmarks with archived scores", async () => {
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    expect(within(older()).getByText("Archived")).toHaveClass("benchmark-archived-marker");
    expect(within(older()).getByRole("button", {name: "Sort by Old Bench"})).toBeInTheDocument();
    expect(within(older()).getByRole("button", {name: "Sort by MMLU-Pro"})).toBeInTheDocument();
    expect(within(older()).queryByRole("button", {name: "Sort by SWE-bench Pro"})).not.toBeInTheDocument();
    expect(within(screen.getByRole("region", {name: "Frontier models"})).queryByRole("button", {name: "Sort by Old Bench"}))
      .not.toBeInTheDocument();
  });

  it("hides the card when filters match no archived model", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.selectOptions(screen.getByLabelText("Provider"), "anthropic");

    expect(screen.queryByRole("region", {name: "Older models"})).not.toBeInTheDocument();
    expect(screen.queryByText(/No Older models/)).not.toBeInTheDocument();
  });

  // Lite released after Frontier here, so release-date-desc order ([Lite, Frontier]) differs from name order and score order.
  const swappedDates = () => vi.mocked(api).mockResolvedValue({
    ...archivedCatalog,
    models: archivedCatalog.models.map((model) => (model.id === "gpt-old-lite" ? {...model, release_date: "2025-11-01"} : model)),
  });

  it("sorts by a benchmark inside the older card", async () => {
    swappedDates();
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");
    expect(modelOrder(older())).toEqual(["GPT Old Lite", "GPT Old Frontier"]);

    await user.click(within(older()).getByRole("button", {name: "Sort by MMLU-Pro"}));
    expect(modelOrder(older())).toEqual(["GPT Old Frontier", "GPT Old Lite"]);
    await user.click(within(older()).getByRole("button", {name: "Sort by MMLU-Pro"}));
    expect(modelOrder(older())).toEqual(["GPT Old Lite", "GPT Old Frontier"]);
  });

  it("keeps release-date order in the older card when sorting by a benchmark it has no scores on", async () => {
    swappedDates();
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.click(within(screen.getByRole("region", {name: "Frontier models"})).getByRole("button", {name: "Sort by SWE-bench Pro"}));
    expect(modelOrder(older())).toEqual(["GPT Old Lite", "GPT Old Frontier"]);
  });

  it("lists archived models in Specs & Pricing", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.click(screen.getByRole("button", {name: "Specs & Pricing"}));

    expect(modelOrder(older())).toEqual(["GPT Old Frontier", "GPT Old Lite"]);
    expect(within(older()).getByRole("columnheader", {name: "Context window"})).toBeInTheDocument();
  });

  it("shows the archive date in model details, and only for archived models", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");
    const panel = () => screen.getByRole("complementary", {name: "Benchmark details"});

    await user.click(screen.getByRole("button", {name: "View details for GPT Old Lite"}));
    expect(within(panel()).getByText("Archived")).toBeInTheDocument();
    expect(within(panel()).getByText("2026-12-01")).toBeInTheDocument();

    await user.click(screen.getByRole("button", {name: "View details for GPT Test Frontier"}));
    expect(within(panel()).queryByText("Archived")).not.toBeInTheDocument();
  });

  it("does not flag archived model records as needing review", async () => {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");

    await user.click(screen.getByRole("button", {name: "View details for GPT Old Lite"}));

    expect(within(screen.getByRole("complementary", {name: "Benchmark details"})).queryByText("Review needed")).not.toBeInTheDocument();
  });
});

describe("Older models by release year", () => {
  beforeEach(() => {
    vi.mocked(api).mockResolvedValue(historyCatalog);
  });

  const older = () => screen.getByRole("region", {name: "Older models"});
  const chips = () => within(within(older()).getByRole("group", {name: "Release year"})).getAllByRole("button");
  const chip = (name: string) => within(older()).getByRole("button", {name});
  const yearHeadings = () => within(older()).getAllByRole("heading", {level: 3}).map((heading) => heading.textContent);

  async function renderCatalog() {
    const user = userEvent.setup();
    render(<ModelBenchmarkCatalog />);
    await screen.findByText("GPT Test Frontier");
    return user;
  }

  it("offers one chip per release year, newest first, with counts, and shows the newest year by default", async () => {
    await renderCatalog();

    expect(chips().map((button) => button.textContent)).toEqual(["2025 (2)", "2024 (1)", "2023 (2)", "All (5)"]);
    expect(chip("2025 (2)")).toHaveAttribute("aria-pressed", "true");
    expect(modelOrder(older())).toEqual(["GPT Old Frontier", "GPT Old Lite"]);
  });

  it("limits rows and columns to the selected year", async () => {
    const user = await renderCatalog();

    await user.click(chip("2023 (2)"));

    expect(chip("2023 (2)")).toHaveAttribute("aria-pressed", "true");
    expect(modelOrder(older())).toEqual(["Mistral 2023", "GPT 2023 A"]);
    expect(yearHeadings()).toEqual(["2023 · 2 models"]);
    expect(within(older()).getByRole("button", {name: "Sort by Old Bench"})).toBeInTheDocument();
  });

  it("shows every year grouped under its heading for All, and sorts inside each year", async () => {
    const user = await renderCatalog();

    await user.click(chip("All (5)"));
    expect(yearHeadings()).toEqual(["2025 · 2 models", "2024 · 1 model", "2023 · 2 models"]);

    await user.click(within(older()).getAllByRole("button", {name: "Sort by MMLU-Pro"})[0]);
    expect(modelOrder(older())).toEqual(["GPT Old Frontier", "GPT Old Lite", "GPT 2024", "Mistral 2023", "GPT 2023 A"]);
    expect(yearHeadings()).toEqual(["2025 · 2 models", "2024 · 1 model", "2023 · 2 models"]);
  });

  it("keeps release-date order for unscored rows in every year group while sorting", async () => {
    vi.mocked(api).mockResolvedValue({
      ...historyCatalog,
      models: [
        ...historyCatalog.models,
        {...historyCatalog.models.find((model) => model.id === "gpt-2024")!, id: "aaa-2024", display_name: "AAA 2024 Early", release_date: "2024-01-05"},
        {...historyCatalog.models.find((model) => model.id === "gpt-2023-a")!, id: "zzz-2023", display_name: "ZZZ 2023 Late", release_date: "2023-12-01"},
      ],
    });
    const user = await renderCatalog();

    await user.click(chip("All (7)"));
    await user.click(within(older()).getAllByRole("button", {name: "Sort by MMLU-Pro"})[0]);

    expect(modelOrder(older())).toEqual([
      "GPT Old Frontier", "GPT Old Lite",
      "GPT 2024", "AAA 2024 Early",
      "Mistral 2023", "ZZZ 2023 Late", "GPT 2023 A",
    ]);
  });

  it("falls back to the newest year present when a filter removes the selected year", async () => {
    const user = await renderCatalog();

    await user.click(chip("2024 (1)"));
    await user.type(screen.getByLabelText("Search full model name"), "GPT 2023");

    expect(chip("2023 (1)")).toHaveAttribute("aria-pressed", "true");
    expect(modelOrder(older())).toEqual(["GPT 2023 A"]);
  });

  it("shows a history-only provider in the older card while every tier card is empty", async () => {
    const user = await renderCatalog();

    await user.selectOptions(screen.getByLabelText("Provider"), "mistral");

    for (const tier of ["Frontier", "Mid-range", "Lite"]) {
      expect(screen.getByText(`No ${tier} models match these filters`)).toBeInTheDocument();
    }
    expect(modelOrder(older())).toEqual(["Mistral 2023"]);
  });

  it("uses the same year chips in Specs & Pricing", async () => {
    const user = await renderCatalog();

    await user.click(screen.getByRole("button", {name: "Specs & Pricing"}));

    expect(chips().map((button) => button.textContent)).toEqual(["2025 (2)", "2024 (1)", "2023 (2)", "All (5)"]);
  });
});

function modelOrder(region: HTMLElement): string[] {
  return within(region).getAllByRole("button", {name: /^View details for /}).map((button) => button.textContent ?? "");
}
