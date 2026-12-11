// Vite = the tool that runs (npm run dev) and builds (npm run build) the dashboard.
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Every address that starts with /api goes to the API on port 8000 (without the /api part).
// So the browser talks to one address only.
const proxy = {
  "/api": {
    target: "http://127.0.0.1:8000",
    rewrite: (path) => path.replace(/^\/api/, ""),
  },
};

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy },      // npm run dev
  preview: { port: 4173, proxy },     // npm run preview (after npm run build)
  build: { chunkSizeWarningLimit: 2000 },   // the map and chart libraries are big: no warning for that
});
