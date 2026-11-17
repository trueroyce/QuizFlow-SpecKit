import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { MappingPreview } from "../src/components/MappingPreview";
import { ExportPanel } from "../src/components/Results";

vi.mock("../src/api/googlePicker", () => ({
  chooseSheetAndFolder: vi.fn(async () => ({ spreadsheetId: "sheet-1", folderId: "folder-1" })),
}));
import { chooseSheetAndFolder } from "../src/api/googlePicker";

type Reply = [number, unknown];

function stub(handler: (path: string, init?: RequestInit) => Reply) {
  const calls: { method: string; path: string; body: Record<string, string> | null }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      calls.push({ method: init?.method ?? "GET", path, body: typeof init?.body === "string" ? JSON.parse(init.body) : null });
      const [status, body] = handler(path, init);
      return new Response(JSON.stringify(body), { status });
    }),
  );
  return calls;
}

const UNKNOWN = { error: { code: "GOOGLE_RESULT_UNKNOWN", message: "Google 沒有回應，結果未知。", retryable: true, correlationId: "x" } };
const MAPPING = {
  mappingVersionId: "m1", revision: 1, status: "DRAFT", sourceKind: "NATIVE_SHEETS",
  sheets: [{ identity: "0:學習單", name: "學習單", selected: true }],
  confirmSheetQualifier: false, warnings: { unsupportedObjects: [] }, questions: [],
};

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.mocked(chooseSheetAndFolder).mockClear();
});

describe("native Google Sheets source", () => {
  it("is not offered until the account and chooser are ready", async () => {
    stub(() => [404, { error: { code: "RESOURCE_NOT_FOUND", message: "尚未匯入學習單。", retryable: false, correlationId: "x" } }]);
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    await screen.findByLabelText("學習單檔案（.xlsx）");
    expect(screen.queryByRole("button", { name: "從 Google 試算表選取" })).toBeNull();
    // GSI-1 scenario 2: suggest linking first, keep the .xlsx fallback.
    expect(screen.getByText(/先在下方「Google Sheets 連結」連結帳號/)).toBeInTheDocument();
  });

  it("makes Google Sheets the main choice once the account is ready, with .xlsx as the fallback", async () => {
    stub(() => [404, { error: { code: "RESOURCE_NOT_FOUND", message: "尚未匯入學習單。", retryable: false, correlationId: "x" } }]);
    render(<MappingPreview activityId="a1" onStarted={() => undefined} googleReady />);
    const main = await screen.findByRole("button", { name: "從 Google 試算表選取" });
    expect(main).not.toHaveClass("secondary");
    expect(screen.getByText(/勝出答案會寫回這份試算表/)).toBeInTheDocument();
    expect(screen.getByText(/備份快照/)).toBeInTheDocument();
    expect(screen.getByText("備用：上傳 .xlsx")).toBeInTheDocument();
    expect(screen.getByLabelText("學習單檔案（.xlsx）")).toBeInTheDocument();
  });

  it("keeps the same request after an unknown result, so no second snapshot is asked for", async () => {
    let attempts = 0;
    const calls = stub((path, init) => {
      if (path.endsWith("/picker-config")) return [200, { apiKey: "k", appId: "1", accessToken: "t" }];
      if (path.endsWith("/google-source") && init?.method === "POST") return ++attempts === 1 ? [503, UNKNOWN] : [201, MAPPING];
      return [404, { error: { code: "RESOURCE_NOT_FOUND", message: "尚未匯入學習單。", retryable: false, correlationId: "x" } }];
    });
    const sources: string[] = [];
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} googleReady onSource={(kind) => sources.push(kind)} />);

    await user.click(await screen.findByRole("button", { name: "從 Google 試算表選取" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("結果未知");
    await user.click(screen.getByRole("button", { name: "重新查證 Google 來源" }));
    expect(await screen.findByText(/備份快照/)).toBeInTheDocument();

    const posts = calls.filter((c) => c.path.endsWith("/google-source"));
    expect(posts).toHaveLength(2);
    expect(posts[0].body).toMatchObject({ spreadsheetId: "sheet-1", folderId: "folder-1" });
    expect(posts[1].body).toEqual(posts[0].body);
    expect(chooseSheetAndFolder).toHaveBeenCalledTimes(1);
    expect(sources).toEqual(["NATIVE_SHEETS"]);
  });
});

const WRITTEN = {
  id: "e1", kind: "sheets", status: "COMPLETE", noWinners: false, writtenCells: 2, otherChanges: 0,
  unpreservedObjects: [], downloadPath: null, openUrl: "https://docs.google.com/spreadsheets/d/original-1/edit",
};
const WRITE_BUTTON = "寫回原本的 Google 試算表";

describe("writing back to the original Google Sheet", () => {
  it("shows the link only when verified and reuses one operation id when pressed again", async () => {
    let attempts = 0;
    const calls = stub(() => (++attempts === 1 ? [503, UNKNOWN] : [201, WRITTEN]));
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" native />);
    expect(screen.getByRole("heading", { name: WRITE_BUTTON })).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: WRITE_BUTTON }));
    expect(await screen.findByRole("alert")).toHaveTextContent("結果未知");
    expect(screen.queryByRole("link")).toBeNull();
    await user.click(screen.getByRole("button", { name: WRITE_BUTTON }));

    expect(await screen.findByRole("link", { name: /開啟原本的 Google 試算表/ })).toHaveAttribute("href", WRITTEN.openUrl);
    expect(screen.getByText(/已寫回 2 格（已讀回核對）/)).toBeInTheDocument();
    expect(calls[0].body!.kind).toBe("sheets");
    expect(calls[1].body!.operationId).toBe(calls[0].body!.operationId);
  });

  it("tells the teacher about other edits that were kept", async () => {
    stub(() => [201, { ...WRITTEN, otherChanges: 3 }]);
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" native />);
    await user.click(screen.getByRole("button", { name: WRITE_BUTTON }));
    expect(await screen.findByText(/原本的試算表有其他修改（3 格），已保留未動/)).toBeInTheDocument();
  });

  it("lists the answer cells someone changed and writes nothing", async () => {
    const changed = {
      error: {
        code: "TARGET_CHANGED", message: "原本的試算表中有答案格已被修改，為避免覆蓋，沒有寫入任何答案。", retryable: false, correlationId: "x",
        details: { reason: "TARGET_CHANGED", cells: [{ sheet: "學習單", identity: "0:學習單", anchor: "G5" }] },
      },
    };
    stub(() => [409, changed]);
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" native />);
    await user.click(screen.getByRole("button", { name: WRITE_BUTTON }));
    expect(await screen.findByRole("alert")).toHaveTextContent("沒有寫入任何答案");
    expect(screen.getByRole("list", { name: "已被修改的答案格" })).toHaveTextContent("學習單!G5");
  });

  it("restores only after confirmation and lists cells it left alone", async () => {
    const restored = { id: "r1", kind: "restore", status: "COMPLETE", restoredCells: 1, keptCells: [{ sheet: "學習單", identity: "0:學習單", anchor: "G7" }], openUrl: WRITTEN.openUrl };
    const calls = stub((path) => (path.endsWith("/restore") ? [201, restored] : [201, WRITTEN]));
    const confirm = vi.spyOn(window, "confirm").mockReturnValueOnce(false).mockReturnValueOnce(true);
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" native />);
    await user.click(screen.getByRole("button", { name: WRITE_BUTTON }));
    const button = await screen.findByRole("button", { name: "還原為匯入時的內容" });

    await user.click(button);
    expect(calls.filter((c) => c.path.endsWith("/restore"))).toHaveLength(0);
    await user.click(button);
    expect(await screen.findByText(/已還原 1 格/)).toBeInTheDocument();
    expect(screen.getByText(/學習單!G7/)).toBeInTheDocument();
    const posts = calls.filter((c) => c.path.endsWith("/restore"));
    expect(posts).toHaveLength(1);
    expect(posts[0].path).toBe("/api/teacher/activities/a1/exports/e1/restore");
    expect(posts[0].body!.operationId).toBeTruthy();
    confirm.mockRestore();

    // Writing back again after a restore is a new operation, not a replay of the first one.
    await user.click(screen.getByRole("button", { name: WRITE_BUTTON }));
    const writes = calls.filter((c) => c.path.endsWith("/exports"));
    expect(writes).toHaveLength(2);
    expect(writes[1].body!.operationId).not.toBe(writes[0].body!.operationId);
  });

  it("says in the export statistics that answers go into the original sheet", async () => {
    stub((path) => (path.includes("/export-preview") ? [200, { sourceName: "學習單", questionCount: 6, targetCells: 6, fillCells: 2, unsubmittedQuestions: 4, submittedNoWinnerQuestions: 0, submittedNoWinnerParts: 0, csvRows: 3 }] : [404, {}]));
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" native />);
    await user.click(screen.getByText("匯出前統計"));
    expect(await screen.findByText("將寫入原本的 Google 試算表")).toBeInTheDocument();
  });
});

describe("output folder sharing", () => {
  it.each([
    ["PUBLIC", /任何知道連結的人都能開啟/],
    ["DOMAIN", /整個網域的人都能開啟/],
    ["UNKNOWN", /無法確認輸出資料夾是否公開/],
  ])("warns for %s without blocking confirmation", async (sharing, text) => {
    stub((path) =>
      path.endsWith("/mapping") ? [200, { ...MAPPING, warnings: { unsupportedObjects: [], outputFolderSharing: sharing } }] : [404, {}],
    );
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    expect(await screen.findByText(text)).toBeInTheDocument();
  });

  it("says nothing for a private folder", async () => {
    stub((path) =>
      path.endsWith("/mapping") ? [200, { ...MAPPING, warnings: { unsupportedObjects: [], outputFolderSharing: "PRIVATE" } }] : [404, {}],
    );
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    await screen.findByText(/備份快照/);
    expect(screen.queryByText(/資料夾/)).toBeNull();
  });
});
