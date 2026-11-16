import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { AnswerForm, OwnSubmission, StudentQuestion } from "../components/AnswerForm";
import { Results } from "../components/Results";
import { usePolling } from "../state/sync";

interface MemberSession {
  activityId: string;
  groupId: string;
  groupName: string;
}

interface JoinOptions {
  state: string;
  groups: { id: string; name: string }[];
}

export interface MemberSnapshot {
  state: "WAITING" | "ACTIVE" | "ENDED";
  /** Bonus BF-08: present from round 2 on. */
  round?: number;
  /** Bonus BF-05: correctness mode, ended but not yet published. */
  awaitingPublication?: boolean;
  ownGroup: { id: string; name: string };
  mappingVersionId?: string;
  questions?: StudentQuestion[];
  ownSubmissions?: OwnSubmission[];
}

const NO_DRAFT: Record<string, string> = {};

export function StudentPage() {
  const [session, setSession] = useState<MemberSession | null>(null);
  const [loading, setLoading] = useState(true);

  const loadSession = useCallback(async () => {
    try {
      setSession(await request<MemberSession>("/api/member/session"));
    } catch {
      setSession(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSession();
  }, [loadSession]);

  if (loading) return <main className="student"><p>載入中…</p></main>;
  if (!session) return <JoinForm onJoined={loadSession} />;
  return <StudentRoom session={session} onExpired={() => setSession(null)} />;
}

/** Bonus BF-03: a join link or QR carries ?code=; it only fills the field, the password is still typed. */
function codeFromLink(): string {
  try {
    return new URLSearchParams(window.location.search).get("code")?.slice(0, 32) ?? "";
  } catch {
    return "";
  }
}

function JoinForm({ onJoined }: { onJoined: () => void }) {
  const [code, setCode] = useState(codeFromLink);
  const [options, setOptions] = useState<JoinOptions | null>(null);
  const [groupId, setGroupId] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function lookUp(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const found = await request<JoinOptions>(`/api/join-options?activityCode=${encodeURIComponent(code)}`);
      setOptions(found);
      setGroupId(found.groups[0]?.id ?? "");
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    } finally {
      setBusy(false);
    }
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await request("/api/member/session", {
        method: "POST",
        json: { activityCode: code, groupId, groupPassword: password },
      });
      onJoined();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="student">
      <h1>QuizFlow 搶答</h1>
      {!options ? (
        <form onSubmit={lookUp} className="card">
          <label>
            活動碼
            <input value={code} onChange={(e) => setCode(e.target.value)} autoCapitalize="characters" autoComplete="off" required />
          </label>
          <button type="submit" disabled={busy}>下一步</button>
        </form>
      ) : (
        <form onSubmit={submit} className="card">
          <label htmlFor="join-group">組別</label>
          <select id="join-group" value={groupId} onChange={(e) => setGroupId(e.target.value)}>
            {options.groups.map((group) => (
              <option key={group.id} value={group.id}>{group.name}</option>
            ))}
          </select>
          <label>
            組別密碼
            <input value={password} onChange={(e) => setPassword(e.target.value)} autoCapitalize="characters" autoComplete="off" required />
          </label>
          <button type="submit" disabled={busy}>加入活動</button>
          <button type="button" className="secondary" onClick={() => setOptions(null)}>重新輸入活動碼</button>
        </form>
      )}
      {error && <p role="alert" className="error">{error}</p>}
    </main>
  );
}

function StudentRoom({ session, onExpired }: { session: MemberSession; onExpired: () => void }) {
  const sync = usePolling<MemberSnapshot>(`/api/activities/${session.activityId}/self`);
  const [selected, setSelected] = useState<string | null>(null);
  const [drafts, setDrafts] = useState<Record<string, Record<string, string>>>({});
  const sentRequestIds = useRef(new Set<string>());
  const [confirmLeave, setConfirmLeave] = useState(false);
  const [leaveError, setLeaveError] = useState<string | null>(null);

  useEffect(() => {
    if (sync.error?.status === 401) onExpired();
  }, [sync.error, onExpired]);

  // Ends only this browser's session. Answers the group already submitted stay with the group.
  async function leave() {
    setLeaveError(null);
    try {
      await request("/api/member/session", { method: "DELETE" });
    } catch (caught) {
      if ((caught as ApiRequestError).status !== 401) {
        setLeaveError("目前無法離開活動，請確認連線後再試一次。");
        return;
      }
    }
    onExpired();
  }

  const snapshot = sync.data;
  const submissions = new Map((snapshot?.ownSubmissions ?? []).map((s) => [s.questionId, s]));
  const question = snapshot?.questions?.find((q) => q.id === selected) ?? null;
  // Text typed but never accepted, one entry per question, shown after the activity ends.
  const current = new Set((snapshot?.questions ?? []).map((q) => q.id));
  const unsent = Object.entries(drafts)
    .filter(([id]) => !submissions.has(id) && current.has(id)) // bonus BF-08: this round's questions only
    .map(([id, parts]) => [id, Object.values(parts).filter((text) => text.trim()).join("\n")] as const)
    .filter(([, text]) => text !== "");

  return (
    <main className="student">
      <header className="student-top">
        {session.groupName}
        {snapshot?.round && <span className="student-round">第 {snapshot.round} 輪</span>}
      </header>
      {!sync.connected && <p role="status" className="signal-unknown">連線中斷，狀態未知，正在重新連線…</p>}
      {snapshot?.state === "WAITING" && (
        <div className="signal-band signal-wait student-wait">
          <span className="signal-mark" aria-hidden="true">□</span>
          <div className="signal-main">
            <p className="signal-title">等待中</p>
            <p className="waiting">等待教師開始活動…</p>
          </div>
        </div>
      )}
      {snapshot?.state === "ACTIVE" && (
        <>
          <nav aria-label="題目清單" className="question-list">
            {snapshot.questions?.map((item) => {
              const done = submissions.has(item.id);
              const name = `第 ${item.displayNumber} 題${item.sheetName ? `（${item.sheetName}）` : ""}${done ? "（已提交）" : ""}`;
              const classes = [done ? "submitted" : "", item.id === selected ? "current" : ""].join(" ").trim();
              return (
                // The accessible name stays exactly as before; the visible text is split into two lines with ■.
                <button key={item.id} type="button" className={classes} aria-label={name} onClick={() => setSelected(item.id)}>
                  <span className="q-num">第 {item.displayNumber} 題{item.sheetName ? `（${item.sheetName}）` : ""}</span>
                  {done && <span className="q-done">■ 已提交</span>}
                </button>
              );
            })}
          </nav>
          {question ? (
            <AnswerForm
              key={question.id}
              activityId={session.activityId}
              mappingVersionId={snapshot.mappingVersionId!}
              question={question}
              submission={submissions.get(question.id) ?? null}
              draft={drafts[question.id] ?? NO_DRAFT}
              sentRequestIds={sentRequestIds.current}
              onDraftChange={(partId, text) => setDrafts((rows) => ({ ...rows, [question.id]: { ...rows[question.id], [partId]: text } }))}
              onSent={sync.refresh}
            />
          ) : (
            <p className="waiting">請選擇一題作答，答案對照教師發的學習單。</p>
          )}
        </>
      )}
      {snapshot?.state === "ENDED" && (
        <>
          <div className="signal-band signal-done student-wait">
            <span className="signal-mark" aria-hidden="true">■</span>
            <div className="signal-main">
              <p role="status" className="signal-title">活動已結束</p>
            </div>
          </div>
          {unsent.length > 0 && (
            <section className="card">
              <h2>未送出的文字</h2>
              <p className="muted">以下文字未送出、不計入，可自行複製保留：</p>
              {unsent.map(([id, text]) => (
                <pre key={id} className="draft">{text}</pre>
              ))}
            </section>
          )}
          {snapshot.awaitingPublication ? (
            <p role="status" className="notice">等待教師公布結果</p>
          ) : (
            <Results activityId={session.activityId} highlightGroupId={session.groupId} />
          )}
          <button type="button" onClick={() => void leave()}>加入其他活動</button>
        </>
      )}
      {snapshot && snapshot.state !== "ENDED" && !confirmLeave && (
        <button type="button" className="secondary" onClick={() => setConfirmLeave(true)}>離開這個活動</button>
      )}
      {snapshot && snapshot.state !== "ENDED" && confirmLeave && (
        <div role="alertdialog" aria-label="確認離開活動" className="warning">
          <p>離開後，本組已送出的答案仍會保留；這個裝置上還沒送出的文字會消失。要再回來需要重新輸入活動碼與組別密碼。</p>
          <button type="button" className="danger" onClick={() => void leave()}>確認離開</button>
          <button type="button" className="secondary" onClick={() => setConfirmLeave(false)}>取消</button>
        </div>
      )}
      {leaveError && <p role="alert" className="error">{leaveError}</p>}
    </main>
  );
}
