import { expect, test } from '@playwright/test';

test('paste resume, submit, and view marked-up proof report', async ({ page }) => {
  await page.route('**/api/analyze', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        summary: 'Strong backend foundation with clear API ownership.',
        ats_score: 84,
        ats_score_note: 'Structured sections with core backend keywords matched.',
        strengths: ['FastAPI and PostgreSQL experience'],
        gaps: ['No automated test metrics listed'],
        suggestions: [
          {
            priority: 'high',
            title: 'Quantify test coverage',
            detail: 'Add pytest coverage and CI pipeline details.',
          },
        ],
        matched_skills: ['Python', 'FastAPI'],
        missing_skills: ['pytest'],
      }),
    });
  });

  await page.goto('/analyze');
  await page.getByRole('tab', { name: 'Paste Text' }).click();
  await page.getByLabel('Resume text').fill('Anirban Das - Python and FastAPI developer.');
  await page.getByLabel('Job description').fill('Looking for Python, FastAPI, and pytest.');
  await page.getByRole('button', { name: 'Run Editorial Review' }).click();

  await expect(page.getByText('Editorial Review Report')).toBeVisible();
  await expect(page.getByText('84')).toBeVisible();
  await expect(page.getByText('FastAPI and PostgreSQL experience')).toBeVisible();
  await expect(page.getByText('Quantify test coverage')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Download Markdown' })).toBeVisible();
});
