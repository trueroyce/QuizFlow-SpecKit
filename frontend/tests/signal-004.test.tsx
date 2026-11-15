// Signal (號誌) T104: the monitor's answering/ended band and the fastest-first results overview.
// Presentation only: requests, ranks, texts used by existing tests and the reveal behaviour stay the same.
import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Monitor } from "../src/components/Monitor";
import { Results } from "../src/components/Results";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  window.sessionStorage.clear();
});

function snapshot(state: "ACTIVE" | "ENDED") {
  return {
    state, mappingVersionId: "m1",
    groups: [{ id: "g1", name: "第 1 組", memberCount: 2 }, { id: "g2", name: "第 2 組", memberCount: 1 }],
    questions: [
      { id: "q1", displayNumber: "1", sheetName: "學習單", submitCount: 1,
        submissions: [{ groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, answers: [{ partId: "p1", label: "1", text: "監控答案" }] }] },
      { id: "q2", displayNumber: "2", sheetName: "學習單", submitCount: 0, submissions: [] },
    ],
  };
}

function monitorApi(state: "ACTIVE" | "ENDED") {
  const calls: { method: string; path: string }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (path: string, init?: RequestInit) => {
    calls.push({ method: init?.method ?? "GET", path });
    return new Response(JSON.stringify(snapshot(state)));
  }));
  return calls;
}

describe("monitor band (SIG-003-02, SIG-004-06)", () => {
  it("answering: dark band with the big status, the end button and the summary, each existing text once", async () => {
    const calls = monitorApi("ACTIVE");
    const user = userEvent.setup();
    const { container } = render(<Monitor activityId="a1" activityCode="ABC123" onResults={() => null} />);
    const end = await screen.findByRole("button", { name: "結束活動" });
    const band = end.closest(".signal-band") as HTMLElement;
    expect(band).toHaveClass("signal-live");
    expect(within(band).getByText("作答中")).toBeInTheDocument();
    expect(within(band).getByText("▶")).toBeInTheDocument();
    expect(within(band).getByText(/活動階段：進行中/)).toBeInTheDocument();
    expect(within(band).getByText("提交進度：1／2 題")).toBeInTheDocument();
    expect(within(band).getByText("已加入：3 人")).toBeInTheDocument();
    expect(band.querySelector(".band-code")).toHaveTextContent("ABC123");
    expect(screen.getAllByText(/連線：/)).toHaveLength(1);
    expect(screen.getAllByText(/最後更新：/)).toHaveLength(1);
    expect(screen.getAllByText(/活動階段：/)).toHaveLength(1);
    expect(container.querySelectorAll("strong.code")).toHaveLength(0);

    await user.click(end);
    expect(band.contains(screen.getByRole("alertdialog", { name: "確認結束活動" }))).toBe(true);
    expect(calls.every((call) => call.method === "GET")).toBe(true);
  });

  it("ended: done band with ■ and the existing phase text, results right after it", async () => {
    monitorApi("ENDED");
    render(<Monitor activityId="a1" onResults={() => <p>結果區</p>} />);
    const after = await screen.findByText("結果區");
    const band = document.querySelector(".signal-band") as HTMLElement;
    expect(band).toHaveClass("signal-done");
    expect(within(band).getByText("已定案")).toBeInTheDocument();
    expect(within(band).getByText("■")).toBeInTheDocument();
    expect(within(band).getByText(/活動階段：已結束/)).toBeInTheDocument();
    expect(band.compareDocumentPosition(after) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(screen.queryByRole("button", { name: "結束活動" })).toBeNull();
  });
});

const RESULTS = {
  state: "ENDED",
  summary: [{ groupId: "g1", groupName: "第 1 組", submitted: 1, fastest: 1 }, { groupId: "g2", groupName: "第 2 組", submitted: 1, fastest: 0 }],
  questions: [
    { id: "q1", displayNumber: "1", winner: { groupId: "g1", groupName: "第 1 組" },
      submissions: [
        { groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, answers: [{ partId: "p1", label: "1", text: "甲答案" }] },
        { groupId: "g2", groupName: "第 2 組", rank: 2, winner: false, answers: [{ partId: "p1", label: "1", text: "乙答案" }] },
      ] },
    { id: "q2", displayNumber: "2", winner: null, submissions: [] },
    { id: "q3", displayNumber: "3", sheetName: "第二張", winner: { groupId: "g2", groupName: "第 2 組" },
      submissions: [{ groupId: "g2", groupName: "第 2 組", rank: 1, winner: true, answers: [{ partId: "p3", label: "3", text: "丙答案" }] }] },
  ],
};

describe("results overview (SIG-004-01 to 05)", () => {
  it("puts every question's fastest group first, then the summary, then the details", async () => {
    const calls: string[] = [];
    vi.stubGlobal("fetch", vi.fn(async (path: string) => {
      calls.push(path);
      return new Response(JSON.stringify(RESULTS));
    }));
    render(<Results activityId="a1" />);
    const overview = await screen.findByRole("list", { name: "每題最快有效提交" });
    expect(overview.tagName).toBe("OL");
    const items = within(overview).getAllByRole("listitem");
    expect(items.map((li) => li.textContent)).toEqual(["題號 1第 1 組", "題號 2本題無人有效提交", "題號 3（第二張）第 2 組"]);
    expect(items[1]).toHaveClass("ov-none");
    expect(overview.querySelector("article")).toBeNull();

    const summary = screen.getByRole("table", { name: "參與摘要" });
    const firstDetail = screen.getAllByRole("article")[0];
    expect(overview.compareDocumentPosition(summary) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(summary.compareDocumentPosition(firstDetail) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();

    const note = screen.getByText(/不代表答案正確/, { selector: "p" });
    expect(note.compareDocumentPosition(overview) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();

    const fastest = screen.getByText("最快有效提交 第 1 組");
    expect(fastest).toHaveClass("fastest");
    expect(fastest).not.toHaveClass("winner");
    expect(calls).toEqual(["/api/activities/a1/results"]);
  });
});
