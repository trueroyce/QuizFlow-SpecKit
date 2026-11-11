import { act, cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Monitor } from "../src/components/Monitor";
import { StudentPage } from "../src/pages/StudentPage";
import { RequestSequence, isStale, nextDelay } from "../src/state/sync";

const SESSION = { activityId: "a1", groupId: "g1", groupName: "第 1 組" };
const QUESTIONS = [
  { id: "q1", displayNumber: "1", parts: [{ id: "p1", label: "1" }] },
  { id: "q2", displayNumber: "2", parts: [{ id: "p2", label: "2" }] },
];

function active(ownSubmissions: unknown[] = []) {
  return { state: "ACTIVE", ownGroup: { id: "g1", name: "第 1 組" }, mappingVersionId: "m1", questions: QUESTIONS, ownSubmissions };
}

function own(text: string, requestId = "other") {
  return { questionId: "q1", status: "accepted", receiptId: "s1", requestId, answers: [{ partId: "p1", text }] };
}

function apiError(code: string, message: string, status = 409) {
  return new Response(JSON.stringify({ error: { code, message, retryable: false, correlationId: "x" } }), { status });
}

function student(self: () => unknown, post?: (body: { requestId: string }) => Response | Promise<Response>) {
  const posts: { requestId: string; answers: unknown[]; mappingVersionId: string }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      if (path === "/api/member/session") return new Response(JSON.stringify(SESSION));
      if (path.endsWith("/self")) return new Response(JSON.stringify(self()));
      if (path.endsWith("/submissions")) {
        const body = JSON.parse(init!.body as string);
        posts.push(body);
        return post ? post(body) : new Response(JSON.stringify({ status: "accepted" }), { status: 201 });
      }
      return apiError("RESOURCE_NOT_FOUND", "找不到", 404);
    }),
  );
  return posts;
}

async function openQuestion(user: ReturnType<typeof userEvent.setup>, number: string) {
  await user.click(await screen.findByRole("button", { name: new RegExp(`^第 ${number} 題`) }));
  return screen.getByLabelText("答案");
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("leaving an activity", () => {
  function deletes() {
    return vi.mocked(fetch).mock.calls.filter(([path, init]) => path === "/api/member/session" && init?.method === "DELETE");
  }

  it("after the activity ended, the student can leave and gets the join form for another activity", async () => {
    student(() => ({ state: "ENDED", ownGroup: { id: "g1", name: "第 1 組" } }));
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.click(await screen.findByRole("button", { name: "加入其他活動" }));
    expect(await screen.findByLabelText("活動碼")).toBeInTheDocument();
    expect(deletes()).toHaveLength(1);
  });

  it("during the activity, leaving asks first and can be cancelled", async () => {
    student(() => active());
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.click(await screen.findByRole("button", { name: "離開這個活動" }));
    await user.click(screen.getByRole("button", { name: "取消" }));
    expect(deletes()).toHaveLength(0);
    await user.click(screen.getByRole("button", { name: "離開這個活動" }));
    await user.click(screen.getByRole("button", { name: "確認離開" }));
    expect(await screen.findByLabelText("活動碼")).toBeInTheDocument();
    expect(deletes()).toHaveLength(1);
  });
});

describe("student answering", () => {
  it("[QF-M03-03] a group question needs every part and is sent as one submission", async () => {
    const grouped = [{ id: "q1", displayNumber: "1", parts: [{ id: "p1", label: "（1）" }, { id: "p2", label: "（2）" }] }];
    const posts = student(() => ({ ...active(), questions: grouped }));
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.click(await screen.findByRole("button", { name: "第 1 題" }));
    await user.type(screen.getByLabelText("小題 （1） 的答案"), "CPU");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    expect(posts).toHaveLength(0);
    expect(screen.getByRole("alert")).toHaveTextContent("每個小題都要填寫");

    await user.type(screen.getByLabelText("小題 （2） 的答案"), "作業系統");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    expect(posts).toHaveLength(1);
    expect(posts[0].answers).toEqual([{ partId: "p1", text: "CPU" }, { partId: "p2", text: "作業系統" }]);
  });

  it("[QF-M03-03] an accepted group answer is shown part by part", async () => {
    const grouped = [{ id: "q1", displayNumber: "1", parts: [{ id: "p1", label: "（1）" }, { id: "p2", label: "（2）" }] }];
    const accepted = { questionId: "q1", status: "accepted", receiptId: "s1", requestId: "other", answers: [{ partId: "p1", text: "CPU" }, { partId: "p2", text: "作業系統" }] };
    student(() => ({ ...active([accepted]), questions: grouped }));
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.click(await screen.findByRole("button", { name: "第 1 題（已提交）" }));
    expect(screen.getByText(/（1） CPU/)).toBeInTheDocument();
    expect(screen.getByText(/（2） 作業系統/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "送出答案" })).toBeNull();
  });

  it("[QF-M06-02] lists all question numbers and marks the submitted one read-only", async () => {
    student(() => active([own("本組答案")]));
    const user = userEvent.setup();
    render(<StudentPage />);

    expect(await screen.findByRole("button", { name: "第 1 題（已提交）" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "第 2 題" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "第 1 題（已提交）" }));
    expect(screen.getByText("本組答案")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "送出答案" })).toBeNull();
    await openQuestion(user, "2");
    expect(screen.getByRole("button", { name: "送出答案" })).toBeEnabled();
  });

  it("[QF-M06-03] sends in one click and Enter only adds a new line", async () => {
    const posts = student(() => active());
    const user = userEvent.setup();
    render(<StudentPage />);

    const box = await openQuestion(user, "1");
    await user.type(box, "第一行{Enter}第二行");
    expect(posts).toHaveLength(0);
    await user.click(screen.getByRole("button", { name: "送出答案" }));

    expect(posts).toHaveLength(1);
    expect(posts[0].answers).toEqual([{ partId: "p1", text: "第一行\n第二行" }]);
    expect(posts[0].mappingVersionId).toBe("m1");
  });

  it("[QF-M06-03] disables the button while sending", async () => {
    let finish: (value: Response) => void = () => undefined;
    student(() => active(), () => new Promise((resolve) => (finish = resolve)));
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.type(await openQuestion(user, "1"), "答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    expect(screen.getByRole("button", { name: "傳送中…" })).toBeDisabled();
    await act(async () => finish(new Response(JSON.stringify({ status: "accepted" }), { status: 201 })));
  });

  it.each([
    ["ALREADY_SUBMITTED", "本組已提交這題，不能覆寫。"],
    ["NOT_STARTED", "活動尚未開始。"],
    ["ACTIVITY_ENDED", "活動已結束，無法提交。"],
    ["INCOMPLETE_ANSWER", "答案不能空白。"],
  ])("[QF-M06-03] shows a distinct message for %s and never claims success", async (code, message) => {
    student(() => active(), () => apiError(code, message, code === "INCOMPLETE_ANSWER" ? 422 : 409));
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.type(await openQuestion(user, "1"), "答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(message);
    expect(screen.queryByText("已成功提交")).toBeNull();
  });

  it("[QF-M04-03] a network failure shows an unknown result, not success", async () => {
    student(() => active(), () => Promise.reject(new TypeError("offline")));
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.type(await openQuestion(user, "1"), "答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("結果未知");
    expect(screen.queryByText("已成功提交")).toBeNull();
    expect(screen.getByLabelText("答案")).toHaveValue("答案");
  });

  it("[QF-M04-04] after a lost reply the same request is retried, and the server record decides", async () => {
    let accepted = false;
    const posts = student(
      () => active(accepted ? [own("答案", posts[0]?.requestId)] : []),
      () => {
        if (posts.length === 1) return Promise.reject(new TypeError("reply lost"));
        accepted = true;
        return new Response(JSON.stringify({ status: "accepted" }), { status: 200 });
      },
    );
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.type(await openQuestion(user, "1"), "答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    await screen.findByRole("alert");
    await user.click(screen.getByRole("button", { name: "送出答案" }));

    expect(posts).toHaveLength(2);
    expect(posts[1].requestId).toBe(posts[0].requestId);
  });

  it("[QF-M04-04] a changed answer after a lost reply uses a new request", async () => {
    const posts = student(() => active(), () => Promise.reject(new TypeError("reply lost")));
    const user = userEvent.setup();
    render(<StudentPage />);

    const box = await openQuestion(user, "1");
    await user.type(box, "答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    await screen.findByRole("alert");
    await user.type(screen.getByLabelText("答案"), "改");
    await user.click(screen.getByRole("button", { name: "送出答案" }));

    expect(posts[1].requestId).not.toBe(posts[0].requestId);
  });

  it("[QF-M04-02] teammate submitting makes the question read-only and keeps my draft to copy", async () => {
    let submissions: unknown[] = [];
    student(() => active(submissions));
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.type(await openQuestion(user, "1"), "我打到一半");
    submissions = [own("組員的答案")];

    expect(await screen.findByText("組員已送出", {}, { timeout: 3000 })).toBeInTheDocument();
    expect(screen.getByText("組員的答案")).toBeInTheDocument();
    expect(screen.getByText("我打到一半")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "送出答案" })).toBeNull();
    expect(screen.queryByLabelText("答案")).toBeNull();
  });

  it("[QF-M06-03] my own accepted answer stays labelled as mine after switching questions", async () => {
    let submissions: unknown[] = [];
    const posts = student(
      () => active(submissions),
      (body) => {
        submissions = [own("答案", body.requestId)];
        return new Response(JSON.stringify({ status: "accepted" }), { status: 201 });
      },
    );
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.type(await openQuestion(user, "1"), "答案");
    await user.click(screen.getByRole("button", { name: "送出答案" }));
    expect(await screen.findByText("已成功提交")).toBeInTheDocument();
    await openQuestion(user, "2");
    await user.click(screen.getByRole("button", { name: "第 1 題（已提交）" }));
    expect(screen.getByText("已成功提交")).toBeInTheDocument();
    expect(posts).toHaveLength(1);
  });

  it("[QF-M06-04] shows no ranks or other groups during the activity", async () => {
    student(() => active([own("本組答案")]));
    render(<StudentPage />);
    await screen.findByRole("button", { name: "第 1 題（已提交）" });
    expect(screen.queryByText(/名次|順位|第 2 組/)).toBeNull();
  });
});

describe("sync rules", () => {
  it("[QF-M04-03] marks the state unknown after 3 seconds without a success", () => {
    expect(isStale(null, 1000)).toBe(true);
    expect(isStale(1000, 4000)).toBe(false);
    expect(isStale(1000, 4001)).toBe(true);
  });

  it("backs off 1, 2, 4, 8 seconds", () => {
    expect([0, 1, 2, 3, 4, 9].map(nextDelay)).toEqual([1000, 1000, 2000, 4000, 8000, 8000]);
  });

  it("[QF-M04-05] a slow old reply cannot overwrite a newer one", () => {
    const sequence = new RequestSequence();
    const older = sequence.begin();
    const newer = sequence.begin();
    expect(sequence.accept(newer)).toBe(true);
    expect(sequence.accept(older)).toBe(false);
  });
});

function snapshot(state = "ACTIVE") {
  return {
    state,
    mappingVersionId: "m1",
    groups: [{ id: "g1", name: "第 1 組", memberCount: 2 }, { id: "g2", name: "第 2 組", memberCount: 1 }],
    questions: [
      {
        id: "q1", displayNumber: "1", sheetName: "學習單", parts: [], submitCount: 2,
        submissions: [
          { groupId: "g1", groupName: "第 1 組", rank: 1, winner: true, acceptedEventSeq: 1, answers: [{ partId: "p", label: "1", text: "A 答案" }] },
          { groupId: "g2", groupName: "第 2 組", rank: 2, winner: false, acceptedEventSeq: 2, answers: [{ partId: "p", label: "1", text: "B 答案" }] },
        ],
      },
      { id: "q2", displayNumber: "2", sheetName: "學習單", parts: [], submitCount: 0, submissions: [] },
    ],
  };
}

function teacherApi(ended = { current: false }) {
  const posts: { path: string; body: unknown }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      if (init?.method === "POST") {
        posts.push({ path, body: JSON.parse(init.body as string) });
        ended.current = true;
        return new Response(JSON.stringify({ state: "ENDED" }));
      }
      return new Response(JSON.stringify(snapshot(ended.current ? "ENDED" : "ACTIVE")));
    }),
  );
  return posts;
}

describe("teacher monitor", () => {
  it("[QF-M05-03] shows answers, counts and ranks for every group", async () => {
    teacherApi();
    render(<Monitor activityId="a1" onResults={() => null} />);
    const row = (await screen.findByText("A 答案")).closest("tr")!;
    expect(within(row).getByText("第 1 組")).toBeInTheDocument();
    expect(within(row).getByText("1")).toBeInTheDocument();
    expect(screen.getByText("B 答案")).toBeInTheDocument();
    expect(screen.getByText("第 1 題：2 組已提交")).toBeInTheDocument();
    expect(screen.getByText("第 2 題：0 組已提交")).toBeInTheDocument();
  });

  it("[QF-M05-02] shows the phase, connection and last update", async () => {
    teacherApi();
    render(<Monitor activityId="a1" onResults={() => null} />);
    expect(await screen.findByText(/活動階段：進行中/)).toBeInTheDocument();
    expect(screen.getByText(/連線：正常/)).toBeInTheDocument();
    expect(screen.getByText(/最後更新：/)).toBeInTheDocument();
  });

  it("[QF-M05-04] cancelling keeps the activity going; the dialog counts and warns", async () => {
    const posts = teacherApi();
    const user = userEvent.setup();
    render(<Monitor activityId="a1" onResults={() => null} />);

    await user.click(await screen.findByRole("button", { name: "結束活動" }));
    const dialog = screen.getByRole("alertdialog");
    expect(dialog).toHaveTextContent("已有提交的題目 1 題／共 2 題");
    expect(dialog).toHaveTextContent("不可復原");
    await user.click(within(dialog).getByRole("button", { name: "取消" }));

    expect(posts).toHaveLength(0);
    expect(screen.queryByRole("alertdialog")).toBeNull();
  });

  it("[QF-M05-04] confirming ends the activity", async () => {
    const posts = teacherApi();
    const user = userEvent.setup();
    render(<Monitor activityId="a1" onResults={() => <p>結果區</p>} />);

    await user.click(await screen.findByRole("button", { name: "結束活動" }));
    await user.click(screen.getByRole("button", { name: "確認結束" }));

    expect(posts[0]).toEqual({ path: "/api/teacher/activities/a1/end", body: { confirmed: true } });
    expect(await screen.findByText("結果區")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "結束活動" })).toBeNull();
  });
});
