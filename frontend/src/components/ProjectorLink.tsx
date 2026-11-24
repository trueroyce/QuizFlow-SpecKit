// QF-B04: the one entry to the projector screen, offered in every phase (setup, monitor, round preparation).
// The projector page follows the phase by itself and never shows group passwords, answers or controls.
export function ProjectorLink({ activityId }: { activityId: string }) {
  return (
    <a className="button-link secondary projector-link" href={`/teacher/projector?activity=${encodeURIComponent(activityId)}`}
      target="_blank" rel="noopener noreferrer">
      開啟投影幕
    </a>
  );
}
