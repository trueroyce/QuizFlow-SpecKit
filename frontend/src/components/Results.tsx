import { useEffect, useRef, useState } from "react";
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

interface SummaryRow {
  groupId: string;
  groupName: string;
  submitted: number;
  fastest: number;
}

interface FinalResults {
  state: string;
  questions: ResultQuestion[];
  summary?: SummaryRow[];
}

// The reveal is decoration only: every result is in the page from the start, the order of
// appearance is the question order, and nothing here decides or changes a result.
const REVEAL_STEP_MS = 700;
const REVEAL_TOTAL_MS = 8000;

function alreadyRevealed(activityId: string): boolean {
  try {
    return window.sessionStorage.getItem(`quizflow-revealed-${activityId}`) === "1";
  } catch {
    return false;
  }
}

function rememberRevealed(activityId: string): void {
  try {
    window.sessionStorage.setItem(`quizflow-revealed-${activityId}`, "1");
  } catch {
    // Storage can be unavailable; the reveal then simply plays again next time.
  }
}

// The own group is marked in words as well as by the row colour.
function GroupName({ name, own }: { name: string; own: boolean }) {
  if (!own) return <>{name}</>;
  return (
    <>
      <span>{name}</span> <span className="own-tag">本組</span>
    </>
  );
}

export function Results({
  activityId,
  highlightGroupId,
  teacher = false,
  round,
}: {
  activityId: string;
  highlightGroupId?: string;
  teacher?: boolean;
  /** Bonus BF-08 (teacher only): an earlier round; omitted means the current round, as before. */
  round?: number;
}) {
  const query = round !== undefined ? `?round=${round}` : "";
  const [results, setResults] = useState<FinalResults | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [revealing, setRevealing] = useState(false);

  useEffect(() => {
    request<FinalResults>(`/api/activities/${activityId}/results${query}`)
      .then(setResults)
      .catch((caught: ApiRequestError) => setError(caught.message));
  }, [activityId, query]);

  const ended = results?.state === "ENDED";
  const count = results?.questions.length ?? 0;
  const step = count > 0 ? Math.min(REVEAL_STEP_MS, REVEAL_TOTAL_MS / count) : 0;

  // Plays once per activity in this tab, only for final results, and ends by itself.
  useEffect(() => {
    if (!ended || count === 0 || alreadyRevealed(activityId)) return;
    rememberRevealed(activityId);
    setRevealing(true);
    const timer = window.setTimeout(() => setRevealing(false), step * count + 600);
    return () => window.clearTimeout(timer);
  }, [activityId, ended, count, step]);

  if (error) return <p role="alert" className="error">{error}</p>;
  if (!results) return <p>結果載入中…</p>;

  return (
    <section className="card" aria-label="逐題結果">
      <h2>逐題結果</h2>
      <p className="result-note">「最快有效提交」只代表最先被伺服器接受的完整答案，不代表答案正確。</p>
      {teacher && results.state === "ENDED" && (
        <p><a className="button-link secondary" href={`/api/teacher/activities/${activityId}/results.csv${query}`} download>下載結果 CSV</a></p>
      )}
      {/* Fastest-first overview: the same results, one line per question, before the summary and the details.
          Not part of the reveal, so it is complete from the start. Wording avoids repeating the detail texts. */}
      <ol className="result-overview" aria-label="每題最快有效提交">
        {results.questions.map((question) => (
          <li key={question.id} className={question.winner ? "ov-item" : "ov-item ov-none"}>
            <span className="ov-num">題號 {question.displayNumber}{question.sheetName ? `（${question.sheetName}）` : ""}</span>
            <span className="ov-group">{question.winner ? question.winner.groupName : "本題無人有效提交"}</span>
          </li>
        ))}
      </ol>
      {results.summary && results.summary.length > 0 && (
        <table aria-label="參與摘要" className="result-table">
          <caption>參與摘要（只計算有效提交，不代表答案正確）</caption>
          <thead><tr><th>組別</th><th>有效提交題數</th><th>最快題數</th></tr></thead>
          <tbody>
            {results.summary.map((row) => (
              <tr key={row.groupId} className={row.groupId === highlightGroupId ? "own" : undefined}>
                <td><GroupName name={row.groupName} own={row.groupId === highlightGroupId} /></td>
                <td>{row.submitted}</td>
                <td>{row.fastest}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {revealing && (
        <p className="reveal-bar">
          <span>結果揭曉中…</span>
          <button type="button" className="secondary" onClick={() => setRevealing(false)}>略過動畫，直接看全部結果</button>
        </p>
      )}
      {results.questions.map((question, index) => (
        <article
          key={question.id}
          className={revealing ? "result reveal" : "result"}
          style={revealing ? { animationDelay: `${Math.round(index * step)}ms` } : undefined}
        >
          <h3>
            第 {question.displayNumber} 題{question.sheetName ? `（${question.sheetName}）` : ""}：
            {question.winner ? <span className="fastest">最快有效提交 {question.winner.groupName}</span> : <span>無人有效提交</span>}
          </h3>
          {question.submissions.length > 0 && (
            <table className="result-table answers">
              {/* Rank and group stay narrow so a long answer keeps most of a phone's width. */}
              <colgroup><col className="col-rank" /><col className="col-group" /><col /></colgroup>
              <thead><tr><th>順位</th><th>組別</th><th>答案</th></tr></thead>
              <tbody>
                {question.submissions.map((row) => (
                  <tr key={row.groupId} className={row.groupId === highlightGroupId ? "own" : undefined}>
                    <td className={row.winner ? "winner" : undefined}>{row.rank}</td>
                    <td><GroupName name={row.groupName} own={row.groupId === highlightGroupId} /></td>
                    <td className="answer-text">{row.answers.map((a) => (row.answers.length > 1 ? `${a.label} ${a.text}` : a.text)).join("\n")}</td>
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
  openUrl?: string | null;
}

export function ExportPanel({ activityId, native = false, round }: { activityId: string; native?: boolean; round?: number }) {
  // A native copy keeps one operation id, so pressing again checks the earlier attempt instead of copying twice.
  const nativeOperation = useRef(newId());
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
          json: native
            ? { kind: "sheets", operationId: nativeOperation.current }
            : { kind: "xlsx", operationId: newId(), ...(round !== undefined ? { round } : {}) },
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
    <section className="card export-panel">
      <h2>完成版學習單</h2>
      <button type="button" disabled={busy} onClick={() => void create()}>
        {busy ? "產生中…" : native ? "建立／驗證 Google 完成版" : "產生完成版"}
      </button>
      {error && <p role="alert" className="error">{error}</p>}
      {view?.status === "COMPLETE" && view.openUrl && (
        <>
          {view.noWinners && <p className="notice">本次沒有勝出答案，內容與來源快照相同。</p>}
          <p><a className="button-link" href={view.openUrl} target="_blank" rel="noopener noreferrer">開啟 Google 完成版（已讀回驗證）</a></p>
        </>
      )}
      {view?.status === "COMPLETE" && view.downloadPath && (
        <>
          {view.noWinners && <p className="notice">本次沒有勝出答案，內容與原學習單相同。</p>}
          {view.unpreservedObjects.length > 0 && (
            <p className="warning">以下物件未保留：{view.unpreservedObjects.join("、")}</p>
          )}
          <p><a className="button-link" href={view.downloadPath} download>下載完成版（.xlsx）</a></p>
        </>
      )}
    </section>
  );
}
