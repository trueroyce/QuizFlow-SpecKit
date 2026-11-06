// The browser tests live in tests/e2e as the task list requires; Playwright itself is installed in frontend/.
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import path from "node:path";
import { expect, test, type APIRequestContext, type Browser, type BrowserContext, type Page } from "../../frontend/node_modules/@playwright/test";

export { expect, test };

// Playwright loads these files as CommonJS, so __dirname is available.
export const REPO = path.resolve(__dirname, "../..");
export const OFFICIAL_SINGLE = path.join(REPO, "tests/fixtures/workbooks/軟工期末專案_單題_範例.xlsx");
const HEADERS = { "X-QuizFlow-CSRF": "1", Origin: "http://127.0.0.1:8765" };

export interface Classroom {
  teacher: BrowserContext;
  activityId: string;
  code: string;
  groups: { id: string; name: string; password: string }[];
  mappingVersionId: string;
}

async function ok(response: Awaited<ReturnType<APIRequestContext["post"]>>) {
  expect(response.ok(), await response.text()).toBeTruthy();
  return response.json();
}

/** Set up an activity through the real API: login, create, upload, confirm, and optionally start. */
export async function classroom(browser: Browser, start = true): Promise<Classroom> {
  const teacher = await browser.newContext();
  const api = teacher.request;
  await ok(await api.post("/api/teacher/session", { headers: HEADERS, data: { password: process.env.QUIZFLOW_E2E_TEACHER_PASSWORD } }));
  const created = await ok(await api.post("/api/teacher/activities", { headers: HEADERS, data: { groupCount: 2 } }));
  const info = await ok(await api.get(`/api/teacher/activities/${created.id}/join-info`));
  const preview = await ok(
    await api.post(`/api/teacher/activities/${created.id}/workbooks`, {
      headers: HEADERS,
      multipart: { file: { name: "notes.xlsx", mimeType: "application/octet-stream", buffer: readFileSync(OFFICIAL_SINGLE) } },
    }),
  );
  const confirmed = await ok(
    await api.post(`/api/teacher/activities/${created.id}/mapping/confirm`, { headers: HEADERS, data: { expectedRevision: preview.revision } }),
  );
  if (start) {
    await ok(await api.post(`/api/teacher/activities/${created.id}/start`, { headers: HEADERS, data: { mappingVersionId: confirmed.mappingVersionId } }));
  }
  return { teacher, activityId: created.id, code: info.activityCode, groups: info.groups, mappingVersionId: confirmed.mappingVersionId };
}

export async function endActivity(room: Classroom) {
  await ok(await room.teacher.request.post(`/api/teacher/activities/${room.activityId}/end`, { headers: HEADERS, data: { confirmed: true } }));
}

/** Join through the student page, like a student typing on a phone. */
export async function joinAs(page: Page, room: Classroom, groupIndex: number) {
  const group = room.groups[groupIndex];
  await page.goto("/");
  await page.getByLabel("活動碼").fill(room.code);
  await page.getByRole("button", { name: "下一步" }).click();
  await page.getByLabel("組別", { exact: true }).selectOption(group.id);
  await page.getByLabel("組別密碼").fill(group.password);
  await page.getByRole("button", { name: "加入活動" }).click();
}

export async function answer(page: Page, number: string, text: string) {
  await page.getByRole("button", { name: new RegExp(`^第 ${number} 題`) }).click();
  await page.getByLabel("答案").fill(text);
  await page.getByRole("button", { name: "送出答案" }).click();
  await expect(page.getByText("已成功提交")).toBeVisible();
}

/** Read cells from a downloaded workbook with the backend's own Python environment. */
export function readCells(file: string, cells: string[]): Record<string, string | null> {
  const script =
    "import json,sys,openpyxl;ws=openpyxl.load_workbook(sys.argv[1]).worksheets[0];" +
    "print(json.dumps({c: ws[c].value for c in sys.argv[2:]}, ensure_ascii=False))";
  const output = execFileSync("uv", ["run", "python", "-c", script, file, ...cells], {
    cwd: path.join(REPO, "backend"),
    env: { ...process.env, PYTHONUTF8: "1" },
  });
  return JSON.parse(output.toString("utf-8"));
}
