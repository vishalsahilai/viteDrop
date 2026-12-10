import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  workers: 2,
  use: {
    browserName: "chromium",
    launchOptions: {
      executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,
    },
  },
  webServer: [
    {
      command: "npm start",
      env: { PORT: "3010", HOSTNAME: "127.0.0.1" },
      url: "http://127.0.0.1:3010",
      timeout: 60000,
    },
    {
      command: "next dev --hostname 127.0.0.1 --port 3011",
      env: { VITAFLOW_LAYOUT_PREVIEW: "1" },
      url: "http://127.0.0.1:3011",
      timeout: 60000,
    },
  ],
});
