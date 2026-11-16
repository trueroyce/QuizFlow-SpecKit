import { useEffect, useRef, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { newId } from "../api/ids";

export interface OwnSubmission {
  questionId: string;
  status: string;
  receiptId: string;
  requestId: string;
  answers: { partId: string; text: string }[];
}

export interface StudentQuestion {
  id: string;
  displayNumber: string;
  sheetName?: string;
  /** Bonus BF-01, only when the teacher turned it on: single-question stem. */
  text?: string;
  /** `prompt` (bonus BF-01): a grouped question's per-part source prompt. */
  parts: { id: string; label: string; prompt?: string }[];
}

interface Props {
  activityId: string;
  mappingVersionId: string;
  question: StudentQuestion;
  submission: OwnSubmission | null;
  /** Unsent text for each part of this question, by part id. */
  draft: Record<string, string>;
  sentRequestIds: Set<string>;
  onDraftChange: (partId: string, text: string) => void;
  onSent: () => Promise<void>;
}

export function AnswerForm({ activityId, mappingVersionId, question, submission, draft, sentRequestIds, onDraftChange, onSent }: Props) {
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  // The same text reuses one request ID, so a retry after a lost reply cannot create a second submission.
  const attempt = useRef<{ text: string; requestId: string } | null>(null);
  const grouped = question.parts.length > 1;
  const answers = question.parts.map((part) => ({ partId: part.id, text: draft[part.id] ?? "" }));

  useEffect(() => {
    setError(null);
  }, [question.id]);

  async function send() {
    if (grouped && answers.some((answer) => answer.text.trim() === "")) {
      // A group question is one submission. The server refuses a partial one too.
      setError("這是題組，每個小題都要填寫，才能一起送出。");
      return;
    }
    const content = JSON.stringify(answers);
    if (!attempt.current || attempt.current.text !== content) {
      attempt.current = { text: content, requestId: newId() };
    }
    sentRequestIds.add(attempt.current.requestId);
    setSending(true);
    setError(null);
    try {
      await request(`/api/activities/${activityId}/questions/${question.id}/submissions`, {
        method: "POST",
        json: {
          requestId: attempt.current.requestId,
          mappingVersionId,
          answers,
        },
      });
    } catch (caught) {
      const failure = caught as ApiRequestError;
      setError(failure.code === "NETWORK_UNKNOWN" ? "連線中斷，結果未知。正在向伺服器確認，請勿以為已成功。" : failure.message);
    } finally {
      setSending(false);
    }
    await onSent().catch(() => undefined);
  }

  function withLabel(partId: string, text: string) {
    if (!grouped) return text;
    return `${question.parts.find((part) => part.id === partId)?.label ?? ""} ${text}`;
  }

  if (submission) {
    const mine = sentRequestIds.has(submission.requestId);
    const unsent = answers.filter((answer) => answer.text.trim() !== "");
    const leftover = !mine && unsent.length > 0 ? unsent.map((answer) => withLabel(answer.partId, answer.text)).join("\n") : null;
    const title = mine ? "已成功提交" : leftover ? "組員已送出" : "本組已提交";
    const look = mine ? "feedback-sent" : leftover ? "feedback-member" : "feedback-done";
    return (
      <section className="card">
        <h2>第 {question.displayNumber} 題</h2>
        {/* Done: light field with a dark block on the left and ■; no box and no send bar below. */}
        <div className="signal-band signal-done answer-state">
          <span className="signal-mark" aria-hidden="true">■</span>
          <div className="signal-main">
            <p role="status" className={`notice ${look}`}>{title}</p>
          </div>
        </div>
        <p className="muted">本組已接受的答案（不能修改）：</p>
        <pre className="draft">{submission.answers.map((a) => withLabel(a.partId, a.text)).join("\n")}</pre>
        {leftover && (
          <>
            <p className="muted">你尚未送出的文字（可複製，不能再送出）：</p>
            <pre className="draft">{leftover}</pre>
          </>
        )}
      </section>
    );
  }

  return (
    <section className="card">
      <h2>第 {question.displayNumber} 題{question.sheetName ? `（${question.sheetName}）` : ""}</h2>
      {/* Live: the whole strip is dark with ▶. */}
      <div className="signal-band signal-live answer-state">
        <span className="signal-mark" aria-hidden="true">▶</span>
        <div className="signal-main">
          {/* Two layers instead of one long line: at 320px the single line broke with one character left over. */}
          <p className="signal-title">作答中</p>
          <p className="signal-sub">本題尚未提交</p>
        </div>
      </div>
      {question.text && <p className="question-text">{question.text}</p>}
      {grouped && <p className="muted">這是題組，共 {question.parts.length} 個小題，要全部填完一起送出，送出後不能修改。</p>}
      {question.parts.map((part, index) => (
        <label key={part.id} className="answer-part">
          {part.prompt && <span className="question-text part-prompt">{part.label} {part.prompt}</span>}
          {grouped ? `小題 ${part.label} 的答案` : "答案"}
          <textarea
            rows={grouped ? 2 : 4}
            value={draft[part.id] ?? ""}
            onChange={(e) => onDraftChange(part.id, e.target.value)}
            disabled={sending}
            autoFocus={index === 0}
          />
        </label>
      ))}
      {error && <p role="alert" className="error feedback-error">{error}</p>}
      {/* Sticky send bar: it keeps its own space at the end of the card; focus scrolling leaves room for it. */}
      <div className="answer-actions">
        <button type="button" className={sending ? "sending" : undefined} disabled={sending} onClick={() => void send()}>
          {sending ? "傳送中…" : "送出答案"}
        </button>
      </div>
    </section>
  );
}
