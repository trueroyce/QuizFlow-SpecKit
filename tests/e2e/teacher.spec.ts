// T045: the teacher's full classroom flow in a real browser, with three isolated student contexts.
import { OFFICIAL_SINGLE, answer, expect, joinAs, readCells, test } from "./fixtures";

test("[QF-M05-01][QF-M05-02][QF-M05-03][QF-M05-04][QF-M07-04][QF-S09] teacher and groups A and B complete a class", async ({ browser }) => {
  const teacherContext = await browser.newContext({ acceptDownloads: true });
  const teacher = await teacherContext.newPage();
  await teacher.goto("/teacher");
  await teacher.getByLabel("教師密碼").fill(process.env.QUIZFLOW_E2E_TEACHER_PASSWORD!);
  await teacher.getByRole("button", { name: "登入" }).click();
  await teacher.getByLabel("組數").fill("2");
  await teacher.getByRole("button", { name: "建立活動" }).click();

  const code = (await teacher.locator("strong.code").innerText()).trim();
  const rows = teacher.locator("table tbody tr");
  await expect(rows).toHaveCount(2);
  const passwords = [await rows.nth(0).locator("td.code").innerText(), await rows.nth(1).locator("td.code").innerText()];

  await teacher.getByLabel("學習單檔案（.xlsx）").setInputFiles(OFFICIAL_SINGLE);
  await teacher.getByRole("button", { name: "匯入" }).click();
  await expect(teacher.getByText("電腦系統中負責執行程式指令")).toBeVisible();
  await teacher.getByRole("button", { name: "確認映射" }).click();
  await teacher.getByRole("button", { name: "開始活動" }).click();
  await expect(teacher.getByText(/活動階段：進行中/)).toBeVisible();

  const groupIds = await teacherContext.request
    .get(`/api/join-options?activityCode=${code}`)
    .then((r) => r.json())
    .then((body) => body.groups.map((g: { id: string }) => g.id));
  const room = { code, groups: [0, 1].map((i) => ({ id: groupIds[i], name: `第 ${i + 1} 組`, password: passwords[i] })) };

  const contexts = await Promise.all([browser.newContext(), browser.newContext(), browser.newContext()]);
  const [a1, a2, b1] = await Promise.all(contexts.map((c) => c.newPage()));
  await joinAs(a1, room as never, 0);
  await joinAs(a2, room as never, 0);
  await joinAs(b1, room as never, 1);

  await answer(a1, "1", "CPU");
  await expect(a2.getByRole("button", { name: "第 1 題（已提交）" })).toBeVisible();
  await answer(b1, "1", "中央處理器");
  await answer(b1, "2", "0");

  await expect(teacher.getByText("第 1 題：2 組已提交")).toBeVisible();
  await expect(teacher.getByText("第 2 題：1 組已提交")).toBeVisible();

  await teacher.getByRole("button", { name: "結束活動" }).click();
  await expect(teacher.getByRole("alertdialog")).toContainText("已有提交的題目 2 題／共 6 題");
  await teacher.getByRole("button", { name: "取消" }).click();
  await expect(teacher.getByText(/活動階段：進行中/)).toBeVisible();
  await teacher.getByRole("button", { name: "結束活動" }).click();
  await teacher.getByRole("button", { name: "確認結束" }).click();
  await expect(teacher.getByText(/活動階段：已結束/)).toBeVisible();

  await expect(b1.getByText("活動已結束")).toBeVisible();
  await expect(b1.getByText("最快有效提交 第 1 組")).toBeVisible();

  await teacher.getByRole("button", { name: "產生完成版" }).click();
  const downloadPromise = teacher.waitForEvent("download");
  await teacher.getByRole("link", { name: "下載完成版（.xlsx）" }).click();
  const download = await downloadPromise;
  expect(download.suggestedFilename()).toBe("軟工期末專案_單題_範例_完成版.xlsx");
  const file = test.info().outputPath("completed.xlsx");
  await download.saveAs(file);
  expect(readCells(file, ["G5", "G7", "G9", "C5"])).toEqual({
    G5: "CPU",
    G7: "0",
    G9: null,
    C5: "電腦系統中負責執行程式指令、處理資料的核心硬體元件，通常被稱為電腦的大腦，它的英文縮寫是什麼？",
  });

  await Promise.all([teacherContext.close(), ...contexts.map((c) => c.close())]);
});
