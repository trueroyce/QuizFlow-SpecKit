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
    expect(screen.queryByRole("button", { name: "改用原生 Google 試算表" })).toBeNull();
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

    await user.click(await screen.findByRole("button", { name: "改用原生 Google 試算表" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("結果未知");
    await user.click(screen.getByRole("button", { name: "重新查證 Google 來源" }));
    expect(await screen.findByText(/凍結快照/)).toBeInTheDocument();

    const posts = calls.filter((c) => c.path.endsWith("/google-source"));
    expect(posts).toHaveLength(2);
    expect(posts[0].body).toMatchObject({ spreadsheetId: "sheet-1", folderId: "folder-1" });
    expect(posts[1].body).toEqual(posts[0].body);
    expect(chooseSheetAndFolder).toHaveBeenCalledTimes(1);
    expect(sources).toEqual(["NATIVE_SHEETS"]);
  });
});

describe("native completed copy", () => {
  it("shows the link only when verified and reuses one operation id when pressed again", async () => {
    let attempts = 0;
    const done = { id: "e1", kind: "sheets", status: "COMPLETE", noWinners: false, unpreservedObjects: [], downloadPath: null, openUrl: "https://docs.google.com/spreadsheets/d/c1/edit" };
    const calls = stub(() => (++attempts === 1 ? [503, UNKNOWN] : [201, done]));
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" native />);

    await user.click(screen.getByRole("button", { name: "建立／驗證 Google 完成版" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("結果未知");
    expect(screen.queryByRole("link")).toBeNull();
    await user.click(screen.getByRole("button", { name: "建立／驗證 Google 完成版" }));

    expect(await screen.findByRole("link", { name: /開啟 Google 完成版/ })).toHaveAttribute("href", done.openUrl);
    expect(calls[0].body!.kind).toBe("sheets");
    expect(calls[1].body!.operationId).toBe(calls[0].body!.operationId);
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
    await screen.findByText(/凍結快照/);
    expect(screen.queryByText(/資料夾/)).toBeNull();
  });
});
