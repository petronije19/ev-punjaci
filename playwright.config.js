import { defineConfig, devices } from "@playwright/test";

const runId = process.env.PLAYWRIGHT_RUN_ID ?? "manual";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: true,
  forbidOnly: true,
  retries: 0,
  workers: 2,
  outputDir: `test-results/${runId}`,
  reporter: [["list"], ["html", { open: "never", outputFolder: `playwright-report/${runId}` }]],
  use: {
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [
    { name: "racunar", use: { ...devices["Desktop Chrome"] } },
    { name: "telefon", use: { ...devices["Pixel 7"] } },
  ],
  // This is only a foreign-origin CORS probe, never a replacement for the S3 site.
  webServer: {
    command: "node e2e/origin-server.js",
    url: "http://127.0.0.1:8099",
    reuseExistingServer: false,
  },
});
