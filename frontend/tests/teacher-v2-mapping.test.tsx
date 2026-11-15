// Teacher v2 T112 (TV2-05 to 09, SC-TV2-02/03): safety summary from the last saved revision, unsaved
// edits marked apart, confirm and draft-replacing actions held while edits are unsaved, and overwrite risk
// per sub-question target. Request paths and payloads must stay exactly as before.
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { MappingPreview, MappingView } from "../src/components/MappingPreview";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const SHEET = "第二週學習單（很長的工作表名稱要完整顯示）";

function view(over: Partial<MappingView> = {}): MappingView {
  return {
    mappingVersionId: "m1",
    revision: 1,
    status: "DRAFT",
    sourceKind: "XLSX",
    sheets: [{ identity: "s1", name: SHEET, selected: true }],
    confirmSheetQualifier: false,
    warnings: { unsupportedObjects: [] },
    questions: [
      { displayNumber: "1", worksheetIdentity: "s1", sheetName: SHEET, questionText: "第一題的長題幹，只能出現在一個元素裡。", issues: [],
        parts: [{ label: "1", anchor: "I8", mergedRange: "I8:J8", previewText: "", reason: "作答區的空白格", overwriteConfirmed: false }] },
      { displayNumber: "2", worksheetIdentity: "s1", sheetName: SHEET, questionText: "第二題", issues: [],
        parts: [{ label: "2", anchor: "I10", mergedRange: "I10:J10", previewText: "", reason: "作答區的空白格", overwriteConfirmed: false }] },
      { displayNumber: "3", worksheetIdentity: "s1", sheetName: SHEET, questionText: "第三題", issues: [],
        parts: [{ label: "3", anchor: "I12", mergedRange: null, previewText: "", reason: "作答區的空白格", overwriteConfirmed: false }] },
      { displayNumber: "7", worksheetIdentity: "s1", sheetName: SHEET, questionText: "題組題",
        issues: [{ code: "NEEDS_OVERWRITE_CONFIRMATION", message: "這格已有文字，確認後才會覆寫。" }],
        parts: [
          { label: "（1）", anchor: "H20", mergedRange: null, previewText: "", reason: "小題標記旁的空白格", overwriteConfirmed: false },
          { label: "（2）", anchor: "I21", mergedRange: null, previewText: "合成既有文字", reason: "作答區已有文字，需確認是否覆寫", overwriteConfirmed: false },
        ] },
    ],
    ...over,
  };
}

type Reply = [number, unknown];
function stub(handler: (method: string, path: string, body: unknown) => Reply) {
  const calls: { method: string; path: string; body: unknown }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (path: string, init?: RequestInit) => {
    const method = init?.method ?? "GET";
    const body = typeof init?.body === "string" ? JSON.parse(init.body) : init?.body;
    calls.push({ method, path, body });
    const [status, reply] = handler(method, path, body);
    return new Response(JSON.stringify(reply), { status });
  }));
  return calls;
}

function part(label: string) {
  return screen.getByRole("group", { name: `第 ${label} 的目前內容` });
}

function row(number: string) {
  return screen.getAllByLabelText(new RegExp(`^第 ${number} 題 .* 的答案格$`))[0].closest("tr")!;
}

async function load(over: Partial<MappingView> = {}, handler?: (method: string, path: string, body: unknown) => Reply) {
  const calls = stub(handler ?? (() => [200, view(over)]));
  const user = userEvent.setup();
  render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
  await screen.findByRole("button", { name: "確認映射" });
  return { calls, user };
}

describe("safety summary from the saved revision (TV2-06)", () => {
  it("names the revision, the full sheet name, counts and the per-cell overwrite list", async () => {
    await load();
    const summary = screen.getByRole("region", { name: "確認前安全摘要" });
    expect(summary).toHaveTextContent("第 1 版");
    expect(summary).toHaveTextContent(SHEET);
    expect(summary).toHaveTextContent("4 題・5 格");
    expect(summary).toHaveTextContent("其中 2 格是合併儲存格");
    expect(summary).toHaveTextContent("I21");
    expect(summary).toHaveTextContent("合成既有文字");
    expect(summary).not.toHaveTextContent("有未儲存的校正");
  });
});

describe("unsaved edits are kept apart and hold confirmation (TV2-07, TV2-09)", () => {
  it("marks the edited row, hides the old target's content, and disables confirm and sheet actions", async () => {
    const { user, calls } = await load({
      questions: view().questions.map((q) => ({ ...q, issues: [], parts: q.parts.map((p) => ({ ...p, overwriteConfirmed: !!p.previewText })) })),
      sheets: [{ identity: "s1", name: SHEET, selected: true }, { identity: "s2", name: "附表", selected: false }],
    });
    expect(screen.getByRole("button", { name: "確認映射" })).toBeEnabled();
    const input = within(row("1")).getByLabelText("第 1 題 1 的答案格");
    await user.clear(input);
    await user.type(input, "i9");

    expect(within(row("1")).getByText(/已修改，待儲存/)).toBeInTheDocument();
    const cell = part("1 題 1");
    expect(within(cell).getByText(/儲存後由伺服器檢查/)).toBeInTheDocument();
    expect(within(cell).queryByText(/空白，可寫入/)).toBeNull();
    expect(within(cell).getByRole("checkbox", { name: /將被覆寫/ })).toBeInTheDocument();

    expect(screen.getByRole("button", { name: "確認映射" })).toBeDisabled();
    expect(screen.getAllByText(/先儲存校正，查看更新後預覽，再確認/).length).toBeGreaterThan(0);
    expect(screen.getByRole("checkbox", { name: "附表" })).toBeDisabled();
    const summary = screen.getByRole("region", { name: "確認前安全摘要" });
    expect(summary).toHaveTextContent("第 1 版");
    expect(summary).toHaveTextContent("有未儲存的校正");
    expect(calls.every((c) => c.method === "GET")).toBe(true);

    await user.clear(input);
    await user.type(input, "I8");
    expect(within(row("1")).queryByText(/已修改，待儲存/)).toBeNull();
    expect(screen.getByRole("button", { name: "確認映射" })).toBeEnabled();
  });

  it("does not mark later rows as edited after a row is deleted, but shows the pending deletion", async () => {
    const { user } = await load();
    await user.click(within(row("2")).getByRole("button", { name: "刪除" }));
    expect(within(row("3")).queryByText(/已修改，待儲存/)).toBeNull();
    expect(screen.getByText(/已刪除 1 題（待儲存）/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "確認映射" })).toBeDisabled();
  });

  it("after a successful save shows the new revision and clears the unsaved mark; payload unchanged", async () => {
    let revision = 1;
    const { user, calls } = await load({}, (method) => {
      if (method === "PATCH") revision = 2;
      return [200, view({ revision })];
    });
    const input = within(row("1")).getByLabelText("第 1 題 1 的答案格");
    await user.clear(input);
    await user.type(input, "i9");
    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    await screen.findByText("第 2 版", { exact: false });
    expect(screen.queryByText(/已修改，待儲存/)).toBeNull();
    const patch = calls.find((c) => c.method === "PATCH")!;
    expect(patch.path).toBe("/api/teacher/activities/a1/mapping");
    expect(Object.keys(patch.body as object).sort()).toEqual(["expectedRevision", "questions"]);
    const sent = (patch.body as { questions: Record<string, unknown>[] }).questions;
    expect(Object.keys(sent[0]).sort()).toEqual(["displayNumber", "parts", "worksheetIdentity"]);
    expect(sent[0].parts).toEqual([{ label: "1", anchor: "I9", overwriteConfirmed: false }]);
  });

  it.each([
    [422, { error: { code: "INVALID_MAPPING", message: "有不允許的答案格，請修正後再儲存。", retryable: false, correlationId: "x", details: { problems: [{ displayNumber: "1", anchor: "I7", reason: "QUESTION_TEXT" }] } } }, "有不允許的答案格"],
    [409, { error: { code: "REVISION_CONFLICT", message: "映射已被更新，請重新載入後再修改。", retryable: false, correlationId: "x" } }, "映射已被更新"],
  ])("keeps the unsaved edit and the old revision when the save answers %s", async (status, reply, text) => {
    const { user } = await load({}, (method) => (method === "PATCH" ? [status, reply] : [200, view()]));
    const input = within(row("1")).getByLabelText("第 1 題 1 的答案格");
    await user.clear(input);
    await user.type(input, "I7");
    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(text);
    expect(input).toHaveValue("I7");
    expect(within(row("1")).getByText(/已修改，待儲存/)).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "確認前安全摘要" })).toHaveTextContent("第 1 版");
    expect(screen.getByRole("button", { name: "確認映射" })).toBeDisabled();
  });
});

describe("overwrite risk per sub-question target (TV2-07, SC-TV2-03)", () => {
  it("shows each part's own cell: blank part without a checkbox, occupied part with its own text", async () => {
    await load();
    const blank = part("7 題 （1）");
    expect(within(blank).getByText("空白，可寫入")).toBeInTheDocument();
    expect(within(blank).queryByRole("checkbox")).toBeNull();
    expect(within(blank).queryByText(/合成既有文字/)).toBeNull();
    const occupied = part("7 題 （2）");
    expect(within(occupied).getByText(/合成既有文字/)).toBeInTheDocument();
    expect(within(occupied).getByRole("checkbox", { name: /將被覆寫/ })).not.toBeChecked();
  });

  it("falls back to a question-level message and offers every part's checkbox when the issue cannot be placed", async () => {
    const q = view().questions[3];
    await load({
      questions: [{ ...q, parts: q.parts.map((p) => ({ ...p, previewText: "" })) }],
    });
    expect(within(row("7")).getByText("這格已有文字，確認後才會覆寫。")).toBeInTheDocument();
    expect(within(part("7 題 （1）")).getByRole("checkbox", { name: /將被覆寫/ })).toBeInTheDocument();
    expect(within(part("7 題 （2）")).getByRole("checkbox", { name: /將被覆寫/ })).toBeInTheDocument();
  });

  it("lists a confirmed overwrite as 將覆寫 with that cell's text", async () => {
    const qs = view().questions.map((q) => ({ ...q, issues: [], parts: q.parts.map((p) => ({ ...p, overwriteConfirmed: !!p.previewText })) }));
    await load({ questions: qs });
    expect(within(part("7 題 （2）")).getByText(/將覆寫/)).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "確認前安全摘要" })).toHaveTextContent(/將覆寫 1 格/);
  });
});

// Stage 16 (T118 fix): consent to overwrite belongs to one target = worksheet identity + normalised address
// (trimmed, upper case, empty = none; the same normalisation as the saved payload). Moving a part to another
// target clears it; the same target written differently, or edits to non-target data, keep it.
describe("overwrite consent never travels to another target (Stage 16)", () => {
  const consented = () => view({
    sheets: [{ identity: "s1", name: SHEET, selected: true }, { identity: "s2", name: "附表", selected: true }],
    questions: view().questions.map((q) => ({ ...q, issues: [], parts: q.parts.map((p) => ({ ...p, overwriteConfirmed: !!p.previewText })) })),
  });
  const REFUSED = { error: { code: "INVALID_MAPPING", message: "有不允許的答案格，請修正後再儲存。", retryable: false, correlationId: "x",
    details: { problems: [{ displayNumber: "7", anchor: "I22", reason: "NEEDS_OVERWRITE_CONFIRMATION" }] } } };
  const sentPart = (calls: { method: string; body: unknown }[], n: number, q: number, p: number) =>
    (calls.filter((c) => c.method === "PATCH")[n].body as { questions: { parts: { anchor: string | null; overwriteConfirmed: boolean }[] }[] }).questions[q].parts[p];

  it("moving a consented part to another cell clears the consent; after the 422 it can be given again for the new cell", async () => {
    const { user, calls } = await load({}, (method) => (method === "PATCH" ? [422, REFUSED] : [200, consented()]));
    const box = () => within(part("7 題 （2）")).getByRole("checkbox", { name: /將被覆寫/ });
    expect(box()).toBeChecked();
    fireEvent.change(screen.getByLabelText("第 7 題 （2） 的答案格"), { target: { value: "I22" } });
    expect(box()).not.toBeChecked();
    expect(within(part("7 題 （2）")).getByText(/儲存後由伺服器檢查/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(sentPart(calls, 0, 3, 1)).toEqual({ label: "（2）", anchor: "I22", overwriteConfirmed: false });
    expect(await screen.findByRole("alert")).toHaveTextContent("I22");
    // Recovery: the box for the new (still unsaved) target stays and can be ticked on purpose.
    await user.click(box());
    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(sentPart(calls, 1, 3, 1)).toEqual({ label: "（2）", anchor: "I22", overwriteConfirmed: true });
  });

  it("the same address on another worksheet clears every part's consent and is checked again by the server", async () => {
    const { user, calls } = await load({}, () => [200, consented()]);
    await user.selectOptions(screen.getByLabelText("第 4 列的工作表"), "s2");
    for (const label of ["7 題 （1）", "7 題 （2）"]) {
      const group = part(label);
      expect(within(group).getByText(/儲存後由伺服器檢查/)).toBeInTheDocument();
      expect(within(group).queryByText(/合成既有文字/)).toBeNull();
      expect(within(group).getByRole("checkbox", { name: /將被覆寫/ })).not.toBeChecked();
    }
    await user.click(within(part("7 題 （2）")).getByRole("checkbox", { name: /將被覆寫/ }));
    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(sentPart(calls, 0, 3, 0).overwriteConfirmed).toBe(false);
    expect(sentPart(calls, 0, 3, 1)).toEqual({ label: "（2）", anchor: "I21", overwriteConfirmed: true });
  });

  it("editing only non-target data keeps the consent", async () => {
    const { user, calls } = await load({}, () => [200, consented()]);
    const number = screen.getByLabelText("第 4 列的題號");
    await user.clear(number);
    await user.type(number, "7a");
    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(sentPart(calls, 0, 3, 1)).toEqual({ label: "（2）", anchor: "I21", overwriteConfirmed: true });
  });

  it("the same address written in lower case or with spaces is the same target and keeps the consent", async () => {
    const { user, calls } = await load({}, () => [200, consented()]);
    fireEvent.change(screen.getByLabelText("第 7 題 （2） 的答案格"), { target: { value: " i21 " } });
    expect(within(part("7 題 （2）")).getByRole("checkbox", { name: /將被覆寫/ })).toBeChecked();
    expect(within(part("7 題 （2）")).getByText(/合成既有文字/)).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(sentPart(calls, 0, 3, 1)).toEqual({ label: "（2）", anchor: "I21", overwriteConfirmed: true });
  });
});

describe("row states, stem and confirmed hint (TV2-08, TV2-09)", () => {
  it("names each row state in words, not only colour (C4)", async () => {
    const q = view().questions;
    const { user } = await load({
      questions: [q[0], { ...q[1], issues: [{ code: "MISSING_TARGET", message: "找不到答案格，請校正" }], parts: [{ ...q[1].parts[0], anchor: null }] }, q[2], q[3]],
    });
    expect(within(row("1")).getByText(/可用/)).toBeInTheDocument();
    expect(within(row("7")).getByText(/需確認覆寫/)).toBeInTheDocument();
    expect(within(screen.getByLabelText("第 2 列的題號").closest("tr")!).getByText(/需要處理/)).toBeInTheDocument();
    await user.type(within(row("3")).getByLabelText("第 3 題 3 的答案格"), "X");
    expect(within(row("3")).getByText(/已修改，待儲存/)).toBeInTheDocument();
  });

  it("keeps the stem in one element inside its row", async () => {
    await load();
    const stems = screen.getAllByText("第一題的長題幹，只能出現在一個元素裡。");
    expect(stems).toHaveLength(1);
    expect(stems[0].closest("tr")).toBe(row("1"));
  });

  it("keeps the table editable after confirmation and says saving returns to draft", async () => {
    const qs = view().questions.map((q) => ({ ...q, issues: [], parts: q.parts.map((p) => ({ ...p, overwriteConfirmed: !!p.previewText })) }));
    stub(() => [200, view({ status: "CONFIRMED", revision: 3, questions: qs })]);
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    expect(await screen.findAllByRole("button", { name: "開始活動" })).toHaveLength(1);
    expect(screen.getByText(/若再修改並儲存，映射會回到草稿/)).toBeInTheDocument();
    expect(screen.getByLabelText("第 1 題 1 的答案格")).toBeEnabled();
    expect(screen.getByRole("button", { name: "儲存校正" })).toBeEnabled();
  });
});
