// T085 (003 UI polish, SC-UI-003-07): a fifty-question list must not push the answer card off the first screen.
// The student API is answered with page.route, so no teacher flow is needed. The existing Playwright
// config still starts the backend web server; if it cannot start, this file is recorded as NOT_RUN.
import { expect, test, type Page } from "../../frontend/node_modules/@playwright/test";
import { ACTIVE_SNAPSHOT, LAST, SESSION } from "./ui-polish-50q.fixture";
import { FOCUS_RGB, walk } from "./ui-polish-keyboard";

async function openStudentPage(page: Page) {
  await page.route("**/api/member/session", (route) => route.fulfill({ json: SESSION }));
  await page.route(`**/api/activities/${SESSION.activityId}/self`, (route) => route.fulfill({ json: ACTIVE_SNAPSHOT }));
  await page.goto("/");
  await expect(page.getByRole("navigation", { name: "題目清單" })).toBeVisible();
}

for (const viewport of [{ width: 360, height: 740 }, { width: 1280, height: 800 }]) {
  test.describe(`${viewport.width}x${viewport.height}`, () => {
    test.use({ viewport });

    test("the question list stays within 40% of the screen and scrolls inside itself", async ({ page }) => {
      await openStudentPage(page);
      const list = page.getByRole("navigation", { name: "題目清單" });
      const size = await list.evaluate((node) => ({ height: node.getBoundingClientRect().height, scroll: node.scrollHeight, client: node.clientHeight }));
      expect(size.height).toBeLessThanOrEqual(viewport.height * 0.4 + 1);
      expect(size.scroll).toBeGreaterThan(size.client);
    });

    test("the last question's send button is on the first screen without scrolling the page", async ({ page }) => {
      await openStudentPage(page);
      const last = page.getByRole("button", { name: `第 ${LAST.displayNumber} 題` });
      await last.evaluate((node) => node.scrollIntoView({ block: "nearest" }));
      expect(await page.evaluate(() => window.scrollY)).toBe(0);
      await last.click();
      await expect(page.getByRole("button", { name: "送出答案" })).toBeInViewport();
      expect(await page.evaluate(() => window.scrollY)).toBe(0);
      expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
      await page.screenshot({ path: test.info().outputPath(`50q-${viewport.width}x${viewport.height}.png`) });
    });

    test("[003 T083] keyboard only: every stop shows the focus colour, in reading order, including the current question", async ({ page }) => {
      await openStudentPage(page);
      await page.getByRole("button", { name: "第 2 題" }).click(); // makes question 2 the "current" one
      const stops = await walk(page, 70);
      expect(stops.length).toBeGreaterThan(50); // 51 numbers, the answer box, the send button, leave
      for (const stop of stops) {
        expect(stop, stop.label).toMatchObject({ focusVisible: true, outline: "solid 3px", outlineColor: FOCUS_RGB });
      }
      expect(stops.some((stop) => stop.label.includes("送出答案"))).toBe(true);
      if (viewport.width === 360) await page.screenshot({ path: test.info().outputPath("keyboard-student-360x740.png") });
    });

    test("a group question's card starts on the first screen", async ({ page }) => {
      await openStudentPage(page);
      await page.getByRole("button", { name: "第 1 題" }).click();
      const card = page.getByRole("heading", { name: "第 1 題" }).locator("xpath=ancestor::section[1]");
      const box = await card.boundingBox();
      expect(box).not.toBeNull();
      expect(box!.y).toBeLessThan(viewport.height);
    });
  });
}
