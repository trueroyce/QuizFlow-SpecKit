import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { StudentPage } from "../src/pages/StudentPage";
import { TeacherPage } from "../src/pages/TeacherPage";

type Route = [string, string, number, unknown];

function stubApi(routes: Route[]) {
  const calls: { method: string; path: string; body: unknown }[] = [];
  const fetchMock = vi.fn(async (input: string, init?: RequestInit) => {
    const method = init?.method ?? "GET";
    const path = input.split("?")[0];
    calls.push({ method, path, body: init?.body ? JSON.parse(init.body as string) : undefined });
    const route = routes.find(([m, p]) => m === method && p === path);
    if (!route) {
      return new Response(JSON.stringify({ error: { code: "SESSION_REQUIRED", message: "請先登入或加入活動。", retryable: false, correlationId: "x" } }), { status: 401 });
    }
    return new Response(JSON.stringify(route[3]), { status: route[2] });
  });
  vi.stubGlobal("fetch", fetchMock);
  return calls;
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const OPTIONS = { state: "WAITING", groups: [{ id: "g1", name: "第 1 組" }, { id: "g2", name: "第 2 組" }] };

describe("student join", () => {
  it("looks up groups from the activity code, then joins with the password", async () => {
    const calls = stubApi([
      ["GET", "/api/join-options", 200, OPTIONS],
      ["POST", "/api/member/session", 201, { activityCode: "x", activityId: "a1", groupId: "g2" }],
    ]);
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.type(await screen.findByLabelText("活動碼"), "abc234");
    await user.click(screen.getByRole("button", { name: "下一步" }));
    await user.selectOptions(await screen.findByLabelText("組別"), "g2");
    await user.type(screen.getByLabelText("組別密碼"), "PASSWORD2345");
    await user.click(screen.getByRole("button", { name: "加入活動" }));

    const post = calls.find((c) => c.method === "POST");
    expect(post?.body).toEqual({ activityCode: "abc234", groupId: "g2", groupPassword: "PASSWORD2345" });
  });

  it("shows the server message when the password is wrong and stays on the form", async () => {
    stubApi([
      ["GET", "/api/join-options", 200, OPTIONS],
      ["POST", "/api/member/session", 401, { error: { code: "JOIN_INVALID", message: "活動或組別資訊不正確。", retryable: false, correlationId: "x" } }],
    ]);
    const user = userEvent.setup();
    render(<StudentPage />);

    await user.type(await screen.findByLabelText("活動碼"), "ABC234");
    await user.click(screen.getByRole("button", { name: "下一步" }));
    await user.type(await screen.findByLabelText("組別密碼"), "WRONG");
    await user.click(screen.getByRole("button", { name: "加入活動" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("活動或組別資訊不正確。");
    expect(screen.getByLabelText("組別密碼")).toBeInTheDocument();
  });

  it("shows only the waiting screen and own group before the activity starts", async () => {
    stubApi([
      ["GET", "/api/member/session", 200, { activityId: "a1", groupId: "g1", groupName: "第 1 組" }],
      ["GET", "/api/activities/a1/self", 200, { state: "WAITING", ownGroup: { id: "g1", name: "第 1 組" } }],
    ]);
    render(<StudentPage />);

    expect(await screen.findByText(/等待教師開始/)).toBeInTheDocument();
    expect(screen.getByText(/第 1 組/)).toBeInTheDocument();
  });
});

describe("teacher start", () => {
  it("logs in, creates an activity and shows the join information", async () => {
    const calls = stubApi([
      ["POST", "/api/teacher/session", 200, { authenticated: true }],
      ["GET", "/api/teacher/activities", 200, { activities: [] }],
      ["POST", "/api/teacher/activities", 201, { id: "a1", activityCode: "ABC234", state: "WAITING", groups: [] }],
      ["GET", "/api/teacher/activities/a1/join-info", 200, { activityCode: "ABC234", groups: [{ id: "g1", name: "第 1 組", password: "PASSWORD2345" }] }],
      ["GET", "/api/activities/a1/self", 200, { state: "WAITING" }],
    ]);
    const user = userEvent.setup();
    render(<TeacherPage />);

    await user.type(await screen.findByLabelText("教師密碼"), "secret");
    await user.click(screen.getByRole("button", { name: "登入" }));
    const count = await screen.findByLabelText("組數");
    await user.clear(count);
    await user.type(count, "3");
    await user.click(screen.getByRole("button", { name: "建立活動" }));

    expect(await screen.findByText("ABC234")).toBeInTheDocument();
    expect(await screen.findByText("PASSWORD2345")).toBeInTheDocument();
    expect(calls.find((c) => c.path === "/api/teacher/activities" && c.method === "POST")?.body).toEqual({ groupCount: 3 });
  });
});
