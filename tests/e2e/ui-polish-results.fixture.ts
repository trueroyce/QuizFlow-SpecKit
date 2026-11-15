// T089 (004 UI polish): made-up ENDED data for the narrow-viewport check. Synthetic text only; not derived
// from any official workbook and not using tests/fixtures.
export const ACTIVITY = { id: "ui-polish-r1", activityCode: "UIP004", name: null, state: "ENDED", archived: false };
export const STUDENT_SESSION = { activityId: ACTIVITY.id, groupId: "g1", groupName: "第 1 組" };
export const LONG_ANSWER = "這是一段很長的合成答案，用來檢查手機版面。".repeat(100).slice(0, 2000);

const GROUPS = [
  { id: "g1", name: "第 1 組" },
  { id: "g2", name: "第 2 組" },
  { id: "g3", name: "第 3 組" },
];

function answersFor(number: number, groupIndex: number) {
  if (number === 1 && groupIndex === 0) return [{ partId: "p1", label: "1", text: LONG_ANSWER }];
  if (number === 2) {
    return [
      { partId: "p2a", label: "（1）", text: `第 ${groupIndex + 1} 組小題一` },
      { partId: "p2b", label: "（2）", text: `第 ${groupIndex + 1} 組小題二` },
      { partId: "p2c", label: "（3）", text: `第 ${groupIndex + 1} 組小題三` },
    ];
  }
  return [{ partId: `p${number}`, label: String(number), text: `第 ${groupIndex + 1} 組第 ${number} 題答案` }];
}

// Question 50 has no submission, so "無人有效提交" appears once.
const NUMBERS = Array.from({ length: 50 }, (_, index) => index + 1);

export const RESULTS = {
  state: "ENDED",
  summary: GROUPS.map((group, index) => ({ groupId: group.id, groupName: group.name, submitted: 49, fastest: index === 0 ? 49 : 0 })),
  questions: NUMBERS.map((number) => ({
    id: `q${number}`,
    displayNumber: String(number),
    winner: number === 50 ? null : { groupId: "g1", groupName: "第 1 組" },
    submissions:
      number === 50
        ? []
        : GROUPS.map((group, index) => ({ groupId: group.id, groupName: group.name, rank: index + 1, winner: index === 0, answers: answersFor(number, index) })),
  })),
};

export const TEACHER_SNAPSHOT = {
  state: "ENDED",
  mappingVersionId: "ui-polish-m1",
  groups: GROUPS.map((group) => ({ id: group.id, name: group.name, memberCount: 2 })),
  questions: RESULTS.questions.map((question) => ({
    id: question.id,
    displayNumber: question.displayNumber,
    sheetName: "學習單",
    submitCount: question.submissions.length,
    submissions: question.submissions,
  })),
};

export const EXPORT_DONE = {
  id: "ui-polish-e1", status: "COMPLETE", noWinners: false, unpreservedObjects: ["圖片：合成.png"], downloadPath: "/api/ui-polish/download",
};
