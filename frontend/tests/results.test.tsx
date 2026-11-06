import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ExportPanel, Results } from "../src/components/Results";
import { StudentPage } from "../src/pages/StudentPage";

const RESULTS = {
  state: "ENDED",
  questions: [
    {
      id: "q1", displayNumber: "1", winner: { groupId: "g1", groupName: "第 1 組" },
      submissions: [
        { groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, answers: [{ partId: "p1", label: "1", text: "A 答案" }] },
        { groupId: "g2", groupName: "第 2 組", rank: 2, winner: false, answers: [{ partId: "p1", label: "1", text: "B 答案" }] },
      ],
    },
    { id: "q2", displayNumber: "2", winner: null, submissions: [] },
  ],
};

function stub(routes: Record<string, () => Response>) {
  const calls: { path: string; init?: RequestInit }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      calls.push({ path, init });
      const key = Object.keys(routes).find((k) => path.endsWith(k));
      return key ? routes[key]() : new Response("{}", { status: 404 });
    }),
  );
  return calls;
}

const json = (body: unknown, status = 200) => () => new Response(JSON.stringify(body), { status });

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("results", () => {
  it("[QF-M07-01] shows the fastest group and keeps later ranks", async () => {
    stub({ "/results": json(RESULTS) });
    render(<Results activityId="a1" />);
    expect(await screen.findByText("最快有效提交 第 1 組")).toBeInTheDocument();
    expect(screen.getByText("B 答案")).toBeInTheDocument();
    expect(screen.getByText("2")).toBeInTheDocument();
  });

  it("[QF-M07-03] says nobody answered instead of inventing a winner", async () => {
    stub({ "/results": json(RESULTS) });
    render(<Results activityId="a1" />);
    expect(await screen.findByText("無人有效提交")).toBeInTheDocument();
  });

  it("never calls the fastest answer correct", async () => {
    stub({ "/results": json(RESULTS) });
    render(<Results activityId="a1" />);
    await screen.findByText("最快有效提交 第 1 組");
    expect(screen.queryByText(/正確答案|答對/)).toBeNull();
  });

  it("[QF-M06-05] the student page switches to results when the activity ends and keeps unsent text", async () => {
    let state = "ACTIVE";
    stub({
      "/api/member/session": json({ activityId: "a1", groupId: "g1", groupName: "第 1 組" }),
      "/self": () =>
        new Response(
          JSON.stringify({
            state, ownGroup: { id: "g1", name: "第 1 組" }, mappingVersionId: "m1",
            questions: [{ id: "q2", displayNumber: "2", parts: [{ id: "p2", label: "2" }] }], ownSubmissions: [],
          }),
        ),
      "/results": json(RESULTS),
    });
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.click(await screen.findByRole("button", { name: "第 2 題" }));
    await user.type(screen.getByLabelText("答案"), "來不及送出");
    state = "ENDED";

    expect(await screen.findByText("活動已結束", {}, { timeout: 3000 })).toBeInTheDocument();
    expect(await screen.findByText("最快有效提交 第 1 組")).toBeInTheDocument();
    expect(screen.getByText(/未送出、不計入/)).toBeInTheDocument();
    expect(screen.getByText("來不及送出")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "送出答案" })).toBeNull();
  });
});

describe("export panel", () => {
  it("[QF-M07-04] offers the download only after the export is complete", async () => {
    const calls = stub({
      "/exports": json({ id: "e1", status: "COMPLETE", noWinners: false, unpreservedObjects: [], downloadPath: "/api/x/download" }, 201),
    });
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" />);

    expect(screen.queryByRole("link")).toBeNull();
    await user.click(screen.getByRole("button", { name: "產生完成版" }));

    expect(await screen.findByRole("link", { name: "下載完成版（.xlsx）" })).toHaveAttribute("href", "/api/x/download");
    expect(JSON.parse(calls[0].init!.body as string).kind).toBe("xlsx");
  });

  it("explains an export with no winners and lists lost objects", async () => {
    stub({
      "/exports": json({ id: "e1", status: "COMPLETE", noWinners: true, unpreservedObjects: ["圖片：a.png"], downloadPath: "/d" }, 201),
    });
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" />);
    await user.click(screen.getByRole("button", { name: "產生完成版" }));
    expect(await screen.findByText("本次沒有勝出答案，內容與原學習單相同。")).toBeInTheDocument();
    expect(screen.getByText("以下物件未保留：圖片：a.png")).toBeInTheDocument();
  });

  it("[QF-M02-10] a failed export shows the error and no file", async () => {
    stub({
      "/exports": json({ error: { code: "EXPORT_UNAVAILABLE", message: "完成版無法產生，原學習單未受影響。", retryable: true, correlationId: "x" } }, 503),
    });
    const user = userEvent.setup();
    render(<ExportPanel activityId="a1" />);
    await user.click(screen.getByRole("button", { name: "產生完成版" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("完成版無法產生");
    expect(screen.queryByRole("link")).toBeNull();
  });
});
