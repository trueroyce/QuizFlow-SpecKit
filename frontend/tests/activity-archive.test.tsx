import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { TeacherPage } from "../src/pages/TeacherPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function stub(refuse = false) {
  const posts: string[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, init?: RequestInit) => {
      const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
      if (path === "/api/teacher/session") return reply({ authenticated: true });
      if (path === "/api/teacher/activities") {
        return reply({
          activities: [
            { id: "a1", activityCode: "AAA111", name: "舊的", state: "ENDED", archived: false },
            { id: "a2", activityCode: "BBB222", name: null, state: "ENDED", archived: true },
          ],
        });
      }
      if (init?.method === "POST" && /\/(archive|unarchive)$/.test(path)) {
        posts.push(path);
        if (refuse) return reply({ error: { code: "ACTIVITY_ACTIVE", message: "進行中的活動不能封存，請先結束活動。", retryable: false, correlationId: "x" } }, 409);
        return reply({ archived: path.endsWith("/archive") });
      }
      return reply({ error: { code: "RESOURCE_NOT_FOUND", message: "x", retryable: false, correlationId: "x" } }, 404);
    }),
  );
  return posts;
}

describe("archiving activities", () => {
  it("hides archived activities until asked, and archiving removes one from the list", async () => {
    const posts = stub();
    const user = userEvent.setup();
    render(<TeacherPage />);

    await user.click(await screen.findByRole("button", { name: "舊的・AAA111（ENDED）" }));
    expect(screen.queryByRole("button", { name: /BBB222/ })).toBeNull();
    await user.click(screen.getByRole("button", { name: "封存這個活動" }));
    expect(posts).toEqual(["/api/teacher/activities/a1/archive"]);
    expect(screen.queryByRole("button", { name: /AAA111/ })).toBeNull();
    expect(screen.getByText("沒有未封存的活動。")).toBeInTheDocument();

    await user.click(screen.getByLabelText("顯示已封存的活動（2）"));
    await user.click(screen.getByRole("button", { name: "BBB222（ENDED）（已封存）" }));
    await user.click(screen.getByRole("button", { name: "還原這個活動" }));
    expect(posts[1]).toBe("/api/teacher/activities/a2/unarchive");
    expect(screen.getByRole("button", { name: "BBB222（ENDED）" })).toBeInTheDocument();
    expect(screen.getByLabelText("顯示已封存的活動（1）")).toBeChecked();
  });

  it("shows the server's reason when a running activity cannot be archived", async () => {
    stub(true);
    const user = userEvent.setup();
    render(<TeacherPage />);

    await user.click(await screen.findByRole("button", { name: "舊的・AAA111（ENDED）" }));
    await user.click(screen.getByRole("button", { name: "封存這個活動" }));
    expect(await screen.findByText("進行中的活動不能封存，請先結束活動。")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "舊的・AAA111（ENDED）" })).toBeInTheDocument();
  });
});
