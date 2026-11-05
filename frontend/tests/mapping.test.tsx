import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { MappingPreview, MappingView } from "../src/components/MappingPreview";

function view(overrides: Partial<MappingView> = {}): MappingView {
  return {
    mappingVersionId: "m1",
    revision: 1,
    status: "DRAFT",
    sheets: [{ identity: "0:學習單", name: "學習單", selected: true }],
    confirmSheetQualifier: false,
    warnings: { unsupportedObjects: [] },
    questions: [
      {
        displayNumber: "1",
        worksheetIdentity: "0:學習單",
        sheetName: "學習單",
        questionText: "題目一",
        issues: [],
        parts: [{ label: "1", anchor: "G5", mergedRange: "G5:H5", previewText: "", reason: "作答區的空白格", overwriteConfirmed: false }],
      },
      {
        displayNumber: "2",
        worksheetIdentity: "0:學習單",
        sheetName: "學習單",
        questionText: "題目二",
        issues: [{ code: "FORMULA_TARGET", message: "作答位置含公式" }],
        parts: [{ label: "2", anchor: null, mergedRange: null, previewText: "", reason: "作答位置含公式", overwriteConfirmed: false }],
      },
    ],
    ...overrides,
  };
}

type Handler = (path: string, init?: RequestInit) => [number, unknown];

function stub(handler: Handler) {
  const calls: { method: string; path: string; body: unknown }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      const isJson = typeof init?.body === "string";
      calls.push({ method: init?.method ?? "GET", path, body: isJson ? JSON.parse(init!.body as string) : init?.body });
      const [status, body] = handler(path, init);
      return new Response(JSON.stringify(body), { status });
    }),
  );
  return calls;
}

const NOT_FOUND = { error: { code: "RESOURCE_NOT_FOUND", message: "尚未匯入學習單。", retryable: false, correlationId: "x" } };

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("mapping preview", () => {
  it("uploads the chosen file and shows questions with their problems", async () => {
    const calls = stub((_path, init) => (init?.method === "POST" ? [201, view()] : [404, NOT_FOUND]));
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);

    const file = new File(["x"], "notes.xlsx");
    await user.upload(await screen.findByLabelText("學習單檔案（.xlsx）"), file);
    await user.click(screen.getByRole("button", { name: "匯入" }));

    expect(await screen.findByText("作答位置含公式")).toBeInTheDocument();
    expect(screen.getByText("題目一")).toBeInTheDocument();
    const upload = calls.find((c) => c.method === "POST")!;
    expect(upload.path).toBe("/api/teacher/activities/a1/workbooks");
    expect(upload.body).toBeInstanceOf(FormData);
  });

  it("does not offer confirmation while a question has a problem", async () => {
    stub(() => [200, view()]);
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    expect(await screen.findByRole("button", { name: "確認映射" })).toBeDisabled();
  });

  it("saves a corrected cell with the current revision", async () => {
    const calls = stub((_path, init) => {
      if (init?.method === "PATCH") {
        return [200, view({ revision: 2, questions: view().questions.map((q) => ({ ...q, issues: [] })) })];
      }
      return [200, view()];
    });
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);

    const row = (await screen.findByText("題目二")).closest("tr")!;
    await user.type(within(row).getByLabelText("第 2 題 2 的答案格"), "i7");
    await user.click(screen.getByRole("button", { name: "儲存校正" }));

    const patch = calls.find((c) => c.method === "PATCH")!.body as {
      expectedRevision: number;
      questions: { parts: { anchor: string | null }[] }[];
    };
    expect(patch.expectedRevision).toBe(1);
    expect(patch.questions[1].parts[0].anchor).toBe("I7");
    expect(patch.questions[0].parts[0].anchor).toBe("G5");
    expect(await screen.findByRole("button", { name: "確認映射" })).toBeEnabled();
  });

  it("shows which cells were refused", async () => {
    stub((_path, init) =>
      init?.method === "PATCH"
        ? [422, { error: { code: "INVALID_MAPPING", message: "有不允許的答案格，請修正後再儲存。", retryable: false, correlationId: "x", details: { problems: [{ displayNumber: "1", anchor: "C5", reason: "QUESTION_TEXT" }] } } }]
        : [200, view()],
    );
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);

    await screen.findByText("題目一");
    await user.click(screen.getByRole("button", { name: "儲存校正" }));

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("有不允許的答案格");
    expect(alert).toHaveTextContent("第 1 題");
    expect(alert).toHaveTextContent("C5");
  });

  it("requires acknowledging objects that will not be kept", async () => {
    const clean = view({ questions: [view().questions[0]], warnings: { unsupportedObjects: ["圖片：image1.png"] } });
    const calls = stub((_path, init) =>
      init?.method === "POST" ? [200, { ...clean, status: "CONFIRMED" }] : [200, clean],
    );
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);

    expect(await screen.findByText(/image1\.png/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "確認映射" })).toBeDisabled();
    await user.click(screen.getByLabelText(/我了解這些物件不會保留/));
    await user.click(screen.getByRole("button", { name: "確認映射" }));

    const confirm = calls.find((c) => c.path.endsWith("/mapping/confirm"))!;
    expect(confirm.body).toEqual({ expectedRevision: 1, acknowledgedWarnings: true });
  });

  it("starts the activity only after confirmation", async () => {
    const onStarted = vi.fn();
    const clean = view({ status: "CONFIRMED", questions: [view().questions[0]] });
    const calls = stub((path, init) => (init?.method === "POST" && path.endsWith("/start") ? [200, { state: "ACTIVE" }] : [200, clean]));
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={onStarted} />);

    await user.click(await screen.findByRole("button", { name: "開始活動" }));

    expect(calls.find((c) => c.path.endsWith("/start"))?.body).toEqual({ mappingVersionId: "m1" });
    await vi.waitFor(() => expect(onStarted).toHaveBeenCalled());
  });

  it("does not show a start button before confirmation", async () => {
    stub(() => [200, view()]);
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    await screen.findByText("題目一");
    expect(screen.queryByRole("button", { name: "開始活動" })).toBeNull();
  });
});
