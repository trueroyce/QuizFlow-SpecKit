// T-nav diagnosis (003 教師端導覽增量): the same synthetic teacher states at five widths. Each test saves a
// viewport screenshot (what the teacher sees without scrolling) and a full-page one, and records whether the
// activity switcher, the step list and a way back to the previous step are reachable without scrolling.
// Screenshots and measurements only, so it runs on the old and the new UI. Output goes to
// <repo>/test-results/teacher-nav/<phase>/ (git-ignored): "before" if that folder does not exist yet,
// otherwise "after". An existing "before" folder is never written again.
import { appendFileSync, existsSync, mkdirSync } from "node:fs";
import path from "node:path";
import type { Page } from "../../frontend/node_modules/@playwright/test";
import { REPO, expect, test } from "./fixtures";
import { ACTIVITY_CODE, type ClassState, freshState, importedState, masks, routeTeacherV2 } from "./teacher-v2.fixture";

const ROOT = path.join(REPO, "test-results", "teacher-nav");
const PHASE = existsSync(path.join(ROOT, "before")) ? "after" : "before";
const OUT = path.join(ROOT, PHASE);
const WIDTHS = [
  { width: 1440, height: 900 },
  { width: 1280, height: 800 },
  { width: 1024, height: 768 },
  { width: 768, height: 1024 },
  { width: 390, height: 844 },
];

function confirmed(phase: ClassState["phase"] = "WAITING") {
  const state = importedState({ phase });
  state.mapping!.questions[6].parts[1].overwriteConfirmed = true;
  state.mapping!.status = phase === "WAITING" ? "CONFIRMED" : "FROZEN";
  state.mapping!.revision = 2;
  return state;
}

/** Is a visible element of this locator inside the first screen (no scrolling)? */
async function firstScreen(page: Page, selector: string) {
  return page.evaluate((css) => {
    const nodes = Array.from(document.querySelectorAll(css)) as HTMLElement[];
    return nodes.some((node) => {
      const box = node.getBoundingClientRect();
      const style = getComputedStyle(node);
      return box.width > 0 && box.height > 0 && style.visibility !== "hidden" && box.top >= 0 && box.top < window.innerHeight;
    });
  }, selector);
}

const STATES: [string, () => ClassState, boolean, ((page: Page) => Promise<void>)?][] = [
  ["1-create", () => freshState(), false],
  ["2-import", () => freshState(), true],
  ["3-mapping", () => importedState(), true],
  ["4-waiting", () => confirmed(), true],
  ["5-monitor", () => confirmed("ACTIVE"), true],
  ["6-end", () => confirmed("ACTIVE"), true, async (page) => {
    await page.getByRole("button", { name: "結束活動" }).click();
  }],
  ["7-results", () => confirmed("ENDED"), true, async (page) => {
    const skip = page.getByRole("button", { name: "略過動畫，直接看全部結果" });
    if (await skip.isVisible().catch(() => false)) await skip.click();
  }],
];

for (const viewport of WIDTHS) {
  const size = `${viewport.width}x${viewport.height}`;
  test.describe(`teacher nav ${size}`, () => {
    test.use({ viewport, reducedMotion: "reduce" });
    for (const [name, make, pick, after] of STATES) {
      test(`${name}`, async ({ page }) => {
        await routeTeacherV2(page, make());
        await page.goto("/teacher");
        await expect(page.getByRole("heading", { name: /QuizFlow 教師端/ })).toBeVisible();
        if (pick) {
          await page.getByRole("navigation", { name: "活動清單" }).getByRole("button", { name: new RegExp(ACTIVITY_CODE) }).first().click();
          await page.waitForTimeout(400);
        }
        if (after) await after(page);
        await page.waitForTimeout(200);
        await page.evaluate(() => window.scrollTo(0, 0));
        mkdirSync(OUT, { recursive: true });
        await page.screenshot({ path: path.join(OUT, `${name}-${size}-screen.png`), mask: masks(page) });
        await page.screenshot({ path: path.join(OUT, `${name}-${size}-full.png`), fullPage: true, mask: masks(page) });
        appendFileSync(path.join(OUT, "nav-report.jsonl"), JSON.stringify({
          state: name,
          size,
          switcherOnFirstScreen: await firstScreen(page, "[data-nav='switch'], nav[aria-label='活動清單'] button"),
          stepsOnFirstScreen: await firstScreen(page, "ol.steps li"),
          backOnFirstScreen: await firstScreen(page, "[data-nav='back']"),
          horizontalScroll: await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1),
          pageHeight: await page.evaluate(() => document.documentElement.scrollHeight),
        }) + "\n");
      });
    }
  });
}
