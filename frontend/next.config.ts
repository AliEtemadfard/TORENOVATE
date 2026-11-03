import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,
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

