// Feature 007 (bonus BF-09): saved / unsaved status of the mapping draft.
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { MappingPreview, MappingView } from "../src/components/MappingPreview";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const VIEW: MappingView = {
  mappingVersionId: "m1",
  revision: 1,
  status: "DRAFT",
  sourceKind: "XLSX",
  sheets: [{ identity: "0:學習單", name: "學習單", selected: true }],
  confirmSheetQualifier: false,
  savedAt: "2026-11-17T01:30:00+08:00",
  warnings: { unsupportedObjects: [] },
  questions: [
    {
      displayNumber: "1", worksheetIdentity: "0:學習單", sheetName: "學習單", questionText: "題目", issues: [],
      parts: [{ label: "1", anchor: "G5", mergedRange: "G5:H5", previewText: "", reason: "作答區的空白格", overwriteConfirmed: false }],
    },
  ],
};

describe("mapping draft save status (BF-09)", () => {
  it("says saved with the time, then unsaved after an edit, then saved again", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string, init?: RequestInit) => {
        if (!input.endsWith("/mapping")) return new Response("{}", { status: 404 });
        if (init?.method === "PATCH") {
          return new Response(JSON.stringify({ ...VIEW, revision: 2, savedAt: "2026-11-17T01:31:00+08:00", questions: [{ ...VIEW.questions[0], parts: [{ ...VIEW.questions[0].parts[0], anchor: "A5", mergedRange: null }] }] }));
        }
        return new Response(JSON.stringify(VIEW));
      }),
    );
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    const status = await screen.findByRole("status", { name: "映射儲存狀態" });
    expect(status).toHaveTextContent("已儲存");
    expect(status).toHaveTextContent(new Date(VIEW.savedAt!).toLocaleTimeString());

    const cell = screen.getAllByRole("textbox").find((box) => (box as HTMLInputElement).value === "G5")!;
    await user.clear(cell);
    await user.type(cell, "A5");
    expect(screen.getByRole("status", { name: "映射儲存狀態" })).toHaveTextContent("有未儲存變更");
    expect(screen.getByRole("status", { name: "映射儲存狀態" })).not.toHaveTextContent("已儲存");

    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(await screen.findByText(`已儲存（${new Date("2026-11-17T01:31:00+08:00").toLocaleTimeString()}）`, { exact: false })).toBeInTheDocument();
  });
});
