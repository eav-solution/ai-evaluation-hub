import {afterEach, describe, expect, it, vi} from "vitest";

import {download, errorDetail} from "@/lib/api";

describe("errorDetail", () => {
  it("keeps a string detail", () => {
    expect(errorDetail("Nope", 400)).toBe("Nope");
  });

  it("joins FastAPI validation items with their field path", () => {
    expect(
      errorDetail(
        [
          {loc: ["body", "metrics", 0, "threshold"], msg: "Input should be less than or equal to 1"},
          {loc: ["body"], msg: "Field required"},
        ],
        422,
      ),
    ).toBe("metrics.0.threshold: Input should be less than or equal to 1; Field required");
  });

  it("falls back to the status code", () => {
    expect(errorDetail(null, 502)).toBe("Request failed (502)");
    expect(errorDetail({unexpected: true}, 500)).toBe("Request failed (500)");
  });
});

describe("download", () => {
  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it("revokes the object URL only after the click is handled", async () => {
    vi.useFakeTimers();
    const revokeObjectURL = vi.fn();
    Object.defineProperty(URL, "createObjectURL", {configurable: true, value: () => "blob:report"});
    Object.defineProperty(URL, "revokeObjectURL", {configurable: true, value: revokeObjectURL});
    const click = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => undefined);
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ok: true, blob: () => Promise.resolve(new Blob(["x"]))}));

    await download("/api/report.html", "report.html");

    expect(click).toHaveBeenCalledOnce();
    expect(revokeObjectURL).not.toHaveBeenCalled();
    vi.runAllTimers();
    expect(revokeObjectURL).toHaveBeenCalledWith("blob:report");
    click.mockRestore();
  });

  it("fails with the server's message", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({ok: false, status: 404, json: () => Promise.resolve({detail: "Run not found"})}),
    );

    await expect(download("/api/report.html", "report.html")).rejects.toThrow(
      "Download failed: Run not found",
    );
  });
});
