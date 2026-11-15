// T078 (003 UI polish): presentation only. The steps, the optional Google block and the answer feedback
// are checked here; requests and payloads must stay exactly as before the polish.
import { act, cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { StudentPage } from "../src/pages/StudentPage";
import { GoogleAccountPanel, TeacherPage } from "../src/pages/TeacherPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "/");
});

const NOT_FOUND = { error: { code: "RESOURCE_NOT_FOUND", message: "尚未匯入學習單。", retryable: false, correlationId: "x" } };
const GOOGLE_NOT_SET = {
  connected: false, email: null, configured: false, pickerConfigured: false, source: null,
  unreadable: false, redirectUri: null, defaultRedirectUri: "http://127.0.0.1:8000/api/teacher/google/callback",
};

function mappingView(status: "DRAFT" | "CONFIRMED") {
  return {
    mappingVersionId: "m1", revision: 1, status, sourceKind: "XLSX",
    sheets: [{ identity: "0:學習單", name: "學習單", selected: true }],
    confirmSheetQualifier: false, warnings: { unsupportedObjects: [] },
    questions: [{ displayNumber: "1", worksheetIdentity: "0:學習單", sheetName: "學習單", questionText: "題目", issues: [],
      parts: [{ label: "1", anchor: "F4", mergedRange: null, previewText: "", reason: "自動偵測", overwriteConfirmed: false }] }],
  };
}

interface TeacherWorld {
  activities: { id: string; activityCode: string; name: string | null; state: string }[];
  snapshot?: Record<string, string>; // activity id -> phase; missing means the request never answers
  mapping?: Record<string, "DRAFT" | "CONFIRMED" | null>;
}

function teacher(world: TeacherWorld) {
  const calls: { method: string; path: string; body: unknown }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn((path: string, init?: RequestInit) => {
      calls.push({ method: init?.method ?? "GET", path, body: typeof init?.body === "string" ? JSON.parse(init.body) : null });
      const reply = (body: unknown, status = 200) => Promise.resolve(new Response(JSON.stringify(body), { status }));
      if (path === "/api/teacher/session") return reply({ authenticated: true });
      if (path === "/api/teacher/activities") return reply({ activities: world.activities });
      if (path === "/api/teacher/google/status") return reply(GOOGLE_NOT_SET);
      const match = /^\/api\/teacher\/activities\/([^/]+)\/(snapshot|mapping|join-info)$/.exec(path);
      if (match) {
        const [, id, kind] = match;
        if (kind === "join-info") return reply({ activityCode: "ABC123", groups: [] });
        if (kind === "snapshot") {
          const phase = world.snapshot?.[id];
          if (phase === undefined) return new Promise<Response>(() => undefined);
          return reply({ state: phase, mappingVersionId: null, groups: [], questions: [] });
        }
        const status = world.mapping?.[id];
        return status ? reply(mappingView(status)) : reply(NOT_FOUND, 404);
      }
      return reply(NOT_FOUND, 404);
    }),
  );
  return calls;
}

function steps() {
  return screen.getByRole("list", { name: "教學步驟" });
}

function currentStep() {
  const item = within(steps()).queryAllByRole("listitem").find((li) => li.getAttribute("aria-current") === "step");
  return item ? within(steps()).getAllByRole("listitem").indexOf(item) + 1 : null;
}

async function openActivity(user: ReturnType<typeof userEvent.setup>, code: string) {
  await user.click(await screen.findByRole("button", { name: new RegExp(code) }));
}

describe("teacher steps (UI-003-01, SC-UI-003-02)", () => {
  // 004 (T091) adds the shared sixth step; ACTIVE stays step 5 and only ENDED moves to 6.
  it("lists the six shared steps and starts at step 1 when no activity is chosen", async () => {
    teacher({ activities: [] });
    render(<TeacherPage />);
    await screen.findByRole("button", { name: "建立活動" });
    const items = within(steps()).getAllByRole("listitem").map((li) => li.textContent);
    expect(items).toEqual(["1 建立活動", "2 匯入 xlsx", "3 預覽、校正並確認映射", "4 開始", "5 監控", "6 結束並下載完成版"]);
    expect(currentStep()).toBe(1);
  });

  it.each([
    [null, "WAITING", 2],
    ["DRAFT", "WAITING", 3],
    ["CONFIRMED", "WAITING", 4],
    ["CONFIRMED", "ACTIVE", 5],
  ] as const)("mapping %s and phase %s mark step %i", async (mapping, phase, step) => {
    teacher({ activities: [{ id: "a1", activityCode: "AAA111", name: null, state: phase }], snapshot: { a1: phase }, mapping: { a1: mapping } });
    const user = userEvent.setup();
    render(<TeacherPage />);
    await openActivity(user, "AAA111");
    await vi.waitFor(() => expect(currentStep()).toBe(step));
  });

  it("marks no step while the activity is still loading", async () => {
    teacher({ activities: [{ id: "a1", activityCode: "AAA111", name: null, state: "WAITING" }], mapping: { a1: null } });
    const user = userEvent.setup();
    render(<TeacherPage />);
    await openActivity(user, "AAA111");
    await act(async () => new Promise((resolve) => setTimeout(resolve, 50)));
    expect(currentStep()).toBeNull();
  });

  it("recomputes the step after switching to another activity", async () => {
    teacher({
      activities: [
        { id: "a1", activityCode: "AAA111", name: null, state: "ACTIVE" },
        { id: "a2", activityCode: "BBB222", name: null, state: "WAITING" },
      ],
      snapshot: { a1: "ACTIVE", a2: "WAITING" },
      mapping: { a1: "CONFIRMED", a2: null },
    });
    const user = userEvent.setup();
    render(<TeacherPage />);
    await openActivity(user, "AAA111");
    await vi.waitFor(() => expect(currentStep()).toBe(5));
    await openActivity(user, "BBB222");
    await vi.waitFor(() => expect(currentStep()).toBe(2));
  });

  it("makes 開始活動 the only main button once the mapping is confirmed (UI-003-02)", async () => {
    teacher({ activities: [{ id: "a1", activityCode: "AAA111", name: null, state: "WAITING" }], snapshot: { a1: "WAITING" }, mapping: { a1: "CONFIRMED" } });
    const user = userEvent.setup();
    render(<TeacherPage />);
    await openActivity(user, "AAA111");
    const start = await screen.findByRole("button", { name: "開始活動" });
    expect(start).not.toHaveClass("secondary");
    expect(screen.getByRole("button", { name: "匯入" })).toHaveClass("secondary");
    expect(screen.getByRole("button", { name: "儲存校正" })).toHaveClass("secondary");
  });

  it("puts the optional Google block after the activity blocks, and sends the same requests as before (UI-003-10)", async () => {
    const calls = teacher({ activities: [{ id: "a1", activityCode: "AAA111", name: null, state: "WAITING" }], snapshot: { a1: "WAITING" }, mapping: { a1: null } });
    const user = userEvent.setup();
    render(<TeacherPage />);
    await openActivity(user, "AAA111");
    await vi.waitFor(() => expect(currentStep()).toBe(2));
    const google = screen.getByRole("region", { name: "Google Sheets 連結（選用）" });
    const create = screen.getByRole("button", { name: "建立活動" });
    const sheet = screen.getByRole("heading", { name: "學習單與答案格" });
    expect(create.compareDocumentPosition(google) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(sheet.compareDocumentPosition(google) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(calls.every((call) => call.method === "GET" && call.body === null)).toBe(true);
    expect(new Set(calls.map((call) => call.path))).toEqual(
      new Set([
        "/api/teacher/session",
        "/api/teacher/activities",
        "/api/teacher/google/status",
        "/api/teacher/activities/a1/snapshot",
        "/api/teacher/activities/a1/mapping",
        "/api/teacher/activities/a1/join-info",
      ]),
    );
  });
});

describe("optional Google block (UI-003-03)", () => {
  function google(status: unknown = GOOGLE_NOT_SET) {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(status))));
  }

  // jsdom does not turn Enter on <summary> into a toggle; the native keyboard opening is checked by hand
  // in a real browser (T083). Here the summary is clicked.
  it("is collapsed and labelled optional, and opens to the unchanged form", async () => {
    google();
    const user = userEvent.setup();
    render(<GoogleAccountPanel onReady={() => undefined} />);
    const details = (await screen.findByText("Google Sheets 連結（選用）")).closest("details")!;
    expect(details).not.toHaveAttribute("open");
    expect(within(details.querySelector("summary")!).getByText("未設定")).toBeInTheDocument();

    await user.click(details.querySelector("summary")!);
    expect(details).toHaveAttribute("open");
    for (const label of ["用戶端 ID", "用戶端密鑰", "重新導向網址（選填）", "Picker API 金鑰（選填）", "專案編號（選填，數字）"]) {
      expect(within(details).getByLabelText(label)).toBeInTheDocument();
    }
    expect(within(details).getByRole("button", { name: "儲存 Google 設定" })).toBeInTheDocument();
  });

  it("keeps the OAuth error visible outside the collapsed part and opens itself", async () => {
    window.history.replaceState(null, "", "/teacher?google=error");
    google();
    render(<GoogleAccountPanel onReady={() => undefined} />);
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("Google 連結失敗");
    const details = (await screen.findByText("Google Sheets 連結（選用）")).closest("details")!;
    expect(details.contains(alert)).toBe(false);
    expect(details).toHaveAttribute("open");
  });

  it("keeps the success notice outside the collapsed part", async () => {
    window.history.replaceState(null, "", "/teacher?google=connected");
    google({ ...GOOGLE_NOT_SET, configured: true, connected: true, email: "t@example.com", source: "environment" });
    render(<GoogleAccountPanel onReady={() => undefined} />);
    const notice = await screen.findByRole("status");
    expect(notice).toHaveTextContent("Google 帳號已連結。");
    const details = screen.getByText("Google Sheets 連結（選用）").closest("details")!;
    expect(details.contains(notice)).toBe(false);
    expect(details).not.toHaveAttribute("open");
    expect(within(details).getByRole("button", { name: "取消連結" })).toBeInTheDocument();
  });

  it("opens itself when the saved settings cannot be read, with the message outside", async () => {
    google({ ...GOOGLE_NOT_SET, configured: true, unreadable: true, source: "web" });
    render(<GoogleAccountPanel onReady={() => undefined} />);
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("無法解密");
    const details = screen.getByText("Google Sheets 連結（選用）").closest("details")!;
    expect(details.contains(alert)).toBe(false);
    expect(details).toHaveAttribute("open");
  });
});

const SESSION = { activityId: "a1", groupId: "g1", groupName: "第 1 組" };

function student(self: () => unknown, post?: () => Response | Promise<Response>) {
  const calls: { method: string; path: string; body: unknown }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      calls.push({ method: init?.method ?? "GET", path, body: typeof init?.body === "string" ? JSON.parse(init.body) : null });
      if (path === "/api/member/session") return new Response(JSON.stringify(SESSION));
      if (path.endsWith("/self")) return new Response(JSON.stringify(self()));
      if (path.endsWith("/submissions")) return post ? post() : new Response(JSON.stringify({ status: "accepted" }), { status: 201 });
      return new Response(JSON.stringify(NOT_FOUND), { status: 404 });
    }),
  );
  return calls;
}

const QUESTIONS = [
  { id: "q1", displayNumber: "1", parts: [{ id: "p1", label: "1" }] },
  { id: "q2", displayNumber: "2", parts: [{ id: "p2a", label: "（1）" }, { id: "p2b", label: "（2）" }] },
];

function active(ownSubmissions: unknown[] = []) {
  return { state: "ACTIVE", ownGroup: { id: "g1", name: "第 1 組" }, mappingVersionId: "m1", questions: QUESTIONS, ownSubmissions };
}

describe("student page (UI-003-04 to 06)", () => {
  it("keeps the existing （已提交） text on submitted numbers, so state is not colour only", async () => {
    student(() => active([{ questionId: "q1", status: "accepted", receiptId: "s", requestId: "other", answers: [{ partId: "p1", text: "答" }] }]));
    render(<StudentPage />);
    expect(await screen.findByRole("button", { name: "第 1 題（已提交）" })).toHaveClass("submitted");
    expect(screen.getByRole("navigation", { name: "題目清單" })).toHaveClass("question-list");
  });

  it("shows no question numbers while waiting", async () => {
    student(() => ({ state: "WAITING", ownGroup: { id: "g1", name: "第 1 組" } }));
    render(<StudentPage />);
    expect(await screen.findByText("等待教師開始活動…")).toBeInTheDocument();
    expect(screen.queryByRole("navigation", { name: "題目清單" })).toBeNull();
  });

  it("binds each group part label to its own box", async () => {
    student(() => active());
    const user = userEvent.setup();
    render(<StudentPage />);
    await user.click(await screen.findByRole("button", { name: "第 2 題" }));
    expect(screen.getByLabelText("小題 （1） 的答案").tagName).toBe("TEXTAREA");
    expect(screen.getByLabelText("小題 （2） 的答案").tagName).toBe("TEXTAREA");
    expect(screen.getByText(/共 2 個小題，要全部填完一起送出/)).toBeInTheDocument();
  });

  it("gives sending, success and failure their own look, and sends the same payload", async () => {
    let finish: (value: Response) => void = () => undefined;
    let submissions: unknown[] = [];
    const calls = student(
      () => active(submissions),
      () => new Promise((resolve) => (finish = resolve)),
    );
    const user = userEvent.setup();
    render(<StudentPage />);
    await user.click(await screen.findByRole("button", { name: "第 1 題" }));
    await user.type(screen.getByLabelText("答案"), "答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    expect(screen.getByRole("button", { name: "傳送中…" })).toHaveClass("sending");

    const post = calls.find((call) => call.method === "POST")!;
    expect(post.path).toBe("/api/activities/a1/questions/q1/submissions");
    expect(post.body).toMatchObject({ mappingVersionId: "m1", answers: [{ partId: "p1", text: "答案" }] });
    expect(Object.keys(post.body as object).sort()).toEqual(["answers", "mappingVersionId", "requestId"]);

    submissions = [{ questionId: "q1", status: "accepted", receiptId: "s", requestId: (post.body as { requestId: string }).requestId, answers: [{ partId: "p1", text: "答案" }] }];
    await act(async () => finish(new Response(JSON.stringify({ status: "accepted" }), { status: 201 })));
    const done = await screen.findByText("已成功提交");
    expect(done).toHaveClass("feedback-sent");
    expect(done).toHaveAttribute("role", "status");
  });

  it("styles a failed send as an alert of its own", async () => {
    student(() => active(), () => new Response(JSON.stringify({ error: { code: "NOT_STARTED", message: "活動尚未開始。", retryable: false, correlationId: "x" } }), { status: 409 }));
    const user = userEvent.setup();
    render(<StudentPage />);
    await user.click(await screen.findByRole("button", { name: "第 1 題" }));
    await user.type(screen.getByLabelText("答案"), "答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    expect(await screen.findByRole("alert")).toHaveClass("feedback-error");
  });

  it("separates the teammate notice, the accepted answer and my unsent draft", async () => {
    let submissions: unknown[] = [];
    student(() => active(submissions));
    const user = userEvent.setup();
    render(<StudentPage />);
    await user.click(await screen.findByRole("button", { name: "第 1 題" }));
    await user.type(screen.getByLabelText("答案"), "我打到一半");
    submissions = [{ questionId: "q1", status: "accepted", receiptId: "s", requestId: "other", answers: [{ partId: "p1", text: "組員的答案" }] }];
    const notice = await screen.findByText("組員已送出", {}, { timeout: 3000 });
    expect(notice).toHaveClass("feedback-member");
    expect(notice).toHaveAttribute("role", "status");
    expect(screen.getByText("組員的答案")).toHaveClass("draft");
    expect(screen.getByText("我打到一半")).toHaveClass("draft");
    expect(screen.queryByRole("button", { name: "送出答案" })).toBeNull();
  });
});
