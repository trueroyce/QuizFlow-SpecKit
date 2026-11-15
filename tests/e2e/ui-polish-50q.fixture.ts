// T085 (003 UI polish): a made-up ACTIVE student snapshot with one group question and fifty plain ones.
// Synthetic text only; not derived from any official workbook and not using tests/fixtures.
export const SESSION = { activityId: "ui-polish-a1", groupId: "ui-polish-g1", groupName: "第 1 組" };

const grouped = {
  id: "q-group",
  displayNumber: "1",
  parts: [
    { id: "p-group-1", label: "（1）" },
    { id: "p-group-2", label: "（2）" },
    { id: "p-group-3", label: "（3）" },
  ],
};

const plain = Array.from({ length: 50 }, (_, index) => ({
  id: `q-${index + 2}`,
  displayNumber: String(index + 2),
  parts: [{ id: `p-${index + 2}`, label: String(index + 2) }],
}));

export const QUESTIONS = [grouped, ...plain];
export const LAST = plain[plain.length - 1];

export const ACTIVE_SNAPSHOT = {
  state: "ACTIVE",
  ownGroup: { id: SESSION.groupId, name: SESSION.groupName },
  mappingVersionId: "ui-polish-m1",
  questions: QUESTIONS,
  ownSubmissions: [],
};
