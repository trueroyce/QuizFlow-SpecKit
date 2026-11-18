// Feature 009 (bonus BF-05 correctness mode, BF-07 review): teacher judging/publishing and student waiting.
import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { MappingPreview } from "../src/components/MappingPreview";
import { Results } from "../src/components/Results";
import { Review } from "../src/components/Review";
import { StudentPage } from "../src/pages/StudentPage";

type Handler = (method: string, url: string, body: unknown) => [number, unknown] | undefined;

function stub(handler: Handler) {
  const calls: { method: string; url: string; body: unknown }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";
      const body = init?.body ? JSON.parse(init.body as string) : undefined;
      calls.push({ method, url: input, body });
      const reply = handler(method, input, body) ?? [404, { error: { code: "RESOURCE_NOT_FOUND", message: "找不到資源。", retryable: false, correlationId: "x" } }];
      return new Response(JSON.stringify(reply[1]), { status: reply[0] });
    }),
  );
  return calls;
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const MAPPING = {
  mappingVersionId: "m1", revision: 1, status: "CONFIRMED", sourceKind: "XLSX", mode: "SPEED",
  sheets: [{ identity: "0:s", name: "s", selected: true }], confirmSheetQualifier: false,
  warnings: { unsupportedObjects: [] }, questions: [],
};

describe("mode choice (009a)", () => {
  it("defaults to speed and sends the chosen mode", async () => {
    const calls = stub((method, url) => {
      if (url.endsWith("/mapping")) return [200, MAPPING];
      if (url.endsWith("/mode") && method === "PUT") return [200, { mode: "CORRECTNESS" }];
      return undefined;
    });
    const user = userEvent.setup();
    render(<MappingPreview activityId="a1" onStarted={() => undefined} />);
    const speed = await screen.findByRole("radio", { name: /速度模式/ });
    expect(speed).toBeChecked();
    await user.click(screen.getByRole("radio", { name: /正確性模式/ }));
    expect(calls.find((c) => c.method === "PUT")).toMatchObject({ url: "/api/teacher/activities/a1/mode", body: { mode: "CORRECTNESS" } });
    expect(await screen.findByRole("radio", { name: /正確性模式/ })).toBeChecked();
  });
});

const GROUPED = {
  state: "ENDED", mode: "CORRECTNESS", published: false,
  questions: [
    {
      id: "q1", displayNumber: "1", winner: null,
      parts: [
        { partId: "p1", label: "（1）", status: "WINNER", winner: { groupId: "g1", groupName: "第 1 組" } },
        { partId: "p2", label: "（2）", status: "UNDETERMINED", winner: null },
      ],
      submissions: [
        { groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, answers: [{ partId: "p1", label: "（1）", text: "CPU" }, { partId: "p2", label: "（2）", text: "錯的" }], verdicts: { p1: "CORRECT", p2: null } },
      ],
    },
  ],
  summary: [{ groupId: "g1", groupName: "第 1 組", submitted: 1, fastest: 1, wins: 1 }],
};

describe("judging and publishing (009b, 009c)", () => {
  it("shows per-part status, sends a verdict and publishes", async () => {
    const calls = stub((method, url) => {
      if (url.startsWith("/api/activities/a1/results")) return [200, GROUPED];
      if (url.endsWith("/judgments") && method === "PUT") return [200, GROUPED];
      if (url.endsWith("/publish") && method === "POST") return [409, { error: { code: "UNDETERMINED_PARTS", message: "還有小題未判定。", retryable: false, correlationId: "x", details: { undetermined: [{ displayNumber: "1", label: "（2）" }] } } }];
      return undefined;
    });
    const user = userEvent.setup();
    render(<Results activityId="a1" teacher />);
    expect(await screen.findByText("（1）勝出：第 1 組")).toBeInTheDocument();
    expect(screen.getByText("（2）未定：前面還有未判定的組")).toBeInTheDocument();
    const group = screen.getByRole("group", { name: "第 1 組 （2） 判定" });
    await user.click(within(group).getByRole("radio", { name: "錯" }));
    expect(calls.find((c) => c.method === "PUT")?.body).toEqual({ questionId: "q1", groupId: "g1", partId: "p2", verdict: "WRONG" });
    await user.click(screen.getByRole("button", { name: "公布結果" }));
    expect(await screen.findByText(/還有小題未判定/)).toHaveTextContent("第 1 題（2）");
  });

  it("locks the verdicts once published", async () => {
    stub((_m, url) => (url.startsWith("/api/activities/a1/results") ? [200, { ...GROUPED, published: true }] : undefined));
    render(<Results activityId="a1" teacher />);
    await screen.findByText("（1）勝出：第 1 組");
    expect(screen.queryByRole("button", { name: "公布結果" })).toBeNull();
    expect(screen.getAllByRole("radio").every((r) => (r as HTMLInputElement).disabled)).toBe(true);
    expect(screen.getByText(/已公布，判定已鎖定/)).toBeInTheDocument();
  });

  it("students see a waiting message before publication", async () => {
    stub((_m, url) => {
      if (url === "/api/member/session") return [200, { activityId: "a1", groupId: "g1", groupName: "第 1 組" }];
      if (url.endsWith("/self")) return [200, { state: "ENDED", awaitingPublication: true, ownGroup: { id: "g1", name: "第 1 組" }, questions: [], ownSubmissions: [] }];
      return undefined;
    });
    render(<StudentPage />);
    expect(await screen.findByText("等待教師公布結果")).toBeInTheDocument();
    expect(screen.queryByText("逐題結果")).toBeNull();
  });
});

describe("per-question review (009d)", () => {
  it("loads only when opened and shows a rate only for fully judged parts", async () => {
    const calls = stub((_m, url) =>
      url.startsWith("/api/teacher/activities/a1/review")
        ? [200, { mode: "CORRECTNESS", questions: [{ id: "q1", displayNumber: "1", submittedGroups: 5, notSubmittedGroups: 0, parts: [{ label: "1", correct: 1, wrong: 1, undetermined: 3, accuracy: null }] }, { id: "q2", displayNumber: "2", submittedGroups: 2, notSubmittedGroups: 3, parts: [{ label: "2", correct: 1, wrong: 1, undetermined: 0, accuracy: 0.5 }] }] }]
        : undefined,
    );
    const user = userEvent.setup();
    render(<Review activityId="a1" />);
    expect(calls).toHaveLength(0);
    await user.click(screen.getByText("按題回顧"));
    const table = await screen.findByRole("table", { name: "按題回顧" });
    expect(within(table).getAllByRole("row")[1]).toHaveTextContent("—");
    expect(table).toHaveTextContent("50%");
  });

  it("speed mode shows only submitted counts", async () => {
    stub((_m, url) => (url.startsWith("/api/teacher/activities/a1/review") ? [200, { mode: "SPEED", questions: [{ id: "q1", displayNumber: "1", submittedGroups: 1, notSubmittedGroups: 1 }] }] : undefined));
    const user = userEvent.setup();
    render(<Review activityId="a1" />);
    await user.click(screen.getByText("按題回顧"));
    const table = await screen.findByRole("table", { name: "按題回顧" });
    expect(table).not.toHaveTextContent("答對率");
  });
});
