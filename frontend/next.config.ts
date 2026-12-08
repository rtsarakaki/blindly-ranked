import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async redirects() {
    return [
      {
        source: "/atletas-olimpicas",
        destination: "/atletas-olimpicos",
        permanent: true,
      },
      {
        source: "/atrizes",
        destination: "/atores",
        permanent: true,
      },
    ];
  },
};

export default nextConfig;
