// T051: the student side on phone sizes, offline behaviour and privacy, in a real browser.
import { answer, classroom, endActivity, expect, joinAs, test } from "./fixtures";

test("[QF-M06-04] the waiting screen shows no questions before the start", async ({ browser }) => {
  const room = await classroom(browser, false);
  const page = await (await browser.newContext()).newPage();
  await joinAs(page, room, 0);
  await expect(page.getByText("等待教師開始活動")).toBeVisible();
  await expect(page.getByRole("navigation", { name: "題目清單" })).toHaveCount(0);
});

for (const width of [320, 375, 768]) {
  test(`[QF-M06-05][SK-UX01] results are readable at ${width}px without sideways scrolling`, async ({ browser }) => {
    const room = await classroom(browser);
    const context = await browser.newContext({ viewport: { width, height: 740 }, reducedMotion: "reduce" });
    const page = await context.newPage();
    await joinAs(page, room, 0);
    await answer(page, "1", "CPU");
    await endActivity(room);

    await expect(page.getByText("最快有效提交 第 1 組")).toBeVisible();
    await expect(page.getByText("無人有效提交").first()).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow).toBeLessThanOrEqual(0);
  });
}

test("[SK-UX01] a student can answer with the keyboard only", async ({ browser }) => {
  const room = await classroom(browser);
  const page = await (await browser.newContext()).newPage();
  await joinAs(page, room, 0);
  await page.getByRole("button", { name: "第 1 題" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByLabel("答案")).toBeFocused();
  await page.keyboard.type("鍵盤作答");
  await page.keyboard.press("Tab");
  await page.keyboard.press("Enter");
  await expect(page.getByText("已成功提交")).toBeVisible();
});

test("[QF-M04-03] going offline shows an unknown state, never a success", async ({ browser }) => {
  const room = await classroom(browser);
  const context = await browser.newContext();
  const page = await context.newPage();
  await joinAs(page, room, 0);
  await page.getByRole("button", { name: "第 1 題" }).click();
  await page.getByLabel("答案").fill("離線答案");
  await context.setOffline(true);
  await page.getByRole("button", { name: "送出答案" }).click();
  await expect(page.getByRole("alert")).toContainText("結果未知");
  await expect(page.getByText("已成功提交")).toHaveCount(0);
  await expect(page.getByText(/連線中斷，狀態未知/)).toBeVisible({ timeout: 15_000 });
  await context.setOffline(false);
  await page.getByRole("button", { name: "送出答案" }).click();
  await expect(page.getByText("已成功提交")).toBeVisible();
});

test("[QF-M06-04] a group never sees another group's answers during the activity", async ({ browser }) => {
  const room = await classroom(browser);
  const a = await (await browser.newContext()).newPage();
  const b = await (await browser.newContext()).newPage();
  await joinAs(a, room, 0);
  await joinAs(b, room, 1);
  await answer(b, "1", "B 組機密答案");
  await a.reload();
  await expect(a.getByRole("button", { name: "第 1 題" })).toBeVisible();
  await expect(a.getByText("B 組機密答案")).toHaveCount(0);
  await a.getByRole("button", { name: "第 1 題" }).click();
  await expect(a.getByRole("button", { name: "送出答案" })).toBeEnabled();
});
