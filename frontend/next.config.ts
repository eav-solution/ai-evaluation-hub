import type { NextConfig } from "next";

const apiOrigin = process.env.API_INTERNAL_URL ?? "http://localhost:8000";

const nextConfig: NextConfig = {
  output: "standalone",
  // `next dev` blocks dev resources (HMR, fonts) for hosts other than localhost.
  // To open the dev server from another host name or LAN address, list them
  // comma-separated in ALLOWED_DEV_ORIGINS.
  allowedDevOrigins: process.env.ALLOWED_DEV_ORIGINS?.split(",").map((origin) => origin.trim()).filter(Boolean),
  experimental: {
    // The /api rewrite buffers request bodies and cuts them at 10 MB by default.
    // Cover the backend's largest upload (50 MiB datasets) plus multipart overhead.
    // Raising MAX_UPLOAD_BYTES on the backend needs this raised too.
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
