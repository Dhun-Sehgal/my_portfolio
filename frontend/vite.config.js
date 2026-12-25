import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwind from "@tailwindcss/vite";

const backend = "http://127.0.0.1:5000";

export default defineConfig({
  plugins: [react(), tailwind()],
  server: { proxy: { "/api": backend, "/media": backend } },
  build: { assetsInlineLimit: 0 },
});
