import { defineConfig } from "@playwright/test"

const work = process.env.ASCENT_LIVE_DIR
if (!work) throw new Error("Use npm run test:live to create the isolated database.")

const baseURL = "http://127.0.0.1:5195"
const api = "http://127.0.0.1:8095"

export default defineConfig({
  testDir: "./live",
  outputDir: work + "/results",
  preserveOutput: "never",
  reporter: [["list", { printSteps: true }]],
  forbidOnly: true,
  timeout: 60_000,
  expect: { timeout: 10_000 },
  use: {
    baseURL,
    channel: process.env.PLAYWRIGHT_CHANNEL || undefined,
    actionTimeout: 10_000,
    navigationTimeout: 15_000,
    // Request headers and multipart bodies must stay out of CI artifacts.
    trace: "off",
    screenshot: "off",
    video: "off",
  },
  webServer: [
    {
      name: "FastAPI",
      cwd: work,
      command: "python -m uvicorn app.main:app --host 127.0.0.1 --port 8095 --no-access-log",
      env: { FRONTEND_URL: baseURL, BACKEND_URL: api, CORS_ORIGINS: baseURL },
      url: api + "/api/jobs?limit=1",
      timeout: 30_000,
      reuseExistingServer: false,
      gracefulShutdown: { signal: "SIGTERM", timeout: 5000 },
    },
    {
      name: "Vite",
      command: "npm run dev -- --host 127.0.0.1 --port 5195 --strictPort",
      env: { VITE_API_URL: api + "/api", VITE_SUPPORT_EMAIL: "" },
      url: baseURL,
      timeout: 30_000,
      reuseExistingServer: false,
    },
  ],
})
