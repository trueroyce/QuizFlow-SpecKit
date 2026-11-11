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
  const [googleReady, setGoogleReady] = useState(false);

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
      <GoogleAccountPanel onReady={setGoogleReady} />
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
      {selected && <ActivityPanel key={selected} activityId={selected} googleReady={googleReady} />}
    </main>
  );
}

interface GoogleStatus {
  connected: boolean;
  email: string | null;
  configured: boolean;
  pickerConfigured?: boolean;
}

function GoogleAccountPanel({ onReady }: { onReady: (ready: boolean) => void }) {
  const [status, setStatus] = useState<GoogleStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const load = useCallback(() => {
    request<GoogleStatus>("/api/teacher/google/status")
      .then((next) => {
        setStatus(next);
        onReady(next.connected && !!next.pickerConfigured);
      })
      .catch((caught: ApiRequestError) => setError(caught.message));
  }, [onReady]);

  useEffect(() => {
    // The OAuth callback redirects back to /teacher?google=connected|error.
    const result = new URLSearchParams(window.location.search).get("google");
    if (result === "connected") setNotice("Google 帳號已連結。");
    if (result === "error") setError("Google 連結失敗，請重試一次。");
    if (result) window.history.replaceState(null, "", window.location.pathname);
    load();
  }, [load]);

  async function connect() {
    setError(null);
    try {
      const { authorizeUrl } = await request<{ authorizeUrl: string }>("/api/teacher/google/authorize");
      window.location.href = authorizeUrl;
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  async function disconnect() {
    setError(null);
    try {
      await request("/api/teacher/google/account", { method: "DELETE" });
      setNotice(null);
      load();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  if (!status) return null;

  return (
    <section className="card">
      <h2>原生 Google Sheets 連結</h2>
      {!status.configured && (
        <p>尚未設定 Google OAuth 用戶端（本機 .env）。本機測試前請先完成 docs/GOOGLE-SHEETS-SETUP.md 的一次性設定。</p>
      )}
      {status.configured && !status.connected && (
        <button type="button" onClick={connect}>連結 Google 帳號</button>
      )}
      {status.connected && (
        <>
          <p>已連結：{status.email ?? "（無法取得 email）"}</p>
          {!status.pickerConfigured && <p>尚未設定選檔器（API key 與專案編號），目前只能連結帳號，還不能選取試算表。</p>}
          {status.pickerConfigured && <p>建立活動後，可在「學習單與答案格」改用原生 Google 試算表。</p>}
          <button type="button" className="secondary" onClick={disconnect}>取消連結</button>
        </>
      )}
      {notice && <p role="status">{notice}</p>}
      {error && <p role="alert" className="error">{error}</p>}
    </section>
  );
}

function ActivityPanel({ activityId, googleReady }: { activityId: string; googleReady: boolean }) {
  const [info, setInfo] = useState<JoinInfo | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [started, setStarted] = useState(false);
  const [native, setNative] = useState(false);

  useEffect(() => {
    request<TeacherSnapshot>(`/api/teacher/activities/${activityId}/snapshot`)
      .then((snapshot) => setStarted(snapshot.state !== "WAITING"))
      .catch(() => undefined);
    request<{ sourceKind?: string }>(`/api/teacher/activities/${activityId}/mapping`)
      .then((mapping) => setNative(mapping.sourceKind === "NATIVE_SHEETS"))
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
              <ExportPanel activityId={activityId} native={native} />
              <Results activityId={activityId} />
            </>
          )}
        />
      ) : (
        <MappingPreview
          activityId={activityId}
          onStarted={() => setStarted(true)}
          googleReady={googleReady}
          onSource={(kind) => setNative(kind === "NATIVE_SHEETS")}
        />
      )}
    </>
  );
}
