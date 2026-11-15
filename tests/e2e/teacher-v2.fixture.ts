// Teacher v2 (T111/T114): one made-up classroom answered with page.route, so the screenshots and layout
// checks never touch the real server, Google or any real data. Every value here is synthetic; the fake
// passwords exist only in this file and are masked in every screenshot.
// The PATCH handler imitates the server rules read from backend/app/services/mapping.py and xlsx_adapter.py
// (revision check -> 409, header/label cells -> 422, text without overwrite -> 422, CONFIRMED -> DRAFT on save),
// only so the page can be driven through its states. It is test scaffolding, not product behaviour.
import type { Page, Route } from "../../frontend/node_modules/@playwright/test";

export const ACTIVITY_ID = "tv2-a";
export const ACTIVITY_CODE = "TVTWO1";
export const SHEET = "第二週學習單（合成示範：長工作表名稱用來檢查完整顯示）";
const SHEET_ID = "0:sheet";
const GROUPS = Array.from({ length: 4 }, (_, i) => ({ id: `g${i + 1}`, name: `第 ${i + 1} 組` }));
const PASSWORDS = GROUPS.map((_, i) => `FAKEPW${String(i + 1).padStart(4, "0")}`);

/** Synthetic sheet: which cells hold text. Header row 7 and number/question cells are rejected like the server. */
const TEXT: Record<string, string> = { I7: "作答", H20: "", I21: "合成既有文字" };
const PROTECTED = new Set(["D7", "E7", "I7", ...Array.from({ length: 7 }, (_, i) => [`D${8 + i * 2}`, `E${8 + i * 2}`]).flat()]);
const STEM = "電腦系統中負責執行程式指令、處理資料的核心硬體元件，通常被稱為電腦的大腦。這是一段合成的長題幹，用來檢查收合與展開。";

type Part = { label: string; anchor: string | null; mergedRange: string | null; previewText: string; reason: string; overwriteConfirmed: boolean };
type Question = { displayNumber: string; worksheetIdentity: string; sheetName: string; questionText: string; issues: { code: string; message: string }[]; parts: Part[] };

function initialQuestions(): Question[] {
  const singles = Array.from({ length: 6 }, (_, i) => {
    const n = i + 1;
    const row = 8 + i * 2;
    return {
      displayNumber: String(n),
      worksheetIdentity: SHEET_ID,
      sheetName: SHEET,
      questionText: n === 1 ? STEM : `合成題目 ${n}：這一題的題幹是合成的示範文字。`,
      issues: [],
      parts: [{ label: String(n), anchor: `I${row}`, mergedRange: `I${row}:J${row}`, previewText: "", reason: "作答區的空白格", overwriteConfirmed: false }],
    };
  });
  const grouped: Question = {
    displayNumber: "7",
    worksheetIdentity: SHEET_ID,
    sheetName: SHEET,
    questionText: "合成題組：兩個小題，第一格空白、第二格已有文字。",
    issues: [{ code: "NEEDS_OVERWRITE_CONFIRMATION", message: "這格已有文字，確認後才會覆寫。" }],
    parts: [
      { label: "（1）", anchor: "H20", mergedRange: null, previewText: "", reason: "小題標記旁的空白格", overwriteConfirmed: false },
      { label: "（2）", anchor: "I21", mergedRange: null, previewText: TEXT.I21, reason: "作答區已有文字，需確認是否覆寫", overwriteConfirmed: false },
    ],
  };
  return [...singles, grouped];
}

export interface ClassState {
  authenticated: boolean;
  phase: "WAITING" | "ACTIVE" | "ENDED";
  mapping: null | { revision: number; status: "DRAFT" | "CONFIRMED" | "FROZEN"; questions: Question[] };
  /** Next PATCH answers 409, to show a revision conflict. */
  conflictNext?: boolean;
  calls: { method: string; path: string; body: unknown }[];
}

export function freshState(over: Partial<ClassState> = {}): ClassState {
  return { authenticated: true, phase: "WAITING", mapping: null, calls: [], ...over };
}

export function importedState(over: Partial<ClassState> = {}): ClassState {
  return freshState({ mapping: { revision: 1, status: "DRAFT", questions: initialQuestions() }, ...over });
}

function issuesOf(q: Question) {
  const out: { code: string; message: string }[] = [];
  for (const p of q.parts) {
    if (p.anchor === null) out.push({ code: "MISSING_TARGET", message: "尚未指定答案格。" });
    else if (p.previewText && !p.overwriteConfirmed) out.push({ code: "NEEDS_OVERWRITE_CONFIRMATION", message: "這格已有文字，確認後才會覆寫。" });
  }
  return out;
}

function view(state: ClassState) {
  const m = state.mapping!;
  return {
    mappingVersionId: "tv2-m1",
    revision: m.revision,
    status: m.status,
    sourceKind: "XLSX",
    sheets: [{ identity: SHEET_ID, name: SHEET, selected: true }],
    confirmSheetQualifier: false,
    warnings: { unsupportedObjects: [] },
    questions: m.questions.map((q) => ({ ...q, issues: issuesOf(q) })),
  };
}

function snapshot(state: ClassState) {
  const qs = state.mapping?.questions ?? [];
  return {
    state: state.phase,
    mappingVersionId: "tv2-m1",
    groups: GROUPS.map((g, i) => ({ ...g, memberCount: state.phase === "WAITING" ? 0 : 1 + (i % 2) })),
    questions: qs.map((q, i) => {
      const subs = state.phase === "WAITING" || i > 1 ? [] : [0, 1].slice(0, i === 0 ? 2 : 1).map((k) => ({
        groupId: GROUPS[k].id,
        groupName: GROUPS[k].name,
        rank: k + 1,
        winner: k === 0,
        answers: q.parts.map((p, j) => ({ partId: `p${i}-${j}`, label: p.label, text: `第 ${k + 1} 組合成答案 ${q.displayNumber}${p.label}` })),
      }));
      return { id: `q${i + 1}`, displayNumber: q.displayNumber, sheetName: SHEET, submitCount: subs.length, submissions: subs };
    }),
  };
}

function results(state: ClassState) {
  const snap = snapshot({ ...state, phase: "ACTIVE" });
  return {
    state: "ENDED",
    summary: GROUPS.map((g, i) => ({ groupId: g.id, groupName: g.name, submitted: i < 2 ? 1 : 0, fastest: i === 0 ? 2 : 0 })),
    questions: snap.questions.map((q) => ({ id: q.id, displayNumber: q.displayNumber, winner: q.submissions[0] ? { groupId: q.submissions[0].groupId, groupName: q.submissions[0].groupName } : null, submissions: q.submissions })),
  };
}

const json = (route: Route, body: unknown, status = 200) => route.fulfill({ status, contentType: "application/json", body: JSON.stringify(body) });
const fail = (route: Route, status: number, code: string, message: string, details?: unknown) =>
  json(route, { error: { code, message, retryable: false, correlationId: "tv2", ...(details ? { details } : {}) } }, status);

function patch(state: ClassState, body: { expectedRevision: number; questions?: { displayNumber: string; worksheetIdentity: string; parts: { label: string; anchor: string | null; overwriteConfirmed: boolean }[] }[] }) {
  const m = state.mapping!;
  if (state.conflictNext || body.expectedRevision !== m.revision) {
    state.conflictNext = false;
    return { status: 409, code: "REVISION_CONFLICT", message: "映射已被更新，請重新載入後再修改。" };
  }
  if (body.questions) {
    const problems: { displayNumber: string; anchor: string | null; reason: string }[] = [];
    const before = new Map(m.questions.map((q) => [q.displayNumber, q]));
    const next: Question[] = [];
    for (const q of body.questions) {
      const old = before.get(q.displayNumber);
      const parts: Part[] = [];
      for (const p of q.parts) {
        if (!p.anchor) { parts.push({ label: p.label, anchor: null, mergedRange: null, previewText: "", reason: "尚未指定答案格。", overwriteConfirmed: false }); continue; }
        if (PROTECTED.has(p.anchor)) { problems.push({ displayNumber: q.displayNumber, anchor: p.anchor, reason: "QUESTION_TEXT" }); continue; }
        const text = TEXT[p.anchor] ?? "";
        if (text && !p.overwriteConfirmed) { problems.push({ displayNumber: q.displayNumber, anchor: p.anchor, reason: "NEEDS_OVERWRITE_CONFIRMATION" }); continue; }
        const was = old?.parts.find((x) => x.label === p.label);
        parts.push({ label: p.label, anchor: p.anchor, mergedRange: was?.anchor === p.anchor ? was.mergedRange : null, previewText: text, reason: was?.anchor === p.anchor ? was.reason : "教師校正", overwriteConfirmed: p.overwriteConfirmed });
      }
      next.push({ displayNumber: q.displayNumber.trim(), worksheetIdentity: q.worksheetIdentity, sheetName: SHEET, questionText: old?.questionText ?? "", issues: [], parts });
    }
    if (problems.length) return { status: 422, code: "INVALID_MAPPING", message: "有不允許的答案格，請修正後再儲存。", details: { problems } };
    m.questions = next;
  }
  m.revision += 1;
  m.status = "DRAFT";
  return null;
}

/** Answer every teacher API call from `state`. Requests are recorded in state.calls. */
export async function routeTeacherV2(page: Page, state: ClassState) {
  await page.route("**/api/**", async (route) => {
    const url = new URL(route.request().url());
    const path = url.pathname;
    const method = route.request().method();
    const raw = route.request().postData();
    let body: unknown = null;
    try { body = raw ? JSON.parse(raw) : null; } catch { body = "(multipart)"; }
    state.calls.push({ method, path, body });

    if (path === "/api/teacher/session") {
      if (method === "GET") return state.authenticated ? json(route, { authenticated: true }) : fail(route, 401, "AUTH_REQUIRED", "請先登入。");
      if (method === "POST") { state.authenticated = true; return json(route, { authenticated: true }); }
      state.authenticated = false;
      return json(route, {});
    }
    if (path === "/api/teacher/google/status") {
      return json(route, { connected: false, email: null, configured: false, pickerConfigured: false, source: null, unreadable: false, redirectUri: null, defaultRedirectUri: "http://127.0.0.1:8765/api/teacher/google/callback" });
    }
    if (path === "/api/teacher/activities") {
      if (method === "POST") return json(route, { id: "tv2-new", activityCode: "NEWAC1", name: null, state: "WAITING", archived: false }, 201);
      return json(route, {
        activities: [
          { id: ACTIVITY_ID, activityCode: ACTIVITY_CODE, name: "計概第二週（合成）", state: state.phase, archived: false },
          { id: "tv2-old", activityCode: "OLDAC1", name: "第一週暖身（合成）", state: "ENDED", archived: false },
          { id: "tv2-arc", activityCode: "ARCAC1", name: null, state: "ENDED", archived: true },
        ],
      });
    }
    const m = /^\/api\/teacher\/activities\/([^/]+)\/(.+)$/.exec(path);
    if (m) {
      const [, , rest] = m;
      if (rest === "join-info") return json(route, { activityCode: ACTIVITY_CODE, groups: GROUPS.map((g, i) => ({ ...g, password: PASSWORDS[i] })) });
      if (rest === "snapshot") return json(route, snapshot(state));
      if (rest === "mapping" && method === "GET") return state.mapping ? json(route, view(state)) : fail(route, 404, "RESOURCE_NOT_FOUND", "尚未匯入學習單。");
      if ((rest === "workbooks" || rest === "example") && method === "POST") {
        state.mapping = { revision: 1, status: "DRAFT", questions: initialQuestions() };
        return json(route, view(state), 201);
      }
      if (rest === "mapping" && method === "PATCH") {
        const error = patch(state, body as Parameters<typeof patch>[1]);
        return error ? fail(route, error.status, error.code, error.message, error.details) : json(route, view(state));
      }
      if (rest === "mapping/confirm") {
        const b = body as { expectedRevision: number };
        if (b.expectedRevision !== state.mapping!.revision) return fail(route, 409, "REVISION_CONFLICT", "映射已被更新，請重新載入後再確認。");
        if (view(state).questions.some((q) => q.issues.length)) return fail(route, 422, "INVALID_MAPPING", "映射還有未解決的問題。");
        state.mapping!.status = "CONFIRMED";
        return json(route, view(state));
      }
      if (rest === "start") { state.phase = "ACTIVE"; state.mapping!.status = "FROZEN"; return json(route, { state: "ACTIVE" }); }
      if (rest === "end") { state.phase = "ENDED"; return json(route, { state: "ENDED" }); }
      if (rest === "exports" && method === "POST") return json(route, { id: "tv2-e1", status: "COMPLETE", noWinners: false, unpreservedObjects: [], downloadPath: "/api/tv2/download" }, 201);
      if (rest === "exports") return json(route, { exports: [] });
    }
    if (/^\/api\/activities\/[^/]+\/results$/.test(path)) return json(route, results(state));
    return fail(route, 404, "RESOURCE_NOT_FOUND", "not in fixture");
  });
}

/** Student page in the same made-up classroom (WAITING or ACTIVE with question 1 already submitted). */
export async function routeStudentV2(page: Page, phase: "WAITING" | "ACTIVE") {
  const questions = [
    { id: "q1", displayNumber: "1", parts: [{ id: "p1", label: "1" }] },
    { id: "q2", displayNumber: "2", parts: [{ id: "p2", label: "2" }] },
    { id: "q7", displayNumber: "7", parts: [{ id: "p7-1", label: "（1）" }, { id: "p7-2", label: "（2）" }] },
  ];
  await page.route("**/api/**", async (route) => {
    const path = new URL(route.request().url()).pathname;
    if (path === "/api/member/session") return json(route, { activityId: ACTIVITY_ID, groupId: "g2", groupName: "第 2 組" });
    if (path === `/api/activities/${ACTIVITY_ID}/self`) {
      if (phase === "WAITING") return json(route, { state: "WAITING", ownGroup: { id: "g2", name: "第 2 組" } });
      return json(route, {
        state: "ACTIVE", ownGroup: { id: "g2", name: "第 2 組" }, mappingVersionId: "tv2-m1", questions,
        ownSubmissions: [{ questionId: "q1", status: "accepted", receiptId: "r1", requestId: "mate-1", answers: [{ partId: "p1", text: "合成答案" }] }],
      });
    }
    return fail(route, 404, "RESOURCE_NOT_FOUND", "not in fixture");
  });
}

/** Activity codes, passwords, the current-activity chip, list buttons and secret inputs. In this synthetic
 * classroom the cell addresses and question numbers are made up, so they stay visible for the glyph and
 * wrapping review. Real-flow screenshots use `masks(page, true)`, which also hides every input. */
export function masks(page: Page, everyInput = false) {
  return [
    page.locator("strong.code"),
    page.locator("td.code"),
    page.locator(".band-code"),
    page.locator(".tv2-current"),
    page.getByRole("navigation", { name: "活動清單" }).getByRole("button"),
    // Only visible ones: the folded Google form keeps its (unpainted) password boxes in the layout, and
    // masking those would paint stray blocks over empty rail space.
    page.locator('input[type="password"]:visible'),
    // Checkboxes carry no typed content and their state (e.g. a cleared overwrite consent) must stay visible.
    ...(everyInput ? [page.locator('input:visible:not([type="checkbox"])'), page.locator("textarea:visible")] : []),
  ];
}

export const RESULT_PROBES: [string, string][] = [
  ["results-heading", "h2:text-is('逐題結果'), h3:text-is('逐題結果')"],
  ["overview-li", ".result-overview li"],
  ["result-td", ".result .result-table td"],
  ["export-button", "button:text-is('產生完成版')"],
];

export const STUDENT_PROBES: [string, string][] = [
  ["main", "main"],
  ["h1", "main h1"],
  ["question-button", ".question-list button"],
  ["top", ".student-top"],
  ["band", ".signal-band"],
];

/** Computed style of the first element per probe: the "no teacher CSS leaks" baseline. */
export async function styleProbe(page: Page, probes: [string, string][]) {
  const out: Record<string, unknown> = {};
  for (const [name, selector] of probes) {
    const el = page.locator(selector).first();
    if (!(await el.count())) { out[name] = null; continue; }
    out[name] = await el.evaluate((node) => {
      const s = getComputedStyle(node);
      return { fontFamily: s.fontFamily, color: s.color, backgroundColor: s.backgroundColor, fontSize: s.fontSize, fontWeight: s.fontWeight, width: Math.round(node.getBoundingClientRect().width) };
    });
  }
  return out;
}
