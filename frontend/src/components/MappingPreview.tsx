import { FormEvent, useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { chooseSheetAndFolder, PickerConfig } from "../api/googlePicker";
import { newId } from "../api/ids";

export interface MappingPart {
  label: string;
  anchor: string | null;
  mergedRange: string | null;
  previewText: string;
  reason: string;
  overwriteConfirmed: boolean;
}

export interface MappingQuestion {
  displayNumber: string;
  worksheetIdentity: string;
  sheetName: string;
  questionText: string;
  issues: { code: string; message: string }[];
  parts: MappingPart[];
}

export interface MappingView {
  mappingVersionId: string;
  revision: number;
  status: "DRAFT" | "CONFIRMED" | "FROZEN";
  sourceKind?: "XLSX" | "NATIVE_SHEETS";
  sheets: { identity: string; name: string; selected: boolean }[];
  confirmSheetQualifier: boolean;
  warnings: { unsupportedObjects: string[]; outputFolderSharing?: "PUBLIC" | "DOMAIN" | "PRIVATE" | "UNKNOWN" };
  questions: MappingQuestion[];
}

const REASONS: Record<string, string> = {
  OUT_OF_RANGE: "超出工作表範圍",
  MISSING_NUMBER: "題號不能空白",
  QUESTION_TEXT: "這格是題目或題號",
  LABEL: "這格是小題標記",
  FORMULA: "這格是公式",
  OVERLAP: "和其他題使用同一格",
  NEEDS_OVERWRITE_CONFIRMATION: "這格已有文字，請勾選確認覆寫",
};

function problemText(error: ApiRequestError): string {
  const problems = error.details?.problems as { displayNumber: string; anchor: string | null; reason: string }[] | undefined;
  if (!problems) return error.message;
  const lines = problems.map((p) => `第 ${p.displayNumber} 題 ${p.anchor ?? ""}：${REASONS[p.reason] ?? p.reason}`);
  return `${error.message}（${lines.join("；")}）`;
}

interface Props {
  activityId: string;
  onStarted: () => void;
  googleReady?: boolean;
  onSource?: (kind: "XLSX" | "NATIVE_SHEETS") => void;
  /** Reports the mapping state this panel already has (null = nothing imported), for the step display only. */
  onStatus?: (status: MappingView["status"] | null) => void;
  /** Already-loaded join information, shown in the waiting band only. */
  activityCode?: string;
}

export function MappingPreview({ activityId, onStarted, googleReady = false, onSource, onStatus, activityCode }: Props) {
  const base = `/api/teacher/activities/${activityId}`;
  const [mapping, setMapping] = useState<MappingView | null>(null);
  const [questions, setQuestions] = useState<MappingQuestion[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [acknowledged, setAcknowledged] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  // One id per chosen source, kept across retries so a lost reply never makes a second snapshot.
  const [pending, setPending] = useState<{ spreadsheetId: string; folderId: string; requestId: string } | null>(null);

  function show(next: MappingView) {
    setMapping(next);
    onSource?.(next.sourceKind ?? "XLSX");
    onStatus?.(next.status);
    setQuestions(next.questions);
  }

  useEffect(() => {
    request<MappingView>(`${base}/mapping`)
      .then(show)
      .catch((caught: ApiRequestError) => {
        if (caught.status === 404) onStatus?.(null);
        else setError(caught.message);
      });
  }, [base]);

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError(null);
    try {
      await action();
    } catch (caught) {
      setError(problemText(caught as ApiRequestError));
    } finally {
      setBusy(false);
    }
  }

  function upload(event: FormEvent) {
    event.preventDefault();
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    void run(async () => show(await request<MappingView>(`${base}/workbooks`, { method: "POST", body })));
  }

  function loadExample(kind: "single" | "grouped") {
    void run(async () => show(await request<MappingView>(`${base}/example`, { method: "POST", json: { kind } })));
  }

  function chooseFromGoogle() {
    return run(async () => {
      let source = pending;
      if (!source) {
        const config = await request<PickerConfig>("/api/teacher/google/picker-config");
        const picked = await chooseSheetAndFolder(config);
        if (!picked) return;
        source = { ...picked, requestId: newId() };
        setPending(source);
      }
      try {
        show(await request<MappingView>(`${base}/google-source`, { method: "POST", json: source }));
        setPending(null);
      } catch (caught) {
        // Only an unknown result keeps the same request for "check again"; anything else starts over.
        if (!(caught as ApiRequestError).retryable) setPending(null);
        throw caught;
      }
    });
  }

  function patch(extra: Record<string, unknown>) {
    return run(async () =>
      show(await request<MappingView>(`${base}/mapping`, { method: "PATCH", json: { expectedRevision: mapping!.revision, ...extra } })),
    );
  }

  function saveCorrections() {
    return patch({
      questions: questions.map((q) => ({
        displayNumber: q.displayNumber,
        worksheetIdentity: q.worksheetIdentity,
        parts: q.parts.map((p) => ({
          label: p.label,
          anchor: p.anchor?.trim() ? p.anchor.trim().toUpperCase() : null,
          overwriteConfirmed: p.overwriteConfirmed,
        })),
      })),
    });
  }

  function editPart(questionIndex: number, partIndex: number, change: Partial<MappingPart>) {
    setQuestions((rows) =>
      rows.map((q, i) =>
        i !== questionIndex ? q : { ...q, parts: q.parts.map((p, j) => (j === partIndex ? { ...p, ...change } : p)) },
      ),
    );
  }

  function editQuestion(questionIndex: number, change: Partial<MappingQuestion>) {
    setQuestions((rows) => rows.map((q, i) => (i === questionIndex ? { ...q, ...change } : q)));
  }

  function addQuestion() {
    const sheet = mapping!.sheets.find((s) => s.selected) ?? mapping!.sheets[0];
    setQuestions((rows) => [
      ...rows,
      {
        displayNumber: "",
        worksheetIdentity: sheet.identity,
        sheetName: sheet.name,
        questionText: "",
        issues: [],
        parts: [{ label: "", anchor: null, mergedRange: null, previewText: "", reason: "教師新增", overwriteConfirmed: false }],
      },
    ]);
  }

  function toggleSheet(identity: string, checked: boolean) {
    const selected = mapping!.sheets.filter((s) => (s.identity === identity ? checked : s.selected)).map((s) => s.identity);
    void patch({ selectedSheets: selected });
  }

  function confirm() {
    return run(async () =>
      show(
        await request<MappingView>(`${base}/mapping/confirm`, {
          method: "POST",
          json: { expectedRevision: mapping!.revision, acknowledgedWarnings: acknowledged },
        }),
      ),
    );
  }

  function start() {
    return run(async () => {
      await request(`${base}/start`, { method: "POST", json: { mappingVersionId: mapping!.mappingVersionId } });
      onStarted();
    });
  }

  const hasIssues = mapping?.questions.some((q) => q.issues.length > 0) ?? true;
  const objects = mapping?.warnings.unsupportedObjects ?? [];
  const ambiguous = mapping?.questions.some((q) => q.issues.some((i) => i.code === "AMBIGUOUS_SHEET")) ?? false;
  const canConfirm = !!mapping && mapping.status === "DRAFT" && !hasIssues && (objects.length === 0 || acknowledged);

  const confirmed = mapping?.status === "CONFIRMED";

  return (
    <section className="card">
      {/* Signal band, waiting state: what is going on and the one next action, before the long mapping table. */}
      <div className="signal-band signal-wait">
        <span className="signal-mark" aria-hidden="true">□</span>
        <div className="signal-main">
          <p className="signal-kicker">活動狀態</p>
          <p className="signal-title">等待中</p>
          <p className="signal-sub">
            {confirmed
              ? `映射已確認，共 ${mapping?.questions.length ?? 0} 題。`
              : mapping
                ? "映射尚未確認，請完成下方校正後按「確認映射」。"
                : "尚未匯入學習單，請先在下方匯入。"}
          </p>
        </div>
        {activityCode && (
          <div className="signal-facts">
            {/* One element for label and code: join information keeps the only element whose text is just the code. */}
            <p className="band-code">活動碼 {activityCode}</p>
          </div>
        )}
        {confirmed && (
          <div className="signal-action">
            <button type="button" disabled={busy} onClick={() => void start()}>開始活動</button>
          </div>
        )}
      </div>
      <h2>學習單與答案格</h2>
      <form onSubmit={upload}>
        <label>
          學習單檔案（.xlsx）
          <input type="file" accept=".xlsx" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        </label>
        <button type="submit" className={mapping ? "secondary" : undefined} disabled={busy || !file}>匯入</button>
      </form>
      {mapping?.status !== "FROZEN" && (
        <p>
          或載入範例學習單：
          <button type="button" className="secondary" disabled={busy} onClick={() => loadExample("single")}>載入單題範例</button>{" "}
          <button type="button" className="secondary" disabled={busy} onClick={() => loadExample("grouped")}>載入題組範例</button>
        </p>
      )}
      {googleReady && mapping?.status !== "FROZEN" && (
        <p>
          <button type="button" className="secondary" disabled={busy} onClick={() => void chooseFromGoogle()}>
            {pending ? "重新查證 Google 來源" : "改用原生 Google 試算表"}
          </button>
        </p>
      )}
      {mapping?.sourceKind === "NATIVE_SHEETS" && (
        <p className="notice">來源是 Google 試算表的凍結快照；原件之後的修改不會影響這個活動。</p>
      )}
      {(mapping?.warnings.outputFolderSharing === "PUBLIC" || mapping?.warnings.outputFolderSharing === "DOMAIN") && (
        <p className="warning">
          提醒：輸出資料夾目前{mapping.warnings.outputFolderSharing === "PUBLIC" ? "任何知道連結的人都能開啟" : "整個網域的人都能開啟"}，
          快照與完成版會放在這裡。若不希望學生看到，請先到 Google 雲端硬碟改成不公開。
        </p>
      )}
      {mapping?.warnings.outputFolderSharing === "UNKNOWN" && (
        <p className="muted">無法確認輸出資料夾是否公開，請自行到 Google 雲端硬碟確認。</p>
      )}
      {error && <p role="alert" className="error">{error}</p>}
      {mapping && (
        <>
          {mapping.sheets.length > 1 && (
            <fieldset>
              <legend>使用的工作表</legend>
              {mapping.sheets.map((sheet) => (
                <label key={sheet.identity}>
                  <input
                    type="checkbox"
                    style={{ display: "inline", width: "auto", marginRight: 8 }}
                    checked={sheet.selected}
                    onChange={(e) => toggleSheet(sheet.identity, e.target.checked)}
                  />
                  {sheet.name}
                </label>
              ))}
            </fieldset>
          )}
          {ambiguous && (
            <p>
              <button type="button" className="secondary" disabled={busy} onClick={() => void patch({ confirmSheetQualifier: true })}>
                確認同時使用這些工作表（學生會看到工作表名稱）
              </button>
            </p>
          )}
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr><th>題號</th><th>工作表</th><th>題目</th><th>答案格</th><th>目前內容</th><th>狀態</th><th></th></tr>
              </thead>
              <tbody>
                {questions.map((question, q) => (
                  <tr key={`${question.worksheetIdentity}-${q}`}>
                    <td>
                      <input
                        aria-label={`第 ${q + 1} 列的題號`}
                        value={question.displayNumber}
                        size={4}
                        onChange={(e) => editQuestion(q, { displayNumber: e.target.value })}
                      />
                    </td>
                    <td>
                      <select
                        aria-label={`第 ${q + 1} 列的工作表`}
                        value={question.worksheetIdentity}
                        onChange={(e) => {
                          const sheet = mapping.sheets.find((s) => s.identity === e.target.value)!;
                          editQuestion(q, { worksheetIdentity: sheet.identity, sheetName: sheet.name });
                        }}
                      >
                        {mapping.sheets.filter((s) => s.selected).map((s) => (
                          <option key={s.identity} value={s.identity}>{s.name}</option>
                        ))}
                      </select>
                    </td>
                    <td>{question.questionText}</td>
                    <td>
                      {question.parts.map((part, p) => (
                        <div key={p}>
                          {question.parts.length > 1 && <span className="muted">小題 {part.label} </span>}
                          <input
                            aria-label={`第 ${question.displayNumber} 題 ${part.label} 的答案格`}
                            value={part.anchor ?? ""}
                            size={6}
                            onChange={(e) => editPart(q, p, { anchor: e.target.value })}
                          />
                          {part.mergedRange && <span className="muted">合併 {part.mergedRange}</span>}
                          <label className="muted">
                            <input
                              type="checkbox"
                              style={{ display: "inline", width: "auto", marginRight: 4 }}
                              checked={part.overwriteConfirmed}
                              onChange={(e) => editPart(q, p, { overwriteConfirmed: e.target.checked })}
                            />
                            將被覆寫
                          </label>
                        </div>
                      ))}
                    </td>
                    <td>{question.parts.map((part) => part.previewText).filter(Boolean).join("；") || "（空白）"}</td>
                    <td>
                      {question.issues.length === 0 ? (
                        <span className="muted">{question.parts[0]?.reason}</span>
                      ) : (
                        question.issues.map((issue) => <div key={issue.code} className="warning">{issue.message}</div>)
                      )}
                    </td>
                    <td>
                      <button type="button" className="secondary" onClick={() => setQuestions((rows) => rows.filter((_, i) => i !== q))}>
                        刪除
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p>
            <button type="button" className="secondary" onClick={addQuestion}>新增題目</button>
            <button type="button" className="secondary" disabled={busy} onClick={() => void saveCorrections()}>儲存校正</button>
          </p>
          {objects.length > 0 && (
            <div className="warning">
              <p>以下物件不會保留在完成版：{objects.join("、")}</p>
              <label>
                <input
                  type="checkbox"
                  style={{ display: "inline", width: "auto", marginRight: 8 }}
                  checked={acknowledged}
                  onChange={(e) => setAcknowledged(e.target.checked)}
                />
                我了解這些物件不會保留
              </label>
            </div>
          )}
          {mapping.status === "DRAFT" && (
            <button type="button" disabled={busy || !canConfirm} onClick={() => void confirm()}>確認映射</button>
          )}
        </>
      )}
    </section>
  );
}
