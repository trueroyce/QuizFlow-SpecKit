
import { readFileSync } from "node:fs";
import path from "node:path";
import { answer, classroom, endActivity, expect, joinAs, REPO, test } from "./fixtures";

const HEADERS = { "X-QuizFlow-CSRF": "1", Origin: "http://127.0.0.1:8765" };
const GROUPED = path.join(REPO, "tests/fixtures/workbooks/軟工期末專案_題組_範例.xlsx");

test("a real second correctness round refreshes review and export figures without mixing historical answers", async ({ browser }) => {
  const room = await classroom(browser, false);
  const teacher = await room.teacher.newPage();
  const projector = await room.teacher.newPage();
  const a = await browser.newPage();
  const b = await browser.newPage();
  const base = `/api/teacher/activities/${room.activityId}`;
  const api = room.teacher.request;
  await teacher.goto("/teacher");
  await teacher.getByRole("button", { name: new RegExp(room.code) }).click();
  await projector.goto(`/teacher/projector?activity=${room.activityId}`);
  await expect(projector.getByRole("heading", { name: "等待開始" })).toBeVisible();
  await expect(projector.getByRole("img", { name: /QR/ })).toHaveCount(0);

  await joinAs(a, room, 0);
  await joinAs(b, room, 1);
  await teacher.getByRole("button", { name: "開始活動", exact: true }).click();
  await expect(projector.getByRole("heading", { name: "作答中" })).toBeVisible();
  await answer(a, "1", "round-one-only");
  await endActivity(room);
  await teacher.getByRole("button", { name: "準備下一輪" }).click();
  await expect(teacher.getByRole("heading", { name: "第 2 輪準備中" })).toBeVisible();
  await expect(teacher.getByText("round-one-only", { exact: true })).toBeVisible();
  await expect(teacher.getByRole("button", { name: "公布結果" })).toHaveCount(0);
  await expect(a.getByText("round-one-only", { exact: true })).toBeVisible();
  await expect(projector.getByRole("heading", { name: "活動已結束" })).toBeVisible();

  const uploaded = await api.post(`${base}/workbooks`, {
    headers: HEADERS, multipart: { file: { name: "grouped.xlsx", mimeType: "application/octet-stream", buffer: readFileSync(GROUPED) } },
  });
  expect(uploaded.ok(), await uploaded.text()).toBeTruthy();
  const draft = await uploaded.json();
  expect((await api.put(`${base}/mode`, { headers: HEADERS, data: { mode: "CORRECTNESS" } })).ok()).toBeTruthy();
  const confirm = await api.post(`${base}/mapping/confirm`, { headers: HEADERS, data: { expectedRevision: draft.revision } });
  expect(confirm.ok(), await confirm.text()).toBeTruthy();
  await teacher.reload();
  await teacher.getByRole("button", { name: new RegExp(room.code) }).click();
  await expect(teacher.getByRole("heading", { name: "第 2 輪準備中" })).toBeVisible();
  await teacher.getByRole("button", { name: "開始活動", exact: true }).click();

  for (const [member, answers] of [[a, ["a-one", "a-two"]], [b, ["b-one", "b-two"]]] as const) {
    await expect(member.getByText("第 2 輪", { exact: true })).toBeVisible();
    await member.getByRole("button", { name: /^第 1 題/ }).click();
    await member.getByRole("textbox").nth(0).fill(answers[0]);
    await member.getByRole("textbox").nth(1).fill(answers[1]);
    await member.getByRole("button", { name: "送出答案" }).click();
    await expect(member.getByText("已成功提交")).toBeVisible();
  }
  await endActivity(room);
  await expect(a.getByText("等待教師公布結果")).toBeVisible();
  await expect(projector.getByRole("heading", { name: "等待公布" })).toBeVisible();
  await expect(projector.getByText("a-one")).toHaveCount(0);
  await expect(projector.getByRole("button")).toHaveCount(0);
  await expect(teacher.getByRole("heading", { name: "第 2 輪結果" })).toBeVisible();

  const stalePublish = await api.post(`${base}/publish?expected_round=1`, { headers: HEADERS });
  expect(stalePublish.status()).toBe(409);
  expect((await stalePublish.json()).error.code).toBe("ROUND_CHANGED");
  await teacher.getByText("匯出前統計", { exact: true }).click();
  await teacher.getByText("按題回顧", { exact: true }).click();
  await expect(teacher.getByText("預計回填 0 格")).toBeVisible();
  const setVerdict = (name: string, value: string) =>
    teacher.getByRole("group", { name, exact: true }).getByRole("radio", { name: value, exact: true }).click();
  await setVerdict("第 1 組 （1） 判定", "對");
  await setVerdict("第 2 組 （2） 判定", "對");
  await expect(teacher.getByText("預計回填 1 格")).toBeVisible();
  await setVerdict("第 1 組 （2） 判定", "錯");
  await expect(teacher.getByText("預計回填 2 格")).toBeVisible();
  await expect(teacher.getByRole("table", { name: "按題回顧" }).getByText("50%")).toBeVisible();
  await teacher.getByRole("button", { name: "公布結果" }).click();
  await expect(teacher.getByText(/已公布，判定已鎖定/)).toBeVisible();
  await expect(teacher.getByText(/數字依目前判定計算/)).toHaveCount(0);
  await expect(teacher.getByText("預計回填 2 格")).toBeVisible();
  await expect(a.getByText("（1）勝出：第 1 組").first()).toBeVisible();
  await expect(a.getByText("（2）勝出：第 2 組").first()).toBeVisible();
  await expect(projector.getByRole("heading", { name: "活動已結束" })).toBeVisible();
  await expect(projector.getByText("a-one")).toHaveCount(0);

  const csv2 = await api.get(`${base}/results.csv?round=2`);
  expect(csv2.ok()).toBeTruthy();
  const second = await csv2.text();
  expect(second).toContain("a-one");
  expect(second).toContain("b-two");
  expect(second).not.toContain("round-one-only");
  await teacher.getByRole("combobox", { name: "查看哪一輪" }).selectOption("1");
  await expect(teacher.getByRole("heading", { name: "第 1 輪結果" })).toBeVisible();
  await expect(teacher.getByText("round-one-only", { exact: true })).toBeVisible();
  await expect(teacher.getByText("a-one", { exact: true })).toHaveCount(0);
  await expect(teacher.getByRole("button", { name: "公布結果" })).toHaveCount(0);
  const csv1 = await api.get(`${base}/results.csv?round=1`);
  expect(csv1.ok()).toBeTruthy();
  const first = await csv1.text();
  expect(first).toContain("round-one-only");
  expect(first).not.toContain("a-one");
});
