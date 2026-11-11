import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { TeacherPage } from "../src/pages/TeacherPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("activity name", () => {
  it("is sent when typed and shown in the activity list", async () => {
    const posts: unknown[] = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (path: string, init?: RequestInit) => {
        const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
        if (path === "/api/teacher/session") return reply({ authenticated: true });
        if (path === "/api/teacher/activities" && init?.method === "POST") {
          posts.push(JSON.parse(String(init.body)));
          return reply({ id: "a1", activityCode: "ABC123", name: "第 3 週", state: "WAITING", groups: [] }, 201);
        }
        if (path === "/api/teacher/activities") return reply({ activities: [] });
        return reply({ error: { code: "RESOURCE_NOT_FOUND", message: "x", retryable: false, correlationId: "x" } }, 404);
      }),
    );
    const user = userEvent.setup();
    render(<TeacherPage />);
    await user.type(await screen.findByLabelText("活動名稱（選填）"), "  第 3 週 ");
    await user.click(screen.getByRole("button", { name: "建立活動" }));
    expect(await screen.findByRole("button", { name: "第 3 週・ABC123（WAITING）" })).toBeInTheDocument();
    expect(posts).toEqual([{ groupCount: 2, name: "第 3 週" }]);
    expect(screen.getByLabelText("活動名稱（選填）")).toHaveValue("");
  });
});
