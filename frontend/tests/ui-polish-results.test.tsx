// T088 (004 UI polish): ending, the completed workbook, results and reveal are restyled only.
// Ranks, reveal timing, requests and payloads stay exactly as before.
import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ExportPanel, Results } from "../src/components/Results";
import { TeacherPage } from "../src/pages/TeacherPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  window.sessionStorage.clear();
});

const LONG = "長答案".repeat(666) + "完";
const NOT_FOUND = { error: { code: "RESOURCE_NOT_FOUND", message: "找不到", retryable: false, correlationId: "x" } };

const RESULTS = {
  state: "ENDED",
  summary: [
    { groupId: "g1", groupName: "第 1 組", submitted: 1, fastest: 1 },
    { groupId: "g2", groupName: "第 2 組", submitted: 1, fastest: 0 },
  ],
  questions: [
    {
      id: "q1", displayNumber: "1", winner: { groupId: "g1", groupName: "第 1 組" },
      submissions: [
        { groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, answers: [{ partId: "p1", label: "1", text: LONG }] },
        { groupId: "g2", groupName: "第 2 組", rank: 2, winner: false, answers: [{ partId: "p1", label: "1", text: "短答案" }] },
      ],
    },
    { id: "q2", displayNumber: "2", winner: null, submissions: [] },
  ],
};

function snapshot(state: string) {
  return {
    state, mappingVersionId: "m1",
    groups: [{ id: "g1", name: "第 1 組", memberCount: 1 }, { id: "g2", name: "第 2 組", memberCount: 1 }],
    questions: [
      { id: "q1", displayNumber: "1", sheetName: "學習單", submitCount: 2,
        submissions: [{ groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, answers: [{ partId: "p1", label: "1", text: "監控答案" }] }] },
      { id: "q2", displayNumber: "2", sheetName: "學習單", submitCount: 0, submissions: [] },
    ],
  };
}

function teacher(initial: "ACTIVE" | "ENDED") {
  let phase: string = initial;
  const calls: { method: string; path: string; body: unknown }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";
      calls.push({ method, path, body: typeof init?.body === "string" ? JSON.parse(init.body) : null });
      const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
      if (path === "/api/teacher/session") return reply({ authenticated: true });
      if (path === "/api/teacher/activities") return reply({ activities: [{ id: "a1", activityCode: "AAA111", name: null, state: initial }] });
      if (path === "/api/teacher/google/status") return reply({ connected: false, email: null, configured: false, unreadable: false, defaultRedirectUri: "x" });
      if (path.endsWith("/snapshot")) return reply(snapshot(phase));
      if (path.endsWith("/join-info")) return reply({ activityCode: "AAA111", groups: [] });
      if (path.endsWith("/end") && method === "POST") {
        phase = "ENDED";
        return reply({ state: "ENDED" });
      }
      if (path.endsWith("/results")) return reply(RESULTS);
      if (path.endsWith("/exports") && method === "POST") {
        return reply({ id: "e1", status: "COMPLETE", noWinners: false, unpreservedObjects: ["圖片：a.png"], downloadPath: "/api/x/download" }, 201);
      }
      return reply(NOT_FOUND, 404);
    }),
  );
  return calls;
}

function currentStep() {
  const list = screen.getByRole("list", { name: "教學步驟" });
  const items = within(list).getAllByRole("listitem");
  const current = items.find((li) => li.getAttribute("aria-current") === "step");
  return current ? items.indexOf(current) + 1 : null;
}

async function open(user: ReturnType<typeof userEvent.setup>) {
  await user.click(await screen.findByRole("button", { name: /AAA111/ }));
}

describe("ending the activity (UI-004-01, UI-004-02)", () => {
  it("shows a sixth step and marks it once the activity has ended", async () => {
    teacher("ENDED");
    const user = userEvent.setup();
    render(<TeacherPage />);
    await open(user);
    const list = screen.getByRole("list", { name: "教學步驟" });
    expect(within(list).getAllByRole("listitem").at(-1)).toHaveTextContent("6 結束並下載完成版");
    await vi.waitFor(() => expect(currentStep()).toBe(6));
  });

  it("stays on step 5 after cancelling, and moves to 6 after confirming", async () => {
    const calls = teacher("ACTIVE");
    const user = userEvent.setup();
    render(<TeacherPage />);
    await open(user);
    await user.click(await screen.findByRole("button", { name: "結束活動" }));
    const dialog = screen.getByRole("alertdialog", { name: "確認結束活動" });
    expect(dialog).toHaveClass("end-confirm");
    expect(within(dialog).getByRole("button", { name: "確認結束" })).toHaveClass("danger");
    expect(within(dialog).getByRole("button", { name: "取消" })).toHaveClass("secondary");
    await user.click(within(dialog).getByRole("button", { name: "取消" }));
    expect(currentStep()).toBe(5);

    await user.click(screen.getByRole("button", { name: "結束活動" }));
    await user.click(screen.getByRole("button", { name: "確認結束" }));
    await vi.waitFor(() => expect(currentStep()).toBe(6));
    const end = calls.filter((call) => call.method === "POST");
    expect(end).toEqual([{ method: "POST", path: "/api/teacher/activities/a1/end", body: { confirmed: true } }]);
  });
});

describe("completed workbook (UI-004-03)", () => {
  it("comes before the results and the monitor list once ended", async () => {
    teacher("ENDED");
    const user = userEvent.setup();
    render(<TeacherPage />);
    await open(user);
    const panel = await screen.findByRole("heading", { name: "完成版學習單" });
    const results = await screen.findByRole("heading", { name: "逐題結果" });
    const monitor = screen.getByText("第 1 題：2 組已提交");
    expect(panel.compareDocumentPosition(results) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(panel.compareDocumentPosition(monitor) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  it("keeps the main button, notices and download together, with the same request", async () => {
    const calls = teacher("ENDED");
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" />);
    const make = screen.getByRole("button", { name: "產生完成版" });
    expect(make).not.toHaveClass("secondary");
    await user.click(make);
    const link = await screen.findByRole("link", { name: "下載完成版（.xlsx）" });
    expect(link).toHaveClass("button-link");
    const panel = make.closest("section")!;
    expect(panel).toHaveClass("export-panel");
    expect(within(panel).getByText("以下物件未保留：圖片：a.png")).toBeInTheDocument();
    const post = calls.find((call) => call.method === "POST")!;
    expect(post.path).toBe("/api/teacher/activities/a1/exports");
    expect(Object.keys(post.body as object).sort()).toEqual(["kind", "operationId"]);
  });
});

describe("results table (UI-004-04 to 06)", () => {
  function results(state = "ENDED") {
    const calls: string[] = [];
    vi.stubGlobal("fetch", vi.fn(async (path: string) => {
      calls.push(path);
      return new Response(JSON.stringify({ ...RESULTS, state }));
    }));
    return calls;
  }

  it("gives the answer column the room and keeps a long answer whole", async () => {
    const calls = results();
    render(<Results activityId="a1" />);
    const cell = await screen.findByText(LONG);
    expect(cell).toHaveClass("answer-text");
    expect(cell.textContent).toBe(LONG);
    const table = cell.closest("table")!;
    expect(table).toHaveClass("result-table");
    expect(table).toHaveClass("answers");
    expect(table.querySelectorAll("colgroup col")).toHaveLength(3);
    expect(calls).toEqual(["/api/activities/a1/results"]);
  });

  it("marks my group's rows with text, in the results and the summary", async () => {
    results();
    render(<Results activityId="a1" highlightGroupId="g1" />);
    const summary = await screen.findByRole("table", { name: "參與摘要" });
    expect(summary).toHaveClass("result-table");
    const ownRows = document.querySelectorAll("tr.own");
    expect(ownRows).toHaveLength(2);
    ownRows.forEach((row) => expect(within(row as HTMLElement).getByText("本組")).toHaveClass("own-tag"));
    expect(screen.getAllByText("本組")).toHaveLength(2);
  });

  it("says nobody answered with no empty table, and styles the CSV link like the others", async () => {
    results();
    render(<Results activityId="a1" teacher />);
    const nobody = await screen.findByText("無人有效提交");
    expect(nobody.closest("article")!.querySelector("table")).toBeNull();
    expect(screen.getByRole("link", { name: "下載結果 CSV" })).toHaveClass("button-link");
  });
});
