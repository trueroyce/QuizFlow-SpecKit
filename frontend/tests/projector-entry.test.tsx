// QF-B04 (T187): the teacher can open the projector screen in every phase, not only while setting up.
// The monitor header carries the link next to the end button; it opens a new tab for this activity.
import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ProjectorPage } from "../src/pages/ProjectorPage";
import { TeacherPage } from "../src/pages/TeacherPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const NOT_FOUND = { error: { code: "RESOURCE_NOT_FOUND", message: "找不到", retryable: false, correlationId: "x" } };

const MAPPING = {
  mappingVersionId: "m1", revision: 1, status: "CONFIRMED", sourceKind: "XLSX",
  sheets: [{ identity: "s1", name: "學習單", selected: true }], confirmSheetQualifier: false, warnings: { unsupportedObjects: [] },
  questions: [{ displayNumber: "1", worksheetIdentity: "s1", sheetName: "學習單", questionText: "題目", issues: [],
    parts: [{ label: "1", anchor: "F4", mergedRange: null, previewText: "", reason: "自動偵測", overwriteConfirmed: false }] }],
};

type Phase = "WAITING" | "ACTIVE" | "ENDED" | "AWAITING" | "PREPARING";

function snapshot(phase: Phase) {
  const state = phase === "AWAITING" || phase === "PREPARING" ? "ENDED" : phase;
  const mode = phase === "AWAITING" ? "CORRECTNESS" : "SPEED";
  return {
    state, mappingVersionId: "m1",
    groups: [{ id: "g1", name: "第 1 組", memberCount: 1 }],
    questions: [{ id: "q1", displayNumber: "1", sheetName: "學習單", submitCount: 0, submissions: [] }],
    round: {
      current: 1,
      preparing: phase === "PREPARING" ? 2 : null,
      rounds: [{ number: 1, state, mode, published: phase !== "AWAITING", sourceKind: "XLSX" }],
    },
  };
}

function stub(phase: Phase) {
  const calls: string[] = [];
  vi.stubGlobal("fetch", vi.fn(async (path: string, init?: RequestInit) => {
    const method = init?.method ?? "GET";
    calls.push(`${method} ${path}`);
    const reply = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status });
    if (path === "/api/teacher/session") return reply({ authenticated: true });
    if (path === "/api/teacher/activities") {
      return reply({ activities: [{ id: "a1", activityCode: "ABC123", name: "計概", state: snapshot(phase).state }] });
    }
    if (path === "/api/teacher/google/status") return reply({ connected: false, email: null, configured: false, unreadable: false, defaultRedirectUri: "x" });
    if (path.endsWith("/snapshot")) return reply(snapshot(phase));
    if (path.endsWith("/mapping")) return reply(MAPPING);
    if (path.endsWith("/join-info")) return reply({ activityCode: "ABC123", join: { path: "/?code=ABC123", url: null, lan: false }, groups: [{ id: "g1", name: "第 1 組", password: "FAKE0001" }] });
    if (path.includes("/results")) return reply({ state: "ENDED", summary: [], questions: [] });
    if (path.includes("/projection")) {
      return reply({ state: "ACTIVE", activityCode: "ABC123", joinUrl: null, groupCount: 1, groups: [{ name: "第 1 組", joined: true }], questions: [], awaitingPublication: false });
    }
    return reply(NOT_FOUND, 404);
  }));
  return calls;
}

async function openActivity(phase: Phase) {
  const calls = stub(phase);
  const user = userEvent.setup();
  const view = render(<TeacherPage />);
  await user.click(await screen.findByRole("button", { name: /ABC123/ }));
  const link = await screen.findByRole("link", { name: "開啟投影幕" });
  return { ...view, calls, link };
}

function expectOpensThisActivityInNewTab(link: HTMLElement) {
  expect(link).toHaveAttribute("target", "_blank");
  expect(link.getAttribute("rel")).toMatch(/noopener/);
  const url = new URL(link.getAttribute("href")!, window.location.origin);
  expect(url.pathname).toBe("/teacher/projector");
  expect(url.searchParams.get("activity")).toBe("a1");
}

describe("projector entry in every phase (QF-B04, T187)", () => {
  it("waiting: offered while setting up", async () => {
    const { link } = await openActivity("WAITING");
    expectOpensThisActivityInNewTab(link);
  });

  it("answering: in the monitor header next to the end button, outside the dark console", async () => {
    const { container, link } = await openActivity("ACTIVE");
    const head = container.querySelector(".signal-band.tv2-mon") as HTMLElement;
    expect(within(head).getByRole("link", { name: "開啟投影幕" })).toBe(link);
    expect(within(head).getByRole("button", { name: "結束活動" })).toBeInTheDocument();
    expect(link.closest(".tv2-console")).toBeNull();
    expect(screen.getAllByRole("link", { name: "開啟投影幕" })).toHaveLength(1);
    expectOpensThisActivityInNewTab(link);
  });

  it("ended: still in the monitor header", async () => {
    const { container, link } = await openActivity("ENDED");
    expect(container.querySelector(".signal-band.tv2-mon")!.contains(link)).toBe(true);
    expect(link.closest(".tv2-console")).toBeNull();
    expectOpensThisActivityInNewTab(link);
  });

  it("ended and awaiting publication (correctness mode): still offered", async () => {
    const { container, link } = await openActivity("AWAITING");
    expect(container.querySelector(".signal-band.tv2-mon")!.contains(link)).toBe(true);
    expectOpensThisActivityInNewTab(link);
  });

  it("preparing the next round: offered on the round notice", async () => {
    await openActivity("PREPARING");
    // The monitor shows first and hands over to the round notice once it reports the preparing round.
    const notice = await screen.findByRole("region", { name: "準備下一輪" });
    const link = within(notice).getByRole("link", { name: "開啟投影幕" });
    expect(screen.getAllByRole("link", { name: "開啟投影幕" })).toHaveLength(1);
    expectOpensThisActivityInNewTab(link);
  });

  it("the linked address opens the projector for that same activity", async () => {
    const { link, calls } = await openActivity("ACTIVE");
    const id = new URL(link.getAttribute("href")!, window.location.origin).searchParams.get("activity");
    cleanup();
    render(<ProjectorPage activityId={id} />);
    expect(await screen.findByText("作答中")).toBeInTheDocument();
    expect(calls).toContain("GET /api/teacher/activities/a1/projection");
    expect(screen.queryByText("FAKE0001")).toBeNull();
    expect(screen.queryAllByRole("button")).toHaveLength(0);
  });
});
