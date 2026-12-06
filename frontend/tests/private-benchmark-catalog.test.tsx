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
  return screen.findByRole("region", {name: "Current models"});
}

const cell = (name: RegExp | string) => screen.getByRole("button", {name}).closest("td") as HTMLElement;

describe("PrivateBenchmarkCatalog", () => {
  it("shows loading, then one row per configuration with model, provider, label and precision", async () => {
    render(<PrivateBenchmarkCatalog />);
    expect(screen.getByText("Loading private benchmarks…")).toBeInTheDocument();
    const current = await screen.findByRole("region", {name: "Current models"});
    expect(api).toHaveBeenCalledWith("/api/model-benchmarks");
    expect(api).toHaveBeenCalledWith("/api/model-benchmarks/private");

    const rows = within(current).getAllByRole("row").slice(1);
    expect(rows).toHaveLength(3);
    const header = within(rows[0]).getByRole("rowheader");
    expect(header).toHaveTextContent("GPT Test Frontier");
    expect(header).toHaveTextContent("OpenAI");
    expect(header).toHaveTextContent("BF16 reference");
    expect(header).toHaveTextContent("BF16");
    expect(within(rows[1]).getByRole("rowheader")).toHaveTextContent("FP8 vLLM");
    expect(within(rows[2]).getByRole("rowheader")).toHaveTextContent("GPT Test Lite");
  });

  it("shows the private value, the public score and signed delta, or Public —", async () => {
    await renderLoaded();
    expect(cell(/SWE-bench Pro result for GPT Test Frontier FP8 vLLM/)).toHaveTextContent("70.8 percentPublic 71.2 (−0.4)");
    expect(cell(/Terminal-Bench 2.1 result for GPT Test Frontier FP8 vLLM/)).toHaveTextContent("55 percentPublic —");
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

  it("lists configurations of archived models under Older models with their public delta", async () => {
    await renderLoaded();
    const older = screen.getByRole("region", {name: "Older models"});
    expect(within(older).getByRole("rowheader")).toHaveTextContent("GPT Old Frontier");
    expect(within(older).getByText(/Public 70/)).toHaveTextContent("(+1.0)");
    expect(within(older).queryByText("GPT Test Lite")).toBeNull();
  });

  it("shows an archived benchmark column for a current model with the Archived marker", async () => {
    await renderLoaded();
    const current = screen.getByRole("region", {name: "Current models"});
    const header = within(current).getByRole("columnheader", {name: /Old Bench/});
    expect(within(header).getByText("Archived")).toBeInTheDocument();
    expect(within(screen.getByRole("region", {name: "Older models"})).queryByRole("columnheader", {name: /Old Bench/})).toBeNull();
  });

  it("limits columns to benchmarks with results on the track and switches with the view", async () => {
    const user = userEvent.setup();
    const current = await renderLoaded();
    expect(within(current).queryByRole("columnheader", {name: /CharXiv/})).toBeNull();
    expect(within(current).queryByRole("columnheader", {name: /MMMU-Pro/})).toBeNull();
    expect(within(current).getByRole("columnheader", {name: /MMLU-Pro/})).toBeInTheDocument();
    await user.click(screen.getByRole("button", {name: "Multimodal"}));
    const next = screen.getByRole("region", {name: "Current models"});
    expect(within(next).getByRole("columnheader", {name: /MMMU-Pro/})).toBeInTheDocument();
    expect(within(next).queryByRole("columnheader", {name: /MMLU-Pro/})).toBeNull();
    expect(screen.queryByRole("region", {name: "Older models"})).toBeNull();
  });

  it("filters by provider and search", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    await user.type(screen.getByLabelText("Search full model name"), "lite");
    expect(screen.queryByText("FP8 vLLM")).toBeNull();
    expect(screen.getAllByText("INT4").length).toBeGreaterThan(0);
  });

  it("shows the empty state when there are no results", async () => {
    mockApi({...privateCatalog, configurations: [], results: []});
    render(<PrivateBenchmarkCatalog />);
    const empty = await screen.findByRole("status");
    expect(empty.textContent).toBe("No private results yet. Add them in backend/app/model_benchmarks/private_catalog.py.");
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
    expect(await screen.findByRole("region", {name: "Current models"})).toBeInTheDocument();
    expect(api).toHaveBeenCalledTimes(2);
  });

  it("opens details with configuration, result setup, notes, artifact and public provenance", async () => {
    const user = userEvent.setup();
    await renderLoaded();
    await user.click(screen.getByRole("button", {name: /SWE-bench Pro result for GPT Test Frontier FP8 vLLM/}));
    const panel = await screen.findByRole("complementary");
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
