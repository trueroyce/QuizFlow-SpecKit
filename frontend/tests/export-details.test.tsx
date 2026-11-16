// Feature 010 (bonus BF-06): pre-export statistics beside the download buttons, no confirmation dialog.
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ExportPanel } from "../src/components/Results";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const STATS = {
  sourceName: "學習單.xlsx", questionCount: 4, targetCells: 6, fillCells: 1,
  unsubmittedQuestions: 3, submittedNoWinnerQuestions: 0, submittedNoWinnerParts: 1, csvRows: 4,
};

describe("pre-export statistics (BF-06)", () => {
  it("loads only when opened and shows every figure", async () => {
    const calls: string[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: string) => {
        calls.push(input);
        return new Response(JSON.stringify(STATS));
      }),
    );
    const confirm = vi.fn();
    vi.stubGlobal("confirm", confirm);
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" round={2} />);
    expect(calls).toHaveLength(0);
    await user.click(screen.getByText("匯出前統計"));
    const list = await screen.findByRole("list", { name: "匯出前統計" });
    expect(calls).toEqual(["/api/teacher/activities/a1/export-preview?round=2"]);
    for (const text of ["來源範本：學習單.xlsx", "預計回填 1 格", "共 4 題、6 個答案格", "無人提交 3 題", "有人提交但無勝出：0 題、1 個小題", "結果 CSV 有效提交 4 筆"]) {
      expect(list).toHaveTextContent(text);
    }
    expect(confirm).not.toHaveBeenCalled();
  });
});
