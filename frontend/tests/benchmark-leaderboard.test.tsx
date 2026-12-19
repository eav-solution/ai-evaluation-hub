import {render, screen, within} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {describe, expect, it, vi} from "vitest";

import {
  BenchmarkLeaderboard,
  TierBadge,
  type LeaderboardEntry,
  type LeaderboardRow,
} from "@/components/BenchmarkLeaderboard";
import type {BenchmarkDefinition} from "@/lib/model-benchmarks";
import {catalog} from "./model-benchmark-fixture";

const base = catalog.benchmarks[0];

function bench(id: string, category: BenchmarkDefinition["category"], extra: Partial<BenchmarkDefinition> = {}): BenchmarkDefinition {
  return {...base, id, display_name: `Bench ${id}`, category, unit: "%", direction: "higher_is_better", archived_at: null, ...extra};
}

function rows(count: number, onSelectScore = vi.fn()): LeaderboardRow[] {
  return Array.from({length: count}, (_, i) => ({
    key: `m${i}`,
    name: `Model ${i}`,
    rank: i + 1,
    label: `Model ${i}`,
    value: 68 - i,
    unit: "%",
    barPercent: 25,
    scoreAriaLabel: `View score for Model ${i}`,
    onSelectScore,
  }));
}

function renderBoard(entries: LeaderboardEntry[], onOpenInfo = vi.fn()) {
  render(<BenchmarkLeaderboard entries={entries} onOpenInfo={onOpenInfo} />);
  return onOpenInfo;
}

describe("BenchmarkLeaderboard", () => {
  it("renders category sections in catalog order with counts", () => {
    renderBoard([
      {benchmark: bench("a", "reasoning"), rows: rows(1)},
      {benchmark: bench("b", "coding"), rows: rows(1)},
      {benchmark: bench("c", "coding"), rows: rows(1)},
    ]);
    const headings = screen.getAllByRole("heading", {level: 2}).map((h) => h.textContent);
    expect(headings).toEqual(["Coding · 2", "Reasoning · 1"]);
    expect(screen.getAllByRole("region")).toHaveLength(2);
  });

  it("shows card heading, subline and info button", async () => {
    const benchmark = bench("a", "coding", {direction: "lower_is_better"});
    const onOpenInfo = renderBoard([{benchmark, rows: rows(1)}]);
    expect(screen.getByRole("heading", {level: 3, name: "Bench a"})).toBeInTheDocument();
    expect(screen.getByText("% · lower is better")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", {name: "About Bench a"}));
    expect(onOpenInfo).toHaveBeenCalledWith(benchmark);
  });

  it("collapses to top 5 and expands", async () => {
    renderBoard([{benchmark: bench("a", "coding"), rows: rows(7)}]);
    expect(screen.getAllByRole("listitem")).toHaveLength(5);
    const toggle = screen.getByRole("button", {name: "Show all 7"});
    expect(toggle).toHaveAttribute("aria-expanded", "false");
    await userEvent.click(toggle);
    expect(screen.getAllByRole("listitem")).toHaveLength(7);
    const less = screen.getByRole("button", {name: "Show less"});
    expect(less).toHaveAttribute("aria-expanded", "true");
    expect(less).toHaveAttribute("aria-controls", screen.getByRole("list").id);
  });

  it("has no toggle for 5 rows and an empty message for 0", () => {
    renderBoard([
      {benchmark: bench("a", "coding"), rows: rows(5)},
      {benchmark: bench("b", "coding"), rows: []},
    ]);
    expect(screen.queryByRole("button", {name: /Show all/})).not.toBeInTheDocument();
    expect(screen.getByText("No scores match these filters")).toBeInTheDocument();
  });

  it("renders rank, score button, and bar", async () => {
    const onSelectScore = vi.fn();
    renderBoard([{benchmark: bench("a", "coding"), rows: rows(1, onSelectScore)}]);
    const item = screen.getByRole("listitem");
    expect(within(item).getByText("1")).toBeInTheDocument();
    const score = within(item).getByRole("button", {name: "View score for Model 0"});
    expect(score).toHaveTextContent("68 %");
    await userEvent.click(score);
    expect(onSelectScore).toHaveBeenCalled();
    const bar = item.querySelector("[aria-hidden='true']") as HTMLElement;
    expect(bar.style.width).toBe("25%");
  });

  it("shows every score in a card at the most decimals any of them recorded", () => {
    const [a, b] = rows(2);
    renderBoard([{benchmark: bench("a", "coding"), rows: [{...a, value: 89.1}, {...b, value: 88.95}]}]);
    expect(screen.getByRole("button", {name: "View score for Model 0"})).toHaveTextContent("89.10 %");
    expect(screen.getByRole("button", {name: "View score for Model 1"})).toHaveTextContent("88.95 %");
  });

  it("leaves an unranked row out of the chart", async () => {
    Object.defineProperty(HTMLDialogElement.prototype, "showModal", {
      configurable: true,
      value: vi.fn(function (this: HTMLDialogElement) {
        this.setAttribute("open", "");
      }),
    });
    const [a, b] = rows(2);
    renderBoard([{benchmark: bench("a", "coding"), rows: [a, {...b, rank: null}]}]);
    expect(within(screen.getAllByRole("listitem")[1]).getByText("Not ranked")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", {name: "Chart Bench a"}));
    expect(within(screen.getByRole("dialog", {name: "Bench a"})).getByText(/^1 shown/)).toBeInTheDocument();
  });

  it("marks archived benchmarks", () => {
    renderBoard([{benchmark: bench("a", "coding", {archived_at: "2026-01-01"}), rows: rows(1)}]);
    expect(screen.getByText("Archived")).toBeInTheDocument();
  });
});

describe("TierBadge", () => {
  it("exposes the full tier name", () => {
    render(<TierBadge tier="mid_range" />);
    expect(screen.getByText("Mid-range")).toBeInTheDocument();
    expect(screen.getByText("M")).toBeInTheDocument();
    expect(screen.getByText("M").closest("[title]")).toBeNull();
  });
});
