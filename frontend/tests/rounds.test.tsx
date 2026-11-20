// Feature 008 (bonus BF-08): next round from the teacher monitor, per-round results/exports, round label for students.
import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Monitor } from "../src/components/Monitor";
import { ExportPanel, Results } from "../src/components/Results";
import { RoundHistory } from "../src/components/RoundHistory";
import { StudentPage } from "../src/pages/StudentPage";

type Handler = (method: string, path: string, body: unknown) => [number, unknown] | undefined;

function stub(handler: Handler) {
  const calls: { method: string; url: string; body: unknown }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";
      const body = init?.body ? JSON.parse(init.body as string) : undefined;
      calls.push({ method, url: input, body });
      const reply = handler(method, input, body) ?? [404, { error: { code: "RESOURCE_NOT_FOUND", message: "找不到資源。", retryable: false, correlationId: "x" } }];
      return new Response(JSON.stringify(reply[1]), { status: reply[0] });
    }),
  );
  return calls;
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const ENDED = {
  state: "ENDED",
  mappingVersionId: "m1",
  groups: [{ id: "g1", name: "第 1 組", memberCount: 1 }],
  questions: [],
  round: { current: 1, preparing: null, rounds: [{ number: 1, state: "ENDED", mode: "SPEED" }] },
};

describe("teacher monitor (BF-08)", () => {
  it("offers the next round after the end and reports the preparing round", async () => {
    let prepared = false;
    const calls = stub((method, path) => {
      if (path.endsWith("/rounds") && method === "POST") {
        prepared = true;
        return [201, { current: 1, preparing: 2, rounds: [] }];
      }
      if (path.endsWith("/snapshot")) return [200, prepared ? { ...ENDED, round: { ...ENDED.round, preparing: 2 } } : ENDED];
      return undefined;
    });
    const onRound = vi.fn();
    const user = userEvent.setup();
    render(<Monitor activityId="a1" onResults={() => null} onRound={onRound} />);
    await user.click(await screen.findByRole("button", { name: "準備下一輪" }));
    expect(calls.some((c) => c.method === "POST" && c.url.endsWith("/api/teacher/activities/a1/rounds"))).toBe(true);
    await vi.waitFor(() => expect(onRound).toHaveBeenLastCalledWith(expect.objectContaining({ preparing: 2 })));
  });

  it("has no next-round button while the round is running", async () => {
    stub((_m, path) => (path.endsWith("/snapshot") ? [200, { ...ENDED, state: "ACTIVE" }] : undefined));
    render(<Monitor activityId="a1" onResults={() => null} />);
    await screen.findByText("作答中");
    expect(screen.queryByRole("button", { name: "準備下一輪" })).toBeNull();
  });
});

describe("per-round results and export (BF-08)", () => {
  it("reads and exports the chosen round", async () => {
    const calls = stub((method, path) => {
      if (path.includes("/results")) return [200, { state: "ENDED", questions: [], summary: [] }];
      if (path.endsWith("/exports") && method === "POST") return [201, { id: "e1", status: "COMPLETE", noWinners: true, unpreservedObjects: [], downloadPath: "/x" }];
      return undefined;
    });
    const user = userEvent.setup();
    render(<><ExportPanel activityId="a1" round={1} /><Results activityId="a1" teacher round={1} /></>);
    await screen.findByText("逐題結果");
    expect(calls.some((c) => c.url === "/api/activities/a1/results?round=1")).toBe(true);
    expect(screen.getByRole("link", { name: "下載結果 CSV" })).toHaveAttribute("href", "/api/teacher/activities/a1/results.csv?round=1");
    await user.click(screen.getByRole("button", { name: "產生完成版" }));
    expect(calls.find((c) => c.method === "POST")?.body).toMatchObject({ kind: "xlsx", round: 1 });
  });

  it("exports each round by its own source: Google write-back or .xlsx", async () => {
    const calls = stub((m, path) => {
      if (path.includes("/results")) return [200, { state: "ENDED", questions: [], summary: [] }];
      if (m === "POST" && path.endsWith("/exports")) return [201, { id: "e1", kind: "sheets", status: "COMPLETE", noWinners: true, writtenCells: 0, otherChanges: 0, unpreservedObjects: [], downloadPath: null, openUrl: "https://docs.google.com/spreadsheets/d/o1/edit" }];
      return undefined;
    });
    const user = userEvent.setup();
    render(<RoundHistory activityId="a1" current={2} sources={{ 1: "NATIVE_SHEETS", 2: "XLSX" }} />);
    expect(await screen.findByRole("button", { name: "產生完成版" })).toBeInTheDocument();
    await user.selectOptions(screen.getByRole("combobox", { name: "查看哪一輪" }), "1");
    await user.click(await screen.findByRole("button", { name: "寫回原本的 Google 試算表" }));
    await screen.findByText(/本次沒有勝出答案/);
    expect(calls.find((c) => c.method === "POST")?.body).toMatchObject({ kind: "sheets", round: 1 });
  });

  it("lets the teacher pick an earlier round", async () => {
    stub((_m, path) => (path.includes("/results") ? [200, { state: "ENDED", questions: [], summary: [] }] : undefined));
    const user = userEvent.setup();
    render(<RoundHistory activityId="a1" current={2} />);
    const picker = await screen.findByRole("combobox", { name: "查看哪一輪" });
    expect(within(picker).getAllByRole("option").map((o) => o.textContent)).toEqual(["第 1 輪", "第 2 輪"]);
    await user.selectOptions(picker, "1");
    expect(await screen.findByRole("heading", { name: "第 1 輪結果" })).toBeInTheDocument();
  });
});

describe("student page (BF-08)", () => {
  it("shows the round number from round 2 on", async () => {
    stub((_m, path) => {
      if (path === "/api/member/session") return [200, { activityId: "a1", groupId: "g1", groupName: "第 1 組" }];
      if (path.endsWith("/self")) return [200, { state: "ACTIVE", round: 2, ownGroup: { id: "g1", name: "第 1 組" }, mappingVersionId: "m2", questions: [], ownSubmissions: [] }];
      return undefined;
    });
    render(<StudentPage />);
    expect(await screen.findByText("第 2 輪")).toBeInTheDocument();
  });
});


describe("currently judging round 2 (BF-05, BF-06, BF-07, BF-08)", () => {
  it("refreshes open panels after verdict and publication without updating history", async () => {
    let judged = false;
    let published = false;
    const calls = stub((method, url) => {
      const historic = url.endsWith("?round=1");
      if (url.includes("/judgments") && method === "PUT") judged = true;
      if (url.includes("/publish") && method === "POST") published = true;
      if (url.includes("/results") || url.includes("/judgments") || url.includes("/publish")) {
        return [200, {
          state: "ENDED", mode: "CORRECTNESS", published: historic || published, summary: [], questions: [
            { id: "q1", displayNumber: "1", winner: null, parts: [
                { partId: "p1", label: "1", status: judged ? "WINNER" : "UNDETERMINED", winner: judged ? { groupName: "第 1 組" } : null },
              ],
              submissions: [{ groupId: "g1", groupName: "第 1 組", rank: 1, winner: false,
                answers: [{ partId: "p1", label: "1", text: historic ? "old-only" : "new-only" }],
                verdicts: { p1: judged ? "CORRECT" : null } }] },
          ],
        }];
      }
      if (url.includes("/export-preview")) return [200, {
        sourceName: historic ? "old.xlsx" : "new.xlsx", questionCount: 1, targetCells: 1, fillCells: judged ? 1 : 0,
        unsubmittedQuestions: 0, submittedNoWinnerQuestions: 0, submittedNoWinnerParts: 0, csvRows: 1,
        published: historic || published, pendingParts: judged ? 0 : 1,
      }];
      if (url.includes("/review")) return [200, { mode: "CORRECTNESS", questions: [{
        id: "q1", displayNumber: "1", submittedGroups: 1, notSubmittedGroups: 0,
        parts: [{ label: "1", correct: judged ? 1 : 0, wrong: 0, undetermined: judged ? 0 : 1, accuracy: judged ? 1 : null }],
      }] }];
      return undefined;
    });
    const user = userEvent.setup();
    const { rerender } = render(<RoundHistory activityId="a1" current={2} />);
    await screen.findByText("new-only");
    await user.click(screen.getByText("匯出前統計"));
    await user.click(screen.getByText("按題回顧"));
    await screen.findByText("預計回填 0 格");
    await screen.findByRole("table", { name: "按題回顧" });
    await user.click(screen.getByRole("radio", { name: /^對$/ }));
    await screen.findByText("預計回填 1 格");
    expect(await screen.findByRole("table", { name: "按題回顧" })).toHaveTextContent("100%");
    await user.click(screen.getByRole("button", { name: "公布結果" }));
    await vi.waitFor(() => expect(screen.queryByText(/數字依目前判定計算/)).toBeNull());
    expect(await screen.findByText("預計回填 1 格")).toBeInTheDocument();
    expect(await screen.findByRole("table", { name: "按題回顧" })).toHaveTextContent("100%");
    expect(calls.filter(c => c.url.endsWith("/review?round=2"))).toHaveLength(3);
    expect(calls.filter(c => c.url.endsWith("/export-preview?round=2"))).toHaveLength(3);

    await user.selectOptions(screen.getByRole("combobox", { name: "查看哪一輪" }), "1");
    await screen.findByText("old-only");
    expect(screen.queryByText("new-only")).toBeNull();
    expect(screen.queryByRole("button", { name: "公布結果" })).toBeNull();
    rerender(<RoundHistory activityId="a1" current={2} editableCurrent={false} />);
    await user.selectOptions(screen.getByRole("combobox", { name: "查看哪一輪" }), "2");
    await screen.findByText("new-only");
    expect(screen.queryByRole("button", { name: "公布結果" })).toBeNull();
  });
});
