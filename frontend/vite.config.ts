import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  // The backend only allows requests from port 5173, so never switch ports
  server: { port: 5173, strictPort: true },
});
