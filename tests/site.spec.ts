import { test, expect } from '@playwright/test';

const BASE = (process.env.PAGE_URL || 'https://maugx3.github.io/ai-tools').replace(/\/+$/, '');

test.describe('AI Tools site', () => {
    test('home page loads', async ({ page }) => {
        await page.goto(BASE + '/');
        await expect(page).toHaveTitle(/AI Tools Collection/i);
        await expect(page.locator('h1')).toBeVisible();
    });

    test('navigation to collection pages works', async ({ page }) => {
        await page.goto(BASE + '/');

        // Test Prompts navigation
        const promptsLink = page.locator('a', { hasText: 'Prompts' }).first();
        await promptsLink.click();
        await expect(page).toHaveURL(/\/prompts\//);
        await expect(page.locator('h1', { hasText: 'Prompts Collection' })).toBeVisible();

        // Go back to home
        await page.goto(BASE + '/');

        // Test Instructions navigation
        const instructionsLink = page.locator('a', { hasText: 'Instructions' }).first();
        await instructionsLink.click();
        await expect(page).toHaveURL(/\/instructions\//);
        await expect(page.locator('h1', { hasText: 'Instructions Collection' })).toBeVisible();

        // Go back to home
        await page.goto(BASE + '/');

        // Test Modes navigation
        const modesLink = page.locator('a', { hasText: 'Modes' }).first();
        await modesLink.click();
        await expect(page).toHaveURL(/\/modes\//);
        await expect(page.locator('h1', { hasText: 'Modes Collection' })).toBeVisible();

        // Go back to home
        await page.goto(BASE + '/');

        // Test Thoughts navigation
        const thoughtsLink = page.locator('a', { hasText: 'Thoughts' }).first();
        await thoughtsLink.click();
        await expect(page).toHaveURL(/\/thoughts\//);
        await expect(page.locator('h1', { hasText: 'Thoughts Collection' })).toBeVisible();

        // Go back to home
        await page.goto(BASE + '/');

        // Test Documentation navigation
        const docsLink = page.locator('a', { hasText: 'Documentation' }).first();
        await docsLink.click();
        await expect(page).toHaveURL(/\/docs\//);
        await expect(page.getByRole('heading', { level: 2, name: 'Documentation', exact: true })).toBeVisible();
    });

    test('individual collection items are accessible', async ({ page }) => {
        const items = [
            {
                collection: '/prompts/',
                slug: 'code-review-assistant',
                title: 'Code Review Assistant',
                heading: 'Review Focus Areas',
            },
            {
                collection: '/instructions/',
                slug: 'performance-python-instructions',
                title: 'Performance Python.instructions',
                heading: 'General Instructions for Python Performance',
            },
            {
                collection: '/modes/',
                slug: 'research-assistant',
                title: 'Research Assistant Mode',
                heading: 'Mode Configuration',
            },
        ];

        const main = page.getByRole('main');
        for (const { collection, slug, title, heading } of items) {
            await page.goto(BASE + collection);
            // Items can appear in both the category list and the full collection.
            await main.getByRole('link', { name: title, exact: true }).first().click();
            await expect(page).toHaveURL(BASE + collection + slug + '/');
            await expect(page).toHaveTitle(title + ' | AI Tools Collection');
            await expect(main.getByRole('heading', { level: 2, name: heading, exact: true })).toBeVisible();
        }
    });

    test('all collection pages have proper structure', async ({ page }) => {
        const collections = [
            { url: '/prompts/', heading: 'Prompts Collection' },
            { url: '/instructions/', heading: 'Instructions Collection' },
            { url: '/modes/', heading: 'Modes Collection' },
            { url: '/thoughts/', heading: 'Thoughts Collection' }
        ];

        for (const collection of collections) {
            await page.goto(BASE + collection.url);
            await expect(page.locator('h1', { hasText: collection.heading })).toBeVisible();

            // Check for category sections
            await expect(page.locator('h2, h3').first()).toBeVisible();

            // Check for "All" section or table
            const allSection = page.locator('h2', { hasText: /All/ });
            if (await allSection.count() > 0) {
                await expect(allSection).toBeVisible();
            }
        }
    });
});
