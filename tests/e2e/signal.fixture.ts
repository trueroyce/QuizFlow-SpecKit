// Signal (號誌) visual increment, T098/T100/T105: one made-up classroom used for the before/after screenshots
// and the layout checks. Synthetic text only; nothing comes from the official workbooks or tests/fixtures.
// The passwords below are fake placeholders that only exist in this file and are masked in every screenshot.
import type { Page, Route } from "../../frontend/node_modules/@playwright/test";

export const WAITING_ID = "sig-wait";
export const ACTIVE_ID = "sig-live";
export const ENDED_ID = "sig-done";

const named = [
  { id: WAITING_ID, activityCode: "SIGW01", name: "號誌 等待", state: "WAITING" },
  { id: ACTIVE_ID, activityCode: "SIGA01", name: "號誌 作答", state: "ACTIVE" },
  { id: ENDED_ID, activityCode: "SIGE01", name: "號誌 結束", state: "ENDED" },
];
const fillers = Array.from({ length: 22 }, (_, i) => ({
  id: `sig-old-${i}`,
  activityCode: `OLD${String(i).padStart(3, "0")}`,
  name: `舊活動 ${i + 1}`,
  state: "ENDED",
}));
export const ACTIVITIES = [...named, ...fillers].map((a) => ({ ...a, archived: false }));

export const GROUPS = Array.from({ length: 20 }, (_, i) => ({ id: `g${i + 1}`, name: `第 ${i + 1} 組` }));
const PASSWORDS = GROUPS.map((_, i) => `FAKEPW${String(i + 1).padStart(4, "0")}`);

export const LONG_ANSWER = "這是一段很長的合成答案，用來檢查版面。".repeat(110).slice(0, 2000);

// 8 questions; question 3 is a group with three parts; question 6 has no submission.
export const QUESTIONS = Array.from({ length: 8 }, (_, i) => {
  const n = i + 1;
  const parts = n === 3 ? ["（1）", "（2）", "（3）"].map((label, j) => ({ id: `p3-${j + 1}`, label })) : [{ id: `p${n}`, label: String(n) }];
  return { id: `q${n}`, displayNumber: String(n), parts };
});

function answers(n: number, groupIndex: number) {
  const q = QUESTIONS[n - 1];
  return q.parts.map((p) => ({
    partId: p.id,
    label: p.label,
    text: n === 1 && groupIndex === 0 ? LONG_ANSWER : `第 ${groupIndex + 1} 組 第 ${n} 題 ${p.label} 合成答案`,
  }));
}

function submissions(n: number) {
  if (n === 6) return [];
  const count = n === 1 ? 4 : n % 3 === 0 ? 1 : 2;
  return Array.from({ length: count }, (_, k) => {
    const g = (n + k * 5) % 20;
    return { groupId: GROUPS[g].id, groupName: GROUPS[g].name, rank: k + 1, winner: k === 0, answers: answers(n, k === 0 && n === 1 ? 0 : g) };
  });
}

export function teacherSnapshot(state: "WAITING" | "ACTIVE" | "ENDED") {
  return {
    state,
    mappingVersionId: "sig-m1",
    groups: GROUPS.map((g, i) => ({ id: g.id, name: g.name, memberCount: i % 4 })),
    questions: QUESTIONS.map((q) => {
      const subs = state === "WAITING" ? [] : submissions(Number(q.displayNumber));
      return { id: q.id, displayNumber: q.displayNumber, sheetName: "學習單", submitCount: subs.length, submissions: subs };
    }),
  };
}

export function results() {
  return {
    state: "ENDED",
    summary: GROUPS.map((g) => ({ groupId: g.id, groupName: g.name, submitted: 1, fastest: 0 })),
    questions: QUESTIONS.map((q) => {
      const subs = submissions(Number(q.displayNumber));
      return {
        id: q.id,
        displayNumber: q.displayNumber,
        winner: subs[0] ? { groupId: subs[0].groupId, groupName: subs[0].groupName } : null,
        submissions: subs,
      };
    }),
  };
}

export const MAPPING = {
  mappingVersionId: "sig-m1",
  revision: 2,
  status: "CONFIRMED",
  sourceKind: "XLSX",
  sheets: [{ identity: "0:學習單", name: "學習單", selected: true }],
  confirmSheetQualifier: false,
  warnings: { unsupportedObjects: [] },
  questions: QUESTIONS.map((q, i) => ({
    displayNumber: q.displayNumber,
    worksheetIdentity: "0:學習單",
    sheetName: "學習單",
    questionText: `合成題目 ${q.displayNumber}`,
    issues: [],
    parts: q.parts.map((p, j) => ({ label: p.label, anchor: `G${5 + i * 2 + j}`, mergedRange: null, previewText: "", reason: "自動偵測", overwriteConfirmed: false })),
  })),
};

export const STUDENT_SESSION = { activityId: ACTIVE_ID, groupId: "g3", groupName: "第 3 組" };

export function studentSelf(options: { submittedQ3?: { requestId: string; answers: { partId: string; text: string }[] } } = {}) {
  const own = [
    { questionId: "q1", status: "accepted", receiptId: "r1", requestId: "teammate-1", answers: [{ partId: "p1", text: "本組第 1 題" }] },
    { questionId: "q2", status: "accepted", receiptId: "r2", requestId: "teammate-2", answers: [{ partId: "p2", text: "本組第 2 題" }] },
  ];
  if (options.submittedQ3) own.push({ questionId: "q3", status: "accepted", receiptId: "r3", ...options.submittedQ3 });
  return { state: "ACTIVE", ownGroup: { id: "g3", name: "第 3 組" }, mappingVersionId: "sig-m1", questions: QUESTIONS, ownSubmissions: own };
}

const json = (route: Route, body: unknown, status = 200) => route.fulfill({ status, contentType: "application/json", body: JSON.stringify(body) });

/** Answer every teacher API call of the page from the synthetic data above. */
export async function routeTeacher(page: Page) {
  await page.route("**/api/**", async (route) => {
    const url = new URL(route.request().url());
    const path = url.pathname;
    const method = route.request().method();
    if (path === "/api/teacher/session") return json(route, { authenticated: true });
    if (path === "/api/teacher/activities") return json(route, { activities: ACTIVITIES });
    if (path === "/api/teacher/google/status") {
      return json(route, { connected: false, email: null, configured: false, pickerConfigured: false, source: null, unreadable: false, redirectUri: null, defaultRedirectUri: "http://127.0.0.1:8765/api/teacher/google/callback" });
    }
    const m = /^\/api\/teacher\/activities\/([^/]+)\/(snapshot|mapping|join-info|exports)$/.exec(path);
    if (m) {
      const [, id, kind] = m;
      const state = id === WAITING_ID ? "WAITING" : id === ACTIVE_ID ? "ACTIVE" : "ENDED";
      if (kind === "snapshot") return json(route, teacherSnapshot(state));
      if (kind === "mapping") return json(route, { ...MAPPING, status: state === "WAITING" ? "CONFIRMED" : "FROZEN" });
      if (kind === "join-info") {
        const code = ACTIVITIES.find((a) => a.id === id)?.activityCode ?? "XXXXXX";
        return json(route, { activityCode: code, groups: GROUPS.map((g, i) => ({ ...g, password: PASSWORDS[i] })) });
      }
      if (kind === "exports" && method === "POST") {
        return json(route, { id: "sig-e1", status: "COMPLETE", noWinners: false, unpreservedObjects: [], downloadPath: "/api/sig/download" }, 201);
      }
    }
    if (/^\/api\/activities\/[^/]+\/results$/.test(path)) return json(route, results());
    return json(route, { error: { code: "RESOURCE_NOT_FOUND", message: "not in fixture", retryable: false, correlationId: "sig" } }, 404);
  });
}

/** Answer the student API; `state.submitted` flips question 3 to accepted with the posted request id. */
export async function routeStudent(page: Page, state: { submitted?: { requestId: string; answers: { partId: string; text: string }[] }; ended?: boolean } = {}) {
  await page.route("**/api/**", async (route) => {
    const path = new URL(route.request().url()).pathname;
    const method = route.request().method();
    if (path === "/api/member/session") return json(route, STUDENT_SESSION);
    if (path === `/api/activities/${ACTIVE_ID}/self`) {
      if (state.ended) return json(route, { state: "ENDED", ownGroup: { id: "g3", name: "第 3 組" } });
      return json(route, studentSelf({ submittedQ3: state.submitted }));
    }
    if (path === `/api/activities/${ACTIVE_ID}/questions/q3/submissions` && method === "POST") {
      const body = JSON.parse(route.request().postData() ?? "{}");
      state.submitted = { requestId: body.requestId, answers: body.answers };
      return json(route, { status: "accepted" }, 201);
    }
    if (path === `/api/activities/${ACTIVE_ID}/results`) return json(route, results());
    return json(route, { error: { code: "RESOURCE_NOT_FOUND", message: "not in fixture", retryable: false, correlationId: "sig" } }, 404);
  });
}

/** Everything that could identify a class: activity codes, group passwords, list buttons, secret inputs.
 * Answer boxes hold only synthetic text here, so they stay visible for the layout comparison. */
export function sensitive(page: Page) {
  return [
    page.locator("strong.code"),
    page.locator("td.code"),
    page.locator(".band-code"),
    page.getByRole("navigation", { name: "活動清單" }).getByRole("button"),
    page.locator('input[type="password"]'),
    // Teacher v2: the top bar also shows the current activity code.
    page.locator(".tv2-current"),
  ];
}
