import type { HelpRequest, RequestStatus } from "./types";

export type WallFilter = "all" | RequestStatus;
export const DEFAULT_FILTER = "open";
const STATUS_ORDER: RequestStatus[] = ["open", "paired", "solved", "closed"];
const CARDS_PER_PAGE = 6;

export function getWallPage(requests: HelpRequest[], filter: WallFilter, page: number) {
  const counts: Record<RequestStatus, number> = { open: 0, paired: 0, solved: 0, closed: 0 };
  for (const item of requests) counts[item.status]++;
  // 加载中和暂无求援时也保留默认选项，避免自动切换到已关闭的项目。
  const statuses = STATUS_ORDER.filter(s => s === "open" || s === "closed" || counts[s] > 0);
  const visible = filter === "all" ? requests : requests.filter(r => r.status === filter);
  const pages = Math.ceil(visible.length / CARDS_PER_PAGE);
  const current = Math.max(1, Math.min(pages, page));
  const cards = visible.slice((current - 1) * CARDS_PER_PAGE, current * CARDS_PER_PAGE);
  return { counts, statuses, pages, current, cards };
}

export function cardPreview(item: HelpRequest) {
  const title = item.title && item.title !== "[求助]" ? item.title : item.summary;
  const text = item.goal || item.summary;
  if (text === title) return { title, excerpt: "" };
  // 卡片只显示纯文本，详情页保留原文。
  const excerpt = text
    .replace(/!?\[([^\]\n]+)\]\(https?:\/\/[^)\n]+\)/g, "$1")
    .replace(/\*\*|`/g, "")
    .replace(/^[ \t]*(?:[-*] |\d+\. )/gm, "")
    .replace(/\s+/g, " ").trim();
  return { title, excerpt: excerpt === title ? "" : excerpt };
}
