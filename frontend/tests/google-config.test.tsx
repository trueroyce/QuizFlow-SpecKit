import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { GoogleAccountPanel } from "../src/pages/TeacherPage";

type Reply = [number, unknown];

function stub(handler: (path: string, init?: RequestInit) => Reply) {
  const calls: { method: string; path: string; body: Record<string, string> | null }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      calls.push({ method: init?.method ?? "GET", path, body: typeof init?.body === "string" ? JSON.parse(init.body) : null });
      const [status, body] = handler(path, init);
      return status === 204 ? new Response(null, { status }) : new Response(JSON.stringify(body), { status });
    }),
  );
  return calls;
}

const NOT_SET = {
  connected: false, email: null, configured: false, pickerConfigured: false, source: null,
  unreadable: false, redirectUri: null, defaultRedirectUri: "http://127.0.0.1:8000/api/teacher/google/callback",
};
const WEB = { ...NOT_SET, configured: true, pickerConfigured: true, source: "web", redirectUri: NOT_SET.defaultRedirectUri };

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("Google settings on the teacher page", () => {
  it("sends the form once, hides the secret, and clears every field afterwards", async () => {
    let saved = false;
    const calls = stub((path, init) => {
      if (path.endsWith("/config") && init?.method === "POST") {
        saved = true;
        return [200, WEB];
      }
      return [200, saved ? WEB : NOT_SET];
    });
    const user = userEvent.setup();
    render(<GoogleAccountPanel onReady={() => undefined} />);

    const secret = await screen.findByLabelText("用戶端密鑰");
    expect(secret).toHaveAttribute("type", "password");
    expect(screen.getByLabelText("Picker API 金鑰（選填）")).toHaveAttribute("type", "password");
    expect(screen.getByText(NOT_SET.defaultRedirectUri)).toBeInTheDocument();

    await user.type(screen.getByLabelText("用戶端 ID"), "abc.apps.googleusercontent.com");
    await user.type(secret, "s3cret");
    await user.type(screen.getByLabelText("專案編號（選填，數字）"), "123");
    await user.click(screen.getByRole("button", { name: "儲存 Google 設定" }));

    expect(await screen.findByText(/網頁設定/)).toBeInTheDocument();
    const post = calls.find((c) => c.method === "POST");
    expect(post?.body).toMatchObject({ clientId: "abc.apps.googleusercontent.com", clientSecret: "s3cret", projectNumber: "123" });
    expect(screen.queryByLabelText("用戶端密鑰")).toBeNull();
    expect(document.body.textContent).not.toContain("s3cret");
    expect(screen.getByRole("button", { name: "連結 Google 帳號" })).toBeInTheDocument();
  });

  it("clears the fields even when the server rejects the input", async () => {
    stub((path, init) =>
      path.endsWith("/config") && init?.method === "POST"
        ? [422, { error: { code: "INVALID_REQUEST", message: "用戶端 ID 格式不正確。", retryable: false, correlationId: "x" } }]
        : [200, NOT_SET],
    );
    const user = userEvent.setup();
    render(<GoogleAccountPanel onReady={() => undefined} />);
    await user.type(await screen.findByLabelText("用戶端 ID"), "wrong");
    await user.type(screen.getByLabelText("用戶端密鑰"), "s3cret");
    await user.click(screen.getByRole("button", { name: "儲存 Google 設定" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("用戶端 ID 格式不正確");
    expect(screen.getByLabelText("用戶端密鑰")).toHaveValue("");
  });

  it("offers clearing only for settings typed on the page", async () => {
    let current: unknown = WEB;
    const calls = stub((path, init) => {
      if (path.endsWith("/config") && init?.method === "DELETE") {
        current = NOT_SET;
        return [204, null];
      }
      return [200, current];
    });
    const user = userEvent.setup();
    render(<GoogleAccountPanel onReady={() => undefined} />);
    await user.click(await screen.findByRole("button", { name: "清除設定" }));
    expect(await screen.findByLabelText("用戶端 ID")).toBeInTheDocument();
    expect(calls.some((c) => c.method === "DELETE" && c.path === "/api/teacher/google/config")).toBe(true);
  });

  it("shows the environment as the source and no clear button", async () => {
    stub(() => [200, { ...WEB, source: "environment" }]);
    render(<GoogleAccountPanel onReady={() => undefined} />);
    expect(await screen.findByText(/環境變數/)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "清除設定" })).toBeNull();
    expect(screen.queryByLabelText("用戶端 ID")).toBeNull();
  });
});
