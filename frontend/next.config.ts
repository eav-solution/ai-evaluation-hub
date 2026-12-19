import type { NextConfig } from "next";

const apiOrigin = process.env.API_INTERNAL_URL ?? "http://localhost:8000";

const nextConfig: NextConfig = {
  output: "standalone",
  // Cho phép HMR (webpack-hmr) + next/font dev hoạt động khi truy cập
  // qua tailnet hostname / LAN IP thay vì localhost (Next 15+ chặn cross-origin dev resource)
  allowedDevOrigins: ["lkt-server.tailad377d.ts.net", "192.168.1.40"],
  experimental: {
    // The /api rewrite buffers request bodies and cuts them at 10 MB by default.
    // Cover the backend's largest upload (50 MiB datasets) plus multipart overhead.
    proxyClientMaxBodySize: "51mb",
  },
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: `${apiOrigin}/api/:path*`,
      },
    ];
  },
};

export default nextConfig;
