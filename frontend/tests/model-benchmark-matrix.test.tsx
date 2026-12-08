import {fireEvent, render, screen, within} from "@testing-library/react";
import {describe, expect, it, vi} from "vitest";

import {ModelSpecsTable} from "@/components/ModelBenchmarkMatrix";
import type {ModelRecord} from "@/lib/model-benchmarks";
import {catalog} from "./model-benchmark-fixture";

function renderTable(current: ModelRecord[] = catalog.models, older: Array<{year: string; models: ModelRecord[]}> = []) {
  const onSelectModel = vi.fn();
  render(<ModelSpecsTable current={current} older={older} providers={catalog.providers} onSelectModel={onSelectModel} />);
  return {onSelectModel};
}

describe("ModelSpecsTable", () => {
  it("renders specifications, a Tier column and base pricing", () => {
    renderTable();

    for (const heading of [
      "Tier", "Release date", "Context window", "Input modalities", "Output modalities", "Weights", "Input", "Cached input", "Output",
    ]) {
      expect(screen.getByRole("columnheader", {name: heading})).toBeInTheDocument();
    }
    const row = screen.getByRole("button", {name: "View details for GPT Test Frontier"}).closest("tr")!;
    expect(within(row).getByRole("cell", {name: "Frontier"})).toBeInTheDocument();
    expect(screen.getAllByText("$2.50 / 1M tokens")).toHaveLength(6);
    expect(screen.getAllByText("Not reported")).toHaveLength(3);
    expect(screen.getAllByText("Not applicable")).toHaveLength(3);
  });

  it("shows a dash for a context window the provider never disclosed", () => {
    renderTable([{...catalog.models[0], context_window_tokens: null}]);

    expect(screen.getByRole("cell", {name: "—"})).toBeInTheDocument();
  });

  it("shows only the name button and provider in the model cell", () => {
    const {onSelectModel} = renderTable();
    const model = catalog.models[0];
    const cell = screen.getByRole("button", {name: `View details for ${model.display_name}`}).closest("th")!;

    expect(cell).toHaveTextContent(`${model.display_name}OpenAI`);
    expect(within(cell).queryByText("Closed weights")).not.toBeInTheDocument();
    expect(within(cell).queryByText("Frontier")).not.toBeInTheDocument();
    fireEvent.click(within(cell).getByRole("button"));
    expect(onSelectModel).toHaveBeenCalledWith({kind: "model", model, provider: catalog.providers[0]});
  });

  it("flags models with additional pricing bands", () => {
    const base = catalog.models[0].pricing.bands[0];
    renderTable([{...catalog.models[0], pricing: {...catalog.models[0].pricing, bands: [base, {...base, is_base: false}]}}]);

    expect(screen.getByText("Additional pricing bands available")).toBeInTheDocument();
  });

  it("puts a release-year sub-heading row before that year's older models", () => {
    const [first, second] = catalog.models;
    renderTable([first], [{year: "2025", models: [second]}]);

    const heading = screen.getByRole("columnheader", {name: "2025"});
    expect(heading).toHaveAttribute("colSpan", "10");
    const rows = screen.getAllByRole("row");
    const headingIndex = rows.indexOf(heading.closest("tr")!);
    expect(rows[headingIndex - 1]).toContainElement(screen.getByRole("button", {name: `View details for ${first.display_name}`}));
    expect(rows[headingIndex + 1]).toContainElement(screen.getByRole("button", {name: `View details for ${second.display_name}`}));
  });
});
