import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  allowedDevOrigins: [
    "pseudooriental-superexpressive-jamari.ngrok-free.dev",
    "*.ngrok-free.dev",
  ],

  async rewrites() {
    return [
      // WebSocket proxy to FastAPI
      { source: "/ws", destination: "http://127.0.0.1:8000/ws" },
    ];
  },
};

export default nextConfig;
