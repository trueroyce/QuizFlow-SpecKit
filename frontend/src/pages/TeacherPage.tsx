import { FormEvent, useCallback, useEffect, useState } from "react";
import { ApiRequestError, request } from "../api/client";
import { JoinLink, JoinLinkInfo } from "../components/JoinLink";
import { MappingPreview, MappingView } from "../components/MappingPreview";
import { Monitor, RoundInfo, TeacherSnapshot } from "../components/Monitor";
import { ProjectorLink } from "../components/ProjectorLink";
import { RoundHistory, TeacherRoundResults } from "../components/RoundHistory";
import "../teacher-v2.css";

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
  join?: JoinLinkInfo;
}

// Display only: worked out from what the page already loaded. It never blocks a button or calls the server.
const STEPS = ["建立活動", "匯入 xlsx", "預覽、校正並確認映射", "開始", "監控", "結束並下載完成版"];
// Google Sheets is the main route (TA notice 2026-11-17); once an account is ready the steps say so.
// Without one the .xlsx fallback keeps its wording.
const GOOGLE_STEPS = ["建立活動", "匯入 Google 試算表", "預覽、校正並確認映射", "開始", "監控", "結束並寫回試算表"];

export function TeacherPage() {
  const [authenticated, setAuthenticated] = useState<boolean | null>(null);

  useEffect(() => {
    request("/api/teacher/session")
      .then(() => setAuthenticated(true))
      .catch(() => setAuthenticated(false));
  }, []);

  if (authenticated === null) return <main className="teacher tv2"><p>載入中…</p></main>;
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

  // Teacher v2: one centred card with one field and one button. Same request as before.
  return (
    <main className="teacher tv2 tv2-login-page">
      <section className="tv2-login" aria-labelledby="tv2-login-title">
        <p className="tv2-kick">QuizFlow 教師端</p>
        <h1 id="tv2-login-title">教師登入</h1>
        <form onSubmit={submit}>
          <label className="tv2-field">
            教師密碼
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              autoFocus
              autoComplete="current-password"
            />
          </label>
          <button type="submit" className="tv2-btn tv2-primary tv2-block">登入</button>
        </form>
        {error && <p role="alert" className="error">{error}</p>}
      </section>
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
  // null while the chosen activity is still loading, so no wrong step is shown.
  // Kept with its activity id, so a step from the previously chosen activity is never shown.
  const [activityStep, setActivityStep] = useState<{ activityId: string; step: number | null } | null>(null);
  const step = !selected ? 1 : activityStep?.activityId === selected ? activityStep.step : null;

  // Opening an activity shows its state band: on one-column screens the list sits below the work area,
  // so without this the teacher would stay scrolled down at the list.
  function choose(id: string) {
    setSelected(id);
    if (window.scrollY > 0) window.scrollTo(0, 0);
  }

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
      choose(created.id);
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

  // One create form at a time: the entry page's main card, or the quieter one in the rail.
  const createForm = (
    <form onSubmit={create} className={selected ? "tv2-create tv2-create-rail" : "tv2-create tv2-create-entry"} aria-label="建立活動">
      {!selected && <h3 className="tv2-card-title">建立活動</h3>}
      <div className="tv2-create-row">
        <label className="tv2-field tv2-w-num">
          組數
          <input type="number" min={2} max={20} step={1} value={groupCount} onChange={(e) => setGroupCount(e.target.value)} required />
        </label>
        <label className="tv2-field tv2-w-name">
          活動名稱（選填）
          <input value={name} maxLength={60} onChange={(e) => setName(e.target.value)} />
        </label>
        <button type="submit" className={selected ? "tv2-btn tv2-secondary tv2-sm" : "tv2-btn tv2-primary tv2-big"}>建立活動</button>
      </div>
    </form>
  );

  const list = activities.length > 0 && (
    <nav aria-label="活動清單" className={selected ? "tv2-list tv2-list-rail" : "tv2-list tv2-list-entry"}>
      {!selected && <h3 className="tv2-card-title">活動清單</h3>}
      {visible.map((activity) => (
        <button
          key={activity.id}
          type="button"
          className={activity.id === selected ? "activity current tv2-arow" : "activity tv2-arow"}
          onClick={() => choose(activity.id)}
        >
          {/* Text pieces join to exactly the old label; the spans only lay them out as columns. */}
          <span className="tv2-an">{activity.name ? `${activity.name}・` : ""}</span>
          <span className="tv2-ac">{activity.activityCode}（{activity.state}）{activity.archived ? "（已封存）" : ""}</span>
        </button>
      ))}
      {visible.length === 0 && <p className="muted">沒有未封存的活動。</p>}
      {archivedCount > 0 && (
        <label className="muted tv2-chk">
          <input type="checkbox" checked={showArchived} onChange={(e) => setShowArchived(e.target.checked)} />
          顯示已封存的活動（{archivedCount}）
        </label>
      )}
      {current && (
        <p className="tv2-archive">
          <button type="button" className="secondary tv2-btn tv2-secondary tv2-sm" onClick={() => void setArchived(current, !current.archived)}>
            {current.archived ? "還原這個活動" : "封存這個活動"}
          </button>
          <span className="muted"> 封存只是從清單隱藏，結果與檔案都會保留，可以還原。</span>
        </p>
      )}
    </nav>
  );

  // Document order: main work first, then the rail (steps, list, create), then Google; the grid places the
  // rail on the left. Keyboard order follows the document: the main task, then navigation, then Google.
  return (
    <main className="teacher tv2 tv2-app">
      <header className="topbar tv2-top">
        <h1 className="tv2-brand">
          <span className="tv2-logo" aria-hidden="true"><i /><i /><i /><i /></span>
          QuizFlow 教師端
        </h1>
        {current && <span className="tv2-current">目前活動：{current.name ? `${current.name}・` : ""}{current.activityCode}</span>}
        <button type="button" className="secondary tv2-btn tv2-on-dark tv2-sm" onClick={signOut}>登出</button>
      </header>
      <div className={selected ? "tv2-shell tv2-work" : "tv2-shell tv2-entry"}>
        <div className="tv2-main">
          {selected ? (
            <ActivityPanel key={selected} activityId={selected} googleReady={googleReady} onStep={setActivityStep} />
          ) : (
            <>
              <header className="tv2-pagehead">
                <p className="tv2-kick">活動入口</p>
                <h2 className="tv2-ptitle">建立活動，或開啟既有活動</h2>
                <p className="tv2-psub">建立後會進入「匯入 xlsx」。也可以從下方清單開啟既有活動。</p>
              </header>
              {createForm}
              {list}
            </>
          )}
          {error && <p role="alert" className="error">{error}</p>}
        </div>
        <aside className="tv2-rail" aria-label="教學步驟與活動">
          <h2 className="tv2-rail-h">教學步驟</h2>
          <ol className="steps" aria-label="教學步驟">
            {(googleReady ? GOOGLE_STEPS : STEPS).map((label, index) => (
              <li
                key={label}
                className={step !== null && index + 1 < step ? "done" : undefined}
                aria-current={step === index + 1 ? "step" : undefined}
              >
                <span className="n">{index + 1}</span> {label}
              </li>
            ))}
          </ol>
          <p className="tv2-steps-note">只顯示目前位置，不能點擊跳步。</p>
          {selected && (
            <>
              <h2 className="tv2-rail-h">活動</h2>
              {list}
              {createForm}
            </>
          )}
        </aside>
        <div className="tv2-google">
          <GoogleAccountPanel onReady={setGoogleReady} />
        </div>
      </div>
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
  // A failed OAuth return opens the folded block so the teacher can retry right away.
  const [callbackFailed, setCallbackFailed] = useState(false);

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
    if (result === "error") {
      setError("Google 連結失敗，請重試一次。");
      setCallbackFailed(true);
    }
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

  // One short line for the folded block; the full wording stays inside.
  const summary = status.unreadable ? "設定無法讀取"
    : status.connected ? "已連結帳號"
    : status.configured ? "已設定，尚未連結帳號"
    : "未設定";

  return (
    <section className="card optional" aria-label="Google Sheets 連結（選用）">
      <details open={callbackFailed || !!status.unreadable || undefined}>
        <summary>
          <span className="summary-title">Google Sheets 連結（選用）</span>
          <span className="muted">{summary}</span>
        </summary>
        <div className="optional-body">
      {status.configured && (
        <p>
          Google 設定來源：{status.source === "environment" ? "環境變數" : "網頁設定（密鑰已加密存在本機資料庫）"}
          {status.redirectUri && <><br />重新導向網址：<span className="code">{status.redirectUri}</span></>}
        </p>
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
          {status.pickerConfigured && <p>建立活動後，在「學習單與答案格」從 Google 試算表選取；結束後勝出答案會寫回那份試算表。</p>}
          <button type="button" className="secondary" onClick={disconnect}>取消連結</button>
        </>
      )}
        </div>
      </details>
      {status.unreadable && (
        <p role="alert" className="error">已儲存的 Google 設定無法解密（伺服器金鑰可能已變更），請清除後重新填寫。</p>
      )}
      {notice && <p role="status">{notice}</p>}
      {error && <p role="alert" className="error">{error}</p>}
    </section>
  );
}

function ActivityPanel({
  activityId,
  googleReady,
  onStep,
}: {
  activityId: string;
  googleReady: boolean;
  onStep: (current: { activityId: string; step: number | null }) => void;
}) {
  const [info, setInfo] = useState<JoinInfo | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [started, setStarted] = useState(false);
  const [native, setNative] = useState(false);
  // Only for the step display: the phase from the snapshot already requested here (kept current by the
  // Monitor's own polling), and the mapping state reported by MappingPreview (undefined = not known yet,
  // null = nothing imported).
  const [phase, setPhase] = useState<TeacherSnapshot["state"] | null>(null);
  const [mappingStatus, setMappingStatus] = useState<MappingView["status"] | null | undefined>(undefined);
  // Bonus BF-08: round information reported by the monitor's own polling (no extra request).
  const [round, setRound] = useState<RoundInfo | null>(null);
  const preparing = round?.preparing ?? null;
  const roundSources = Object.fromEntries((round?.rounds ?? []).map((r) => [r.number, r.sourceKind]));

  const step =
    phase === "ENDED" ? 6
    : started ? 5
    : phase === null || mappingStatus === undefined ? null
    : mappingStatus === null ? 2
    : mappingStatus === "DRAFT" ? 3
    : 4;

  useEffect(() => {
    onStep({ activityId, step });
  }, [activityId, step, onStep]);

  useEffect(() => {
    request<TeacherSnapshot>(`/api/teacher/activities/${activityId}/snapshot`)
      .then((snapshot) => {
        setPhase(snapshot.state);
        setStarted(snapshot.state !== "WAITING");
      })
      .catch(() => undefined);
    request<{ sourceKind?: string }>(`/api/teacher/activities/${activityId}/mapping`)
      .then((mapping) => setNative(mapping.sourceKind === "NATIVE_SHEETS"))
      .catch(() => undefined);
    request<JoinInfo>(`/api/teacher/activities/${activityId}/join-info`)
      .then(setInfo)
      .catch((caught: ApiRequestError) => setError(caught.message));
  }, [activityId]);

  const join = (
    <section className="card tv2-join" aria-label="加入資訊">
      <h2>加入資訊</h2>
      {error && <p role="alert" className="error">{error}</p>}
      {info && (
        <>
          <p>活動碼：<strong className="code">{info.activityCode}</strong></p>
          {/* Bonus BF-03/BF-04: offered while setting up. After the start the projector entry sits in the monitor
              header (QF-B04, T187), and the monitor's dark console keeps only its existing controls. */}
          {!started && <JoinLink activityCode={info.activityCode} join={info.join} />}
          {!started && (
            <p>
              <ProjectorLink activityId={activityId} />
              <span className="muted"> 投影頁不顯示組別密碼與答案，開賽後會自動切換畫面。</span>
            </p>
          )}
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
  );

  // Signal layout: the state band (inside Monitor or MappingPreview) comes first. Join information ends the
  // setup area while waiting and sits in the monitor's side column once the activity has started.
  if (started && preparing) {
    return (
      <>
        <section className="card notice round-prep" aria-label="準備下一輪">
          <h2>第 {preparing} 輪準備中</h2>
          <p>學生仍看到第 {preparing - 1} 輪的結果；按「開始活動」後才會切換到新題目。組別、活動碼與組別密碼不變。</p>
          <p><ProjectorLink activityId={activityId} /><span className="muted"> 投影幕在新一輪開始前仍顯示上一輪已結束。</span></p>
        </section>
        <MappingPreview
          key={`round-${preparing}`}
          activityId={activityId}
          activityCode={info?.activityCode}
          onStarted={() => setRound((r) => (r ? { ...r, current: preparing, preparing: null } : r))}
          googleReady={googleReady}
          onSource={(kind) => setNative(kind === "NATIVE_SHEETS")}
          onStatus={setMappingStatus}
        />
        <RoundHistory activityId={activityId} current={preparing - 1} editableCurrent={false} sources={roundSources} />
      </>
    );
  }

  return started ? (
    <Monitor
      activityId={activityId}
      activityCode={info?.activityCode}
      onPhase={setPhase}
      onRound={setRound}
      side={join}
      onResults={(shownRound) =>
        shownRound && shownRound.current > 1 ? (
          <RoundHistory key={shownRound.current} activityId={activityId} current={shownRound.current}
            editableCurrent={!shownRound.preparing} native={native}
            sources={Object.fromEntries(shownRound.rounds.map((r) => [r.number, r.sourceKind]))} />
        ) : (
          <TeacherRoundResults activityId={activityId} round={shownRound?.current}
            editable={!shownRound?.preparing}
            native={shownRound?.rounds.find((r) => r.number === shownRound.current)?.sourceKind === "NATIVE_SHEETS" || (!shownRound && native)} />
        )
      }
    />
  ) : (
    <>
      <MappingPreview
        activityId={activityId}
        activityCode={info?.activityCode}
        onStarted={() => setStarted(true)}
        googleReady={googleReady}
        onSource={(kind) => setNative(kind === "NATIVE_SHEETS")}
        onStatus={setMappingStatus}
      />
      {join}
    </>
  );
}
