// Bonus BF-07: teacher-only per-question review. Loaded only when opened, so the results page
// makes no extra request until the teacher asks. No charts and no export (out of scope this round).
import { useDeferredPanel } from "../state/deferred-panel";

interface ReviewPart {
  label: string;
  correct: number;
  wrong: number;
  undetermined: number;
  accuracy: number | null;
}

interface ReviewQuestion {
  id: string;
  displayNumber: string;
  sheetName?: string;
  submittedGroups: number;
  notSubmittedGroups: number;
  parts?: ReviewPart[];
}

interface ReviewView {
  mode: "SPEED" | "CORRECTNESS";
  questions: ReviewQuestion[];
}

function rate(value: number | null): string {
  return value === null ? "—" : `${Math.round(value * 100)}%`;
}

export function Review({ activityId, round, revision = 0 }: { activityId: string; round?: number; revision?: number }) {
  const { value: view, error, setOpen } = useDeferredPanel<ReviewView>(
    `/api/teacher/activities/${activityId}/review${round !== undefined ? `?round=${round}` : ""}`, revision,
  );

  const correctness = view?.mode === "CORRECTNESS";
  return (
    <details className="card review" onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary>按題回顧</summary>
      {error && <p role="alert" className="error">{error}</p>}
      {view && (
        <table aria-label="按題回顧" className="result-table">
          <thead>
            <tr>
              <th>題號</th><th>作答組數</th><th>未作答組數</th>
              {correctness && <><th>小題</th><th>答對</th><th>答錯</th><th>未判定</th><th>答對率</th></>}
            </tr>
          </thead>
          <tbody>
            {view.questions.flatMap((question) => {
              const parts = correctness ? question.parts ?? [] : [];
              const head = (
                <>
                  <td>第 {question.displayNumber} 題</td>
                  <td>{question.submittedGroups}</td>
                  <td>{question.notSubmittedGroups}</td>
                </>
              );
              if (!correctness) return [<tr key={question.id}>{head}</tr>];
              // A grouped question opens into its parts; only a part (or a single question) has a rate.
              return parts.map((part, index) => (
                <tr key={`${question.id}-${part.label}`}>
                  {index === 0 ? head : <><td /><td /><td /></>}
                  <td>{parts.length > 1 ? part.label : "—"}</td>
                  <td>{part.correct}</td>
                  <td>{part.wrong}</td>
                  <td>{part.undetermined}</td>
                  <td>{rate(part.accuracy)}</td>
                </tr>
              ));
            })}
          </tbody>
        </table>
      )}
      {view && correctness && <p className="muted">答對率只在該題或小題的有效提交全部判完時顯示。</p>}
    </details>
  );
}
