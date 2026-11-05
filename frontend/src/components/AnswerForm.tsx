import { useEffect, useRef, useState } from "react";
import { ApiRequestError, request } from "../api/client";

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
  parts: { id: string; label: string }[];
}

interface Props {
  activityId: string;
  mappingVersionId: string;
  question: StudentQuestion;
  submission: OwnSubmission | null;
  draft: string;
  sentRequestIds: Set<string>;
  onDraftChange: (text: string) => void;
  onSent: () => Promise<void>;
}

function newRequestId(): string {
  return crypto.randomUUID();
}

export function AnswerForm({ activityId, mappingVersionId, question, submission, draft, sentRequestIds, onDraftChange, onSent }: Props) {
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  // The same text reuses one request ID, so a retry after a lost reply cannot create a second submission.
  const attempt = useRef<{ text: string; requestId: string } | null>(null);

  useEffect(() => {
    setError(null);
  }, [question.id]);

  async function send() {
    if (!attempt.current || attempt.current.text !== draft) {
      attempt.current = { text: draft, requestId: newRequestId() };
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
          answers: [{ partId: question.parts[0].id, text: draft }],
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

  if (submission) {
    const mine = sentRequestIds.has(submission.requestId);
    const leftover = !mine && draft.trim() !== "" ? draft : null;
    const title = mine ? "已成功提交" : leftover ? "組員已送出" : "本組已提交";
    return (
      <section className="card">
        <h2>第 {question.displayNumber} 題</h2>
        <p className="notice">{title}</p>
        <p className="muted">本組已接受的答案（不能修改）：</p>
        <pre className="draft">{submission.answers.map((a) => a.text).join("\n")}</pre>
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
      <label>
        答案
        <textarea rows={4} value={draft} onChange={(e) => onDraftChange(e.target.value)} disabled={sending} />
      </label>
      <button type="button" disabled={sending} onClick={() => void send()}>
        {sending ? "傳送中…" : "送出答案"}
      </button>
      {error && <p role="alert" className="error">{error}</p>}
    </section>
  );
}
