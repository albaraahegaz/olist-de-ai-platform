import type { NextConfig } from "next";

const staticExport = process.env.STATIC_EXPORT === "1";
const rawBasePath = process.env.PAGES_BASE_PATH ?? "";
const basePath = rawBasePath === "/" ? "" : rawBasePath.replace(/\/$/, "");

const nextConfig: NextConfig = {
  ...(staticExport
    ? {
        output: "export" as const,
        trailingSlash: true,
        images: { unoptimized: true },
        basePath,
      }
    : {
        cacheComponents: true,
        partialPrefetching: true,
      }),
};

export default nextConfig;
