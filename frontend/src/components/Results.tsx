import { useEffect, useRef, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { newId } from "../api/ids";
import { useDeferredPanel } from "../state/deferred-panel";

interface ResultRow {
  groupId: string;
  groupName: string;
  rank: number;
  winner: boolean;
  answers: { partId: string; label: string; text: string }[];
  /** Bonus BF-05: the teacher's verdict per part (correctness mode only). */
  verdicts?: Record<string, Verdict>;
}

type Verdict = "CORRECT" | "WRONG" | null;

interface PartOutcome {
  partId: string;
  label: string;
  status: "WINNER" | "NO_WINNER" | "UNDETERMINED" | "NO_SUBMISSION";
  winner: { groupId: string; groupName: string } | null;
}

interface ResultQuestion {
  id: string;
  displayNumber: string;
  sheetName?: string;
  winner: { groupId: string; groupName: string } | null;
  submissions: ResultRow[];
  /** Bonus BF-05: per-part outcomes (correctness mode only). */
  parts?: PartOutcome[];
}

interface SummaryRow {
  groupId: string;
  groupName: string;
  submitted: number;
  fastest: number;
  wins?: number;
}

interface FinalResults {
  state: string;
  questions: ResultQuestion[];
  summary?: SummaryRow[];
  /** Bonus BF-05: present only in correctness mode. */
  mode?: "CORRECTNESS";
  published?: boolean;
}

function outcomeText(part: PartOutcome): string {
  if (part.status === "WINNER") return `${part.label}勝出：${part.winner!.groupName}`;
  if (part.status === "UNDETERMINED") return `${part.label}未定：前面還有未判定的組`;
  if (part.status === "NO_WINNER") return `${part.label}無人答對`;
  return `${part.label}無人提交`;
}

const VERDICT_LABELS: [Verdict, string][] = [["CORRECT", "對"], ["WRONG", "錯"], [null, "未判"]];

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
  allowJudging = round === undefined,
  onJudgmentChange,
}: {
  activityId: string;
  highlightGroupId?: string;
  teacher?: boolean;
  /** The displayed round (teacher only). Omitted means the current round. */
  round?: number;
  /** A displayed round is editable only when the teacher is viewing the actual current round. */
  allowJudging?: boolean;
  onJudgmentChange?: () => void;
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

  const [judgeError, setJudgeError] = useState<string | null>(null);
  const [judgmentBusy, setJudgmentBusy] = useState(false);
  const correctness = results?.mode === "CORRECTNESS";
  const judging = teacher && allowJudging && correctness && !results?.published;
  const expectedRound = round === undefined ? "" : `?expected_round=${round}`;

  // Bonus BF-05: each reply is the server's recomputed results, so winners are never worked out here.
  async function judge(question: ResultQuestion, row: ResultRow, partId: string, verdict: Verdict) {
    if (!judging || judgmentBusy) return;
    setJudgmentBusy(true);
    setJudgeError(null);
    try {
      setResults(
        await request<FinalResults>(`/api/teacher/activities/${activityId}/judgments${expectedRound}`, {
          method: "PUT",
          json: { questionId: question.id, groupId: row.groupId, partId, verdict },
        }),
      );
      onJudgmentChange?.();
    } catch (caught) {
      setJudgeError((caught as ApiRequestError).message);
    } finally {
      setJudgmentBusy(false);
    }
  }

  async function publish() {
    if (!judging || judgmentBusy) return;
    setJudgmentBusy(true);
    setJudgeError(null);
    try {
      setResults(await request<FinalResults>(`/api/teacher/activities/${activityId}/publish${expectedRound}`, { method: "POST" }));
      onJudgmentChange?.();
    } catch (caught) {
      const failure = caught as ApiRequestError;
      const open = failure.details?.undetermined as { displayNumber: string; label: string }[] | undefined;
      setJudgeError(open ? `${failure.message}（${open.map((o) => `第 ${o.displayNumber} 題${o.label}`).join("、")}）` : failure.message);
    } finally {
      setJudgmentBusy(false);
    }
  }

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
      {correctness ? (
        <p className="result-note">
          正確性模式：每個小題由原始順位最早被判「對」的組勝出；判定由老師決定。
          {results.published ? " 已公布，判定已鎖定。" : teacher ? " 尚未公布，學生只看到等待公布。" : ""}
        </p>
      ) : (
        <p className="result-note">「最快有效提交」只代表最先被伺服器接受的完整答案，不代表答案正確。</p>
      )}
      {judging && (
        <p>
          <button type="button" disabled={judgmentBusy} onClick={() => void publish()}>公布結果</button>
          <span className="muted"> 每個有提交的小題都判到能確定結果後才能公布；公布後不能再改。</span>
        </p>
      )}
      {judgeError && <p role="alert" className="error">{judgeError}</p>}
      {teacher && results.state === "ENDED" && (
        <p><a className="button-link secondary" href={`/api/teacher/activities/${activityId}/results.csv${query}`} download>下載結果 CSV</a></p>
      )}
      {/* Fastest-first overview: the same results, one line per question, before the summary and the details.
          Not part of the reveal, so it is complete from the start. Wording avoids repeating the detail texts. */}
      <ol className="result-overview" aria-label="每題最快有效提交">
        {results.questions.map((question) => (
          <li key={question.id} className={question.winner ? "ov-item" : "ov-item ov-none"}>
            <span className="ov-num">題號 {question.displayNumber}{question.sheetName ? `（${question.sheetName}）` : ""}</span>
            <span className="ov-group">
              {question.parts && question.parts.length > 1
                ? question.parts.map(outcomeText).join("；")
                : question.parts
                  ? outcomeText(question.parts[0]).replace(question.parts[0].label, "")
                  : question.winner ? question.winner.groupName : "本題無人有效提交"}
            </span>
          </li>
        ))}
      </ol>
      {results.summary && results.summary.length > 0 && (
        <table aria-label="參與摘要" className="result-table">
          <caption>{correctness ? "參與摘要（勝出次數以小題計）" : "參與摘要（只計算有效提交，不代表答案正確）"}</caption>
          <thead><tr><th>組別</th><th>有效提交題數</th><th>{correctness ? "勝出次數" : "最快題數"}</th></tr></thead>
          <tbody>
            {results.summary.map((row) => (
              <tr key={row.groupId} className={row.groupId === highlightGroupId ? "own" : undefined}>
                <td><GroupName name={row.groupName} own={row.groupId === highlightGroupId} /></td>
                <td>{row.submitted}</td>
                <td>{correctness ? row.wins ?? 0 : row.fastest}</td>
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
            {correctness ? null : question.winner ? <span className="fastest">最快有效提交 {question.winner.groupName}</span> : <span>無人有效提交</span>}
          </h3>
          {question.parts && (
            <ul className="part-outcomes">
              {question.parts.map((part) => <li key={part.partId}>{outcomeText(part)}</li>)}
            </ul>
          )}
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
                    <td className="answer-text">
                      {row.answers.map((a) => (row.answers.length > 1 ? `${a.label} ${a.text}` : a.text)).join("\n")}
                      {correctness && teacher && row.verdicts && (
                        <span className="verdicts">
                          {row.answers.map((a) => (
                            <span key={a.partId} role="group" aria-label={`${row.groupName} ${a.label} 判定`} className="verdict-group">
                              {row.answers.length > 1 && <span>{a.label}</span>}
                              {VERDICT_LABELS.map(([value, label]) => (
                                <label key={label} className="verdict">
                                  <input
                                    type="radio"
                                    name={`v-${question.id}-${row.groupId}-${a.partId}`}
                                    checked={(row.verdicts![a.partId] ?? null) === value}
                                    disabled={!judging || judgmentBusy}
                                    onChange={() => void judge(question, row, a.partId, value)}
                                  />
                                  {label}
                                </label>
                              ))}
                            </span>
                          ))}
                        </span>
                      )}
                    </td>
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
  writtenCells?: number;
  otherChanges?: number;
}

interface CellRef {
  sheet: string;
  anchor: string;
}

interface RestoreView {
  id: string;
  status: string;
  restoredCells: number;
  keptCells: CellRef[];
  openUrl: string | null;
}

const WRITE_BACK = "寫回原本的 Google 試算表";

export function ExportPanel({ activityId, native = false, round, revision = 0 }: { activityId: string; native?: boolean; round?: number; revision?: number }) {
  // A write-back keeps one operation id, so pressing again checks the earlier attempt instead of writing twice.
  // A restore starts a new one, so writing back afterwards is a fresh operation.
  const nativeOperation = useRef(newId());
  const restoreOperation = useRef(newId());
  const [view, setView] = useState<ExportView | null>(null);
  const [restored, setRestored] = useState<RestoreView | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [changedCells, setChangedCells] = useState<CellRef[]>([]);
  const [busy, setBusy] = useState(false);
  const roundField = round !== undefined ? { round } : {};

  async function create() {
    setBusy(true);
    setError(null);
    setChangedCells([]);
    setRestored(null);
    try {
      setView(
        await request<ExportView>(`/api/teacher/activities/${activityId}/exports`, {
          method: "POST",
          json: native
            ? { kind: "sheets", operationId: nativeOperation.current, ...roundField }
            : { kind: "xlsx", operationId: newId(), ...roundField },
        }),
      );
    } catch (caught) {
      const failure = caught as ApiRequestError;
      setView(null);
      setError(failure.message);
      if (failure.code === "TARGET_CHANGED") setChangedCells((failure.details?.cells as CellRef[] | undefined) ?? []);
    } finally {
      setBusy(false);
    }
  }

  async function restore() {
    if (!view) return;
    if (!window.confirm("確定要把本系統寫入的答案格還原為匯入時的內容嗎？寫回後被其他人改過的格子不會被動到。")) return;
    setBusy(true);
    setError(null);
    try {
      setRestored(
        await request<RestoreView>(`/api/teacher/activities/${activityId}/exports/${view.id}/restore`, {
          method: "POST",
          json: { operationId: restoreOperation.current },
        }),
      );
      setView(null);
      nativeOperation.current = newId();
      restoreOperation.current = newId();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="card export-panel">
      <h2>{native ? WRITE_BACK : "完成版學習單"}</h2>
      {native && <p className="muted">只寫入勝出答案的答案格；寫入前會確認這些格子沒被改過，寫入後讀回核對。</p>}
      <button type="button" disabled={busy} onClick={() => void create()}>
        {busy ? (native ? "寫回中…" : "產生中…") : native ? WRITE_BACK : "產生完成版"}
      </button>
      <ExportStats activityId={activityId} round={round} native={native} revision={revision} />
      {error && <p role="alert" className="error">{error}</p>}
      {changedCells.length > 0 && (
        <ul aria-label="已被修改的答案格">
          {changedCells.map((cell) => (
            <li key={`${cell.sheet}!${cell.anchor}`}>{`${cell.sheet}!${cell.anchor}`}</li>
          ))}
        </ul>
      )}
      {view?.status === "COMPLETE" && view.openUrl && (
        <>
          {view.noWinners ? (
            <p className="notice">本次沒有勝出答案，沒有寫入任何格子。</p>
          ) : (
            <p className="notice">已寫回 {view.writtenCells ?? 0} 格（已讀回核對）。</p>
          )}
          {!!view.otherChanges && <p className="warning">原本的試算表有其他修改（{view.otherChanges} 格），已保留未動。</p>}
          <p><a className="button-link" href={view.openUrl} target="_blank" rel="noopener noreferrer">開啟原本的 Google 試算表</a></p>
          {!view.noWinners && (
            <p>
              <button type="button" className="secondary" disabled={busy} onClick={() => void restore()}>還原為匯入時的內容</button>
            </p>
          )}
        </>
      )}
      {restored?.status === "COMPLETE" && (
        <>
          <p className="notice">已還原 {restored.restoredCells} 格為匯入時的內容（已讀回核對）。</p>
          {restored.keptCells.length > 0 && (
            <p className="warning">
              以下格子在寫回後被修改過，未還原：{restored.keptCells.map((cell) => `${cell.sheet}!${cell.anchor}`).join("、")}
            </p>
          )}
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

interface ExportPreview {
  sourceName: string | null;
  questionCount: number;
  targetCells: number;
  fillCells: number;
  unsubmittedQuestions: number;
  submittedNoWinnerQuestions: number;
  submittedNoWinnerParts: number;
  /** Handbook QF-B06: correctness mode, parts not yet decided (never counted as "no winner"). */
  pendingParts?: number;
  csvRows: number;
  published?: boolean;
}

/** Bonus BF-06: figures beside the download buttons, computed by the server from the same winner set
 * as the completed workbook. Read only when opened; no confirmation dialog. */
function ExportStats({ activityId, round, native = false, revision }: { activityId: string; round?: number; native?: boolean; revision: number }) {
  const { value: stats, error, setOpen } = useDeferredPanel<ExportPreview>(
    `/api/teacher/activities/${activityId}/export-preview${round !== undefined ? `?round=${round}` : ""}`, revision,
  );
  return (
    <details className="export-stats" onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary>匯出前統計</summary>
      {error && <p role="alert" className="error">{error}</p>}
      {stats && (
        <ul aria-label="匯出前統計">
          {native && <li>將寫入原本的 Google 試算表</li>}
          <li>來源範本：{stats.sourceName ?? "（未知）"}</li>
          <li>預計回填 {stats.fillCells} 格</li>
          <li>共 {stats.questionCount} 題、{stats.targetCells} 個答案格</li>
          <li>無人提交 {stats.unsubmittedQuestions} 題</li>
          <li>有人提交但無勝出：{stats.submittedNoWinnerQuestions} 題、{stats.submittedNoWinnerParts} 個小題</li>
          {!!stats.pendingParts && <li>尚未判定到能確定結果：{stats.pendingParts} 個小題（不算無勝出）</li>}
          <li>結果 CSV 有效提交 {stats.csvRows} 筆</li>
          {stats.published === false && <li>正確性模式尚未公布：數字依目前判定計算，公布後才能產生完成版。</li>}
        </ul>
      )}
    </details>
  );
}
