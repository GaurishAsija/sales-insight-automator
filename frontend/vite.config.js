import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Vite dev-server configuration for the React frontend container and local runs.
export default defineConfig({
  plugins: [react()],
  server: {
    host: "0.0.0.0",
    port: 3000,
  },
});
