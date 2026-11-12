import { act, cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { Results } from "../src/components/Results";

const QUESTIONS = [1, 2, 3].map((n) => ({
  id: `q${n}`,
  displayNumber: String(n),
  winner: n === 2 ? null : { groupId: "g1", groupName: "第 1 組" },
  submissions:
    n === 2 ? [] : [{ groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, answers: [{ partId: `p${n}`, label: String(n), text: `答案${n}` }] }],
}));

function stub(state = "ENDED") {
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ state, questions: QUESTIONS }))));
}

beforeEach(() => window.sessionStorage.clear());

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("[QF-M07-07] results reveal", () => {
  it("never hides a result from the page, and the teacher can still export while it plays", async () => {
    stub();
    render(<Results activityId="a1" teacher />);

    expect(await screen.findByText("結果揭曉中…")).toBeInTheDocument();
    for (const n of [1, 3]) expect(screen.getByText(`答案${n}`)).toBeInTheDocument();
    expect(screen.getAllByRole("article")).toHaveLength(3);
    expect(screen.getByRole("link", { name: "下載結果 CSV" })).toHaveAttribute("href", "/api/teacher/activities/a1/results.csv");
    const delays = screen.getAllByRole("article").map((item) => item.style.animationDelay);
    expect(delays).toEqual(["0ms", "700ms", "1400ms"]);
  });

  it("can be skipped at once, and the results stay the same", async () => {
    stub();
    const user = userEvent.setup();
    render(<Results activityId="a1" />);

    // Wait for the reveal itself: the results are on the page one render before it starts.
    expect(await screen.findByText("結果揭曉中…")).toBeInTheDocument();
    const before = screen.getAllByRole("article").map((item) => item.textContent);
    await user.click(screen.getByRole("button", { name: "略過動畫，直接看全部結果" }));
    expect(screen.queryByText("結果揭曉中…")).toBeNull();
    const after = screen.getAllByRole("article");
    expect(after.map((item) => item.textContent)).toEqual(before);
    expect(after.every((item) => item.className === "result" && item.style.animationDelay === "")).toBe(true);
  });

  it("ends by itself and does not play again for the same activity", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    stub();
    const first = render(<Results activityId="a1" />);
    expect(await screen.findByText("結果揭曉中…")).toBeInTheDocument();
    await act(async () => {
      await vi.advanceTimersByTimeAsync(3 * 700 + 600);
    });
    expect(screen.queryByText("結果揭曉中…")).toBeNull();
    first.unmount();

    render(<Results activityId="a1" />);
    expect(await screen.findByText("答案1")).toBeInTheDocument();
    expect(screen.queryByText("結果揭曉中…")).toBeNull();
  });

  it("does not play for results the teacher reads before the activity has ended", async () => {
    stub("ACTIVE");
    render(<Results activityId="a1" teacher />);
    expect(await screen.findByText("答案1")).toBeInTheDocument();
    expect(screen.queryByText("結果揭曉中…")).toBeNull();
  });

  it("keeps a long activity short: fifty questions finish within eight seconds", async () => {
    const many = Array.from({ length: 50 }, (_, i) => ({ id: `q${i}`, displayNumber: String(i + 1), winner: null, submissions: [] }));
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ state: "ENDED", questions: many }))));
    render(<Results activityId="a2" />);
    expect(await screen.findByText("結果揭曉中…")).toBeInTheDocument();
    const items = screen.getAllByRole("article");
    expect(items[49].style.animationDelay).toBe("7840ms");
  });
});
