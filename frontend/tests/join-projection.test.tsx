// Feature 005: join link / QR (BF-03) and the projector page (BF-04).
import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { JoinLink } from "../src/components/JoinLink";
import { ProjectorPage } from "../src/pages/ProjectorPage";
import { StudentPage } from "../src/pages/StudentPage";

type Route = [string, string, number, unknown];

function stubApi(routes: Route[]) {
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";
      const path = input.split("?")[0];
      const route = routes.find(([m, p]) => m === method && p === path);
      if (!route) {
        return new Response(JSON.stringify({ error: { code: "SESSION_REQUIRED", message: "請先登入或加入活動。", retryable: false, correlationId: "x" } }), { status: 401 });
      }
      return new Response(JSON.stringify(route[3]), { status: route[2] });
    }),
  );
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  window.history.replaceState(null, "", "/");
});

describe("join link (BF-03)", () => {
  it("selects the URL and offers manual copy when clipboard is unavailable", async () => {
    const user = userEvent.setup();
    vi.spyOn(navigator.clipboard, "writeText").mockRejectedValueOnce(new Error("not available"));
    render(<JoinLink activityCode="ABC234" join={{ path: "/?code=ABC234", url: "http://192.168.1.5:8000/?code=ABC234", lan: true }} />);
    await user.click(screen.getByRole("button", { name: "複製連結" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Ctrl+C");
    expect(screen.getByRole("textbox", { name: "加入連結" })).toHaveFocus();
    vi.restoreAllMocks();
  });

  it("shows only a copyable local link and no QR when there is no LAN address", async () => {
    render(<JoinLink activityCode="ABC234" join={{ path: "/?code=ABC234", url: null, lan: false }} />);
    expect(await screen.findByText(/手機無法使用/)).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: "加入連結" })).toHaveValue(`${window.location.origin}/?code=ABC234`);
    expect(screen.queryByRole("img", { name: /QR/ })).toBeNull();
  });

  it("shows a QR code of the same link when a LAN address exists", async () => {
    render(<JoinLink activityCode="ABC234" join={{ path: "/?code=ABC234", url: "http://192.168.1.5:8000/?code=ABC234", lan: true }} />);
    const image = await screen.findByRole("img", { name: /QR/ });
    expect(image.getAttribute("src")).toMatch(/^data:image\/svg\+xml/);
    expect(screen.getByRole("textbox", { name: "加入連結" })).toHaveValue("http://192.168.1.5:8000/?code=ABC234");
    expect(screen.queryByText(/手機無法使用/)).toBeNull();
  });
});

describe("student page prefill (BF-03)", () => {
  it("fills the activity code from ?code= and still asks for the group password", async () => {
    window.history.replaceState(null, "", "/?code=abc234");
    stubApi([]);
    render(<StudentPage />);
    expect(await screen.findByLabelText("活動碼")).toHaveValue("abc234");
    expect(screen.queryByLabelText("組別密碼")).toBeNull();
  });
});

const GROUPS = [{ name: "第 1 組", joined: true }, { name: "第 2 組", joined: false }];

function projection(state: string, extra: object = {}) {
  return { state, activityCode: "ABC234", joinUrl: "http://192.168.1.5:8000/?code=ABC234", groupCount: 2, groups: GROUPS, questions: [], awaitingPublication: false, ...extra };
}

describe("projector page (BF-04)", () => {
  it("waiting: code, steps and QR, no buttons", async () => {
    stubApi([["GET", "/api/teacher/activities/a1/projection", 200, projection("WAITING")]]);
    render(<ProjectorPage activityId="a1" />);
    expect(await screen.findByText("ABC234")).toBeInTheDocument();
    expect(screen.getByText(/輸入組別密碼/)).toBeInTheDocument();
    expect(await screen.findByRole("img", { name: /QR/ })).toBeInTheDocument();
    expect(screen.queryAllByRole("button")).toHaveLength(0);
  });

  it("active: per-question submitted counts only", async () => {
    stubApi([
      ["GET", "/api/teacher/activities/a1/projection", 200, projection("ACTIVE", { questions: [{ displayNumber: "1", submittedGroups: 2 }, { displayNumber: "2", submittedGroups: 0 }] })],
    ]);
    render(<ProjectorPage activityId="a1" />);
    expect(await screen.findByText("作答中")).toBeInTheDocument();
    expect(screen.getByText("第 1 題")).toBeInTheDocument();
    expect(screen.getByText("2／2 組已提交")).toBeInTheDocument();
    expect(screen.getByText("0／2 組已提交")).toBeInTheDocument();
    expect(screen.queryAllByRole("button")).toHaveLength(0);
  });

  it("ended: says ended, no winners; awaiting publication says so", async () => {
    stubApi([["GET", "/api/teacher/activities/a1/projection", 200, projection("ENDED")]]);
    render(<ProjectorPage activityId="a1" />);
    expect(await screen.findByText("活動已結束")).toBeInTheDocument();
    expect(screen.queryByText(/最快/)).toBeNull();
    cleanup();
    vi.unstubAllGlobals();
    stubApi([["GET", "/api/teacher/activities/a1/projection", 200, projection("ENDED", { awaitingPublication: true })]]);
    render(<ProjectorPage activityId="a1" />);
    expect(await screen.findByText("等待公布")).toBeInTheDocument();
  });
});
