import { ReactNode, useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { usePolling } from "../state/sync";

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

export interface TeacherSnapshot {
  state: "WAITING" | "ACTIVE" | "ENDED";
  mappingVersionId: string | null;
  groups: { id: string; name: string; memberCount: number }[];
  questions: TeacherQuestion[];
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
}: {
  activityId: string;
  /** Already-loaded join information, shown in the band only. */
  activityCode?: string;
  onResults: () => ReactNode;
  /** Reports the phase this monitor already polled, for the teacher step display only. */
  onPhase?: (state: TeacherSnapshot["state"]) => void;
}) {
  const sync = usePolling<TeacherSnapshot>(`/api/teacher/activities/${activityId}/snapshot`);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const snapshot = sync.data;
  const phase = snapshot?.state;

  useEffect(() => {
    if (phase) onPhase?.(phase);
  }, [phase, onPhase]);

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

  return (
    <section className="card">
      {/* Signal band: state, the one next action and the summary, compact enough to share the first screen. */}
      <div className={`signal-band ${signal.look}`}>
        <span className="signal-mark" aria-hidden="true">{signal.mark}</span>
        <div className="signal-main">
          <h2 className="signal-kicker">活動監控</h2>
          <p className="signal-title">{signal.title}</p>
          <p className="signal-sub">活動階段：{PHASES[snapshot.state]}</p>
        </div>
        <div className="signal-facts">
          {/* Label and code in one element, so join information keeps the only element whose text is just the code. */}
          {activityCode && <p className="band-code">活動碼 {activityCode}</p>}
          <p>提交進度：{answered}／{snapshot.questions.length} 題</p>
          <p>已加入：{joined} 人</p>
          <p className={sync.connected ? undefined : "warning"}>連線：{sync.connected ? "正常" : "中斷，狀態未知"}</p>
          <p className="muted">最後更新：{sync.lastUpdated?.toLocaleTimeString() ?? "—"}</p>
        </div>
        {snapshot.state === "ACTIVE" && !confirming && (
          <div className="signal-action">
            <button type="button" className="danger" onClick={() => setConfirming(true)}>結束活動</button>
          </div>
        )}
        {confirming && snapshot.state === "ACTIVE" && (
          <div role="alertdialog" aria-label="確認結束活動" className="warning end-confirm">
            <p>已有提交的題目 {answered} 題／共 {snapshot.questions.length} 題。結束後學生不能再提交，此操作不可復原。</p>
            <button type="button" className="danger" onClick={() => void end()}>確認結束</button>
            <button type="button" className="secondary" onClick={() => setConfirming(false)}>取消</button>
          </div>
        )}
      </div>
      {error && <p role="alert" className="error">{error}</p>}
      {snapshot.state === "ENDED" && onResults()}
      <p className="muted monitor-joined">
        已加入人數：{snapshot.groups.map((g) => `${g.name} ${g.memberCount} 人`).join("、")}
      </p>
      {snapshot.questions.map((question) => (
        <div key={question.id}>
          <h3>第 {question.displayNumber} 題：{question.submitCount} 組已提交</h3>
          {question.submissions.length > 0 && (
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
          )}
        </div>
      ))}
    </section>
  );
}
