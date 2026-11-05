import { useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { newId } from "../api/ids";

interface ResultRow {
  groupId: string;
  groupName: string;
  rank: number;
  winner: boolean;
  answers: { partId: string; label: string; text: string }[];
}

interface ResultQuestion {
  id: string;
  displayNumber: string;
  sheetName?: string;
  winner: { groupId: string; groupName: string } | null;
  submissions: ResultRow[];
}

interface FinalResults {
  state: string;
  questions: ResultQuestion[];
}

export function Results({ activityId, highlightGroupId }: { activityId: string; highlightGroupId?: string }) {
  const [results, setResults] = useState<FinalResults | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    request<FinalResults>(`/api/activities/${activityId}/results`)
      .then(setResults)
      .catch((caught: ApiRequestError) => setError(caught.message));
  }, [activityId]);

  if (error) return <p role="alert" className="error">{error}</p>;
  if (!results) return <p>結果載入中…</p>;

  return (
    <section className="card" aria-label="逐題結果">
      <h2>逐題結果</h2>
      <p className="muted">「最快有效提交」只代表最先被伺服器接受的完整答案，不代表答案正確。</p>
      {results.questions.map((question) => (
        <article key={question.id} className="result">
          <h3>
            第 {question.displayNumber} 題{question.sheetName ? `（${question.sheetName}）` : ""}：
            {question.winner ? <span className="winner">最快有效提交 {question.winner.groupName}</span> : <span>無人有效提交</span>}
          </h3>
          {question.submissions.length > 0 && (
            <table>
              <thead><tr><th>順位</th><th>組別</th><th>答案</th></tr></thead>
              <tbody>
                {question.submissions.map((row) => (
                  <tr key={row.groupId} className={row.groupId === highlightGroupId ? "own" : undefined}>
                    <td className={row.winner ? "winner" : undefined}>{row.rank}</td>
                    <td>{row.groupName}</td>
                    <td style={{ whiteSpace: "pre-wrap" }}>{row.answers.map((a) => a.text).join("\n")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </article>
      ))}
    </section>
  );
}

interface ExportView {
  id: string;
  status: string;
  noWinners: boolean;
  unpreservedObjects: string[];
  downloadPath: string | null;
}

export function ExportPanel({ activityId }: { activityId: string }) {
  const [view, setView] = useState<ExportView | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function create() {
    setBusy(true);
    setError(null);
    try {
      setView(
        await request<ExportView>(`/api/teacher/activities/${activityId}/exports`, {
          method: "POST",
          json: { kind: "xlsx", operationId: newId() },
        }),
      );
    } catch (caught) {
      setView(null);
      setError((caught as ApiRequestError).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card">
      <h2>完成版學習單</h2>
      <button type="button" disabled={busy} onClick={() => void create()}>{busy ? "產生中…" : "產生完成版"}</button>
      {error && <p role="alert" className="error">{error}</p>}
      {view?.status === "COMPLETE" && view.downloadPath && (
        <>
          {view.noWinners && <p className="notice">本次沒有勝出答案，內容與原學習單相同。</p>}
          {view.unpreservedObjects.length > 0 && (
            <p className="warning">以下物件未保留：{view.unpreservedObjects.join("、")}</p>
          )}
          <p><a href={view.downloadPath} download>下載完成版（.xlsx）</a></p>
        </>
      )}
    </section>
  );
}
