import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Keep tracing inside frontend/, even if a lockfile exists in the repo root.
  outputFileTracingRoot: __dirname,
};

export default nextConfig;
