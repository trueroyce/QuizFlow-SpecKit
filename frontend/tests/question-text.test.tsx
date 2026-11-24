// Feature 006 (bonus BF-01): question text switch in the mapping preview and display on the answer card.
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AnswerForm } from "../src/components/AnswerForm";
import { MappingPreview, MappingView } from "../src/components/MappingPreview";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function mapping(extra: Partial<MappingView> = {}): MappingView {
  return {
    mappingVersionId: "m1",
    revision: 2,
    status: "CONFIRMED",
    sourceKind: "XLSX",
    sheets: [{ identity: "0:學習單", name: "學習單", selected: true }],
    confirmSheetQualifier: false,
    showQuestionText: false,
    warnings: { unsupportedObjects: [] },
    questions: [
      {
        displayNumber: "1", worksheetIdentity: "0:學習單", sheetName: "學習單", questionText: "（1）的提示", issues: [],
        parts: [
          { label: "（1）", anchor: "H5", mergedRange: null, previewText: "", reason: "空白格", overwriteConfirmed: false },
          { label: "（2）", anchor: "H6", mergedRange: null, previewText: "", reason: "空白格", overwriteConfirmed: false },
        ],
        studentView: { text: null, prompts: [null, null] },
      },
      {
        displayNumber: "2", worksheetIdentity: "0:學習單", sheetName: "學習單", questionText: "", issues: [],
        parts: [{ label: "2", anchor: "G8", mergedRange: null, previewText: "", reason: "空白格", overwriteConfirmed: false }],
        studentView: { text: null, prompts: [null] },
      },
    ],
    ...extra,
  };
}

function stub(first: MappingView, afterPatch: MappingView) {
  const calls: { method: string; body: unknown }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";
      calls.push({ method, body: init?.body ? JSON.parse(init.body as string) : undefined });
      if (input.endsWith("/mapping")) return new Response(JSON.stringify(method === "PATCH" ? afterPatch : first));
      return new Response("{}", { status: 404 });
    }),
  );
  return calls;
}

describe("mapping preview switch (BF-01)", () => {
  it("is off by default, sends showQuestionText and then previews what students see", async () => {
    const on = mapping({
      revision: 3,
      showQuestionText: true,
      questions: mapping().questions.map((q, i) =>
        i === 0 ? { ...q, studentView: { text: null, prompts: ["小題一的提示", "小題二的提示"] } } : q,
      ),
    });
    const calls = stub(mapping(), on);
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    const box = await screen.findByRole("checkbox", { name: "學生端顯示題目文字（預設關閉）" });
    expect(box).not.toBeChecked();
    expect(screen.queryByRole("list", { name: "學生端題目文字預覽" })).toBeNull();
    await user.click(box);
    expect(calls.find((c) => c.method === "PATCH")?.body).toEqual({ expectedRevision: 2, showQuestionText: true });
    const preview = await screen.findByRole("list", { name: "學生端題目文字預覽" });
    expect(preview).toHaveTextContent("（1） 小題一的提示");
    expect(preview).toHaveTextContent("（2） 小題二的提示");
    expect(preview).toHaveTextContent("第 2 題（只顯示題號）");
  });

  it("works the same for native Google sources (2026-11-23)", async () => {
    const calls = stub(mapping({ sourceKind: "NATIVE_SHEETS" }), mapping({ sourceKind: "NATIVE_SHEETS", showQuestionText: true }));
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    const box = await screen.findByRole("checkbox", { name: "學生端顯示題目文字（預設關閉）" });
    expect(box).toBeEnabled();
    expect(box).not.toBeChecked();
    expect(screen.queryByText(/暫不支援/)).toBeNull();
    await user.click(box);
    expect(calls.find((c) => c.method === "PATCH")?.body).toEqual({ expectedRevision: 2, showQuestionText: true });
    expect(await screen.findByRole("list", { name: "學生端題目文字預覽" })).toBeInTheDocument();
  });

  it("is locked after start for native Google sources", async () => {
    stub(mapping({ sourceKind: "NATIVE_SHEETS", status: "FROZEN" }), mapping());
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    expect(await screen.findByRole("checkbox", { name: "學生端顯示題目文字（預設關閉）" })).toBeDisabled();
    expect(screen.getByText("活動開始後已鎖定，不能再切換。")).toBeInTheDocument();
  });
});

describe("answer card (BF-01)", () => {
  const base = { activityId: "a1", mappingVersionId: "m1", submission: null, draft: {}, sentRequestIds: new Set<string>(), onDraftChange: () => undefined, onSent: async () => undefined };

  it("shows the stem of a single question", () => {
    render(<AnswerForm {...base} question={{ id: "q1", displayNumber: "1", text: "CPU 是什麼？", parts: [{ id: "p1", label: "1" }] }} />);
    expect(screen.getByText("CPU 是什麼？")).toBeInTheDocument();
  });

  it("shows each part prompt of a grouped question and no common stem", () => {
    render(
      <AnswerForm
        {...base}
        question={{ id: "q1", displayNumber: "1", parts: [{ id: "p1", label: "（1）", prompt: "硬體簡稱？" }, { id: "p2", label: "（2）", prompt: "系統軟體？" }] }}
      />,
    );
    expect(screen.getByText("（1） 硬體簡稱？")).toBeInTheDocument();
    expect(screen.getByText("（2） 系統軟體？")).toBeInTheDocument();
  });

  it("shows only the number without text", () => {
    const { container } = render(<AnswerForm {...base} question={{ id: "q1", displayNumber: "3", parts: [{ id: "p1", label: "3" }] }} />);
    expect(container.querySelector(".question-text")).toBeNull();
    expect(screen.getByRole("heading", { name: "第 3 題" })).toBeInTheDocument();
  });
});
