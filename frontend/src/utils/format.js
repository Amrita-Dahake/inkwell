export const WORK_TYPES = [
  ["POETRY", "Poetry"], ["NOVEL", "Novel"], ["SHORT_STORY", "Short story"],
  ["ESSAY", "Essay"], ["SHAYARI", "Shayari"], ["ARTICLE", "Article"], ["OTHER", "Other"],
];
export const typeLabel = (v) => WORK_TYPES.find(([k]) => k === v)?.[1] ?? v;

export const STAGES = ["DRAFT", "SUBMITTED", "UNDER_REVIEW", "REVISION_REQUIRED", "APPROVED", "READY_FOR_PUBLICATION", "PUBLISHED"];
export const statusLabel = (s) => s.replaceAll("_", " ").toLowerCase().replace(/^./, (c) => c.toUpperCase());

// Server timestamps are UTC without a zone suffix.
export const formatDate = (iso) =>
  new Date(iso.endsWith("Z") ? iso : iso + "Z").toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });
