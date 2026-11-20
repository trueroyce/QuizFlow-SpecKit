
// Bonus BF-08: display a specific round irrespective of whether it is still editable.
import { useState } from "react";
import { ExportPanel, Results } from "./Results";
import { Review } from "./Review";

export function TeacherRoundResults({
  activityId, round, native = false, editable = true,
}: { activityId: string; round?: number; native?: boolean; editable?: boolean }) {
  const [revision, setRevision] = useState(0);
  return (
    <>
      <ExportPanel activityId={activityId} native={native} round={round} revision={revision} />
      <Results activityId={activityId} teacher round={round} allowJudging={editable} onJudgmentChange={() => setRevision((value) => value + 1)} />
      <Review activityId={activityId} round={round} revision={revision} />
    </>
  );
}

export function RoundHistory({
  activityId,
  current,
  editableCurrent = true,
  native = false,
  sources = {},
}: {
  activityId: string;
  current: number;
  editableCurrent?: boolean;
  native?: boolean;
  // Each round's own source, never another round's mapping.
  sources?: Record<number, string | null | undefined>;
}) {
  const [chosen, setChosen] = useState(current);
  const numbers = Array.from({ length: current }, (_, i) => i + 1);
  return (
    <section className="card round-history" aria-label="各輪結果">
      <label className="tv2-field">
        查看哪一輪
        <select value={chosen} onChange={(e) => setChosen(Number(e.target.value))}>
          {numbers.map((n) => (
            <option key={n} value={n}>第 {n} 輪</option>
          ))}
        </select>
      </label>
      <h2>第 {chosen} 輪結果</h2>
      <TeacherRoundResults
        key={chosen}
        activityId={activityId}
        native={sources[chosen] ? sources[chosen] === "NATIVE_SHEETS" : native && chosen === current}
        round={chosen}
        editable={editableCurrent && chosen === current}
      />
    </section>
  );
}
