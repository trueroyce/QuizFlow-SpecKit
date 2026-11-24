import { ReactNode, useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { usePolling } from "../state/sync";
import { ProjectorLink } from "./ProjectorLink";

interface TeacherSubmission {
  groupId: string;
  groupName: string;
  rank: number;
  winner: boolean;
  answers: { partId: string; label: string; text: string }[];
}

interface TeacherQuestion {
  id: string;
  displayNumber: string;
  sheetName: string;
  submitCount: number;
  submissions: TeacherSubmission[];
}

/** Bonus BF-08: the activity's rounds; `preparing` is the next round being set up, if any. */
export interface RoundInfo {
  current: number;
  preparing: number | null;
  rounds: { number: number; state: "WAITING" | "ACTIVE" | "ENDED"; mode: string; published?: boolean; sourceKind?: string | null }[];
}

export interface TeacherSnapshot {
  state: "WAITING" | "ACTIVE" | "ENDED";
  mappingVersionId: string | null;
  groups: { id: string; name: string; memberCount: number }[];
  questions: TeacherQuestion[];
  round?: RoundInfo;
}

const PHASES = { WAITING: "等待開始", ACTIVE: "進行中", ENDED: "已結束" };
// Signal look per phase: class, mark and big title. Display only; the phase itself comes from the snapshot.
const SIGNALS = {
  WAITING: { look: "signal-wait", mark: "□", title: "等待中" },
  ACTIVE: { look: "signal-live", mark: "▶", title: "作答中" },
  ENDED: { look: "signal-done", mark: "■", title: "已定案" },
};

export function Monitor({
  activityId,
  activityCode,
  onResults,
  onPhase,
  onRound,
  side,
}: {
  activityId: string;
  /** Already-loaded join information, shown in the band only. */
  activityCode?: string;
  onResults: (round?: RoundInfo) => ReactNode;
  /** Reports the phase this monitor already polled, for the teacher step display only. */
  onPhase?: (state: TeacherSnapshot["state"]) => void;
  /** Bonus BF-08: reports the round information from the same snapshot. */
  onRound?: (round: RoundInfo) => void;
  /** Join information, shown in the console's side column. */
  side?: ReactNode;
}) {
  const sync = usePolling<TeacherSnapshot>(`/api/teacher/activities/${activityId}/snapshot`);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const snapshot = sync.data;
  const phase = snapshot?.state;

  useEffect(() => {
    if (phase) onPhase?.(phase);
  }, [phase, onPhase]);

  const round = snapshot?.round;
  useEffect(() => {
    if (round) onRound?.(round);
  }, [round?.current, round?.preparing, onRound]); // eslint-disable-line react-hooks/exhaustive-deps

  // Bonus BF-08: students keep this round's results until the teacher starts the next one.
  async function prepareNext() {
    setError(null);
    try {
      await request(`/api/teacher/activities/${activityId}/rounds`, { method: "POST" });
      await sync.refresh();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  async function end() {
    setError(null);
    try {
      await request(`/api/teacher/activities/${activityId}/end`, { method: "POST", json: { confirmed: true } });
      setConfirming(false);
      await sync.refresh();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  if (!snapshot) return <section className="card"><p>載入中…</p></section>;

  const answered = snapshot.questions.filter((q) => q.submitCount > 0).length;
  const joined = snapshot.groups.reduce((sum, g) => sum + g.memberCount, 0);
  const signal = SIGNALS[snapshot.state];

  // Teacher v2: the monitor is its own area, apart from the setup. Header row one: mark, state and the end
  // button; row two: the figures. Results after the end sit in a plain host that keeps their own look.
  return (
    <section className={`card tv2-monitor tv2-${snapshot.state.toLowerCase()}`}>
      <div className={`signal-band ${signal.look} tv2-band tv2-mon`}>
        <span className="signal-mark" aria-hidden="true">{signal.mark}</span>
        <div className="signal-main tv2-stat">
          <h2 className="signal-kicker">活動監控</h2>
          <p className="signal-title">{signal.title}</p>
          <p className="signal-sub">活動階段：{PHASES[snapshot.state]}{round && round.current > 1 ? `（第 ${round.current} 輪）` : ""}</p>
        </div>
        <div className="signal-facts">
          {/* Label and code in one element, so join information keeps the only element whose text is just the code. */}
          {activityCode && <p className="band-code">活動碼 {activityCode}</p>}
          <p>提交進度：{answered}／{snapshot.questions.length} 題</p>
          <p>已加入：{joined} 人</p>
          <p className={sync.connected ? undefined : "warning"}>連線：{sync.connected ? "正常" : "中斷，狀態未知"}</p>
          <p className="muted">最後更新：{sync.lastUpdated?.toLocaleTimeString() ?? "—"}</p>
        </div>
        {/* QF-B04: the projector entry stays in the header in every phase after the start, beside the end
            button (or the next-round button once ended), outside the console that shows the answers. */}
        {snapshot.state === "ENDED" && (
          <div className="signal-action tv2-actions">
            <ProjectorLink activityId={activityId} />
            {round && !round.preparing && (
              <button type="button" className="secondary" onClick={() => void prepareNext()}>準備下一輪</button>
            )}
          </div>
        )}
        {snapshot.state === "ACTIVE" && (
          <div className="signal-action tv2-end tv2-actions">
            <ProjectorLink activityId={activityId} />
            {!confirming && <button type="button" className="danger" onClick={() => setConfirming(true)}>結束活動</button>}
          </div>
        )}
        {/* Stays inside the band (an existing SIG check), as its own full-width row in the normal flow. */}
        {confirming && snapshot.state === "ACTIVE" && (
          <div role="alertdialog" aria-label="確認結束活動" className="warning end-confirm tv2-confirm">
            <p>已有提交的題目 {answered} 題／共 {snapshot.questions.length} 題。結束後學生不能再提交，此操作不可復原。</p>
            <button type="button" className="danger" onClick={() => void end()}>確認結束</button>
            <button type="button" className="secondary" onClick={() => setConfirming(false)}>取消</button>
          </div>
        )}
      </div>
      {error && <p role="alert" className="error">{error}</p>}
      {snapshot.state === "ENDED" && <div className="tv2-legacy">{onResults(round)}</div>}
      <div className="tv2-console">
        <aside className="tv2-side">
          <p className="muted monitor-joined">
            已加入人數：{snapshot.groups.map((g) => `${g.name} ${g.memberCount} 人`).join("、")}
          </p>
          {side}
        </aside>
        <div className="tv2-qgrid">
          {snapshot.questions.map((question) => (
            <div key={question.id} className={question.submissions.length > 0 ? "tv2-qcard tv2-has" : "tv2-qcard"}>
              <h3>第 {question.displayNumber} 題：{question.submitCount} 組已提交</h3>
              <p className="tv2-qsheet">{question.sheetName}</p>
              {question.submissions.length > 0 ? (
                <table className="result-table answers">
                  {/* Same fixed columns as the results: a long answer no longer squeezes rank and group to one character wide. */}
                  <colgroup><col className="col-rank" /><col className="col-group" /><col /></colgroup>
                  <thead><tr><th>順位</th><th>組別</th><th>答案</th></tr></thead>
                  <tbody>
                    {question.submissions.map((row) => (
                      <tr key={row.groupId}>
                        <td className={row.winner ? "winner" : undefined}>{row.rank}</td>
                        <td>{row.groupName}</td>
                        <td className="answer-text">{row.answers.map((a) => (row.answers.length > 1 ? `${a.label} ${a.text}` : a.text)).join("\n")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p className="tv2-empty">尚無提交</p>
              )}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
