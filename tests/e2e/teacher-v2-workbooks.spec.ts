// Teacher v2 T121 (SC-TV2-01/02, TV2-07/09): the real files through the real teacher UI and server.
// Real login (the run's one-off password), the entry page, real import, then on an occupied cell that the
// server itself reports as "needs overwrite confirmation" (the sheet title, found read-only with the repo's
// xlsx_adapter; see the stage-15 record): unsaved edit -> confirm held -> save answers 422 -> confirm the
// overwrite -> saved revision shows that cell's own text -> back to the original blank cell -> confirm,
// start, end, export, and the title cell is untouched in the completed copy. Ranks, the partial-group
// rejection and the cell-by-cell comparison for these same files stay in ui-polish-workbooks.spec.ts.
// Screenshots mask every input, the activity code and passwords.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import path from "node:path";
import type { Page } from "../../frontend/node_modules/@playwright/test";
import { REPO, expect, readCells, test } from "./fixtures";
import { masks } from "./teacher-v2.fixture";

const FILES = [
  {
    name: "grouped",
    file: path.join(REPO, "tests/fixtures/workbooks/軟工期末專案_題組_範例.xlsx"),
    sha256: "e7e3435064d05f129fca9c30e2faaf8b318a47c27ab2e80e2af7be4bb7f66f7f",
    occupied: "B2",
    download: "軟工期末專案_題組_範例_完成版.xlsx",
  },
  {
    name: "shifted",
    file: path.join(REPO, "tests/fixtures/workbooks/variants/single_shifted.xlsx"),
    sha256: "89e547ae6fb8354d6e80ad95d5227bc4db886e5d1028400d5161a57d9a0bd343",
    occupied: "D5",
    download: "single_shifted_完成版.xlsx",
  },
];
const TITLE = "計算機概論基礎 學習單";

const sha256 = (file: string) => createHash("sha256").update(readFileSync(file)).digest("hex");

async function shot(page: Page, name: string) {
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: test.info().outputPath(`${name}.png`), fullPage: true, mask: masks(page, true) });
}

test.describe.configure({ mode: "serial" });

for (const source of FILES) {
  test(`[SC-TV2-01] ${source.name}: real login, entry, import, occupied-cell gate, saved revision, confirm, export`, async ({ browser }) => {
    test.setTimeout(240_000);
    expect(sha256(source.file)).toBe(source.sha256);
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, acceptDownloads: true, reducedMotion: "reduce" });
    const teacher = await context.newPage();

    await teacher.goto("/teacher");
    await expect(teacher.getByRole("heading", { name: "教師登入" })).toBeVisible();
    await teacher.getByLabel("教師密碼").fill(process.env.QUIZFLOW_E2E_TEACHER_PASSWORD!);
    await teacher.getByRole("button", { name: "登入" }).click();
    await expect(teacher.getByText("活動入口")).toBeVisible();
    await teacher.getByLabel("組數").fill("2");
    await teacher.getByRole("button", { name: "建立活動" }).click();
    await expect(teacher.getByRole("heading", { name: "學習單與答案格" })).toBeVisible();

    await teacher.getByLabel("學習單檔案（.xlsx）").setInputFiles(source.file);
    await teacher.getByRole("button", { name: "匯入" }).click();
    const summary = teacher.getByRole("region", { name: "確認前安全摘要" });
    await expect(summary).toContainText("第 1 版");
    await expect(teacher.getByRole("button", { name: "確認映射" })).toBeEnabled();

    const anchor = teacher.locator(".tv2-map input.tv2-coord").first();
    const label = (await anchor.getAttribute("aria-label"))!;
    const original = await anchor.inputValue();
    // Located by its own label, so the row keeps being found after the input's value changes.
    const row = teacher.getByLabel(label).locator("xpath=ancestor::tr[1]");
    const risk = teacher.getByRole("group", { name: label.replace(/的答案格$/, "的目前內容") });
    await expect(risk).toContainText("空白，可寫入");

    // Unsaved: the old cell's "blank" must not be shown as current, and confirmation waits.
    await anchor.fill(source.occupied);
    await expect(row).toContainText("已修改，待儲存");
    await expect(risk).toContainText("儲存後由伺服器檢查");
    await expect(risk).not.toContainText("空白，可寫入");
    await expect(teacher.getByRole("button", { name: "確認映射" })).toBeDisabled();
    await expect(summary).toContainText("第 1 版");
    await expect(summary).toContainText("有未儲存的校正");
    await shot(teacher, `${source.name}-1440-dirty`);

    // The server refuses an occupied cell without the overwrite tick; the draft stays.
    await teacher.getByRole("button", { name: "儲存校正" }).click();
    await expect(teacher.getByRole("alert")).toContainText(source.occupied);
    await expect(teacher.getByRole("alert")).toContainText("請勾選確認覆寫");
    await expect(anchor).toHaveValue(source.occupied);
    await expect(row).toContainText("已修改，待儲存");
    await expect(summary).toContainText("第 1 版");

    // Tick and save: the saved revision shows this cell's own text.
    await risk.getByRole("checkbox", { name: /將被覆寫/ }).check();
    await teacher.getByRole("button", { name: "儲存校正" }).click();
    await expect(summary).toContainText("第 2 版");
    await expect(summary).toContainText(source.occupied);
    await expect(summary).toContainText(TITLE);
    await expect(risk).toContainText(TITLE);
    await expect(risk).toContainText("將覆寫這格既有文字");
    await expect(row).not.toContainText("已修改，待儲存");
    // A long merged range (the title spans several columns) must stay inside its own cell, never over the next.
    const spill = await teacher.evaluate(() =>
      [...document.querySelectorAll(".tv2-map td")].flatMap((td) => {
        const cell = td.getBoundingClientRect();
        return [...td.querySelectorAll("*")]
          .filter((el) => { const r = el.getBoundingClientRect(); return r.width > 0 && (r.right > cell.right + 1 || r.left < cell.left - 1); })
          .map((el) => `${el.tagName}.${(el as HTMLElement).className}:${(el.textContent || "").slice(0, 16)}`);
      }),
    );
    expect(spill).toEqual([]);
    await shot(teacher, `${source.name}-1440-saved-occupied`);

    // Stage 16: consent belongs to the title cell only. Moving back to the original cell clears it.
    const box = risk.getByRole("checkbox", { name: /將被覆寫/ });
    await anchor.fill(original);
    await expect(box).not.toBeChecked();
    await shot(teacher, `${source.name}-1440-moved-consent-cleared`);
    await teacher.getByRole("button", { name: "儲存校正" }).click();
    await expect(summary).toContainText("第 3 版");
    await expect(summary).toContainText("不會覆寫任何文字");
    await expect(risk).toContainText("空白，可寫入");

    // Using the occupied cell again needs a new, explicit consent: the old one did not come back.
    await anchor.fill(source.occupied);
    await expect(box).not.toBeChecked();
    await teacher.getByRole("button", { name: "儲存校正" }).click();
    await expect(teacher.getByRole("alert")).toContainText("請勾選確認覆寫");
    await expect(summary).toContainText("第 3 版");
    await expect(box).toBeVisible();
    await box.check();
    await teacher.getByRole("button", { name: "儲存校正" }).click();
    await expect(summary).toContainText("第 4 版");
    await expect(risk).toContainText("將覆寫這格既有文字");

    // Back to the original blank cell before confirming, so the title is never written.
    await anchor.fill(original);
    await expect(box).not.toBeChecked();
    await teacher.getByRole("button", { name: "儲存校正" }).click();
    await expect(summary).toContainText("第 5 版");
    await expect(summary).toContainText("不會覆寫任何文字");
    await expect(risk).toContainText("空白，可寫入");
    await teacher.getByRole("button", { name: "確認映射" }).click();
    await expect(teacher.getByRole("button", { name: "開始活動" })).toBeEnabled();
    await shot(teacher, `${source.name}-1440-confirmed`);

    await teacher.getByRole("button", { name: "開始活動" }).click();
    await expect(teacher.getByText(/活動階段：進行中/)).toBeVisible();
    await shot(teacher, `${source.name}-1440-live`);
    await teacher.getByRole("button", { name: "結束活動" }).click();
    await teacher.getByRole("button", { name: "確認結束" }).click();
    await expect(teacher.getByText(/活動階段：已結束/)).toBeVisible();
    await teacher.getByRole("button", { name: "產生完成版" }).click();
    const link = teacher.getByRole("link", { name: "下載完成版（.xlsx）" });
    await expect(link).toBeVisible();
    await shot(teacher, `${source.name}-1440-ended`);
    const pending = teacher.waitForEvent("download");
    await link.click();
    const file = await pending;
    expect(file.suggestedFilename()).toBe(source.download);
    const target = test.info().outputPath(`${source.name}-completed.xlsx`);
    await file.saveAs(target);

    expect(readCells(target, [source.occupied])[source.occupied]).toBe(TITLE);
    expect(readCells(source.file, [source.occupied])[source.occupied]).toBe(TITLE);
    expect(sha256(source.file)).toBe(source.sha256);
    await context.close();
  });
}
