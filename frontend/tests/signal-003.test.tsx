// Signal (號誌) T099: teacher waiting band and student three states. Presentation only; requests and
// payloads must stay as before, and existing accessible names must not change.
import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { StudentPage } from "../src/pages/StudentPage";
import { TeacherPage } from "../src/pages/TeacherPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const NOT_FOUND = { error: { code: "RESOURCE_NOT_FOUND", message: "找不到", retryable: false, correlationId: "x" } };

function mapping(status: "DRAFT" | "CONFIRMED") {
  return {
    mappingVersionId: "m1", revision: 1, status, sourceKind: "XLSX",
    sheets: [{ identity: "0:學習單", name: "學習單", selected: true }],
    confirmSheetQualifier: false, warnings: { unsupportedObjects: [] },
    questions: [{ displayNumber: "1", worksheetIdentity: "0:學習單", sheetName: "學習單", questionText: "題目", issues: [],
      parts: [{ label: "1", anchor: "F4", mergedRange: null, previewText: "", reason: "自動偵測", overwriteConfirmed: false }] }],
  };
}

function teacher(mappingStatus: "DRAFT" | "CONFIRMED") {
  const calls: { method: string; path: string }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (path: string, init?: RequestInit) => {
    calls.push({ method: init?.method ?? "GET", path });
    const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
    if (path === "/api/teacher/session") return reply({ authenticated: true });
    if (path === "/api/teacher/activities") return reply({ activities: [{ id: "a1", activityCode: "ABC123", name: null, state: "WAITING" }] });
    if (path === "/api/teacher/google/status") return reply({ connected: false, email: null, configured: false, unreadable: false, defaultRedirectUri: "x" });
    if (path.endsWith("/snapshot")) return reply({ state: "WAITING", mappingVersionId: null, groups: [], questions: [] });
    if (path.endsWith("/mapping")) return reply(mapping(mappingStatus));
    if (path.endsWith("/join-info")) return reply({ activityCode: "ABC123", groups: [{ id: "g1", name: "第 1 組", password: "FAKE0001" }] });
    return reply(NOT_FOUND, 404);
  }));
  return calls;
}

async function openActivity(user: ReturnType<typeof userEvent.setup>) {
  await user.click(await screen.findByRole("button", { name: /ABC123/ }));
}

describe("teacher waiting band (SIG-003-01 to 03)", () => {
  it("puts a waiting band with the start button first, ahead of the create form and the list", async () => {
    const calls = teacher("CONFIRMED");
    const user = userEvent.setup();
    const { container } = render(<TeacherPage />);
    await openActivity(user);
    const start = await screen.findByRole("button", { name: "開始活動" });
    const band = start.closest(".signal-band")!;
    expect(band).not.toBeNull();
    expect(band).toHaveClass("signal-wait");
    expect(within(band as HTMLElement).getByText("等待中")).toBeInTheDocument();
    expect(within(band as HTMLElement).getByText("□")).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: "開始活動" })).toHaveLength(1);
    expect(band.querySelector(".band-code")).toHaveTextContent("ABC123");
    expect(container.querySelectorAll("strong.code")).toHaveLength(1);
    const create = screen.getByRole("button", { name: "建立活動" });
    expect(band.compareDocumentPosition(create) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(calls.every((call) => call.method === "GET")).toBe(true);
  });

  it("shows only a hint and no start button while the mapping is still a draft", async () => {
    teacher("DRAFT");
    const user = userEvent.setup();
    const { container } = render(<TeacherPage />);
    await openActivity(user);
    await screen.findByRole("button", { name: "確認映射" });
    const band = container.querySelector(".signal-band.signal-wait")!;
    expect(band).not.toBeNull();
    expect(band).toHaveTextContent("映射尚未確認");
    expect(screen.queryByRole("button", { name: "開始活動" })).toBeNull();
  });
});

const SESSION = { activityId: "a1", groupId: "g1", groupName: "第 1 組" };
const QUESTIONS = [
  { id: "q1", displayNumber: "1", parts: [{ id: "p1", label: "1" }] },
  { id: "q2", displayNumber: "2", parts: [{ id: "p2", label: "2" }] },
];

function student(self: () => unknown | Promise<never>, post?: (body: { requestId: string }) => void) {
  const posts: { path: string; body: Record<string, unknown> }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (path: string, init?: RequestInit) => {
    if (path === "/api/member/session") return new Response(JSON.stringify(SESSION));
    if (path.endsWith("/self")) {
      const body = self();
      if (body instanceof Promise) return body;
      return new Response(JSON.stringify(body));
    }
    if (path.endsWith("/submissions")) {
      const body = JSON.parse(init!.body as string);
      posts.push({ path, body });
      post?.(body);
      return new Response(JSON.stringify({ status: "accepted" }), { status: 201 });
    }
    return new Response(JSON.stringify(NOT_FOUND), { status: 404 });
  }));
  return posts;
}

function active(ownSubmissions: unknown[] = []) {
  return { state: "ACTIVE", ownGroup: { id: "g1", name: "第 1 組" }, mappingVersionId: "m1", questions: QUESTIONS, ownSubmissions };
}

function own(requestId: string) {
  return { questionId: "q1", status: "accepted", receiptId: "s1", requestId, answers: [{ partId: "p1", text: "已收答案" }] };
}

describe("student three states (SIG-003-04 to 06)", () => {
  it("shows an answering band and keeps the send button in the action bar", async () => {
    student(() => active());
    const user = userEvent.setup();
    const { container } = render(<StudentPage />);
    await user.click(await screen.findByRole("button", { name: "第 1 題" }));
    const live = container.querySelector(".signal-band.signal-live")!;
    expect(live).not.toBeNull();
    expect(live).toHaveTextContent("作答中");
    expect(live).toHaveTextContent("▶");
    const bar = container.querySelector(".answer-actions")!;
    expect(within(bar as HTMLElement).getByRole("button", { name: "送出答案" })).toBeInTheDocument();
  });

  it("locks the question after my own send: done band, no box, no action bar, same payload", async () => {
    let submissions: unknown[] = [];
    const posts = student(() => active(submissions), (body) => (submissions = [own(body.requestId)]));
    const user = userEvent.setup();
    const { container } = render(<StudentPage />);
    await user.click(await screen.findByRole("button", { name: "第 1 題" }));
    await user.type(screen.getByLabelText("答案"), "我的答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    const sent = await screen.findByText("已成功提交");
    expect(sent.closest(".signal-band")).toHaveClass("signal-done");
    expect(container.querySelector(".signal-band.signal-done")).toHaveTextContent("■");
    expect(container.querySelector("textarea")).toBeNull();
    expect(container.querySelector(".answer-actions")).toBeNull();
    expect(posts[0].path).toBe("/api/activities/a1/questions/q1/submissions");
    expect(Object.keys(posts[0].body).sort()).toEqual(["answers", "mappingVersionId", "requestId"]);
  });

  it("keeps teammate-sent and previously-sent apart from my own send", async () => {
    let submissions: unknown[] = [];
    student(() => active(submissions));
    const user = userEvent.setup();
    render(<StudentPage />);
    await user.click(await screen.findByRole("button", { name: "第 1 題" }));
    await user.type(screen.getByLabelText("答案"), "打到一半");
    submissions = [own("teammate")];
    const member = await screen.findByText("組員已送出", {}, { timeout: 3000 });
    expect(member.closest(".signal-band")).toHaveClass("signal-done");
    cleanup();

    student(() => active([own("earlier")]));
    render(<StudentPage />);
    await user.click(await screen.findByRole("button", { name: "第 1 題（已提交）" }));
    const earlier = await screen.findByText("本組已提交");
    expect(earlier.closest(".signal-band")).toHaveClass("signal-done");
  });

  it("keeps the exact accessible names on question buttons and shows ■ for submitted ones", async () => {
    student(() => active([own("earlier")]));
    render(<StudentPage />);
    const done = await screen.findByRole("button", { name: "第 1 題（已提交）" });
    expect(done).toHaveAttribute("aria-label", "第 1 題（已提交）");
    expect(within(done).getByText("■ 已提交")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "第 2 題" })).toHaveAttribute("aria-label", "第 2 題");
  });

  it("gives waiting and unknown connection their own looks", async () => {
    student(() => ({ state: "WAITING", ownGroup: { id: "g1", name: "第 1 組" } }));
    render(<StudentPage />);
    const waiting = await screen.findByText("等待教師開始活動…");
    expect(waiting.closest(".signal-band")).toHaveClass("signal-wait");
    cleanup();

    // A failed poll (network error) is what turns the connection to unknown; a request that never answers
    // keeps the initial "connected" value, which the first draft of this test wrongly relied on.
    student(() => Promise.reject(new TypeError("offline")) as Promise<never>);
    render(<StudentPage />);
    const unknown = await screen.findByText("連線中斷，狀態未知，正在重新連線…");
    expect(unknown).toHaveClass("signal-unknown");
  });
});
