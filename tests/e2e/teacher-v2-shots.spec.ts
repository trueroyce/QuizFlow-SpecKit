// Teacher v2 T111/T121: the same synthetic teacher states captured before and after the redesign, plus the
// student page at 360x740 and computed-style baselines for Results and the student page (no teacher CSS may leak).
// Only screenshots and "page is loaded" checks, so it runs on the old UI too. Output goes to
// <repo>/test-results/teacher-v2/<phase>/ (git-ignored). The phase is fixed when this file loads: "before" if
// that folder does not exist yet, otherwise "after". An existing "before" folder is never written again.
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import type { Page } from "../../frontend/node_modules/@playwright/test";
import { REPO, expect, test } from "./fixtures";
import {
  ACTIVITY_CODE, RESULT_PROBES, STUDENT_PROBES, type ClassState,
  freshState, importedState, masks, routeStudentV2, routeTeacherV2, styleProbe,
} from "./teacher-v2.fixture";

const ROOT = path.join(REPO, "test-results", "teacher-v2");
const PHASE = existsSync(path.join(ROOT, "before")) ? "after" : "before";
const OUT = path.join(ROOT, PHASE);

async function shot(page: Page, name: string) {
  mkdirSync(OUT, { recursive: true });
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: path.join(OUT, `${name}.png`), fullPage: true, mask: masks(page) });
}

async function open(page: Page, state: ClassState, pick = true) {
  await routeTeacherV2(page, state);
  await page.goto("/teacher");
  if (pick) await page.getByRole("navigation", { name: "活動清單" }).getByRole("button", { name: new RegExp(ACTIVITY_CODE) }).click();
}

function confirmedState(phase: ClassState["phase"] = "WAITING") {
  const state = importedState({ phase });
  state.mapping!.questions[6].parts[1].overwriteConfirmed = true;
  state.mapping!.status = phase === "WAITING" ? "CONFIRMED" : "FROZEN";
  state.mapping!.revision = 2;
  return state;
}

for (const viewport of [{ width: 1440, height: 900 }, { width: 1280, height: 800 }]) {
  const size = `${viewport.width}x${viewport.height}`;
  test.describe(`teacher v2 shots ${size}`, () => {
    test.use({ viewport, reducedMotion: "reduce" });

    test("01 login", async ({ page }) => {
      await open(page, freshState({ authenticated: false }), false);
      await expect(page.getByLabel("教師密碼")).toBeVisible();
      await shot(page, `01-login-${size}`);
    });

    test("02 entry", async ({ page }) => {
      await open(page, freshState(), false);
      await expect(page.getByRole("button", { name: "建立活動" })).toBeVisible();
      await shot(page, `02-entry-${size}`);
    });

    test("03 not imported", async ({ page }) => {
      await open(page, freshState());
      await expect(page.getByRole("heading", { name: "學習單與答案格" })).toBeVisible();
      await shot(page, `03-not-imported-${size}`);
    });

    test("04 draft with a pending question", async ({ page }) => {
      await open(page, importedState());
      await expect(page.getByRole("button", { name: "確認映射" })).toBeVisible();
      await shot(page, `04-draft-${size}`);
    });

    test("05 dirty: answer cell changed, not saved", async ({ page }) => {
      await open(page, importedState());
      await page.getByLabel("第 1 題 1 的答案格").fill("I9");
      await shot(page, `05-dirty-${size}`);
    });

    test("06 saved: overwrite of the occupied cell confirmed", async ({ page }) => {
      const state = importedState();
      await open(page, state);
      const row = page.locator("tr", { has: page.getByLabel("第 7 題 （2） 的答案格") });
      await row.getByRole("checkbox", { name: /將被覆寫/ }).last().check();
      await page.getByRole("button", { name: "儲存校正" }).click();
      await expect.poll(() => state.mapping!.revision).toBe(2);
      await expect(page.getByRole("button", { name: "確認映射" })).toBeEnabled();
      await shot(page, `06-saved-${size}`);
    });

    test("07 confirmed, can start", async ({ page }) => {
      await open(page, confirmedState());
      await expect(page.getByRole("button", { name: "開始活動" })).toBeVisible();
      await shot(page, `07-confirmed-${size}`);
    });

    test("08 answering with submissions", async ({ page }) => {
      await open(page, confirmedState("ACTIVE"));
      await expect(page.getByText(/活動階段：進行中/)).toBeVisible();
      await shot(page, `08-live-${size}`);
    });

    test("09 end confirmation", async ({ page }) => {
      await open(page, confirmedState("ACTIVE"));
      await page.getByRole("button", { name: "結束活動" }).click();
      await expect(page.getByRole("alertdialog", { name: "確認結束活動" })).toBeVisible();
      await shot(page, `09-end-confirm-${size}`);
    });

    test("10 ended, results and computed-style baseline", async ({ page }) => {
      await open(page, confirmedState("ENDED"));
      const skip = page.getByRole("button", { name: "略過動畫，直接看全部結果" });
      if (await skip.isVisible().catch(() => false)) await skip.click();
      await expect(page.getByRole("button", { name: "產生完成版" })).toBeVisible();
      await expect(page.getByRole("heading", { name: "逐題結果" })).toBeVisible();
      await shot(page, `10-ended-${size}`);
      mkdirSync(OUT, { recursive: true });
      writeFileSync(path.join(OUT, `results-style-${size}.json`), JSON.stringify(await styleProbe(page, RESULT_PROBES), null, 2));
    });
  });
}

test.describe("student 360x740, same synthetic classroom", () => {
  test.use({ viewport: { width: 360, height: 740 }, reducedMotion: "reduce" });

  test("student waiting", async ({ page }) => {
    await routeStudentV2(page, "WAITING");
    await page.goto("/");
    await expect(page.getByText(/等待教師開始活動/)).toBeVisible();
    await shot(page, "student-360-waiting");
  });

  test("student answering, style baseline", async ({ page }) => {
    await routeStudentV2(page, "ACTIVE");
    await page.goto("/");
    await expect(page.getByRole("navigation", { name: "題目清單" })).toBeVisible();
    await page.getByRole("button", { name: /^第 2 題/ }).click();
    await expect(page.getByRole("button", { name: "送出答案" })).toBeVisible();
    await shot(page, "student-360-answering");
    writeFileSync(path.join(OUT, "student-style.json"), JSON.stringify(await styleProbe(page, STUDENT_PROBES), null, 2));
  });
});
