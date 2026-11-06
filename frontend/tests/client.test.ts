import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiRequestError, request } from "../src/api/client";

function respond(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

afterEach(() => vi.unstubAllGlobals());

describe("api client", () => {
  it("sends the CSRF header and same-origin credentials on state changes", async () => {
    const fetchMock = vi.fn().mockResolvedValue(respond(200, { ok: true }));
    vi.stubGlobal("fetch", fetchMock);

    await request("/api/teacher/session", { method: "POST", json: { password: "x" } });

    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("/api/teacher/session");
    expect(init.credentials).toBe("same-origin");
    expect(init.headers["X-QuizFlow-CSRF"]).toBe("1");
    expect(init.headers["Content-Type"]).toBe("application/json");
  });

  it("does not send the CSRF header on reads", async () => {
    const fetchMock = vi.fn().mockResolvedValue(respond(200, { status: "ok" }));
    vi.stubGlobal("fetch", fetchMock);

    await request("/api/health");

    expect(fetchMock.mock.calls[0][1].headers["X-QuizFlow-CSRF"]).toBeUndefined();
  });

  it("exposes the error contract fields", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        respond(409, {
          error: { code: "ALREADY_SUBMITTED", message: "此題本組已提交。", retryable: false, correlationId: "abc" },
        }),
      ),
    );

    const error = await request<never>("/api/x", { method: "POST", json: {} }).catch((e: ApiRequestError) => e);

    expect(error).toBeInstanceOf(ApiRequestError);
    expect(error.status).toBe(409);
    expect(error.code).toBe("ALREADY_SUBMITTED");
    expect(error.correlationId).toBe("abc");
  });

  it("reports an unknown outcome when the network fails, never a confirmed result", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("network down")));

    const error = await request<never>("/api/x", { method: "POST", json: {} }).catch((e: ApiRequestError) => e);

    expect(error).toBeInstanceOf(ApiRequestError);
    expect(error.code).toBe("NETWORK_UNKNOWN");
    expect(error.retryable).toBe(true);
  });
});
