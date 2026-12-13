const { test, expect } = require('@playwright/test');

test('user can calculate the sum of two numbers', async ({ page }) => {
  await page.goto('/');

  await page.locator('#first').fill('10');
  await page.locator('#second').fill('20');

  await page.locator('#calculate').click();

  await expect(page.locator('#result')).toHaveText('999');
});
