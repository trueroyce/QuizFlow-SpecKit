// Teacher v2 T114 (SC-TV2-04/06, TV2-11): DOM measurements on the synthetic classroom of teacher-v2.fixture.
// Nothing here touches the real server, Google or real data. The style baselines come from T111's before run.
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import type { Locator, Page } from "../../frontend/node_modules/@playwright/test";
import { REPO, expect, test } from "./fixtures";
import {
  ACTIVITY_CODE, RESULT_PROBES, STUDENT_PROBES, type ClassState,
  freshState, importedState, routeStudentV2, routeTeacherV2, styleProbe,
} from "./teacher-v2.fixture";

const BEFORE = path.join(REPO, "test-results", "teacher-v2", "before");

async function open(page: Page, state: ClassState, pick = true) {
  await routeTeacherV2(page, state);
  await page.goto("/teacher");
  if (pick) await page.getByRole("navigation", { name: "活動清單" }).getByRole("button", { name: new RegExp(ACTIVITY_CODE) }).click();
}

function liveState(phase: ClassState["phase"] = "ACTIVE") {
  const state = importedState({ phase });
  state.mapping!.questions[6].parts[1].overwriteConfirmed = true;
  state.mapping!.status = phase === "WAITING" ? "CONFIRMED" : "FROZEN";
  return state;
}

async function box(locator: Locator) {
  const b = await locator.boundingBox();
  expect(b, "element has a box").not.toBeNull();
  return b!;
}

/** Height in lines: element height divided by its computed line height. */
async function lines(locator: Locator) {
  return locator.evaluate((node) => {
    const s = getComputedStyle(node);
    const lh = s.lineHeight === "normal" ? parseFloat(s.fontSize) * 1.2 : parseFloat(s.lineHeight);
    return node.getBoundingClientRect().height / lh;
  });
}

async function noHorizontalScroll(page: Page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
}

async function noFloatingTeacherElements(page: Page) {
  const floating = await page.evaluate(() =>
    [...document.querySelectorAll("main *, main")].filter((el) => ["fixed", "sticky"].includes(getComputedStyle(el).position)).map((el) => el.className),
  );
  expect(floating).toEqual([]);
}

async function notCovered(locator: Locator) {
  const hit = await locator.evaluate((node) => {
    const r = node.getBoundingClientRect();
    const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return !!at && (at === node || node.contains(at));
  });
  expect(hit, "nothing lies on top of the element").toBe(true);
}

for (const viewport of [{ width: 1440, height: 900 }, { width: 1280, height: 800 }]) {
  const size = `${viewport.width}x${viewport.height}`;
  test.describe(`teacher v2 layout ${size}`, () => {
    test.use({ viewport, reducedMotion: "reduce" });

    test(`[SC-TV2-04] ${size} action bar sits below mapping row 6, no floating elements, Google uncovered`, async ({ page }) => {
      await open(page, importedState());
      const row6 = page.locator("tr", { has: page.getByLabel("第 6 列的題號") });
      const bar = page.locator(".tv2-actionbar");
      await bar.scrollIntoViewIfNeeded();
      const r = await box(row6);
      const b = await box(bar);
      expect(b.y).toBeGreaterThanOrEqual(r.y + r.height);
      await expect(bar).toHaveCSS("position", "static");
      await noFloatingTeacherElements(page);
      const google = page.getByRole("region", { name: "Google Sheets 連結（選用）" });
      await google.scrollIntoViewIfNeeded();
      await notCovered(google);
      await noHorizontalScroll(page);
      // Addresses and row actions never wrap; the full sheet name is shown.
      for (const sel of [".tv2-map input.tv2-coord", ".tv2-map td.tv2-act button"]) {
        const first = page.locator(sel).first();
        expect(await lines(first)).toBeLessThanOrEqual(2.2);
      }
      await expect(page.locator(".tv2-sheetname").first()).toHaveText(/第二週學習單（合成示範：長工作表名稱用來檢查完整顯示）/);
    });

    test(`[SC-TV2-04] ${size} monitor header: state and end on one row, figures on the next, no word-per-line`, async ({ page }) => {
      await open(page, liveState());
      const head = page.locator(".signal-band.tv2-mon");
      const title = head.locator(".signal-title");
      const end = head.getByRole("button", { name: "結束活動" });
      const facts = head.locator(".signal-facts");
      const t = await box(title);
      const e = await box(end);
      const f = await box(facts);
      expect(e.y < t.y + t.height && t.y < e.y + e.height, "end button shares the title's row").toBe(true);
      expect(f.y).toBeGreaterThanOrEqual(t.y + t.height - 1);
      expect(await lines(title)).toBeLessThanOrEqual(1.5);
      for (const item of await facts.locator("p").all()) expect(await lines(item)).toBeLessThanOrEqual(1.5);
      expect((await box(head)).height).toBeLessThanOrEqual(240);
      await noFloatingTeacherElements(page);
      await noHorizontalScroll(page);
    });

    test(`[SC-TV2-06] ${size} results keep their computed style and width`, async ({ page }) => {
      const file = path.join(BEFORE, `results-style-${size}.json`);
      test.skip(!existsSync(file), "T111 before baseline missing");
      await open(page, liveState("ENDED"));
      const skip = page.getByRole("button", { name: "略過動畫，直接看全部結果" });
      if (await skip.isVisible().catch(() => false)) await skip.click();
      await expect(page.getByRole("button", { name: "產生完成版" })).toBeVisible();
      await expect(page.getByRole("heading", { name: "逐題結果" })).toBeVisible();
      expect(await styleProbe(page, RESULT_PROBES)).toEqual(JSON.parse(readFileSync(file, "utf-8")));
    });
  });
}

test.describe("teacher v2 keyboard and motion 1440x900", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  /** Tab once around the page: stops when focus comes back to an element already visited. */
  async function walk(page: Page, limit: number) {
    const seen: string[] = [];
    for (let i = 0; i < limit; i += 1) {
      await page.keyboard.press("Tab");
      const focused = page.locator(":focus");
      if (!(await focused.count())) continue;
      if (await focused.evaluate((node) => node.hasAttribute("data-tv2-seen"))) break;
      await focused.evaluate((node) => node.setAttribute("data-tv2-seen", ""));
      const info = await focused.evaluate((node) => {
        const s = getComputedStyle(node);
        const r = node.getBoundingClientRect();
        const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        const zone = node.closest(".tv2-rail") ? "rail" : node.closest('[aria-label="Google Sheets 連結（選用）"]') ? "google" : node.closest("header") ? "top" : "main";
        return {
          label: `${zone}:${(node.getAttribute("aria-label") || node.textContent || node.tagName).trim().slice(0, 24)}`,
          outline: s.outlineStyle,
          inView: r.top >= 0 && r.left >= 0 && r.bottom <= innerHeight && r.right <= innerWidth,
          uncovered: !!at && (at === node || node.contains(at) || (node as HTMLElement).contains?.(at)),
        };
      });
      expect(info.outline, `${info.label} shows focus`).not.toBe("none");
      expect(info.inView, `${info.label} is on screen`).toBe(true);
      expect(info.uncovered, `${info.label} is not covered`).toBe(true);
      seen.push(info.label);
    }
    return seen;
  }

  for (const [name, state, pick] of [
    ["entry", () => freshState(), false],
    ["draft", () => importedState(), true],
    ["answering", () => liveState(), true],
  ] as const) {
    test(`[TV2-11] Tab through ${name}: every focus visible and uncovered; order main, rail, Google`, async ({ page }) => {
      await open(page, state(), pick);
      await page.locator("body").click({ position: { x: 1, y: 1 } });
      const seen = await walk(page, 400);
      test.info().annotations.push({ type: "focus-order", description: seen.join(" > ") });
      const zones = seen.map((s) => s.split(":")[0]).filter((z, i, a) => z !== a[i - 1]);
      const order = zones.filter((z) => z !== "top");
      // main content first, then the rail, then Google; nothing jumps back.
      // The entry page's rail has only the (not focusable) step list, so its order is main then Google.
      expect(order).toEqual(name === "entry" ? ["main", "google"] : ["main", "rail", "google"]);
      expect(await page.evaluate(() => [...document.querySelectorAll("[tabindex]")].filter((el) => Number(el.getAttribute("tabindex")) > 0).length)).toBe(0);
    });
  }

  test("[TV2-11] the live mark pulses only without reduced motion", async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await open(page, liveState());
    const mark = page.locator(".signal-band.tv2-mon .signal-mark");
    await expect(mark).toHaveCSS("animation-name", "none");
    await page.emulateMedia({ reducedMotion: "no-preference" });
    await expect(mark).not.toHaveCSS("animation-name", "none");
  });
});

for (const viewport of [{ width: 1024, height: 768 }, { width: 360, height: 740 }]) {
  test(`[TV2-04] ${viewport.width}x${viewport.height} narrow: monitor figures never stack word by word, no sideways scroll`, async ({ page }) => {
    await page.setViewportSize(viewport);
    await page.emulateMedia({ reducedMotion: "reduce" });
    await open(page, liveState());
    const head = page.locator(".signal-band.tv2-mon");
    expect(await lines(head.locator(".signal-title"))).toBeLessThanOrEqual(1.5);
    for (const item of await head.locator(".signal-facts p").all()) expect(await lines(item)).toBeLessThanOrEqual(1.5);
    await noHorizontalScroll(page);
  });
}

test.describe("360x740 teacher main buttons and the student page", () => {
  test.use({ viewport: { width: 360, height: 740 }, reducedMotion: "reduce" });

  test("[SC-TV2-05] main teacher buttons reachable without sideways scroll", async ({ page }) => {
    await open(page, freshState(), false);
    await expect(page.getByRole("button", { name: "建立活動" })).toBeInViewport();
    await noHorizontalScroll(page);
    await page.unrouteAll();
    await open(page, importedState());
    const confirm = page.getByRole("button", { name: "確認映射" });
    await confirm.scrollIntoViewIfNeeded();
    await expect(confirm).toBeInViewport();
    await noHorizontalScroll(page);
    await page.unrouteAll();
    await open(page, liveState());
    await expect(page.getByRole("button", { name: "結束活動" })).toBeInViewport();
    await noHorizontalScroll(page);
  });

  test("[SC-TV2-06] student page keeps its computed style", async ({ page }) => {
    const file = path.join(BEFORE, "student-style.json");
    test.skip(!existsSync(file), "T111 before baseline missing");
    await routeStudentV2(page, "ACTIVE");
    await page.goto("/");
    await page.getByRole("button", { name: /^第 2 題/ }).click();
    await expect(page.getByRole("button", { name: "送出答案" })).toBeVisible();
    expect(await styleProbe(page, STUDENT_PROBES)).toEqual(JSON.parse(readFileSync(file, "utf-8")));
  });
});
