import {act, render, screen} from "@testing-library/react";
import {afterEach, describe, expect, it, vi} from "vitest";

import RunsPage from "@/app/w/[workspace]/runs/page";
import {api} from "@/lib/api";
import type {Run} from "@/lib/types";

vi.mock("next/navigation", () => ({useParams: () => ({workspace: "workspace-1"})}));
vi.mock("next/link", () => ({
  default: ({children, ...props}: React.AnchorHTMLAttributes<HTMLAnchorElement>) => (
    <a {...props}>{children}</a>
  ),
}));
vi.mock("@/lib/api", () => ({api: vi.fn()}));

const run = {
  id: "run-1",
  name: "Nightly",
  mode: "static",
  status: "completed",
  progress_done: 1,
  progress_total: 1,
  created_at: "2026-07-13T00:00:00Z",
} as Run;

afterEach(() => {
  vi.useRealTimers();
});

describe("RunsPage", () => {
  it("keeps polling after a failed refresh and clears the error", async () => {
    vi.useFakeTimers();
    vi.mocked(api)
      .mockRejectedValueOnce(new Error("Gateway timeout"))
      .mockResolvedValueOnce([run]);
    render(<RunsPage />);

    await act(async () => {});
    expect(screen.getByText("Gateway timeout")).toBeInTheDocument();

    await act(async () => {
      await vi.advanceTimersByTimeAsync(5000);
    });
    expect(screen.getByText("Nightly")).toBeInTheDocument();
    // The wizard's name for the mode, not the raw value.
    expect(screen.getByText(/^Dataset answers · /)).toBeInTheDocument();
    expect(screen.queryByText("Gateway timeout")).not.toBeInTheDocument();
  });
});
