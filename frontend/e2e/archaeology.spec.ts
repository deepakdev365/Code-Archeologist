import { test, expect } from '@playwright/test';

test.describe('Code Archeologist End-to-End Workflow', () => {
  test('should load application, register repository, select file, and generate grounded Archaeology report', async ({ page }) => {
    // 1. Navigate to application homepage
    await page.goto('/');

    // 2. Verify page title and header tagline
    await expect(page.locator('.brand-title')).toHaveText('CODE ARCHAEOLOGIST');
    await expect(page.locator('.brand-tagline')).toHaveText('"Understand why the code exists before you change it."');

    // 3. Load repository by clicking Load Repo
    const loadBtn = page.locator('.load-btn');
    await expect(loadBtn).toBeVisible();
    await loadBtn.click();

    // 4. Verify repository files populate in sidebar
    const fileItem = page.locator('.file-item', { hasText: 'README.md' });
    await expect(fileItem).toBeVisible({ timeout: 10000 });

    // 5. Select file
    await fileItem.click();

    // 6. Verify code inspector loads content
    await expect(page.locator('.code-filepath')).toHaveText('README.md');

    // 7. Click Investigate Code button
    const investigateBtn = page.locator('.investigate-btn');
    await expect(investigateBtn).toBeVisible();
    await investigateBtn.click();

    // 8. Verify Grounded Evidence Report displays Facts, Purpose, and Confidence badge
    await expect(page.locator('.report-title')).toBeVisible({ timeout: 10000 });
    await expect(page.locator('.confidence-badge')).toBeVisible();
    await expect(page.locator('.facts-section')).toBeVisible();
  });
});
