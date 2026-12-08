import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
      },
    },
  },
  experimental: {
    // Let the CSS loader run without a loopback socket where Next.js supports it.
    turbopackPluginRuntimeStrategy: "workerThreads",
    useTypeScriptCli: false,
  },
};

export default nextConfig;
