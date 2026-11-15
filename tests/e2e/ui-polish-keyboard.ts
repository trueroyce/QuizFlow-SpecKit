// UI polish (003 T083 / 004 T094): walk a page with real Tab presses in Chrome and record every stop.
import type { Page } from "../../frontend/node_modules/@playwright/test";

export interface FocusStop {
  label: string;
  focusVisible: boolean;
  outline: string;
  outlineColor: string;
  order: number; // position of the element in document order
}

/** Press Tab from the top of the page up to `steps` times and describe each focused element. */
export async function walk(page: Page, steps: number): Promise<FocusStop[]> {
  // blur() alone keeps Chrome's sequential-focus starting point where the old focus was (first run of
  // this helper found that). A click on the empty top-left corner moves the starting point to the top.
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.mouse.click(2, 2);
  const stops: FocusStop[] = [];
  for (let i = 0; i < steps; i += 1) {
    await page.keyboard.press("Tab");
    const stop = await page.evaluate(() => {
      const node = document.activeElement as HTMLElement | null;
      if (!node || node === document.body) return null;
      const all = [...document.querySelectorAll("*")];
      const style = getComputedStyle(node);
      return {
        label: `${node.tagName.toLowerCase()} ${(node.getAttribute("aria-label") ?? node.textContent ?? "").trim().slice(0, 30)}`,
        focusVisible: node.matches(":focus-visible"),
        outline: `${style.outlineStyle} ${style.outlineWidth}`,
        outlineColor: style.outlineColor,
        order: all.indexOf(node),
      };
    });
    if (!stop) break;
    if (stops.length > 0 && stop.order <= stops[stops.length - 1].order) break; // wrapped to the browser UI or the top
    stops.push(stop);
  }
  return stops;
}

/** The focus colour from styles.css (--focus: #b35f00). */
export const FOCUS_RGB = "rgb(179, 95, 0)";
