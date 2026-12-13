import {describe, expect, it} from "vitest";

import nextConfig from "../next.config";

describe("next.config", () => {
  it("lets the /api proxy forward uploads up to the backend's 50 MiB limit", () => {
    const limit = String(nextConfig.experimental?.proxyClientMaxBodySize);
    const megabytes = Number(limit.replace(/mb$/i, ""));
    expect(limit).toMatch(/^\d+mb$/i);
    expect(megabytes).toBeGreaterThan(50);
  });
});
