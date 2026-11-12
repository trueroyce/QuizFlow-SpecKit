import { FormEvent, useCallback, useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { MappingPreview } from "../components/MappingPreview";
import { Monitor, TeacherSnapshot } from "../components/Monitor";
import { ExportPanel, Results } from "../components/Results";

interface ActivitySummary {
  id: string;
  activityCode: string;
  name?: string | null;
  state: string;
  archived?: boolean;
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
  const [name, setName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [googleReady, setGoogleReady] = useState(false);
  const [showArchived, setShowArchived] = useState(false);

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
        // Without a name the body stays exactly { groupCount }, as before names existed.
        json: name.trim() ? { groupCount: Number(groupCount), name: name.trim() } : { groupCount: Number(groupCount) },
      });
      setName("");
      setActivities((rows) => [...rows, created]);
      setSelected(created.id);
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  // Archiving hides an activity from this list. Its results and files stay and it can be restored.
  async function setArchived(activity: ActivitySummary, archived: boolean) {
    setError(null);
    try {
      await request(`/api/teacher/activities/${activity.id}/${archived ? "archive" : "unarchive"}`, { method: "POST" });
      setActivities((rows) => rows.map((row) => (row.id === activity.id ? { ...row, archived } : row)));
      if (archived) setSelected(null);
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  const archivedCount = activities.filter((activity) => activity.archived).length;
  const visible = activities.filter((activity) => showArchived || !activity.archived);
  const current = activities.find((activity) => activity.id === selected) ?? null;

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
        <label>
          活動名稱（選填）
          <input value={name} maxLength={60} onChange={(e) => setName(e.target.value)} />
        </label>
        <button type="submit">建立活動</button>
      </form>
      <GoogleAccountPanel onReady={setGoogleReady} />
      {activities.length > 0 && (
        <nav aria-label="活動清單" className="card">
          {visible.map((activity) => (
            <button
              key={activity.id}
              type="button"
              className={activity.id === selected ? "activity current" : "activity"}
              onClick={() => setSelected(activity.id)}
            >
              {activity.name ? `${activity.name}・` : ""}{activity.activityCode}（{activity.state}）{activity.archived ? "（已封存）" : ""}
            </button>
          ))}
          {visible.length === 0 && <p className="muted">沒有未封存的活動。</p>}
          {archivedCount > 0 && (
            <label className="muted">
              <input
                type="checkbox"
                style={{ display: "inline", width: "auto", marginRight: 4 }}
                checked={showArchived}
                onChange={(e) => setShowArchived(e.target.checked)}
              />
              顯示已封存的活動（{archivedCount}）
            </label>
          )}
          {current && (
            <p>
              <button type="button" className="secondary" onClick={() => void setArchived(current, !current.archived)}>
                {current.archived ? "還原這個活動" : "封存這個活動"}
              </button>
              <span className="muted"> 封存只是從清單隱藏，結果與檔案都會保留，可以還原。</span>
            </p>
          )}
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
  source?: "environment" | "web" | null;
  unreadable?: boolean;
  redirectUri?: string | null;
  defaultRedirectUri?: string;
}

const EMPTY_FORM = { clientId: "", clientSecret: "", redirectUri: "", pickerApiKey: "", projectNumber: "" };

export function GoogleAccountPanel({ onReady }: { onReady: (ready: boolean) => void }) {
  const [status, setStatus] = useState<GoogleStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [busy, setBusy] = useState(false);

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

  async function saveConfig(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setNotice(null);
    setBusy(true);
    try {
      await request("/api/teacher/google/config", { method: "POST", json: form });
      setNotice("Google 設定已儲存。");
      load();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    } finally {
      // Secrets never stay in the page, whether or not the save worked.
      setForm(EMPTY_FORM);
      setBusy(false);
    }
  }

  async function clearConfig() {
    setError(null);
    setNotice(null);
    try {
      await request("/api/teacher/google/config", { method: "DELETE" });
      setNotice("已清除網頁上的 Google 設定。");
      load();
    } catch (caught) {
      setError((caught as ApiRequestError).message);
    }
  }

  function field(name: keyof typeof EMPTY_FORM) {
    return { value: form[name], onChange: (e: { target: { value: string } }) => setForm((f) => ({ ...f, [name]: e.target.value })) };
  }

  if (!status) return null;

  return (
    <section className="card">
      <h2>原生 Google Sheets 連結</h2>
      {status.configured && (
        <p>
          Google 設定來源：{status.source === "environment" ? "環境變數" : "網頁設定（密鑰已加密存在本機資料庫）"}
          {status.redirectUri && <><br />重新導向網址：<span className="code">{status.redirectUri}</span></>}
        </p>
      )}
      {status.unreadable && (
        <p role="alert" className="error">已儲存的 Google 設定無法解密（伺服器金鑰可能已變更），請清除後重新填寫。</p>
      )}
      {!status.configured && !status.unreadable && (
        <form onSubmit={saveConfig} aria-label="Google 設定">
          <p>
            尚未設定 Google OAuth 用戶端。請貼上你在 Google Cloud Console 建立的憑證（步驟見 docs/GOOGLE-SHEETS-SETUP.md）。
            重新導向 URI 請登記為 <span className="code">{status.defaultRedirectUri}</span>。
          </p>
          <label>用戶端 ID<input {...field("clientId")} required autoComplete="off" /></label>
          <label>用戶端密鑰<input type="password" {...field("clientSecret")} required autoComplete="off" /></label>
          <label>重新導向網址（選填）<input {...field("redirectUri")} placeholder={status.defaultRedirectUri} autoComplete="off" /></label>
          <label>Picker API 金鑰（選填）<input type="password" {...field("pickerApiKey")} autoComplete="off" /></label>
          <label>專案編號（選填，數字）<input {...field("projectNumber")} inputMode="numeric" autoComplete="off" /></label>
          <button type="submit" disabled={busy}>{busy ? "儲存中…" : "儲存 Google 設定"}</button>
        </form>
      )}
      {status.source === "web" && (
        <button type="button" className="secondary" onClick={clearConfig}>清除設定</button>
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
              <Results activityId={activityId} teacher />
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
