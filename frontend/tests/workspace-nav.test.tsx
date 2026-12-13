import {render, screen} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {beforeEach, describe, expect, it, vi} from "vitest";

import {WorkspaceNav} from "@/components/WorkspaceNav";
import {api} from "@/lib/api";

let pathname = "/w/workspace-1/datasets";
const push = vi.fn();

vi.mock("next/link", () => ({
  default: ({children, ...props}: React.AnchorHTMLAttributes<HTMLAnchorElement>) => (
    <a {...props}>{children}</a>
  ),
}));

vi.mock("next/navigation", () => ({
  usePathname: () => pathname,
  useRouter: () => ({push}),
}));

vi.mock("@/lib/api", () => ({api: vi.fn(), clearToken: vi.fn()}));

describe("WorkspaceNav", () => {
  beforeEach(() => {
    pathname = "/w/workspace-1/datasets";
    push.mockReset();
    vi.mocked(api).mockResolvedValue([
      {id: "workspace-1", name: "Default"},
      {id: "workspace-2", name: "Team B"},
    ]);
  });

  it("marks the active workspace destination as the current page", () => {
    render(<WorkspaceNav workspaceId="workspace-1" />);

    expect(screen.getByRole("link", {name: "Datasets"})).toHaveAttribute("aria-current", "page");
    expect(screen.getByRole("link", {name: "Runs"})).not.toHaveAttribute("aria-current");
  });

  it("links to Public and Private Benchmarks and marks only the open one as current", () => {
    pathname = "/w/workspace-1/private-benchmarks";
    render(<WorkspaceNav workspaceId="workspace-1" />);

    expect(screen.getByRole("link", {name: "Public Benchmarks"})).toHaveAttribute("href", "/w/workspace-1/model-benchmarks");
    expect(screen.getByRole("link", {name: "Public Benchmarks"})).not.toHaveAttribute("aria-current");
    expect(screen.getByRole("link", {name: "Private Benchmarks"})).toHaveAttribute("href", "/w/workspace-1/private-benchmarks");
    expect(screen.getByRole("link", {name: "Private Benchmarks"})).toHaveAttribute("aria-current", "page");
    expect(screen.queryByRole("link", {name: /Reasoning/})).not.toBeInTheDocument();
  });

  it("shows the active workspace and switches to the same section of another", async () => {
    const user = userEvent.setup();
    pathname = "/w/workspace-1/runs/run-9";
    render(<WorkspaceNav workspaceId="workspace-1" />);

    const switcher = await screen.findByRole("combobox", {name: "Workspace"});
    expect(switcher).toHaveDisplayValue("Default");

    await user.selectOptions(switcher, "Team B");
    expect(push).toHaveBeenCalledWith("/w/workspace-2/runs");
  });
});
