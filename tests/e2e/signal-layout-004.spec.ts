// Signal (號誌) T105, SC-SIG-003-01 / SC-SIG-004-01/03/04: in real Chrome with synthetic data (page.route):
// the answering and ended bands sit on the first 1920x1080 screen with their actions and summary, and the results
// page shows every question's fastest group before the summary and the details, at desktop and phone widths.
import type { Page } from "../../frontend/node_modules/@playwright/test";
import { expect, test } from "./fixtures";
import { ACTIVE_ID, ACTIVITIES, ENDED_ID, LONG_ANSWER, routeStudent, routeTeacher } from "./signal.fixture";

async function openTeacher(page: Page, id: string) {
  await page.setViewportSize({ width: 1920, height: 1080 });
  await routeTeacher(page);
  await page.goto("/teacher");
  await page.getByRole("button", { name: new RegExp(ACTIVITIES.find((a) => a.id === id)!.activityCode) }).click();
}

test("[SIG-003-02] 1920x1080 answering: compact band with the end button and the summary on the first screen", async ({ page }) => {
  await openTeacher(page, ACTIVE_ID);
  const end = page.getByRole("button", { name: "結束活動" });
  await expect(end).toBeVisible();
  await page.evaluate(() => window.scrollTo(0, 0));
  const band = page.locator(".signal-band").first();
  const box = (await band.boundingBox())!;
  expect(box.height).toBeLessThanOrEqual(240);
  expect(box.height).toBeLessThanOrEqual(1080 * 0.3);
  await expect(end).toBeInViewport();
  await expect(band.getByText(/提交進度：/)).toBeInViewport();
  await expect(band.getByText(/連線：/)).toBeInViewport();
  await expect(band.getByText(/最後更新：/)).toBeInViewport();
});

test("[SIG-004-06] 1920x1080 ended: done band and the completed-workbook button on the first screen", async ({ page }) => {
  await openTeacher(page, ENDED_ID);
  const make = page.getByRole("button", { name: "產生完成版" });
  await expect(make).toBeVisible();
  await page.evaluate(() => window.scrollTo(0, 0));
  await expect(page.locator(".signal-band.signal-done").first()).toBeInViewport();
  await expect(make).toBeInViewport();
});

for (const viewport of [{ width: 1280, height: 800 }, { width: 360, height: 740 }, { width: 320, height: 640 }]) {
  test(`[SIG-004-01/05] results ${viewport.width}x${viewport.height}: fastest overview first, all on one screen`, async ({ page }) => {
    await page.setViewportSize(viewport);
    await routeStudent(page, { ended: true });
    await page.goto("/");
    const skip = page.getByRole("button", { name: "略過動畫，直接看全部結果" });
    if (await skip.isVisible().catch(() => false)) await skip.click();
    const heading = page.getByRole("heading", { name: "逐題結果" });
    await expect(heading).toBeVisible();
    await heading.evaluate((node) => node.scrollIntoView({ block: "start" }));

    const items = page.getByRole("list", { name: "每題最快有效提交" }).getByRole("listitem");
    await expect(items).toHaveCount(8);
    for (let i = 0; i < 8; i += 1) await expect(items.nth(i)).toBeInViewport();

    const order = await page.evaluate(() => {
      const overview = document.querySelector("ol.result-overview")!;
      const summary = document.querySelector('table[aria-label="參與摘要"]')!;
      const detail = document.querySelector("article")!;
      const follows = (a: Node, b: Node) => (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING) !== 0;
      return { summaryAfter: follows(overview, summary), detailAfter: follows(overview, detail) && follows(summary, detail) };
    });
    expect(order).toEqual({ summaryAfter: true, detailAfter: true });
    expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);

    const sizes = await page.evaluate((long) => {
      const cells = [...document.querySelectorAll("td.answer-text")] as HTMLElement[];
      const longCell = cells.find((cell) => cell.textContent === long)!;
      const other = cells.find((cell) => cell !== longCell)!;
      return [getComputedStyle(longCell).fontSize, getComputedStyle(other).fontSize];
    }, LONG_ANSWER);
    expect(sizes[0]).toBe(sizes[1]);
  });
}
