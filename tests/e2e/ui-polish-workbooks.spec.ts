// 003+004 UI polish joint acceptance (003 T084, 004 T096): two real workbooks through the whole UI with
// Teacher / A1 / A2 / B1 in separate contexts, the downloaded copy compared cell by cell with the original.
// Only synthetic answers are typed. Read-only API calls are used to check ranks and mapping, never to answer.
// Screenshots mask the activity code, group passwords and inputs.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import type { BrowserContext, Locator, Page } from "../../frontend/node_modules/@playwright/test";
import { REPO, expect, joinAs, test } from "./fixtures";
import { FOCUS_RGB, walk } from "./ui-polish-keyboard";

const DESKTOP = { width: 1280, height: 800 };
const PHONE = { width: 360, height: 740 };
const MANIFEST = JSON.parse(readFileSync(path.join(REPO, "tests/fixtures/workbooks/manifest.json"), "utf-8")) as {
  files: { file: string; sha256: string; sheet?: string; targets?: Record<string, string[]> }[];
};

const WORKBOOKS = {
  grouped: {
    file: path.join(REPO, "tests/fixtures/workbooks/軟工期末專案_題組_範例.xlsx"),
    manifest: "軟工期末專案_題組_範例.xlsx",
    sha256: "e7e3435064d05f129fca9c30e2faaf8b318a47c27ab2e80e2af7be4bb7f66f7f",
    download: "軟工期末專案_題組_範例_完成版.xlsx",
  },
  shifted: {
    file: path.join(REPO, "tests/fixtures/workbooks/variants/single_shifted.xlsx"),
    manifest: "variants/single_shifted.xlsx",
    sha256: "89e547ae6fb8354d6e80ad95d5227bc4db886e5d1028400d5161a57d9a0bd343",
    download: "single_shifted_完成版.xlsx",
  },
};

function sha256(file: string) {
  return createHash("sha256").update(readFileSync(file)).digest("hex");
}

interface MappingView {
  questions: { displayNumber: string; sheetName: string; parts: { label: string; anchor: string | null }[] }[];
}
interface ResultsView {
  questions: {
    displayNumber: string;
    sheetName?: string;
    winner: { groupId: string } | null;
    submissions: { groupId: string; rank: number; winner: boolean; answers: { label: string; text: string }[] }[];
  }[];
}

interface Room {
  teacherContext: BrowserContext;
  teacher: Page;
  activityId: string;
  code: string;
  groups: { id: string; name: string; password: string }[];
  mapping: MappingView;
}

function masked(page: Page): Locator[] {
  // Activity codes also appear on the activity list buttons; the first run left them visible.
  return [
    page.locator("strong.code"),
    page.locator("td.code"),
    // Signal increment: the state band also shows the activity code.
    page.locator(".band-code"),
    page.locator("input"),
    page.locator("textarea"),
    page.getByRole("navigation", { name: "活動清單" }).getByRole("button"),
    // Teacher v2: the top bar also shows the current activity code.
    page.locator(".tv2-current"),
  ];
}

async function shot(page: Page, name: string) {
  const file = test.info().outputPath(`${name}.png`);
  await page.screenshot({ path: file, mask: masked(page) });
  return file;
}

/** Real Tab walk (003 T083 / 004 T094): every stop visible in the focus colour, and the named controls reached. */
async function expectKeyboardWalk(page: Page, where: string, mustReach: string[]) {
  const stops = await walk(page, 200);
  // The student's ended page has only two controls (skip reveal, join another); the first draft of this
  // check wrongly demanded more than three.
  expect(stops.length, where).toBeGreaterThanOrEqual(mustReach.length);
  for (const stop of stops) {
    expect(stop, `${where}: ${stop.label}`).toMatchObject({ focusVisible: true, outline: "solid 3px", outlineColor: FOCUS_RGB });
  }
  for (const name of mustReach) {
    expect(stops.some((stop) => stop.label.includes(name)), `${where} reaches ${name}`).toBe(true);
  }
}

function stepNow(page: Page) {
  return page.getByRole("list", { name: "教學步驟" }).locator('li[aria-current="step"]');
}

/** Teacher UI only: log in, create two groups, upload the real file, check the preview, confirm, start. */
async function openClassroom(browser: import("../../frontend/node_modules/@playwright/test").Browser, workbook: string): Promise<Room> {
  const teacherContext = await browser.newContext({ viewport: DESKTOP, acceptDownloads: true, reducedMotion: "reduce" });
  const teacher = await teacherContext.newPage();
  await teacher.goto("/teacher");
  await teacher.getByLabel("教師密碼").fill(process.env.QUIZFLOW_E2E_TEACHER_PASSWORD!);
  await teacher.getByRole("button", { name: "登入" }).click();
  await expect(stepNow(teacher)).toHaveText("1 建立活動");
  await teacher.getByLabel("組數").fill("2");
  await teacher.getByRole("button", { name: "建立活動" }).click();

  const code = (await teacher.locator("strong.code").innerText()).trim();
  const rows = teacher.locator("table tbody tr");
  await expect(rows).toHaveCount(2);
  const passwords = [await rows.nth(0).locator("td.code").innerText(), await rows.nth(1).locator("td.code").innerText()];
  await expect(stepNow(teacher)).toHaveText("2 匯入 xlsx");

  await teacher.getByLabel("學習單檔案（.xlsx）").setInputFiles(workbook);
  await teacher.getByRole("button", { name: "匯入" }).click();
  await expect(stepNow(teacher)).toHaveText("3 預覽、校正並確認映射");
  await expect(teacher.getByRole("button", { name: "確認映射" })).toBeEnabled();
  await expectKeyboardWalk(teacher, "教師映射預覽", ["確認映射"]);
  await teacher.getByRole("button", { name: "確認映射" }).click();
  await expect(stepNow(teacher)).toHaveText("4 開始");
  await teacher.getByRole("button", { name: "開始活動" }).click();
  await expect(teacher.getByText(/活動階段：進行中/)).toBeVisible();
  await expect(stepNow(teacher)).toHaveText("5 監控");

  const activityId = await teacher.evaluate(async (activityCode) => {
    const body = await (await fetch("/api/teacher/activities")).json();
    return body.activities.find((a: { activityCode: string }) => a.activityCode === activityCode).id as string;
  }, code);
  const options = await (await teacherContext.request.get(`/api/join-options?activityCode=${code}`)).json();
  const groups = [0, 1].map((i) => ({ id: options.groups[i].id as string, name: `第 ${i + 1} 組`, password: passwords[i] }));
  const mapping = (await (await teacherContext.request.get(`/api/teacher/activities/${activityId}/mapping`)).json()) as MappingView;
  return { teacherContext, teacher, activityId, code, groups, mapping };
}

async function student(browser: import("../../frontend/node_modules/@playwright/test").Browser, room: Room, groupIndex: number, viewport: typeof DESKTOP) {
  const context = await browser.newContext({ viewport, reducedMotion: "reduce" });
  const page = await context.newPage();
  await joinAs(page, room as never, groupIndex);
  await expect(page.getByRole("navigation", { name: "題目清單" })).toBeVisible();
  return { context, page };
}

async function submitCount(room: Room, displayNumber: string) {
  const snapshot = await (await room.teacherContext.request.get(`/api/teacher/activities/${room.activityId}/snapshot`)).json();
  return snapshot.questions.find((q: { displayNumber: string }) => q.displayNumber === displayNumber).submitCount as number;
}

/** End with one cancel first, then confirm; the step moves 5 -> 5 -> 6. */
async function endWithCancelFirst(room: Room) {
  const { teacher } = room;
  await teacher.getByRole("button", { name: "結束活動" }).click();
  await expect(teacher.getByRole("alertdialog", { name: "確認結束活動" })).toContainText("不可復原");
  await teacher.getByRole("alertdialog").getByRole("button", { name: "取消" }).click();
  await expect(teacher.getByText(/活動階段：進行中/)).toBeVisible();
  await expect(stepNow(teacher)).toHaveText("5 監控");
  await teacher.getByRole("button", { name: "結束活動" }).click();
  await teacher.getByRole("button", { name: "確認結束" }).click();
  await expect(teacher.getByText(/活動階段：已結束/)).toBeVisible();
  await expect(stepNow(teacher)).toHaveText("6 結束並下載完成版");
}

/** Download through the UI; on a phone-sized window the button must sit right under the monitor heading. */
async function download(room: Room, name: string, expectedName: string, label: string) {
  const { teacher } = room;
  const monitorHeading = teacher.getByRole("heading", { name: "活動監控" });
  await teacher.setViewportSize(PHONE);
  await monitorHeading.evaluate((node) => node.scrollIntoView({ block: "start" }));
  await expect(teacher.getByRole("button", { name: "產生完成版" })).toBeInViewport();
  await shot(teacher, `${label}-teacher-phone-ended`);
  await teacher.setViewportSize(DESKTOP);
  await teacher.getByRole("button", { name: "產生完成版" }).click();
  const link = teacher.getByRole("link", { name: "下載完成版（.xlsx）" });
  await expect(link).toBeVisible();
  await monitorHeading.evaluate((node) => node.scrollIntoView({ block: "start" }));
  await expect(link).toBeInViewport();
  await shot(teacher, `${label}-teacher-desktop-ended`);
  const pending = teacher.waitForEvent("download");
  await link.click();
  const file = await pending;
  expect(file.suggestedFilename()).toBe(expectedName);
  const target = test.info().outputPath(name);
  await file.saveAs(target);
  return target;
}

/** Winner texts at the mapped anchors, built from read-only results and the confirmed mapping. */
async function expectedCells(room: Room) {
  const results = (await (await room.teacherContext.request.get(`/api/activities/${room.activityId}/results`)).json()) as ResultsView;
  const expected: Record<string, Record<string, string>> = {};
  for (const question of results.questions) {
    if (!question.winner) continue;
    const winner = question.submissions.find((s) => s.winner)!;
    const mapped = room.mapping.questions.find((q) => q.displayNumber === question.displayNumber)!;
    for (const answer of winner.answers) {
      const part = mapped.parts.length === 1 ? mapped.parts[0] : mapped.parts.find((p) => p.label === answer.label)!;
      (expected[mapped.sheetName] ??= {})[part.anchor!] = answer.text;
    }
  }
  return { results, expected };
}

function compare(original: string, completed: string, expected: Record<string, Record<string, string>>) {
  const expectedFile = test.info().outputPath("expected-cells.json");
  writeFileSync(expectedFile, JSON.stringify(expected), "utf-8");
  const output = execFileSync("uv", ["run", "python", path.join(REPO, "tests/e2e/ui_polish_compare.py"), original, completed, expectedFile], {
    cwd: path.join(REPO, "backend"),
    env: { ...process.env, PYTHONUTF8: "1" },
  });
  const report = JSON.parse(output.toString("utf-8"));
  writeFileSync(test.info().outputPath("compare-report.json"), JSON.stringify(report, null, 2), "utf-8");
  return report;
}

function expectCleanRoundTrip(report: Record<string, unknown>, expected: Record<string, Record<string, string>>) {
  const sheets = report.sheets as { original: string[]; completed: string[] };
  expect(sheets.completed).toEqual(sheets.original);
  expect(report.unexpectedValueChanges).toEqual([]);
  expect(report.missingOrWrongExpected).toEqual([]);
  // First run found question cells whose alignment shrinkToFit went from False to None after the backend
  // writer saved the copy (OOXML default false, same rendering). Only that exact pair is tolerated;
  // the raw list is kept in compare-report.json and any other style change still fails.
  expect(report.styleDiffsOutsideTargetsBeyondShrinkToFitDefault).toEqual([]);
  for (const diff of report.styleDiffsOutsideTargets as { diff: Record<string, unknown> }[]) {
    expect(Object.keys(diff.diff)).toEqual(["alignment"]);
  }
  expect(report.mergeDiffs).toEqual([]);
  expect(report.dimensionDiffs).toEqual([]);
  const changed = (report.changed as { sheet: string; cell: string }[]).map((c) => `${c.sheet}!${c.cell}`).sort();
  const wanted = Object.entries(expected).flatMap(([sheet, cells]) => Object.keys(cells).map((cell) => `${sheet}!${cell}`)).sort();
  expect(changed).toEqual(wanted);
  expect(report.cellsCompared as number).toBeGreaterThan(50);
}

test.describe.configure({ mode: "serial" });

test("[003 T084][004 T096] grouped sample: partial group rejected, ranks 1 and 2, teammate read-only, clean download", async ({ browser }) => {
  test.setTimeout(240_000);
  const source = WORKBOOKS.grouped;
  expect(sha256(source.file)).toBe(source.sha256);
  const room = await openClassroom(browser, source.file);
  const oracle = MANIFEST.files.find((f) => f.file === source.manifest)!;
  for (const [number, anchors] of Object.entries(oracle.targets!)) {
    expect(room.mapping.questions.find((q) => q.displayNumber === number)!.parts.map((p) => p.anchor)).toEqual(anchors);
  }
  await shot(room.teacher, "grouped-teacher-desktop-active");

  const a1 = await student(browser, room, 0, PHONE);
  const a2 = await student(browser, room, 0, PHONE);
  const b1 = await student(browser, room, 1, DESKTOP);

  // A2 starts typing on question 1 first, so it can turn read-only when A1 submits.
  await a2.page.getByRole("button", { name: "第 1 題" }).click();
  await a2.page.getByLabel("小題 （1） 的答案").fill("A2 合成草稿");

  await a1.page.getByRole("button", { name: "第 1 題" }).click();
  await a1.page.getByLabel("小題 （1） 的答案").fill("A1 合成答案 一");
  await a1.page.getByRole("button", { name: "送出答案" }).click();
  await expect(a1.page.getByRole("alert")).toContainText("每個小題都要填寫");
  expect(await submitCount(room, "1")).toBe(0);
  await shot(a1.page, "grouped-a1-phone-partial-rejected");

  await a1.page.getByLabel("小題 （2） 的答案").fill("A1 合成答案 二");
  await a1.page.getByRole("button", { name: "送出答案" }).click();
  await expect(a1.page.getByText("已成功提交")).toBeVisible();

  await expect(a2.page.getByText("組員已送出")).toBeVisible({ timeout: 15_000 });
  await expect(a2.page.getByRole("button", { name: "送出答案" })).toHaveCount(0);
  await expect(a2.page.getByText("A2 合成草稿")).toBeVisible();
  await shot(a2.page, "grouped-a2-phone-teammate-readonly");

  await b1.page.getByRole("button", { name: "第 1 題" }).click();
  await b1.page.getByLabel("小題 （1） 的答案").fill("B1 合成答案 一");
  await b1.page.getByLabel("小題 （2） 的答案").fill("B1 合成答案 二");
  await b1.page.getByRole("button", { name: "送出答案" }).click();
  await expect(b1.page.getByText("已成功提交")).toBeVisible();
  await b1.page.getByRole("button", { name: /^第 3 題/ }).click();
  await b1.page.getByLabel("答案").fill("B1 合成答案 第三題");
  await b1.page.getByRole("button", { name: "送出答案" }).click();
  await expect(b1.page.getByText("已成功提交")).toBeVisible();
  await shot(b1.page, "grouped-b1-desktop-active");

  await expect(room.teacher.getByText("第 1 題：2 組已提交")).toBeVisible();
  await endWithCancelFirst(room);
  const completed = await download(room, "grouped-completed.xlsx", source.download, "grouped");

  await expect(a1.page.getByText("活動已結束")).toBeVisible({ timeout: 15_000 });
  await expect(a1.page.locator("tr.own .own-tag").first()).toHaveText("本組");
  await shot(a1.page, "grouped-a1-phone-ended");
  await expectKeyboardWalk(a1.page, "學生結束畫面", ["加入其他活動"]);
  await expectKeyboardWalk(room.teacher, "教師結束畫面", ["下載完成版（.xlsx）", "下載結果 CSV", "Google Sheets 連結（選用）"]);
  await expect(b1.page.getByText("活動已結束")).toBeVisible({ timeout: 15_000 });
  await shot(b1.page, "grouped-b1-desktop-ended");

  const { results, expected } = await expectedCells(room);
  const q1 = results.questions.find((q) => q.displayNumber === "1")!;
  expect(q1.submissions.map((s) => [s.groupId, s.rank])).toEqual([[room.groups[0].id, 1], [room.groups[1].id, 2]]);
  expect(results.questions.find((q) => q.displayNumber === "3")!.winner!.groupId).toBe(room.groups[1].id);
  expect(expected).toEqual({ 學習單: { H5: "A1 合成答案 一", H6: "A1 合成答案 二", G11: "B1 合成答案 第三題" } });

  const report = compare(source.file, completed, expected);
  expectCleanRoundTrip(report, expected);
  expect(sha256(source.file)).toBe(source.sha256);

  await Promise.all([room.teacherContext.close(), a1.context.close(), a2.context.close(), b1.context.close()]);
});

test("[003 T084][004 T096] shifted single: ranks 1 and 2 on Q1, Q2 by B, I8/I10 written and old G5 kept", async ({ browser }) => {
  test.setTimeout(240_000);
  const source = WORKBOOKS.shifted;
  expect(sha256(source.file)).toBe(source.sha256);
  const room = await openClassroom(browser, source.file);
  const oracle = MANIFEST.files.find((f) => f.file === source.manifest)!;
  for (const [number, anchors] of Object.entries(oracle.targets!)) {
    expect(room.mapping.questions.find((q) => q.displayNumber === number)!.parts.map((p) => p.anchor)).toEqual(anchors);
  }

  const a1 = await student(browser, room, 0, PHONE);
  const a2 = await student(browser, room, 0, PHONE);
  const b1 = await student(browser, room, 1, DESKTOP);

  await a1.page.getByRole("button", { name: /^第 1 題/ }).click();
  await a1.page.getByLabel("答案").fill("A1 合成答案 移位第一題");
  await a1.page.getByRole("button", { name: "送出答案" }).click();
  await expect(a1.page.getByText("已成功提交")).toBeVisible();
  await expect(a2.page.getByRole("button", { name: "第 1 題（已提交）" })).toBeVisible({ timeout: 15_000 });
  await shot(a1.page, "shifted-a1-phone-active");

  await b1.page.getByRole("button", { name: /^第 1 題/ }).click();
  await b1.page.getByLabel("答案").fill("B1 合成答案 移位第一題");
  await b1.page.getByRole("button", { name: "送出答案" }).click();
  await expect(b1.page.getByText("已成功提交")).toBeVisible();
  await b1.page.getByRole("button", { name: /^第 2 題/ }).click();
  await b1.page.getByLabel("答案").fill("B1 合成答案 移位第二題");
  await b1.page.getByRole("button", { name: "送出答案" }).click();
  await expect(b1.page.getByText("已成功提交")).toBeVisible();

  await expect(room.teacher.getByText("第 1 題：2 組已提交")).toBeVisible();
  await endWithCancelFirst(room);
  const completed = await download(room, "shifted-completed.xlsx", source.download, "shifted");
  await expect(b1.page.getByText("活動已結束")).toBeVisible({ timeout: 15_000 });
  await shot(b1.page, "shifted-b1-desktop-ended");
  await expect(a2.page.getByText("活動已結束")).toBeVisible({ timeout: 15_000 });
  await shot(a2.page, "shifted-a2-phone-ended");

  const { results, expected } = await expectedCells(room);
  const q1 = results.questions.find((q) => q.displayNumber === "1")!;
  expect(q1.submissions.map((s) => [s.groupId, s.rank])).toEqual([[room.groups[0].id, 1], [room.groups[1].id, 2]]);
  expect(expected).toEqual({ 第二週學習單: { I8: "A1 合成答案 移位第一題", I10: "B1 合成答案 移位第二題" } });

  const report = compare(source.file, completed, expected);
  expectCleanRoundTrip(report, expected);
  const probe = report.probe as Record<string, { before: unknown; after: unknown }>;
  expect(probe["第二週學習單!I8"].after).toBe("A1 合成答案 移位第一題");
  expect(probe["第二週學習單!I10"].after).toBe("B1 合成答案 移位第二題");
  expect(probe["第二週學習單!G5"].after).toEqual(probe["第二週學習單!G5"].before);
  expect(sha256(source.file)).toBe(source.sha256);

  await Promise.all([room.teacherContext.close(), a1.context.close(), a2.context.close(), b1.context.close()]);
});

test("[003 T083] the optional Google block opens and closes with the keyboard and shows a visible focus ring", async ({ browser }) => {
  const context = await browser.newContext({ viewport: DESKTOP });
  const page = await context.newPage();
  await page.goto("/teacher");
  await page.getByLabel("教師密碼").fill(process.env.QUIZFLOW_E2E_TEACHER_PASSWORD!);
  await page.getByRole("button", { name: "登入" }).click();
  const summary = page.locator("details > summary", { hasText: "Google Sheets 連結（選用）" });
  await expect(summary).toBeVisible();
  const details = summary.locator("xpath=..");
  await expect(details).not.toHaveAttribute("open");

  // Real Tab presses from the top of the page; earlier tests may have added activity buttons before it.
  let reached = false;
  for (let i = 0; i < 80 && !reached; i += 1) {
    await page.keyboard.press("Tab");
    reached = await summary.evaluate((node) => node === document.activeElement);
  }
  expect(reached).toBe(true);
  const ring = await summary.evaluate((node) => {
    const style = getComputedStyle(node);
    return { visible: node.matches(":focus-visible"), style: style.outlineStyle, width: style.outlineWidth };
  });
  expect(ring).toEqual({ visible: true, style: "solid", width: "3px" });

  await page.keyboard.press("Enter");
  await expect(details).toHaveAttribute("open", "");
  await shot(page, "google-desktop-keyboard-open");
  await page.keyboard.press("Space");
  await expect(details).not.toHaveAttribute("open");

  // Whole teacher dashboard by keyboard: every stop visible in the focus colour, in reading order.
  const stops = await walk(page, 80);
  expect(stops.length).toBeGreaterThan(4);
  for (const stop of stops) {
    expect(stop, stop.label).toMatchObject({ focusVisible: true, outline: "solid 3px", outlineColor: FOCUS_RGB });
  }
  expect(stops.map((stop) => stop.label)).toEqual(expect.arrayContaining([expect.stringContaining("建立活動"), expect.stringContaining("Google Sheets 連結（選用）")]));
  await context.close();
});
