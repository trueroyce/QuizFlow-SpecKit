import { randomBytes } from "node:crypto";
import { defineConfig } from "@playwright/test";

// A fresh teacher password for each run. It only exists in this process and the test server.
process.env.QUIZFLOW_E2E_TEACHER_PASSWORD ??= randomBytes(12).toString("base64url");
const PORT = 8765;

export default defineConfig({
  testDir: "../tests/e2e",
  outputDir: "test-results",
  workers: 1,
  timeout: 90_000,
  reporter: [["list"], ["junit", { outputFile: "test-results/e2e-junit.xml" }]],
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    // Uses the Chrome already installed on this computer; no browser is downloaded.
    channel: "chrome",
    headless: true,
  },
  webServer: {
    command: `uv run python scripts/run_local.py --e2e --port ${PORT}`,
    cwd: "../backend",
    url: `http://127.0.0.1:${PORT}/api/health`,
    timeout: 180_000,
    reuseExistingServer: false,
    env: { QUIZFLOW_E2E_TEACHER_PASSWORD: process.env.QUIZFLOW_E2E_TEACHER_PASSWORD, PYTHONUTF8: "1" },
  },
});
