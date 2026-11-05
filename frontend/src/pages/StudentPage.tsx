import { FormEvent, useCallback, useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { usePolling } from "../state/sync";

interface MemberSession {
  activityId: string;
  groupId: string;
  groupName: string;
}

interface JoinOptions {
  state: string;
  groups: { id: string; name: string }[];
}

export interface MemberSnapshot {
  state: "WAITING" | "ACTIVE" | "ENDED";
  ownGroup: { id: string; name: string };
}

export function StudentPage() {
  const [session, setSession] = useState<MemberSession | null>(null);
  const [loading, setLoading] = useState(true);

  const loadSession = useCallback(async () => {
    try {
      setSession(await request<MemberSession>("/api/member/session"));
    } catch {
      setSession(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSession();
  }, [loadSession]);

  if (loading) return <main className="student"><p>載入中…</p></main>;
  if (!session) return <JoinForm onJoined={loadSession} />;
  return <StudentRoom session={session} onExpired={() => setSession(null)} />;
}

function JoinForm({ onJoined }: { onJoined: () => void }) {
  const [code, setCode] = useState("");
  const [options, setOptions] = useState<JoinOptions | null>(null);
  const [groupId, setGroupId] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function lookUp(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const found = await request<JoinOptions>(`/api/join-options?activityCode=${encodeURIComponent(code)}`);
      setOptions(found);
      setGroupId(found.groups[0]?.id ?? "");
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    } finally {
      setBusy(false);
    }
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await request("/api/member/session", {
        method: "POST",
        json: { activityCode: code, groupId, groupPassword: password },
      });
      onJoined();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="student">
      <h1>QuizFlow 搶答</h1>
      {!options ? (
        <form onSubmit={lookUp} className="card">
          <label>
            活動碼
            <input value={code} onChange={(e) => setCode(e.target.value)} autoCapitalize="characters" autoComplete="off" required />
          </label>
          <button type="submit" disabled={busy}>下一步</button>
        </form>
      ) : (
        <form onSubmit={submit} className="card">
          <label>
            組別
            <select value={groupId} onChange={(e) => setGroupId(e.target.value)}>
              {options.groups.map((group) => (
                <option key={group.id} value={group.id}>{group.name}</option>
              ))}
            </select>
          </label>
          <label>
            組別密碼
            <input value={password} onChange={(e) => setPassword(e.target.value)} autoCapitalize="characters" autoComplete="off" required />
          </label>
          <button type="submit" disabled={busy}>加入活動</button>
          <button type="button" className="secondary" onClick={() => setOptions(null)}>重新輸入活動碼</button>
        </form>
      )}
      {error && <p role="alert" className="error">{error}</p>}
    </main>
  );
}

function StudentRoom({ session, onExpired }: { session: MemberSession; onExpired: () => void }) {
  const sync = usePolling<MemberSnapshot>(`/api/activities/${session.activityId}/self`);

  useEffect(() => {
    if (sync.error?.status === 401) onExpired();
  }, [sync.error, onExpired]);

  return (
    <main className="student">
      <header className="group-banner">{session.groupName}</header>
      {!sync.connected && <p role="status" className="warning">連線中斷，狀態未知，正在重新連線…</p>}
      {sync.data?.state === "WAITING" && <p className="waiting">等待教師開始活動…</p>}
    </main>
  );
}
