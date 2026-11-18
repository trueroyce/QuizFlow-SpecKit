// Bonus BF-04: the classroom screen. Read-only on purpose: no buttons, no passwords, no answers,
// no ranks or winners. After results are public the teacher switches to the results page by hand.
import { QrImage } from "../components/JoinLink";
import { usePolling } from "../state/sync";

export interface ProjectionView {
  state: "WAITING" | "ACTIVE" | "ENDED";
  activityCode: string;
  joinUrl: string | null;
  groupCount: number;
  groups: { name: string; joined: boolean }[];
  questions: { displayNumber: string; sheetName?: string; submittedGroups: number }[];
  awaitingPublication: boolean;
  round?: number;
}

export function ProjectorPage({ activityId }: { activityId: string | null }) {
  const sync = usePolling<ProjectionView>(activityId ? `/api/teacher/activities/${activityId}/projection` : null);
  const view = sync.data;

  if (!activityId) return <main className="projector"><p>網址缺少活動。請從教師頁的「開啟投影頁」進入。</p></main>;
  if (sync.error?.status === 401) return <main className="projector"><p>請先在這個瀏覽器登入教師端，再開啟投影頁。</p></main>;
  if (!view) return <main className="projector"><p>載入中…</p></main>;

  return (
    <main className={`projector projector-${view.state.toLowerCase()}`}>
      {!sync.connected && <p role="status" className="signal-unknown">連線中斷，狀態未知</p>}
      {view.round && view.round > 1 && <p className="projector-round">第 {view.round} 輪</p>}
      {view.state === "WAITING" && (
        <section className="projector-wait">
          <h1>等待開始</h1>
          <p className="projector-label">活動碼</p>
          <p className="projector-code">{view.activityCode}</p>
          {view.joinUrl && <QrImage url={view.joinUrl} size={320} />}
          <ol className="projector-steps">
            <li>{view.joinUrl ? "用手機掃 QR 碼，或開啟學生頁輸入活動碼" : "開啟學生頁，輸入活動碼"}</li>
            <li>選擇自己的組別</li>
            <li>輸入組別密碼，加入活動</li>
          </ol>
          <ul className="projector-groups" aria-label="各組加入狀態">
            {view.groups.map((group) => (
              <li key={group.name}>{group.name}：{group.joined ? "已有人加入" : "尚未加入"}</li>
            ))}
          </ul>
        </section>
      )}
      {view.state === "ACTIVE" && (
        <section>
          <h1>作答中</h1>
          <ul className="projector-questions" aria-label="各題提交狀態">
            {view.questions.map((question) => (
              <li key={`${question.sheetName ?? ""}-${question.displayNumber}`}>
                <span>第 {question.displayNumber} 題{question.sheetName ? `（${question.sheetName}）` : ""}</span>
                <span>{question.submittedGroups}／{view.groupCount} 組已提交</span>
              </li>
            ))}
          </ul>
        </section>
      )}
      {view.state === "ENDED" && (
        <section>
          <h1>{view.awaitingPublication ? "等待公布" : "活動已結束"}</h1>
          <p>{view.awaitingPublication ? "老師正在判定答案，公布後再看結果。" : "請老師切換到結果頁。"}</p>
        </section>
      )}
    </main>
  );
}
