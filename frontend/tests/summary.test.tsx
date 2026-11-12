import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Results } from "../src/components/Results";

const RESULTS = {
  state: "ENDED",
  summary: [
    { groupId: "g1", groupName: "第 1 組", submitted: 2, fastest: 1 },
    { groupId: "g2", groupName: "第 2 組", submitted: 0, fastest: 0 },
  ],
  questions: [{ id: "q1", displayNumber: "1", winner: null, submissions: [] }],
};

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("participation summary", () => {
  it("shows each group's counts above the per-question results, zeros included", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(RESULTS), { status: 200 })));
    render(<Results activityId="a1" />);
    const table = await screen.findByRole("table", { name: "參與摘要" });
    const rows = within(table).getAllByRole("row").map((row) => row.textContent);
    expect(rows).toEqual(["組別有效提交題數最快題數", "第 1 組21", "第 2 組00"]);
    expect(table.compareDocumentPosition(screen.getByText(/第 1 題/)) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(screen.queryByText(/答對|正確率/)).toBeNull();
  });
});
