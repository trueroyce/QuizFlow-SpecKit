import { FormEvent, useCallback, useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { MappingPreview } from "../components/MappingPreview";
import { Monitor, TeacherSnapshot } from "../components/Monitor";
import { ExportPanel, Results } from "../components/Results";

interface ActivitySummary {
  id: string;
  activityCode: string;
  state: string;
}

interface JoinInfo {
  activityCode: string;
  groups: { id: string; name: string; password: string }[];
}

export function TeacherPage() {
  const [authenticated, setAuthenticated] = useState<boolean | null>(null);

  useEffect(() => {
    request("/api/teacher/session")
      .then(() => setAuthenticated(true))
      .catch(() => setAuthenticated(false));
  }, []);

  if (authenticated === null) return <main className="teacher"><p>載入中…</p></main>;
  if (!authenticated) return <LoginForm onDone={() => setAuthenticated(true)} />;
  return <Dashboard onSignedOut={() => setAuthenticated(false)} />;
}

function LoginForm({ onDone }: { onDone: () => void }) {
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      await request("/api/teacher/session", { method: "POST", json: { password } });
      onDone();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  return (
    <main className="teacher">
      <h1>QuizFlow 教師端</h1>
      <form onSubmit={submit} className="card">
        <label>
          教師密碼
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        <button type="submit">登入</button>
      </form>
      {error && <p role="alert" className="error">{error}</p>}
    </main>
  );
}

function Dashboard({ onSignedOut }: { onSignedOut: () => void }) {
  const [activities, setActivities] = useState<ActivitySummary[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [groupCount, setGroupCount] = useState("2");
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    const body = await request<{ activities: ActivitySummary[] }>("/api/teacher/activities");
    setActivities(body.activities);
  }, []);

  useEffect(() => {
    load().catch((caught: ApiRequestError) => setError(caught.message));
  }, [load]);

  async function create(event: FormEvent) {
    event.preventDefault();
    setError(null);
    try {
      const created = await request<ActivitySummary>("/api/teacher/activities", {
        method: "POST",
        json: { groupCount: Number(groupCount) },
      });
      setActivities((rows) => [...rows, created]);
      setSelected(created.id);
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  async function signOut() {
    await request("/api/teacher/session", { method: "DELETE" }).catch(() => undefined);
    onSignedOut();
  }

  return (
    <main className="teacher">
      <header className="topbar">
        <h1>QuizFlow 教師端</h1>
        <button type="button" className="secondary" onClick={signOut}>登出</button>
      </header>
      <form onSubmit={create} className="card inline">
        <label>
          組數
          <input type="number" min={2} max={20} step={1} value={groupCount} onChange={(e) => setGroupCount(e.target.value)} required />
        </label>
        <button type="submit">建立活動</button>
      </form>
      {activities.length > 0 && (
        <nav aria-label="活動清單" className="card">
          {activities.map((activity) => (
            <button
              key={activity.id}
              type="button"
              className={activity.id === selected ? "activity current" : "activity"}
              onClick={() => setSelected(activity.id)}
            >
              {activity.activityCode}（{activity.state}）
            </button>
          ))}
        </nav>
      )}
      {error && <p role="alert" className="error">{error}</p>}
      {selected && <ActivityPanel key={selected} activityId={selected} />}
    </main>
  );
}

function ActivityPanel({ activityId }: { activityId: string }) {
  const [info, setInfo] = useState<JoinInfo | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [started, setStarted] = useState(false);

  useEffect(() => {
    request<TeacherSnapshot>(`/api/teacher/activities/${activityId}/snapshot`)
      .then((snapshot) => setStarted(snapshot.state !== "WAITING"))
      .catch(() => undefined);
    request<JoinInfo>(`/api/teacher/activities/${activityId}/join-info`)
      .then(setInfo)
      .catch((caught: ApiRequestError) => setError(caught.message));
  }, [activityId]);

  return (
    <>
      <section className="card">
        <h2>加入資訊</h2>
        {error && <p role="alert" className="error">{error}</p>}
        {info && (
          <>
            <p>活動碼：<strong className="code">{info.activityCode}</strong></p>
            <table>
              <thead><tr><th>組別</th><th>密碼</th></tr></thead>
              <tbody>
                {info.groups.map((group) => (
                  <tr key={group.id}><td>{group.name}</td><td className="code">{group.password}</td></tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </section>
      {started ? (
        <Monitor
          activityId={activityId}
          onResults={() => (
            <>
              <ExportPanel activityId={activityId} />
              <Results activityId={activityId} />
            </>
          )}
        />
      ) : (
        <MappingPreview activityId={activityId} onStarted={() => setStarted(true)} />
      )}
    </>
  );
}
