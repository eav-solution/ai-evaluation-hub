import {describe, expect, it} from "vitest";

import {errorDetail} from "@/lib/api";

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
