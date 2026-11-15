// Signal (號誌) T100, SC-SIG-003-01/04: in real Chrome, the teacher's waiting band stays compact with the start
// button on the first 1920x1080 screen despite 25 activities and 20 groups, and on a 320x640 phone the student's
// sticky action bar never covers the focused answer box. API replies come from page.route (synthetic data).
// A desktop viewport is not a phone with an on-screen keyboard; that case is not covered here.
import { expect, test } from "./fixtures";
import { WAITING_ID, ACTIVITIES, routeStudent, routeTeacher } from "./signal.fixture";

test("[SIG-003-02/03] 1920x1080 waiting: compact band, start button on the first screen", async ({ page }) => {
  await page.setViewportSize({ width: 1920, height: 1080 });
  await routeTeacher(page);
  await page.goto("/teacher");
  await page.getByRole("button", { name: new RegExp(ACTIVITIES.find((a) => a.id === WAITING_ID)!.activityCode) }).click();
  const start = page.getByRole("button", { name: "開始活動" });
  await expect(start).toBeVisible();
  await page.evaluate(() => window.scrollTo(0, 0));
  const band = page.locator(".signal-band").first();
  const box = (await band.boundingBox())!;
  expect(box.height).toBeLessThanOrEqual(240);
  expect(box.height).toBeLessThanOrEqual(1080 * 0.3);
  await expect(start).toBeInViewport();
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
});

test("[SIG-003-06] 320x640 group question: every focused box stays clear of the sticky action bar", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 });
  const state: Parameters<typeof routeStudent>[1] = {};
  await routeStudent(page, state);
  await page.goto("/");
  await page.getByRole("button", { name: /^第 3 題/ }).click();
  const labels = ["小題 （1） 的答案", "小題 （2） 的答案", "小題 （3） 的答案"];
  for (const label of labels) await page.getByLabel(label).fill(`長答案 ${label} `.repeat(30));

  await page.evaluate(() => window.scrollTo(0, 0));
  await page.getByLabel(labels[0]).click();
  for (let i = 0; i < labels.length; i += 1) {
    if (i > 0) await page.keyboard.press("Tab");
    const geometry = await page.evaluate(() => {
      const focused = document.activeElement as HTMLElement;
      const bar = document.querySelector(".answer-actions") as HTMLElement | null;
      const f = focused.getBoundingClientRect();
      const b = bar?.getBoundingClientRect();
      return { tag: focused.tagName, top: f.top, bottom: f.bottom, barTop: b?.top ?? null, barBottom: b?.bottom ?? null, height: window.innerHeight };
    });
    expect(geometry.tag, labels[i]).toBe("TEXTAREA");
    expect(geometry.barTop, "the action bar exists").not.toBeNull();
    // The focused box plus its 3px ring and 2px offset must be fully visible and not under the bar.
    expect(geometry.top - 5, labels[i]).toBeGreaterThanOrEqual(0);
    const clear = geometry.bottom + 5 <= geometry.barTop! || geometry.top - 5 >= geometry.barBottom!;
    expect(clear, `${labels[i]} is not covered by the action bar`).toBe(true);
    expect(geometry.bottom + 5, labels[i]).toBeLessThanOrEqual(geometry.height);
  }

  await page.getByRole("button", { name: "送出答案" }).click();
  await expect(page.getByText("已成功提交")).toBeVisible();
  await expect(page.locator(".answer-actions")).toHaveCount(0);
});
