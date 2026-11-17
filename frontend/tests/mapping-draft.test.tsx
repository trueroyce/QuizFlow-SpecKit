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

// 2026-11-17 handbook QF-B09 (T168): a failed save never shows as saved and can be retried.
describe("mapping draft save failure (QF-B09)", () => {
  it("keeps the unsaved state and the edit after a failed save, then saves on retry", async () => {
    let patches = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string, init?: RequestInit) => {
        if (!input.endsWith("/mapping")) return new Response("{}", { status: 404 });
        if (init?.method === "PATCH") {
          patches += 1;
          if (patches === 1) {
            return new Response(JSON.stringify({ error: { code: "TEMPORARILY_UNAVAILABLE", message: "暫時無法儲存，請再試一次。", retryable: true } }), { status: 503 });
          }
          return new Response(JSON.stringify({ ...VIEW, revision: 2, savedAt: "2026-11-17T01:32:00+08:00", questions: [{ ...VIEW.questions[0], parts: [{ ...VIEW.questions[0].parts[0], anchor: "A5", mergedRange: null }] }] }));
        }
        return new Response(JSON.stringify(VIEW));
      }),
    );
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    await screen.findByRole("status", { name: "映射儲存狀態" });
    const cell = screen.getAllByRole("textbox").find((box) => (box as HTMLInputElement).value === "G5")!;
    await user.clear(cell);
    await user.type(cell, "A5");
    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(await screen.findByText("暫時無法儲存，請再試一次。", { exact: false })).toBeInTheDocument();
    const status = screen.getByRole("status", { name: "映射儲存狀態" });
    expect(status).toHaveTextContent("有未儲存變更");
    expect(status).not.toHaveTextContent("已儲存");
    expect(screen.getAllByRole("textbox").some((box) => (box as HTMLInputElement).value === "A5")).toBe(true);

    await user.click(screen.getByRole("button", { name: "儲存校正" }));
    expect(await screen.findByText(`已儲存（${new Date("2026-11-17T01:32:00+08:00").toLocaleTimeString()}）`, { exact: false })).toBeInTheDocument();
    expect(patches).toBe(2);
  });
});
