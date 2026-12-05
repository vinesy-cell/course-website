// 2026-12-05 当天为第 98 期，之后每个上海自然日 +1。
const BASE_DATE = "2026-12-05";
const BASE_ISSUE = 98;
const SHANGHAI_DATE = new Intl.DateTimeFormat("en-US", {
  timeZone: "Asia/Shanghai",
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
});

function dateParts(value) {
  return Object.fromEntries(
    SHANGHAI_DATE.formatToParts(value)
      .filter((part) => part.type !== "literal")
      .map((part) => [part.type, Number(part.value)]),
  );
}

export function getIssueNumber(value = new Date()) {
  const today = dateParts(value);
  const [year, month, day] = BASE_DATE.split("-").map(Number);
  const days = Math.floor(
    (Date.UTC(today.year, today.month - 1, today.day) - Date.UTC(year, month - 1, day)) / 86_400_000,
  );
  return BASE_ISSUE + Math.max(0, days);
}

export function formatIssueNumber(value = new Date()) {
  return String(getIssueNumber(value)).padStart(4, "0");
}

export function formatIssue(value = new Date()) {
  return `试运行至第 ${formatIssueNumber(value)} 期`;
}

export function updateIssueCounters(root = document, value = new Date()) {
  const text = formatIssue(value);
  root.querySelectorAll("[data-issue-counter]").forEach((element) => {
    element.textContent = text;
  });
}
