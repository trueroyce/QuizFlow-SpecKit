import { ReactNode, useState } from "react";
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

export function Monitor({ activityId, onResults }: { activityId: string; onResults: () => ReactNode }) {
  const sync = usePolling<TeacherSnapshot>(`/api/teacher/activities/${activityId}/snapshot`);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const snapshot = sync.data;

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

  return (
    <section className="card">
      <h2>活動監控</h2>
      <p>
        活動階段：{PHASES[snapshot.state]}
        <span className={sync.connected ? "muted" : "warning"}>連線：{sync.connected ? "正常" : "中斷，狀態未知"}</span>
        <span className="muted">最後更新：{sync.lastUpdated?.toLocaleTimeString() ?? "—"}</span>
      </p>
      <p className="muted">
        已加入人數：{snapshot.groups.map((g) => `${g.name} ${g.memberCount} 人`).join("、")}
      </p>
      {error && <p role="alert" className="error">{error}</p>}
      {snapshot.state === "ACTIVE" && !confirming && (
        <button type="button" className="danger" onClick={() => setConfirming(true)}>結束活動</button>
      )}
      {confirming && snapshot.state === "ACTIVE" && (
        <div role="alertdialog" aria-label="確認結束活動" className="warning">
          <p>已有提交的題目 {answered} 題／共 {snapshot.questions.length} 題。結束後學生不能再提交，此操作不可復原。</p>
          <button type="button" className="danger" onClick={() => void end()}>確認結束</button>
          <button type="button" className="secondary" onClick={() => setConfirming(false)}>取消</button>
        </div>
      )}
      {snapshot.state === "ENDED" && onResults()}
      {snapshot.questions.map((question) => (
        <div key={question.id}>
          <h3>第 {question.displayNumber} 題：{question.submitCount} 組已提交</h3>
          {question.submissions.length > 0 && (
            <table>
              <thead><tr><th>順位</th><th>組別</th><th>答案</th></tr></thead>
              <tbody>
                {question.submissions.map((row) => (
                  <tr key={row.groupId}>
                    <td className={row.winner ? "winner" : undefined}>{row.rank}</td>
                    <td>{row.groupName}</td>
                    <td style={{ whiteSpace: "pre-wrap" }}>{row.answers.map((a) => (row.answers.length > 1 ? `${a.label} ${a.text}` : a.text)).join("\n")}</td>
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
