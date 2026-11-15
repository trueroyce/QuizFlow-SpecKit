// Teacher v2 T113 (TV2-01 to 04, TV2-10, TV2-13): login card, activity entry, workspace frame, document
// order, monitor header and the results host kept outside the teacher console. Requests stay as before.
import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { TeacherPage } from "../src/pages/TeacherPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const NOT_FOUND = { error: { code: "RESOURCE_NOT_FOUND", message: "找不到", retryable: false, correlationId: "x" } };
const DEMO_WORDS = /示範|模擬|原型/;

const MAPPING = {
  mappingVersionId: "m1", revision: 1, status: "CONFIRMED", sourceKind: "XLSX",
  sheets: [{ identity: "s1", name: "學習單", selected: true }], confirmSheetQualifier: false, warnings: { unsupportedObjects: [] },
  questions: [{ displayNumber: "1", worksheetIdentity: "s1", sheetName: "學習單", questionText: "題目", issues: [],
    parts: [{ label: "1", anchor: "F4", mergedRange: null, previewText: "", reason: "自動偵測", overwriteConfirmed: false }] }],
};

function snapshot(state: "WAITING" | "ACTIVE" | "ENDED") {
  return {
    state, mappingVersionId: "m1",
    groups: [{ id: "g1", name: "第 1 組", memberCount: 2 }, { id: "g2", name: "第 2 組", memberCount: 1 }],
    questions: [{ id: "q1", displayNumber: "1", sheetName: "學習單", submitCount: state === "WAITING" ? 0 : 2,
      submissions: state === "WAITING" ? [] : [
        { groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, answers: [{ partId: "p1", label: "1", text: "A 答案" }] },
        { groupId: "g2", groupName: "第 2 組", rank: 2, winner: false, answers: [{ partId: "p1", label: "1", text: "B 答案" }] },
      ] }],
  };
}

function stub(options: { authenticated?: boolean; state?: "WAITING" | "ACTIVE" | "ENDED" } = {}) {
  const calls: { method: string; path: string; body: unknown }[] = [];
  let authenticated = options.authenticated ?? true;
  vi.stubGlobal("fetch", vi.fn(async (path: string, init?: RequestInit) => {
    const method = init?.method ?? "GET";
    const body = typeof init?.body === "string" ? JSON.parse(init.body) : undefined;
    calls.push({ method, path, body });
    const reply = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status });
    if (path === "/api/teacher/session") {
      if (method === "POST") {
        if ((body as { password: string }).password !== "right") return reply({ error: { code: "AUTH_FAILED", message: "密碼不正確。", retryable: false, correlationId: "x" } }, 401);
        authenticated = true;
        return reply({ authenticated: true });
      }
      return authenticated ? reply({ authenticated: true }) : reply({ error: { code: "AUTH_REQUIRED", message: "請先登入。", retryable: false, correlationId: "x" } }, 401);
    }
    if (path === "/api/teacher/activities" && method === "POST") return reply({ id: "a2", activityCode: "NEW222", name: null, state: "WAITING" }, 201);
    if (path === "/api/teacher/activities") {
      return reply({ activities: [
        { id: "a1", activityCode: "ABC123", name: "計概", state: options.state ?? "WAITING" },
        { id: "a9", activityCode: "OLD999", name: null, state: "ENDED", archived: true },
      ] });
    }
    if (path === "/api/teacher/google/status") return reply({ connected: false, email: null, configured: false, unreadable: false, defaultRedirectUri: "x" });
    if (path.endsWith("/snapshot")) return reply(snapshot(options.state ?? "WAITING"));
    if (path.endsWith("/mapping")) return path.includes("a2") ? reply(NOT_FOUND, 404) : reply(MAPPING);
    if (path.endsWith("/join-info")) return reply({ activityCode: path.includes("a2") ? "NEW222" : "ABC123", groups: [{ id: "g1", name: "第 1 組", password: "FAKE0001" }] });
    if (path.endsWith("/results")) {
      return reply({ state: "ENDED", summary: [{ groupId: "g1", groupName: "第 1 組", submitted: 1, fastest: 1 }],
        questions: [{ id: "q1", displayNumber: "1", winner: { groupId: "g1", groupName: "第 1 組" }, submissions: snapshot("ENDED").questions[0].submissions }] });
    }
    return reply(NOT_FOUND, 404);
  }));
  return calls;
}

const follows = (a: Node, b: Node) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);

describe("login card (TV2-02)", () => {
  it("has one form, one main button, a focused password field and no demo wording", async () => {
    const calls = stub({ authenticated: false });
    const user = userEvent.setup();
    const { container } = render(<TeacherPage />);
    const field = await screen.findByLabelText("教師密碼");
    expect(screen.getByRole("heading", { name: "教師登入" })).toBeInTheDocument();
    expect(container.querySelectorAll("form")).toHaveLength(1);
    expect(screen.getAllByRole("button")).toHaveLength(1);
    expect(field).toHaveFocus();
    expect(container.textContent).not.toMatch(DEMO_WORDS);
    await user.type(field, "wrong");
    await user.click(screen.getByRole("button", { name: "登入" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("密碼不正確。");
    expect(calls.find((c) => c.method === "POST")!.body).toEqual({ password: "wrong" });
  });
});

describe("activity entry (TV2-03)", () => {
  it("shows the entry page with one create form and unchanged list button names", async () => {
    stub();
    const { container } = render(<TeacherPage />);
    expect(await screen.findByText("活動入口")).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: "建立活動" })).toHaveLength(1);
    const list = await screen.findByRole("navigation", { name: "活動清單" });
    expect(within(list).getByRole("button", { name: "計概・ABC123（WAITING）" })).toBeInTheDocument();
    expect(container.querySelector(".tv2-current")).toBeNull();
    expect(container.textContent).not.toMatch(DEMO_WORDS);
  });

  it("enters the new activity after creating it, at step 2", async () => {
    stub();
    const user = userEvent.setup();
    render(<TeacherPage />);
    await screen.findByText("活動入口");
    await user.click(screen.getByRole("button", { name: "建立活動" }));
    const steps = await screen.findByRole("list", { name: "教學步驟" });
    await vi.waitFor(() => expect(steps.querySelector('[aria-current="step"]')).toHaveTextContent("2 匯入 xlsx"));
    expect(screen.queryByText("活動入口")).toBeNull();
  });
});

describe("workspace frame and document order (TV2-04, TV2-13)", () => {
  it("keeps band before create, Google last, rail after main, one code element and one create form", async () => {
    const calls = stub();
    const user = userEvent.setup();
    const { container } = render(<TeacherPage />);
    await user.click(await screen.findByRole("button", { name: /ABC123/ }));
    const start = await screen.findByRole("button", { name: "開始活動" });
    const band = start.closest(".signal-band")!;
    const create = screen.getByRole("button", { name: "建立活動" });
    const google = await screen.findByRole("region", { name: "Google Sheets 連結（選用）" });
    const sheet = screen.getByRole("heading", { name: "學習單與答案格" });
    const main = container.querySelector(".tv2-main")!;
    const rail = container.querySelector("aside.tv2-rail")!;
    expect(follows(band, create)).toBe(true);
    expect(follows(create, google) && follows(sheet, google)).toBe(true);
    expect(follows(main, rail)).toBe(true);
    expect(rail.contains(create)).toBe(true);
    expect(screen.getAllByRole("button", { name: "建立活動" })).toHaveLength(1);

    const current = container.querySelectorAll(".tv2-current");
    expect(current).toHaveLength(1);
    // No state in the chip: the list's state is the one loaded with the list and can be stale after a start.
    expect(current[0]).toHaveTextContent("目前活動：計概・ABC123");
    expect(current[0]).not.toHaveTextContent("WAITING");
    const exact = [...container.querySelectorAll("*")].filter((el) => el.children.length === 0 && el.textContent?.trim() === "ABC123");
    expect(exact).toHaveLength(1);
    expect(exact[0].matches("strong.code")).toBe(true);

    const steps = screen.getByRole("list", { name: "教學步驟" });
    expect(steps).toHaveTextContent("6 結束並下載完成版");
    expect(steps.querySelector('[aria-current="step"]')).toHaveTextContent("4 開始");
    expect(container.textContent).not.toMatch(DEMO_WORDS);
    expect(calls.every((c) => c.method === "GET")).toBe(true);
  });
});

describe("monitor (TV2-10)", () => {
  it("puts state and end in the header, figures in their own row, join info in the console side", async () => {
    stub({ state: "ACTIVE" });
    const user = userEvent.setup();
    const { container } = render(<TeacherPage />);
    await user.click(await screen.findByRole("button", { name: /ABC123/ }));
    await screen.findByText(/活動階段：進行中/);
    const head = container.querySelector(".signal-band.tv2-mon")!;
    expect(head).not.toBeNull();
    expect(within(head as HTMLElement).getByText("作答中")).toBeInTheDocument();
    expect(within(head as HTMLElement).getByRole("button", { name: "結束活動" })).toBeInTheDocument();
    const facts = head.querySelector(".signal-facts")!;
    expect(facts).toHaveTextContent("提交進度：1／1 題");
    expect(within(facts as HTMLElement).getByText("已加入：3 人")).toBeInTheDocument();
    expect(screen.getByText("第 1 題：2 組已提交")).toBeInTheDocument();
    const console = container.querySelector(".tv2-console")!;
    expect(within(console as HTMLElement).getByRole("heading", { name: "加入資訊" })).toBeInTheDocument();
    expect(container.querySelectorAll("strong.code")).toHaveLength(1);
    expect(container.textContent).not.toMatch(DEMO_WORDS);

    await user.click(screen.getByRole("button", { name: "結束活動" }));
    expect(screen.getByRole("alertdialog", { name: "確認結束活動" })).toHaveTextContent("不可復原");
    await user.click(screen.getByRole("button", { name: "取消" }));
    expect(screen.getByText(/活動階段：進行中/)).toBeInTheDocument();
  });

  it("renders results inside the legacy host, outside the dark console", async () => {
    stub({ state: "ENDED" });
    const user = userEvent.setup();
    const { container } = render(<TeacherPage />);
    await user.click(await screen.findByRole("button", { name: /ABC123/ }));
    const make = await screen.findByRole("button", { name: "產生完成版" });
    const host = make.closest(".tv2-legacy")!;
    expect(host).not.toBeNull();
    expect(host.closest(".tv2-console")).toBeNull();
    expect(container.querySelector(".signal-band.signal-done")).not.toBeNull();
  });
});
