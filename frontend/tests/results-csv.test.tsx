import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Results } from "../src/components/Results";

const RESULTS = { state: "ENDED", questions: [{ id: "q1", displayNumber: "1", winner: null, submissions: [] }] };

function stub(body: unknown) {
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(body), { status: 200 })));
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("results CSV link", () => {
  it("is offered to the teacher once the activity ended", async () => {
    stub(RESULTS);
    render(<Results activityId="a1" teacher />);
    const link = await screen.findByRole("link", { name: "下載結果 CSV" });
    expect(link).toHaveAttribute("href", "/api/teacher/activities/a1/results.csv");
  });

  it("is not shown to students or before the end", async () => {
    stub(RESULTS);
    render(<Results activityId="a1" />);
    await screen.findByText("逐題結果");
    expect(screen.queryByRole("link", { name: "下載結果 CSV" })).toBeNull();
    cleanup();
    stub({ ...RESULTS, state: "ACTIVE" });
    render(<Results activityId="a1" teacher />);
    await screen.findByText("逐題結果");
    expect(screen.queryByRole("link", { name: "下載結果 CSV" })).toBeNull();
  });
});
