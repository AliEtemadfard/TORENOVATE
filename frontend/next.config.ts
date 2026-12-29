import { execFileSync } from "node:child_process";
import type { NextConfig } from "next";

function getBuildRevision(): string {
  const git = (args: string[]) => execFileSync("git", ["--no-optional-locks", ...args], {
    cwd: __dirname,
    encoding: "utf8",
    stdio: ["ignore", "pipe", "ignore"],
  }).trim();

  try {
    const commit = git(["rev-parse", "HEAD"]);
    return git(["status", "--porcelain"]) ? `${commit}-dirty` : commit;
  } catch {
    const commit = process.env.TORENOVATE_BUILD_SHA?.trim();
    if (commit && !/^[a-f0-9]{40}$/i.test(commit)) {
      throw new Error("TORENOVATE_BUILD_SHA must be a full Git commit SHA.");
    }
    return commit?.toLowerCase() || "unknown";
  }
}

const nextConfig: NextConfig = {
  reactStrictMode: true,
  env: {
    BUILD_REVISION: getBuildRevision(),
  },
  async redirects() {
    return [
      {
        source: "/services/interior-renovation",
        destination: "/services/general-contracting",
        permanent: true,
      },
    ];
  },
};

export default nextConfig;

