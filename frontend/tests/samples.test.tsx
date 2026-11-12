import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { MappingPreview } from "../src/components/MappingPreview";

const MAPPING = {
  mappingVersionId: "m1", revision: 1, status: "DRAFT", sourceKind: "XLSX",
  sheets: [{ identity: "0:學習單", name: "學習單", selected: true }],
  confirmSheetQualifier: false, warnings: { unsupportedObjects: [] },
  questions: [
    {
      displayNumber: "1", worksheetIdentity: "0:學習單", sheetName: "學習單", questionText: "第一題", issues: [],
      parts: [{ label: "（1）", anchor: "G5", mergedRange: "G5:H5", previewText: "", reason: "", overwriteConfirmed: false }],
    },
  ],
};
const NONE = { error: { code: "RESOURCE_NOT_FOUND", message: "尚未匯入學習單。", retryable: false, correlationId: "x" } };

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("sample workbooks", () => {
  it.each([
    ["載入單題範例", "single"],
    ["載入題組範例", "grouped"],
  ])("%s asks the server for that sample and shows its mapping", async (label, kind) => {
    const calls: { method: string; path: string; body: unknown }[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (path: string, init?: RequestInit) => {
        calls.push({ method: init?.method ?? "GET", path, body: typeof init?.body === "string" ? JSON.parse(init.body) : null });
        if (path.endsWith("/example")) return new Response(JSON.stringify(MAPPING), { status: 201 });
        return new Response(JSON.stringify(NONE), { status: 404 });
      }),
    );
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    await user.click(await screen.findByRole("button", { name: label }));
    expect(await screen.findByDisplayValue("G5")).toBeInTheDocument();
    expect(calls).toContainEqual({ method: "POST", path: "/api/teacher/activities/a1/example", body: { kind } });
  });
});
