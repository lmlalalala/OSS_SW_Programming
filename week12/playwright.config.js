const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './e2e',

  use: {
    browserName: 'chromium',
    baseURL: 'http://localhost:3000',
    screenshot: 'only-on-failure'
  },

  outputDir: 'test-results',

  webServer: {
    command: 'node server.js',
    url: 'http://localhost:3000',
    reuseExistingServer: false
  }
});
