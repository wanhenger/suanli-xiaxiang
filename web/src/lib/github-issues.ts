/**
 * 主仓库（wanhenger/suanli-xiaxiang）的 `[求助]` Issue → 求助墙卡片。
 * 只读：拉主仓库公开 Issue，解析求助模板的字段，统一成 HelpRequest。
 * 用匿名 GitHub REST API（60 次/小时）；配了 GITHUB_TOKEN 时自动带上。
 */
import { MAIN_REPO, MAIN_REPO_URL } from "./repo";
import type { HelpRequest, RequestStatus } from "./types";
import { parseProject } from "./validation";

const API = "https://api.github.com";
/** 列表缓存 60 秒，避免每次请求都打到 GitHub（也省匿名配额） */
const LIST_TTL_MS = 60_000;
const COMMENTS_TTL_MS = 60_000;
// 从上次完整读取算起，仅在短暂故障时允许回退，避免长期展示已经删除的记录。
const MAX_CACHE_AGE_MS = 5 * 60_000;
const FETCH_TIMEOUT_MS = 10_000;

const GITHUB_RESERVED_OWNERS = new Set([
  "about", "apps", "codespaces", "collections", "enterprise", "events", "explore",
  "features", "gist", "issues", "login", "marketplace", "new", "notifications",
  "orgs", "pricing", "pulls", "search", "settings", "signup", "sponsors", "topics",
  "trending", "users",
]);

const HELP_TEMPLATE_HEADINGS = [
  "项目或原 Issue 链接",
  "你卡在哪里",
  "复现步骤",
  "希望得到什么帮助",
];

export interface GhIssueRaw {
  number: number;
  title: string;
  body: string | null;
  state: "open" | "closed";
  state_reason?: string | null;
  user: { login: string; avatar_url: string } | null;
  html_url: string;
  created_at: string;
  updated_at: string;
  comments: number;
  pull_request?: unknown;
}

interface GhCommentRaw {
  id: number;
  body: string | null;
  user: { login: string; avatar_url: string } | null;
  created_at: string;
  html_url: string;
}

function headers(): Record<string, string> {
  const h: Record<string, string> = {
    Accept: "application/vnd.github+json",
    "User-Agent": "suanli-gongshe",
    "X-GitHub-Api-Version": "2022-11-28",
  };
  const token = process.env.GITHUB_TOKEN;
  if (token) h.Authorization = `Bearer ${token}`;
  return h;
}

/* ── 求助模板字段解析 ─────────────────────────────────────────────────── */

export interface ParsedHelpBody {
  projectUrl: string | null;
  repo: string;
  problem: string;
  repro: string;
  goal: string;
}

function cleanSection(text: string): string {
  const t = text.trim();
  if (!t || /^_No response_$/i.test(t)) return "";
  return t;
}

function httpError(status: number): string {
  if (status === 403 || status === 429) return "RATE_LIMITED";
  if (status === 404 || status === 410) return "NOT_FOUND";
  return `HTTP ${status}`;
}

function isTemplateHeading(heading: string): boolean {
  return HELP_TEMPLATE_HEADINGS.some((prefix) => heading.startsWith(prefix));
}

/** 解析表单的 `###` 分段，兼容手写求助用 `##` 标注的同名字段。 */
export function splitSections(body: string): Array<{ heading: string; content: string }> {
  const out: Array<{ heading: string; content: string }> = [];
  let cur: { level: number; heading: string; lines: string[] } | null = null;
  let fence: { char: string; len: number } | null = null;
  for (const line of body.replace(/\r\n?/g, "\n").split("\n")) {
    const m = line.match(/^(#{2,3})\s+(.+?)\s*$/);
    if (m) {
      const level = m[1].length;
      const heading = m[2];
      const field = isTemplateHeading(heading);
      // 二级字段内保留普通三级小标题。只有表单的三级字段能结束未闭合的代码块。
      const startsSection = level === 2
        ? !fence && field
        : field || (!fence && cur?.level !== 2);
      if (startsSection) {
        fence = null;
        if (cur) out.push({ heading: cur.heading, content: cur.lines.join("\n").trim() });
        cur = { level, heading, lines: [] };
        continue;
      }
    }
    if (fence) {
      const close = line.match(/^\s{0,3}(`{3,}|~{3,})\s*$/);
      if (close && close[1][0] === fence.char && close[1].length >= fence.len) fence = null;
    } else {
      const open = line.match(/^\s{0,3}(`{3,}|~{3,})(.*)$/);
      if (open && (open[1][0] === "~" || !open[2].includes("`"))) {
        fence = { char: open[1][0], len: open[1].length };
      }
    }
    if (cur) cur.lines.push(line);
  }
  if (cur) out.push({ heading: cur.heading, content: cur.lines.join("\n").trim() });
  return out;
}

interface ExtractedGithubLink {
  url: string;
  repo: string;
}

function extractGithubLinks(text: string): ExtractedGithubLink[] {
  const matches = text.match(/https?:\/\/(?:www\.)?github\.com\/[^\s)）\]>'"`”’】》]+/gi);
  if (!matches) return [];
  const out: ExtractedGithubLink[] = [];
  for (const raw of matches) {
    const cleaned = raw.replace(/[.,;!?。，、；：！？]+$/, "").replace(/#$/, "");
    let parsed: URL;
    try {
      parsed = new URL(cleaned);
    } catch {
      continue;
    }
    if (!["http:", "https:"].includes(parsed.protocol)) continue;
    if (!/^(?:www\.)?github\.com$/i.test(parsed.hostname)) continue;
    const segs = parsed.pathname.split("/").filter(Boolean);
    if (segs.length < 2) continue;
    if (GITHUB_RESERVED_OWNERS.has(segs[0].toLowerCase())) continue;
    const repo = parseProject(`${segs[0]}/${segs[1]}`);
    if (!repo.includes("/")) continue;
    out.push({ url: cleaned, repo });
  }
  return out;
}

export function parseHelpBody(body: string | null): ParsedHelpBody {
  const rawBody = body ?? "";
  const sections = splitSections(rawBody);
  const pick = (prefix: string) => cleanSection(sections.find((s) => s.heading.startsWith(prefix))?.content ?? "");
  const projectField = pick("项目或原 Issue 链接");

  const fieldLinks = extractGithubLinks(projectField);
  let selected: ExtractedGithubLink | null = fieldLinks[0] ?? null;
  let repo = selected?.repo ?? "";

  // 项目字段若直接写了 owner/repo 纯文本（或反引号包裹），优先采信，不被正文里的其他链接覆盖
  if (!selected && projectField) {
    const plain = parseProject(projectField.replace(/^`+|`+$/g, ""));
    if (plain.includes("/")) repo = plain;
  }

  // 项目字段未解析出仓库时，才从正文兜底提取，并跳过主仓库自身链接
  if (!selected && !repo) {
    const bodyLink = extractGithubLinks(rawBody).find(
      (link) => link.repo.toLowerCase() !== MAIN_REPO.toLowerCase(),
    );
    if (bodyLink) {
      selected = bodyLink;
      repo = bodyLink.repo;
    }
  }

  const projectUrl =
    selected && selected.url.replace(/\/+$/, "").toLowerCase() !== MAIN_REPO_URL.toLowerCase()
      ? selected.url
      : null;
  const problem = pick("你卡在哪里");
  const repro = pick("复现步骤");
  const goal = pick("希望得到什么帮助");
  return { projectUrl, repo, problem, repro, goal };
}

export function cleanIssueTitle(title: string): string {
  return title.replace(/^\s*\[求助\]\s*/u, "").trim() || title.trim();
}

export function isHelpIssue(issue: { title: string; pull_request?: unknown }): boolean {
  return !issue.pull_request && /^\s*\[求助\]/u.test(issue.title);
}

export function githubStatus(issue: { state: string }): RequestStatus {
  // GitHub 只有 open / closed 两种状态；closed 的求助帖统一显示「已关闭」
  return issue.state === "closed" ? "closed" : "open";
}

export function issueToRequest(issue: GhIssueRaw, comments?: HelpRequest["comments"]): HelpRequest {
  const parsed = parseHelpBody(issue.body);
  const title = cleanIssueTitle(issue.title);
  const summary = parsed.problem || title;
  return {
    id: `gh-${issue.number}`,
    source: "github",
    repo: parsed.repo,
    title,
    projectUrl: parsed.projectUrl,
    issueUrl: issue.html_url || `${MAIN_REPO_URL}/issues/${issue.number}`,
    issueNumber: String(issue.number),
    summary,
    repro: parsed.repro,
    goal: parsed.goal,
    status: githubStatus(issue),
    authorId: null,
    author: issue.user?.login ?? "unknown",
    authorImage: issue.user?.avatar_url ?? null,
    createdAt: new Date(issue.created_at).toISOString(),
    commentCount: comments !== undefined ? comments.length : (issue.comments || 0),
    comments: comments ?? [],
  };
}

/* ── GitHub 拉取（带 60s 内存缓存） ───────────────────────────────────── */

interface CacheEntry<T> {
  at: number;
  value: T;
}

interface Pages<T> {
  ok: boolean;
  error?: string;
  items: T[];
}

// Follow GitHub's raw pages even if a page contains no help issues.
// Preserve opaque cursors in Link, but never send credentials to another origin.
async function fetchPages<T>(endpoint: string, key: (item: T) => number, include?: (item: T) => boolean): Promise<Pages<T>> {
  let url = new URL(endpoint);
  const visited = new Set<string>();
  const seen = new Set<number>();
  const items: T[] = [];
  const fail = (error: string) => ({ ok: false, error, items });
  try {
    for (;;) {
      if (url.origin !== API || visited.has(url.href)) return fail("INVALID_PAGINATION");
      visited.add(url.href);
      const response = await fetch(url.href, {
        headers: headers(),
        cache: "no-store",
        redirect: "error",
        signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
      });
      if (!response.ok) return fail(httpError(response.status));
      const data: T[] = await response.json();
      if (!Array.isArray(data)) return fail("INVALID_RESPONSE");
      for (const item of data) {
        const id = key(item);
        if (!seen.has(id) && (!include || include(item))) items.push(item);
        seen.add(id);
      }
      const link = response.headers.get("link") ?? "";
      const next = link.match(/<([^>]+)>\s*;\s*rel="next"/i);
      if (!next) return { ok: true, items };
      url = new URL(next[1], url);
    }
  } catch {
    return fail("NETWORK");
  }
}

// Concurrent readers share one traversal. Never cache an incomplete page set.
function cachedPages<T>(ttl: number) {
  const cache = new Map<number, CacheEntry<Pages<T>>>();
  const pending = new Map<number, Promise<Pages<T>>>();
  return (id: number, load: () => Promise<Pages<T>>, force = false): Promise<Pages<T>> => {
    const entry = cache.get(id);
    if (!force && entry && Date.now() - entry.at < ttl) return Promise.resolve(entry.value);
    const current = pending.get(id);
    if (current) return current;
    const task = load().then((value) => {
      if (value.ok) {
        const now = Date.now();
        for (const [key, old] of cache) if (now - old.at >= MAX_CACHE_AGE_MS) cache.delete(key);
        cache.set(id, { at: now, value });
        return value;
      }
      const transient = value.error === "RATE_LIMITED" || value.error === "NETWORK"
        || /^HTTP 5\d\d$/.test(value.error ?? "");
      if (!transient || !entry || Date.now() - entry.at >= MAX_CACHE_AGE_MS) {
        cache.delete(id);
        return value;
      }
      // 不重置时间，下一次访问可立即重试。已有新一页数据时保留本次结果。
      if (!force && value.items.length === 0 && entry.value.items.length > 0) {
        return { ok: false, error: value.error, items: entry.value.items };
      }
      return value;
    }).finally(() => pending.delete(id));
    pending.set(id, task);
    return task;
  };
}

const issuePages = cachedPages<GhIssueRaw>(LIST_TTL_MS);
const commentPages = cachedPages<GhCommentRaw>(COMMENTS_TTL_MS);

// A single snapshot covers all cards. Never reuse a stale roster on a failed read.
const rosterPages = cachedPages<Record<string, unknown>>(LIST_TTL_MS);
export async function fetchClaimRoster() {
  const result = await rosterPages(0, async () => {
    try {
      const response = await fetch(`${API}/repos/${MAIN_REPO}/contents/data/claims.json?ref=main`, {
        headers: { ...headers(), Accept: "application/vnd.github.raw+json" },
        cache: "no-store", redirect: "error", signal: AbortSignal.timeout(5000),
      });
      if (response.ok) {
        const data = await response.json();
        if (data && typeof data === "object" && !Array.isArray(data)) return { ok: true, items: [data] };
      }
    } catch { /* Still show the request and its discussion. */ }
    return { ok: false, error: "NO_ROSTER", items: [] };
  });
  return result.ok ? result.items[0] : undefined;
}

export async function fetchMainRepoIssues(force = false) {
  const result = await issuePages(0, () => fetchPages<GhIssueRaw>(
    `${API}/repos/${MAIN_REPO}/issues?state=all&per_page=100&sort=created&direction=desc`,
    (issue) => issue.number, isHelpIssue,
  ), force);
  return { ok: result.ok, error: result.error, issues: result.items };
}

export async function fetchIssue(
  number: number,
): Promise<{ ok: boolean; error?: string; issue?: GhIssueRaw }> {
  if (!Number.isSafeInteger(number) || number < 1) return { ok: false, error: "NOT_FOUND" };
  // 复用列表结果。若列表刷新不全或有新帖，再单独查原帖。
  const list = await fetchMainRepoIssues();
  const hit = list.issues.find((i) => i.number === number);
  if (hit) return { ok: true, issue: hit };
  try {
    const res = await fetch(`${API}/repos/${MAIN_REPO}/issues/${number}`, {
      headers: headers(),
      next: { revalidate: 60 },
      signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
    });
    if (!res.ok) return { ok: false, error: httpError(res.status) };
    const issue = (await res.json()) as GhIssueRaw;
    if (!isHelpIssue(issue)) return { ok: false, error: "NOT_FOUND" };
    return { ok: true, issue };
  } catch {
    return { ok: false, error: "NETWORK" };
  }
}

export async function fetchIssueComments(number: number) {
  const result = await commentPages(number, () => fetchPages<GhCommentRaw>(
    `${API}/repos/${MAIN_REPO}/issues/${number}/comments?per_page=100&sort=created&direction=asc`,
    (comment) => comment.id,
  ));
  return { ok: result.ok, error: result.error, comments: result.items };
}

/** 主仓库 Issue 的一级评论 → RequestComment（只读展示） */
export function commentToRequestComment(c: GhCommentRaw): HelpRequest["comments"][number] {
  const text = (c.body ?? "").trim();
  return {
    id: c.id,
    author: c.user?.login ?? "unknown",
    authorImage: c.user?.avatar_url ?? null,
    text,
    createdAt: new Date(c.created_at).toISOString(),
  };
}

/** 主仓库里全部 `[求助]` Issue（新的在前） */
export async function listGithubRequests(): Promise<{ ok: boolean; error?: string; requests: HelpRequest[] }> {
  const res = await fetchMainRepoIssues();
  const requests = res.issues.map((i) => issueToRequest(i));
  requests.sort((a, b) => (a.createdAt < b.createdAt ? 1 : a.createdAt > b.createdAt ? -1 : 0));
  return { ok: res.ok, error: res.error, requests };
}
