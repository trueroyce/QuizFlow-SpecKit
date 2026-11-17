// Bonus BF-08: earlier rounds stay readable and exportable. Each round is shown on its own;
// there is no cross-round leaderboard.
import { useState } from "react";
import { ExportPanel, Results } from "./Results";
import { Review } from "./Review";

export function RoundHistory({
  activityId,
  current,
  native = false,
  sources = {},
}: {
  activityId: string;
  current: number;
  native?: boolean;
  // Each round's source kind (from the snapshot's round info): a Google round is written back, an .xlsx round downloaded.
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
      <ExportPanel
        key={`e${chosen}`}
        activityId={activityId}
        native={sources[chosen] ? sources[chosen] === "NATIVE_SHEETS" : native && chosen === current}
        round={chosen}
      />
      <Results key={`r${chosen}`} activityId={activityId} teacher round={chosen} />
      <Review key={`v${chosen}`} activityId={activityId} round={chosen} />
    </section>
  );
}
