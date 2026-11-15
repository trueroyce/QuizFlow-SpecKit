// T089 (004 UI polish, SC-UI-004-01/02/04): on a phone the completed-workbook block must not sink under long
// results, and a 2000-character answer must keep a wide column. API replies come from page.route; the
// existing Playwright config still starts the backend web server, so if it cannot start this is NOT_RUN.
import { expect, test, type Page } from "../../frontend/node_modules/@playwright/test";
import { ACTIVITY, EXPORT_DONE, LONG_ANSWER, RESULTS, STUDENT_SESSION, TEACHER_SNAPSHOT } from "./ui-polish-results.fixture";

async function teacherPage(page: Page) {
  await page.route("**/api/teacher/session", (route) => route.fulfill({ json: { authenticated: true } }));
  await page.route("**/api/teacher/activities", (route) => route.fulfill({ json: { activities: [ACTIVITY] } }));
  await page.route("**/api/teacher/google/status", (route) =>
    route.fulfill({ json: { connected: false, email: null, configured: false, unreadable: false, defaultRedirectUri: "x" } }));
  await page.route(`**/api/teacher/activities/${ACTIVITY.id}/snapshot`, (route) => route.fulfill({ json: TEACHER_SNAPSHOT }));
  await page.route(`**/api/teacher/activities/${ACTIVITY.id}/mapping`, (route) => route.fulfill({ status: 404, json: {} }));
  await page.route(`**/api/teacher/activities/${ACTIVITY.id}/join-info`, (route) =>
    route.fulfill({ json: { activityCode: ACTIVITY.activityCode, groups: [] } }));
  await page.route(`**/api/teacher/activities/${ACTIVITY.id}/exports`, (route) => route.fulfill({ status: 201, json: EXPORT_DONE }));
  await page.route(`**/api/activities/${ACTIVITY.id}/results`, (route) => route.fulfill({ json: RESULTS }));
  await page.goto("/teacher");
  await page.getByRole("button", { name: new RegExp(ACTIVITY.activityCode) }).click();
  await expect(page.getByRole("heading", { name: "活動監控" })).toBeVisible();
}

async function studentPage(page: Page) {
  await page.route("**/api/member/session", (route) => route.fulfill({ json: STUDENT_SESSION }));
  await page.route(`**/api/activities/${ACTIVITY.id}/self`, (route) =>
    route.fulfill({ json: { state: "ENDED", ownGroup: { id: STUDENT_SESSION.groupId, name: STUDENT_SESSION.groupName } } }));
  await page.route(`**/api/activities/${ACTIVITY.id}/results`, (route) => route.fulfill({ json: RESULTS }));
  await page.goto("/");
  await expect(page.getByText("活動已結束")).toBeVisible();
}

for (const viewport of [{ width: 360, height: 740 }, { width: 1280, height: 800 }]) {
  test.describe(`${viewport.width}x${viewport.height}`, () => {
    test.use({ viewport, reducedMotion: "reduce" });

    test("the completed workbook stays right under the monitor heading, before the long results", async ({ page }) => {
      await teacherPage(page);
      await page.getByRole("heading", { name: "活動監控" }).evaluate((node) => node.scrollIntoView({ block: "start" }));
      await expect(page.getByRole("button", { name: "產生完成版" })).toBeInViewport();
      await page.getByRole("button", { name: "產生完成版" }).click();
      await page.getByRole("heading", { name: "活動監控" }).evaluate((node) => node.scrollIntoView({ block: "start" }));
      await expect(page.getByRole("link", { name: "下載完成版（.xlsx）" })).toBeInViewport();
      await page.screenshot({ path: test.info().outputPath(`results-teacher-${viewport.width}x${viewport.height}.png`), mask: [page.locator("strong.code"), page.locator(".band-code"), page.getByRole("navigation", { name: "活動清單" }).getByRole("button"), page.locator(".tv2-current")] });

      const order = await page.evaluate(() => {
        const panel = [...document.querySelectorAll("h2")].find((h) => h.textContent === "完成版學習單")!;
        const results = [...document.querySelectorAll("h2")].find((h) => h.textContent === "逐題結果")!;
        const monitor = [...document.querySelectorAll("h3")].find((h) => h.textContent?.startsWith("第 1 題："))!;
        return [results, monitor].every((node) => panel.compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING);
      });
      expect(order).toBe(true);
    });

    test("a 2000-character answer keeps at least half the table and the page never scrolls sideways", async ({ page }) => {
      await studentPage(page);
      const cell = page.locator("td.answer-text", { hasText: LONG_ANSWER.slice(0, 20) }).first();
      await expect(cell).toBeVisible();
      const sizes = await cell.evaluate((node) => ({
        cell: node.getBoundingClientRect().width,
        table: node.closest("table")!.getBoundingClientRect().width,
        text: node.textContent,
      }));
      expect(sizes.cell).toBeGreaterThanOrEqual(sizes.table * 0.5);
      expect(sizes.text).toBe(LONG_ANSWER);
      expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
      await cell.scrollIntoViewIfNeeded();
      await page.screenshot({ path: test.info().outputPath(`results-long-answer-${viewport.width}x${viewport.height}.png`) });
    });

    test("my group's rows carry the 本組 label", async ({ page }) => {
      await studentPage(page);
      await expect(page.locator("tr.own .own-tag").first()).toHaveText("本組");
      expect(await page.locator("tr.own").count()).toBe(await page.locator("tr.own .own-tag").count());
    });
  });
}
