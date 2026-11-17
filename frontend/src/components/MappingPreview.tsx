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
  /** Bonus BF-01: what students will see, from the same rule the student page uses. */
  studentView?: { text: string | null; prompts: (string | null)[] };
}

export interface MappingView {
  mappingVersionId: string;
  revision: number;
  status: "DRAFT" | "CONFIRMED" | "FROZEN";
  sourceKind?: "XLSX" | "NATIVE_SHEETS";
  sheets: { identity: string; name: string; selected: boolean }[];
  confirmSheetQualifier: boolean;
  /** Bonus BF-01: off by default; frozen with the mapping when the activity starts. */
  showQuestionText?: boolean;
  /** Bonus BF-09: last successful manual save (ISO time). */
  savedAt?: string | null;
  /** Bonus BF-05 (009a): the round's mode; speed by default, fixed once the round starts. */
  mode?: "SPEED" | "CORRECTNESS";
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

/** Same normalisation as the saved payload: trimmed, upper case, empty means no cell. */
function norm(anchor: string | null | undefined): string | null {
  return anchor?.trim() ? anchor.trim().toUpperCase() : null;
}

/** A row being edited. `key` is local only (the saved row's index, or "new-N"); it is never sent. */
type Row = MappingQuestion & { key: string };

/**
 * Overwrite risk of one sub-question, read only from the server's saved row for that same part:
 * pending  = the cell was changed here and is not saved, so its content is unknown until the server checks it;
 * missing  = no cell; needs = the cell has text and overwrite is not confirmed; will = text and confirmed;
 * blank    = an empty cell. Never guessed from the question's other parts.
 */
type Risk = "pending" | "missing" | "needs" | "will" | "blank";

const PENDING_HINT = "先儲存校正，查看更新後預覽，再確認。";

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
  const [rows, setRows] = useState<Row[]>([]);
  const [deleted, setDeleted] = useState(0);
  const [added, setAdded] = useState(0);
  const [file, setFile] = useState<File | null>(null);
  const [acknowledged, setAcknowledged] = useState(false);
  // Where the last error belongs: next to the source controls, or next to save and confirm.
  const [error, setError] = useState<{ text: string; at: "top" | "bar" } | null>(null);
  const [busy, setBusy] = useState(false);

  // One id per chosen source, kept across retries so a lost reply never makes a second snapshot.
  const [pending, setPending] = useState<{ spreadsheetId: string; folderId: string; requestId: string } | null>(null);

  // Every successful reply is the server's newest saved version: local edits start again from it.
  function show(next: MappingView) {
    setMapping(next);
    onSource?.(next.sourceKind ?? "XLSX");
    onStatus?.(next.status);
    setRows(next.questions.map((q, i) => ({ ...q, key: String(i) })));
    setDeleted(0);
  }

  useEffect(() => {
    request<MappingView>(`${base}/mapping`)
      .then(show)
      .catch((caught: ApiRequestError) => {
        if (caught.status === 404) onStatus?.(null);
        else setError({ text: caught.message, at: "top" });
      });
  }, [base]);

  // A failed request leaves the rows as they are, so unsaved edits are never lost.
  async function run(action: () => Promise<void>, at: "top" | "bar") {
    setBusy(true);
    setError(null);
    try {
      await action();
    } catch (caught) {
      setError({ text: problemText(caught as ApiRequestError), at });
    } finally {
      setBusy(false);
    }
  }

  function upload(event: FormEvent) {
    event.preventDefault();
    if (!file) return;
    const body = new FormData();
    body.append("file", file);
    void run(async () => show(await request<MappingView>(`${base}/workbooks`, { method: "POST", body })), "top");
  }

  function loadExample(kind: "single" | "grouped") {
    void run(async () => show(await request<MappingView>(`${base}/example`, { method: "POST", json: { kind } })), "top");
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
    }, "top");
  }

  function patch(extra: Record<string, unknown>) {
    return run(
      async () => show(await request<MappingView>(`${base}/mapping`, { method: "PATCH", json: { expectedRevision: mapping!.revision, ...extra } })),
      "bar",
    );
  }

  function saveCorrections() {
    return patch({
      questions: rows.map((q) => ({
        displayNumber: q.displayNumber,
        worksheetIdentity: q.worksheetIdentity,
        parts: q.parts.map((p) => ({
          label: p.label,
          anchor: norm(p.anchor),
          overwriteConfirmed: p.overwriteConfirmed,
        })),
      })),
    });
  }

  // Consent to overwrite belongs to one target: worksheet identity + normalised address. Any edit that moves a
  // part to another target clears it, so it never carries over to a cell the teacher has not looked at; the
  // same address written in another case or with spaces is the same target and keeps it.
  function editPart(questionIndex: number, partIndex: number, change: Partial<MappingPart>) {
    setRows((list) =>
      list.map((q, i) =>
        i !== questionIndex
          ? q
          : {
              ...q,
              parts: q.parts.map((p, j) => {
                if (j !== partIndex) return p;
                const moved = "anchor" in change && norm(change.anchor) !== norm(p.anchor);
                return { ...p, ...change, ...(moved ? { overwriteConfirmed: false } : {}) };
              }),
            },
      ),
    );
  }

  function editQuestion(questionIndex: number, change: Partial<MappingQuestion>) {
    setRows((list) =>
      list.map((q, i) => {
        if (i !== questionIndex) return q;
        const moved = change.worksheetIdentity !== undefined && change.worksheetIdentity !== q.worksheetIdentity;
        return { ...q, ...change, ...(moved ? { parts: q.parts.map((p) => ({ ...p, overwriteConfirmed: false })) } : {}) };
      }),
    );
  }

  function addQuestion() {
    const sheet = mapping!.sheets.find((s) => s.selected) ?? mapping!.sheets[0];
    setAdded((n) => n + 1);
    setRows((list) => [
      ...list,
      {
        key: `new-${added}`,
        displayNumber: "",
        worksheetIdentity: sheet.identity,
        sheetName: sheet.name,
        questionText: "",
        issues: [],
        parts: [{ label: "", anchor: null, mergedRange: null, previewText: "", reason: "教師新增", overwriteConfirmed: false }],
      },
    ]);
  }

  function removeQuestion(index: number) {
    if (!rows[index].key.startsWith("new-")) setDeleted((n) => n + 1);
    setRows((list) => list.filter((_, i) => i !== index));
  }

  function toggleSheet(identity: string, checked: boolean) {
    const selected = mapping!.sheets.filter((s) => (s.identity === identity ? checked : s.selected)).map((s) => s.identity);
    void patch({ selectedSheets: selected });
  }

  function confirm() {
    return run(
      async () =>
        show(
          await request<MappingView>(`${base}/mapping/confirm`, {
            method: "POST",
            json: { expectedRevision: mapping!.revision, acknowledgedWarnings: acknowledged },
          }),
        ),
      "bar",
    );
  }

  function start() {
    return run(async () => {
      await request(`${base}/start`, { method: "POST", json: { mappingVersionId: mapping!.mappingVersionId } });
      onStarted();
    }, "top");
  }

  // ---- derived from "saved" (the last server reply) and "rows" (local edits); nothing is stored twice ----
  const savedRow = (row: Row) => (row.key.startsWith("new-") ? undefined : mapping?.questions[Number(row.key)]);
  const projection = (q: MappingQuestion) =>
    JSON.stringify([q.displayNumber, q.worksheetIdentity, q.parts.map((p) => [p.label, norm(p.anchor), p.overwriteConfirmed])]);
  const rowDirty = (row: Row) => {
    const saved = savedRow(row);
    return !saved || projection(saved) !== projection(row);
  };
  // A part's target is its worksheet and normalised address; a different one means the saved preview is not about it.
  const partChanged = (row: Row, j: number) => {
    const savedQuestion = savedRow(row);
    const saved = savedQuestion?.parts[j];
    return !saved || savedQuestion!.worksheetIdentity !== row.worksheetIdentity || saved.label !== row.parts[j].label || norm(saved.anchor) !== norm(row.parts[j].anchor);
  };
  const risk = (row: Row, j: number): Risk => {
    if (partChanged(row, j)) return "pending";
    const saved = savedRow(row)!.parts[j];
    if (saved.anchor === null) return "missing";
    if (saved.previewText) return saved.overwriteConfirmed ? "will" : "needs";
    return "blank";
  };
  // The server says this question needs an overwrite confirmation, but no part's own text shows which one.
  const unattributed = (q: MappingQuestion) =>
    q.issues.some((i) => i.code === "NEEDS_OVERWRITE_CONFIRMATION") && !q.parts.some((p) => p.previewText && !p.overwriteConfirmed);

  const dirtyRows = rows.filter(rowDirty).length;
  const dirty = dirtyRows > 0 || deleted > 0;

  const hasIssues = mapping?.questions.some((q) => q.issues.length > 0) ?? true;
  const objects = mapping?.warnings.unsupportedObjects ?? [];
  const ambiguous = mapping?.questions.some((q) => q.issues.some((i) => i.code === "AMBIGUOUS_SHEET")) ?? false;
  // Confirmation applies to the server's saved version only, so unsaved edits must be saved (and seen) first.
  const canConfirm = !!mapping && mapping.status === "DRAFT" && !hasIssues && (objects.length === 0 || acknowledged) && !dirty;

  const confirmed = mapping?.status === "CONFIRMED";
  const selectedSheets = mapping?.sheets.filter((s) => s.selected) ?? [];

  return (
    <section className="card tv2-setup">
      {/* Signal band, waiting state: what is going on and the one next action, before the long mapping table. */}
      <div className="signal-band signal-wait tv2-band">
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
            <button type="button" disabled={busy || dirty} aria-describedby={dirty ? "tv2-pending-hint" : undefined} onClick={() => void start()}>
              開始活動
            </button>
          </div>
        )}
      </div>
      <h2 className="tv2-sec">學習單與答案格</h2>
      <div className={mapping ? "tv2-source" : "tv2-import"}>
        {!mapping && (
          <div className="tv2-import-text">
            <h3>匯入學習單</h3>
            {googleReady ? (
              <>
                <p>
                  從 Google 試算表選取學習單：活動結束後，勝出答案會寫回這份試算表；選取時會先在你指定的資料夾建立一份備份快照，需要時可用它還原。
                </p>
                <p>
                  <button type="button" disabled={busy} onClick={() => void chooseFromGoogle()}>
                    {pending ? "重新查證 Google 來源" : "從 Google 試算表選取"}
                  </button>
                </p>
              </>
            ) : (
              <p>
                建議先在下方「Google Sheets 連結」連結帳號，直接從 Google 試算表選取並在結束後寫回。尚未連結時，可先用 .xlsx 備用：選擇檔案後按「匯入」，系統會列出每題的答案格，讓你在確認前檢查。
              </p>
            )}
            {googleReady && <p className="muted">備用：上傳 .xlsx</p>}
          </div>
        )}
        <form onSubmit={upload} className="tv2-upload">
          <label className="tv2-field">
            學習單檔案（.xlsx）
            <input type="file" accept=".xlsx" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
          </label>
          <button type="submit" className={mapping ? "secondary" : undefined} disabled={busy || !file}>匯入</button>
        </form>
        {mapping?.status !== "FROZEN" && (
          <p className="tv2-examples">
            或載入範例學習單：
            <button type="button" className="secondary" disabled={busy} onClick={() => loadExample("single")}>載入單題範例</button>{" "}
            <button type="button" className="secondary" disabled={busy} onClick={() => loadExample("grouped")}>載入題組範例</button>
          </p>
        )}
        {googleReady && mapping && mapping.status !== "FROZEN" && (
          <p className="tv2-examples">
            <button type="button" className="secondary" disabled={busy} onClick={() => void chooseFromGoogle()}>
              {pending ? "重新查證 Google 來源" : "改選 Google 試算表"}
            </button>
          </p>
        )}
      </div>
      {mapping?.sourceKind === "NATIVE_SHEETS" && (
        <p className="notice">
          來源是 Google 試算表。活動使用匯入時建立的備份快照（之後原表的修改不影響題目與答案格）；結束後勝出答案會寫回原本的試算表，快照可用來還原。
        </p>
      )}
      {(mapping?.warnings.outputFolderSharing === "PUBLIC" || mapping?.warnings.outputFolderSharing === "DOMAIN") && (
        <p className="warning">
          提醒：輸出資料夾目前{mapping.warnings.outputFolderSharing === "PUBLIC" ? "任何知道連結的人都能開啟" : "整個網域的人都能開啟"}，
          備份快照會放在這裡。若不希望學生看到，請先到 Google 雲端硬碟改成不公開。
        </p>
      )}
      {mapping?.warnings.outputFolderSharing === "UNKNOWN" && (
        <p className="muted">無法確認輸出資料夾是否公開，請自行到 Google 雲端硬碟確認。</p>
      )}
      {error && (error.at === "top" || !mapping) && <p role="alert" className="error">{error.text}</p>}
      {mapping && (
        <>
          <SafetySummary mapping={mapping} dirty={dirty} unattributed={unattributed} />
          {mapping.sheets.length > 1 && (
            <fieldset className="tv2-sheets">
              <legend>使用的工作表</legend>
              {mapping.sheets.map((sheet) => (
                <label key={sheet.identity} className="tv2-chk">
                  <input
                    type="checkbox"
                    checked={sheet.selected}
                    disabled={dirty}
                    aria-describedby={dirty ? "tv2-pending-hint" : undefined}
                    onChange={(e) => toggleSheet(sheet.identity, e.target.checked)}
                  />
                  {sheet.name}
                </label>
              ))}
              {dirty && <p className="muted">有未儲存的校正：{PENDING_HINT}</p>}
            </fieldset>
          )}
          {ambiguous && (
            <p>
              <button
                type="button"
                className="secondary"
                disabled={busy || dirty}
                aria-describedby={dirty ? "tv2-pending-hint" : undefined}
                onClick={() => void patch({ confirmSheetQualifier: true })}
              >
                確認同時使用這些工作表（學生會看到工作表名稱）
              </button>
            </p>
          )}
          <ModeSetting
            activityId={activityId}
            mapping={mapping}
            disabled={busy}
            onSaved={(mode) => setMapping((m) => (m ? { ...m, mode } : m))}
          />
          <QuestionTextSetting
            mapping={mapping}
            disabled={busy || dirty}
            onChange={(on) => void patch({ showQuestionText: on })}
          />
          {/* Bonus BF-09: saving is manual, so the page always says whether the shown mapping is saved. */}
          <p role="status" aria-label="映射儲存狀態" className={dirty ? "tv2-savestate tv2-unsaved" : "tv2-savestate tv2-saved"}>
            {dirty
              ? "有未儲存變更：按「儲存校正」才會保存，關閉頁面會遺失。"
              : `已儲存${mapping.savedAt ? `（${new Date(mapping.savedAt).toLocaleTimeString()}）` : ""}。關閉頁面後重新開啟，會從已儲存的內容繼續。`}
          </p>
          <p className="tv2-sheetstrip">
            <span className="tv2-strip-lab">工作表</span>
            <span className="tv2-sheetname">{selectedSheets.map((s) => s.name).join("、")}</span>
            <span className="muted">{rows.length} 題・長題幹預設收合，按「展開」看全文</span>
          </p>
          <div className="tv2-tablewrap">
            <table className="tv2-map">
              <colgroup>
                <col className="tv2-c-num" /><col className="tv2-c-sheet" /><col className="tv2-c-anchor" />
                <col className="tv2-c-cur" /><col /><col className="tv2-c-state" /><col className="tv2-c-act" />
              </colgroup>
              <thead>
                <tr>
                  <th>題號</th><th>工作表</th><th>答案格</th><th>目前內容／覆寫</th><th>題目</th><th>狀態</th>
                  <th><span className="tv2-sr">動作</span></th>
                </tr>
              </thead>
              <tbody>
                {rows.map((question, q) => {
                  const isDirty = rowDirty(question);
                  const saved = savedRow(question);
                  const issues = saved?.issues ?? [];
                  const needsConfirm = issues.some((i) => i.code === "NEEDS_OVERWRITE_CONFIRMATION");
                  const loose = !!saved && unattributed(saved);
                  const look = isDirty ? "tv2-dirty" : needsConfirm ? "tv2-need" : issues.length ? "tv2-bad" : undefined;
                  return (
                    <tr key={question.key} className={look}>
                      <td>
                        <input
                          className="tv2-num"
                          aria-label={`第 ${q + 1} 列的題號`}
                          value={question.displayNumber}
                          size={4}
                          onChange={(e) => editQuestion(q, { displayNumber: e.target.value })}
                        />
                      </td>
                      <td>
                        <select
                          aria-label={`第 ${q + 1} 列的工作表`}
                          title={question.sheetName}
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
                      <td>
                        {question.parts.map((part, p) => (
                          <div key={p} className="tv2-anc">
                            {question.parts.length > 1 && <span className="muted">小題 {part.label}</span>}
                            <input
                              className="tv2-coord"
                              aria-label={`第 ${question.displayNumber} 題 ${part.label} 的答案格`}
                              value={part.anchor ?? ""}
                              size={6}
                              spellCheck={false}
                              autoComplete="off"
                              onChange={(e) => editPart(q, p, { anchor: e.target.value })}
                            />
                            {part.mergedRange && risk(question, p) !== "pending" && (
                              <span className="tv2-chip" title="合併儲存格">合併 <span className="tv2-mono">{part.mergedRange}</span></span>
                            )}
                          </div>
                        ))}
                      </td>
                      <td>
                        {question.parts.map((part, p) => (
                          <PartRisk
                            key={p}
                            part={question.parts.length > 1 ? part.label : null}
                            label={`第 ${question.displayNumber} 題 ${part.label} 的目前內容`}
                            risk={risk(question, p)}
                            previewText={saved?.parts[p]?.previewText ?? ""}
                            offerCheckbox={loose || part.overwriteConfirmed}
                            checked={part.overwriteConfirmed}
                            onChange={(checked) => editPart(q, p, { overwriteConfirmed: checked })}
                          />
                        ))}
                      </td>
                      <td>
                        {question.questionText ? (
                          // The stem lives in one element; it is one line while folded and wraps when opened.
                          <details className="tv2-stem">
                            <summary><span className="tv2-stem-text">{question.questionText}</span><span className="tv2-more" aria-hidden="true" /></summary>
                          </details>
                        ) : (
                          <span className="muted">（教師新增，無題目文字）</span>
                        )}
                      </td>
                      <td className="tv2-st">
                        {isDirty ? (
                          <span className="tv2-pend">● 已修改，待儲存</span>
                        ) : needsConfirm ? (
                          <span className="tv2-iss">⚠ 需確認覆寫</span>
                        ) : issues.length ? (
                          <span className="tv2-iss tv2-warnc">✕ 需要處理</span>
                        ) : (
                          <span className="tv2-okline">✓ 可用</span>
                        )}
                        {!isDirty && issues.map((issue) => <span key={issue.code} className="tv2-reason warning">{issue.message}</span>)}
                        {!isDirty && !issues.length && <span className="tv2-reason muted">{question.parts[0]?.reason}</span>}
                      </td>
                      <td className="tv2-act">
                        <button type="button" className="secondary" onClick={() => removeQuestion(q)}>刪除</button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {objects.length > 0 && (
            <div className="warning">
              <p>以下物件不會保留在完成版：{objects.join("、")}</p>
              <label className="tv2-chk">
                <input type="checkbox" checked={acknowledged} onChange={(e) => setAcknowledged(e.target.checked)} />
                我了解這些物件不會保留
              </label>
            </div>
          )}
          {error && error.at === "bar" && <p role="alert" className="error">{error.text}</p>}
          {/* Normal document flow: the bar takes its own space under the table and never covers a row. */}
          <div className="tv2-actionbar">
            <button type="button" className="secondary" onClick={addQuestion}>新增題目</button>
            <button type="button" className="secondary" disabled={busy} onClick={() => void saveCorrections()}>儲存校正</button>
            <span className={dirty ? "tv2-hint tv2-hint-dirty" : hasIssues ? "tv2-hint tv2-hint-warn" : "tv2-hint tv2-hint-ok"} id="tv2-pending-hint">
              {dirty ? (
                <>
                  <b>{PENDING_HINT}</b>
                  {deleted > 0 && <span> 已刪除 {deleted} 題（待儲存）。</span>}
                </>
              ) : confirmed ? (
                <><b>映射已確認（第 {mapping.revision} 版）。</b>開始活動請按上方狀態列的「開始活動」。若再修改並儲存，映射會回到草稿，需要重新確認。</>
              ) : hasIssues ? (
                <><b>還有 {mapping.questions.filter((q) => q.issues.length).length} 題需要處理。</b>處理並儲存後才能確認映射。</>
              ) : (
                <><b>全部答案格可用。</b>確認後即可開始活動。</>
              )}
            </span>
            {mapping.status === "DRAFT" && (
              <button type="button" disabled={busy || !canConfirm} title={dirty ? PENDING_HINT : undefined} onClick={() => void confirm()}>
                確認映射
              </button>
            )}
          </div>
        </>
      )}
    </section>
  );
}

function PartRisk({
  part, label, risk, previewText, offerCheckbox, checked, onChange,
}: {
  /** The sub-question label when the question has several parts, so each line names its own part. */
  part: string | null;
  label: string;
  risk: Risk;
  previewText: string;
  offerCheckbox: boolean;
  checked: boolean;
  onChange: (checked: boolean) => void;
}) {
  const showBox = offerCheckbox || risk === "needs" || risk === "will" || risk === "pending";
  return (
    <div role="group" aria-label={label} className={`tv2-cur tv2-risk-${risk}`}>
      {part && <span className="tv2-partlab muted">小題 {part}</span>}
      {risk === "pending" && <span className="tv2-pendtext">已改格位，儲存後由伺服器檢查目前內容</span>}
      {risk === "missing" && <span className="muted">未指定答案格</span>}
      {risk === "blank" && <span className="tv2-ow-empty">空白，可寫入</span>}
      {(risk === "needs" || risk === "will") && <span className="tv2-curtext" title={previewText}>「{previewText}」</span>}
      {risk === "needs" && <span className="tv2-hotnote">⚠ 已有文字，未確認</span>}
      {risk === "will" && <span className="tv2-willnote">將覆寫這格既有文字</span>}
      {showBox && (
        <label className={risk === "needs" ? "tv2-ow tv2-hot" : "tv2-ow"}>
          <input type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} />
          將被覆寫
        </label>
      )}
    </div>
  );
}

/** Computed only from the server's last saved version; unsaved local edits are flagged, never counted. */
function SafetySummary({
  mapping, dirty, unattributed,
}: {
  mapping: MappingView;
  dirty: boolean;
  unattributed: (q: MappingQuestion) => boolean;
}) {
  const parts = mapping.questions.flatMap((q) => q.parts.map((p) => ({ q, p })));
  const needs = parts.filter(({ p }) => p.anchor && p.previewText && !p.overwriteConfirmed);
  const will = parts.filter(({ p }) => p.anchor && p.previewText && p.overwriteConfirmed);
  const loose = mapping.questions.filter(unattributed);
  const merged = parts.filter(({ p }) => p.mergedRange).length;
  const issueCount = mapping.questions.filter((q) => q.issues.length).length;
  const sheets = mapping.sheets.filter((s) => s.selected);
  const cell = ({ q, p }: { q: MappingQuestion; p: MappingPart }) => (
    <span key={`${q.displayNumber}-${p.label}`} className="tv2-cellref">
      <span className="tv2-chip"><span className="tv2-mono">{p.anchor}</span></span>
      「{p.previewText}」<span className="muted">（第 {q.displayNumber} 題{q.parts.length > 1 ? ` ${p.label}` : ""}）</span>
    </span>
  );
  const hot = needs.length > 0 || loose.length > 0;
  return (
    <section className="tv2-safety" aria-label="確認前安全摘要">
      <div className="tv2-safety-head">
        <span>確認前安全摘要</span>
        <span className="tv2-safety-basis">依伺服器最後一次儲存的版本計算</span>
      </div>
      <div className="tv2-safety-grid">
        <div className="tv2-tile">
          <p className="tv2-lab">工作表</p>
          <p className="tv2-val tv2-sheetval">{sheets.map((s) => s.name).join("、")}</p>
          <p className="tv2-sub">共 {mapping.sheets.length} 個工作表，已選用 {sheets.length} 個</p>
        </div>
        <div className="tv2-tile">
          <p className="tv2-lab">題目與答案格</p>
          <p className="tv2-val">{mapping.questions.length} 題・{parts.length} 格</p>
          <p className="tv2-sub">其中 {merged} 格是合併儲存格</p>
        </div>
        <div className={hot ? "tv2-tile tv2-ow-hot" : will.length ? "tv2-tile tv2-ow-warn" : "tv2-tile tv2-ow-ok"}>
          <p className="tv2-lab">覆寫安全</p>
          {needs.length > 0 && <p className="tv2-val">⚠ {needs.length} 格已有文字，未確認</p>}
          {loose.length > 0 && (
            <p className="tv2-val">⚠ {loose.length} 題需確認覆寫（伺服器未指明是哪一格）</p>
          )}
          {will.length > 0 && <p className={hot ? "tv2-sub" : "tv2-val"}>將覆寫 {will.length} 格既有文字</p>}
          {!hot && will.length === 0 && <p className="tv2-val">✓ 不會覆寫任何文字</p>}
          {(needs.length > 0 || will.length > 0) && <p className="tv2-sub">{[...needs, ...will].map(cell)}</p>}
          {loose.length > 0 && <p className="tv2-sub">第 {loose.map((q) => q.displayNumber).join("、")} 題：請在該列勾選覆寫，或改用空白格後儲存。</p>}
        </div>
        <div className={issueCount ? "tv2-tile tv2-ow-hot" : "tv2-tile"}>
          <p className="tv2-lab">映射</p>
          <p className="tv2-val">{mapping.status === "DRAFT" ? "草稿" : mapping.status === "CONFIRMED" ? "已確認" : "已凍結"}・第 {mapping.revision} 版</p>
          <p className="tv2-sub">{issueCount ? `${issueCount} 題需要處理` : "沒有需要處理的題目"}</p>
          {dirty && <p className="tv2-sub tv2-dirtynote">有未儲存的校正（摘要尚未包含）</p>}
        </div>
      </div>
      {mapping.warnings.unsupportedObjects.length > 0 && (
        <p className="tv2-safety-foot">有 {mapping.warnings.unsupportedObjects.length} 個物件不會保留在完成版，確認前需要勾選下方的「我了解這些物件不會保留」。</p>
      )}
    </section>
  );
}

/** Bonus BF-01: the student-side question text switch and a preview of exactly what students will see. */
function QuestionTextSetting({ mapping, disabled, onChange }: { mapping: MappingView; disabled: boolean; onChange: (on: boolean) => void }) {
  const native = mapping.sourceKind === "NATIVE_SHEETS";
  const frozen = mapping.status === "FROZEN";
  const on = !!mapping.showQuestionText;
  return (
    <fieldset className="tv2-qtext">
      <legend>學生端題目文字</legend>
      <label className="tv2-chk">
        <input type="checkbox" checked={on} disabled={disabled || native || frozen} onChange={(e) => onChange(e.target.checked)} />
        學生端顯示題目文字（預設關閉）
      </label>
      <p className="muted">
        {native
          ? "Google Sheets 來源暫不支援顯示題目文字。"
          : frozen
            ? "活動開始後已鎖定，不能再切換。"
            : "只顯示學習單上的題目文字，不顯示解答；題組只顯示各小題的提示。沒有文字的題目只顯示題號。不影響提交、順位與匯出。"}
      </p>
      {on && (
        <ul className="tv2-qtext-preview" aria-label="學生端題目文字預覽">
          {mapping.questions.map((question) => {
            const view = question.studentView;
            const prompts = view?.prompts ?? [];
            const any = !!view?.text || prompts.some((x) => x);
            return (
              <li key={`${question.worksheetIdentity}-${question.displayNumber}`}>
                <strong>第 {question.displayNumber} 題</strong>
                {view?.text && <span>：{view.text}</span>}
                {question.parts.length > 1 &&
                  question.parts.map((part, index) =>
                    prompts[index] ? (
                      <span key={part.label} className="tv2-qtext-part">
                        {part.label} {prompts[index]}
                      </span>
                    ) : null,
                  )}
                {!any && <span className="muted">（只顯示題號）</span>}
              </li>
            );
          })}
        </ul>
      )}
    </fieldset>
  );
}

/** Bonus BF-05 (009a): speed mode (default) or correctness mode, chosen before the round starts. */
function ModeSetting({
  activityId, mapping, disabled, onSaved,
}: { activityId: string; mapping: MappingView; disabled: boolean; onSaved: (mode: "SPEED" | "CORRECTNESS") => void }) {
  const [error, setError] = useState<string | null>(null);
  const mode = mapping.mode ?? "SPEED";
  const frozen = mapping.status === "FROZEN";
  async function choose(next: "SPEED" | "CORRECTNESS") {
    setError(null);
    try {
      await request(`/api/teacher/activities/${activityId}/mode`, { method: "PUT", json: { mode: next } });
      onSaved(next);
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }
  return (
    <fieldset className="tv2-mode">
      <legend>作答模式</legend>
      <label className="tv2-chk">
        <input type="radio" name="tv2-mode" checked={mode === "SPEED"} disabled={disabled || frozen} onChange={() => void choose("SPEED")} />
        速度模式（預設）：每題最快的有效提交勝出
      </label>
      <label className="tv2-chk">
        <input type="radio" name="tv2-mode" checked={mode === "CORRECTNESS"} disabled={disabled || frozen} onChange={() => void choose("CORRECTNESS")} />
        正確性模式：結束後由你判定對錯，每個小題由最早答對的組勝出，判完再公布
      </label>
      {frozen && <p className="muted">本輪已開始，模式已鎖定。</p>}
      {error && <p role="alert" className="error">{error}</p>}
    </fieldset>
  );
}
