// Signal (號誌) T098/T109: the same synthetic states captured before and after the redesign, in colour and in
// a real browser greyscale render (CSS filter). Only screenshots and "page is loaded" checks, so it also runs on
// the old UI. Output: <repo>/test-results/signal/<phase>/ (git-ignored, outside Playwright's outputDir).
// The phase is fixed once when this file loads: "before" if that folder does not exist yet, otherwise "after".
// An existing "before" folder is never written again.
import { existsSync, mkdirSync } from "node:fs";
import path from "node:path";
import type { Page } from "../../frontend/node_modules/@playwright/test";
import { REPO, expect, test } from "./fixtures";
import { ACTIVE_ID, ACTIVITIES, ENDED_ID, WAITING_ID, routeStudent, routeTeacher, sensitive } from "./signal.fixture";

const ROOT = path.join(REPO, "test-results", "signal");
const PHASE = existsSync(path.join(ROOT, "before")) ? "after" : "before";
const OUT = path.join(ROOT, PHASE);

async function capture(page: Page, name: string) {
  mkdirSync(OUT, { recursive: true });
  await page.screenshot({ path: path.join(OUT, `${name}.png`), mask: sensitive(page) });
  await page.addStyleTag({ content: "html { filter: grayscale(1) !important; }" });
  await page.screenshot({ path: path.join(OUT, `${name}-gray.png`), mask: sensitive(page) });
}

async function openTeacher(page: Page, activityId: string) {
  await routeTeacher(page);
  await page.goto("/teacher");
  const code = ACTIVITIES.find((a) => a.id === activityId)!.activityCode;
  await page.getByRole("button", { name: new RegExp(code) }).click();
  await expect(page.getByRole("heading", { name: "加入資訊" })).toBeVisible();
}

test.describe("signal screenshots", () => {
  test.use({ reducedMotion: "reduce" });

  test("teacher 1920x1080 waiting, mapping confirmed", async ({ page }) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await openTeacher(page, WAITING_ID);
    await expect(page.getByRole("button", { name: "開始活動" })).toBeAttached();
    await page.evaluate(() => window.scrollTo(0, 0));
    await capture(page, "teacher-1920x1080-waiting");
  });

  test("teacher 1920x1080 answering", async ({ page }) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await openTeacher(page, ACTIVE_ID);
    await expect(page.getByText(/活動階段：進行中/)).toBeAttached();
    await page.evaluate(() => window.scrollTo(0, 0));
    await capture(page, "teacher-1920x1080-answering");
  });

  test("results 1280x800 ended, skip pressed, results heading at the top", async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 800 });
    await openTeacher(page, ENDED_ID);
    const skip = page.getByRole("button", { name: "略過動畫，直接看全部結果" });
    if (await skip.isVisible().catch(() => false)) await skip.click();
    const heading = page.getByRole("heading", { name: "逐題結果" });
    await expect(heading).toBeAttached();
    await heading.evaluate((node) => node.scrollIntoView({ block: "start" }));
    await capture(page, "results-1280x800-ended");
  });

  test("student 320x640 question 3 can be answered", async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await routeStudent(page);
    await page.goto("/");
    await page.getByRole("button", { name: /^第 3 題/ }).click();
    await expect(page.getByLabel("小題 （1） 的答案")).toBeVisible();
    await page.getByLabel("小題 （1） 的答案").fill("合成答案：第一小題");
    await capture(page, "student-320x640-q3-open");
  });

  test("student 320x640 question 3 already submitted by the group", async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await routeStudent(page, { submitted: { requestId: "teammate-3", answers: [{ partId: "p3-1", text: "甲" }, { partId: "p3-2", text: "乙" }, { partId: "p3-3", text: "丙" }] } });
    await page.goto("/");
    await page.getByRole("button", { name: /^第 3 題/ }).click();
    await expect(page.getByText("本組已提交")).toBeVisible();
    await capture(page, "student-320x640-q3-locked");
  });
});
