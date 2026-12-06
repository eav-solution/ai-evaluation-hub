import {render, screen} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {beforeEach, describe, expect, it, vi} from "vitest";
import {ModelBenchmarkTabs} from "@/components/ModelBenchmarkTabs";

let search = "";
const replace = vi.fn();

vi.mock("next/navigation", () => ({
  usePathname: () => "/w/acme/model-benchmarks",
  useRouter: () => ({replace}),
  useSearchParams: () => new URLSearchParams(search),
}));
vi.mock("@/components/ModelBenchmarkCatalog", () => ({ModelBenchmarkCatalog: () => <div>public-catalog</div>}));
vi.mock("@/components/PrivateBenchmarkCatalog", () => ({PrivateBenchmarkCatalog: () => <div>private-catalog</div>}));

describe("ModelBenchmarkTabs", () => {
  beforeEach(() => {
    search = "";
    replace.mockClear();
  });

  it("defaults to Public inside a tablist of two tabs", () => {
    render(<ModelBenchmarkTabs />);
    expect(screen.getByRole("tablist")).toBeInTheDocument();
    expect(screen.getAllByRole("tab")).toHaveLength(2);
    expect(screen.getByRole("tab", {name: "Public"})).toHaveAttribute("aria-selected", "true");
    expect(screen.getByText("Provider-reported evidence")).toBeInTheDocument();
    expect(screen.getByText("Compare one public benchmark at a time, with source and setup details.")).toBeInTheDocument();
    expect(screen.getByText("public-catalog")).toBeInTheDocument();
    expect(screen.getByRole("heading", {name: "Model benchmarks"})).toBeInTheDocument();
  });

  it("shows Private for ?tab=private", () => {
    search = "tab=private";
    render(<ModelBenchmarkTabs />);
    expect(screen.getByRole("tab", {name: "Private"})).toHaveAttribute("aria-selected", "true");
    expect(screen.getByText("Owner-run evidence")).toBeInTheDocument();
    expect(screen.getByText("Your own runs of the same benchmarks, by configuration.")).toBeInTheDocument();
    expect(screen.getByText("private-catalog")).toBeInTheDocument();
  });

  it("treats unknown tab values as Public", () => {
    search = "tab=foo";
    render(<ModelBenchmarkTabs />);
    expect(screen.getByRole("tab", {name: "Public"})).toHaveAttribute("aria-selected", "true");
    expect(screen.getByText("public-catalog")).toBeInTheDocument();
  });

  it("writes the tab to the URL", async () => {
    render(<ModelBenchmarkTabs />);
    await userEvent.click(screen.getByRole("tab", {name: "Private"}));
    expect(replace).toHaveBeenCalledWith("/w/acme/model-benchmarks?tab=private");
    search = "tab=private";
    render(<ModelBenchmarkTabs />);
    await userEvent.click(screen.getAllByRole("tab", {name: "Public"})[1]);
    expect(replace).toHaveBeenCalledWith("/w/acme/model-benchmarks");
  });
});
