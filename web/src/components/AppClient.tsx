"use client";

import dynamic from "next/dynamic";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  CLAIM_BOARD_URL,
  CONTRIBUTION_FORM_URL,
  CONTRIBUTIONS_URL,
  HELP_FORM_URL,
  HONOR_WALL_URL,
  MAIN_REPO,
  MAIN_REPO_URL,
  SITE_URL,
} from "@/lib/repo";
import { SOURCE_LABEL, STATUS_LABEL, type HelpRequest } from "@/lib/types";
import { cardPreview, DEFAULT_FILTER, getWallPage, type WallFilter } from "@/lib/wall";
import { OFFICIAL_GROUPS } from "@/lib/groups";
import { Avatar, Icon } from "./Icon";
import { JoinGroups } from "./JoinGroups";
import { ClaimSlots } from "./ClaimSlots";
import { timeAgo } from "./time";

const CommentMarkdown = dynamic(() => import("./CommentMarkdown"));

type Route = { page: "home" } | { page: "detail"; id: string } | { page: "join" };

function parseHash(hash: string): Route {
  const h = hash.replace(/^#/, "");
  const m = h.match(/^a\/((?:gh|site)-[1-9]\d*)$/);
  if (m) return { page: "detail", id: m[1] };
  if (h === "join") return { page: "join" };
  return { page: "home" };
}

interface Feed {
  requests: HelpRequest[];
  sourceError?: string | null;
  githubCount?: number;
  siteCount?: number;
}

const COMMENTS_PER_PAGE = 10;

function Pager({ label, heading, page, pages, onChange }: {
  label: string;
  heading: string;
  page: number;
  pages: number;
  onChange: (page: number) => void;
}) {
  if (pages < 2) return null;
  function jump(value: number) {
    onChange(value);
    const target = document.getElementById(heading);
    target?.focus({ preventScroll: true });
    target?.scrollIntoView({ block: "start" });
  }
  return (
    <nav aria-label={label} className="pager">
      <button className="btn outline" type="button" disabled={page <= 1} onClick={() => jump(page - 1)}>上一页</button>
      <span aria-live="polite" aria-atomic="true">第 {page} / {pages} 页</span>
      <button className="btn outline" type="button" disabled={page >= pages} onClick={() => jump(page + 1)}>下一页</button>
    </nav>
  );
}

function RequestPreview({ item, onOpen }: { item: HelpRequest; onOpen: () => void }) {
  const { title, excerpt } = cardPreview(item);
  return (
    <>
      <h3 className="card-title">
        <a className="repo-link" href={`#a/${item.id}`} onClick={(e) => { e.preventDefault(); onOpen(); }}>
          <span className="od-clamp-3">{title}</span>
        </a>
      </h3>
      {excerpt && <p className="request od-clamp-2">{excerpt}</p>}
    </>
  );
}

function ext(href: string): { href: string; target: string; rel: string } {
  return { href, target: "_blank", rel: "noopener noreferrer" };
}

export function AppClient() {
  const [requests, setRequests] = useState<HelpRequest[]>([]);
  const [meta, setMeta] = useState<{ sourceError: string | null; githubCount: number; siteCount: number }>({
    sourceError: null,
    githubCount: 0,
    siteCount: 0,
  });
  const [route, setRoute] = useState<Route>({ page: "home" });
  const [filter, setFilter] = useState<WallFilter>(DEFAULT_FILTER);
  const [showGuide, setShowGuide] = useState(false);
  const [page, setPage] = useState(1);
  const [loaded, setLoaded] = useState(false);
  const showCounts = loaded && !meta.sourceError;

  function chooseFilter(value: WallFilter) {
    setFilter(value);
    setPage(1);
  }

  function showWall(value: WallFilter) {
    chooseFilter(value);
    const heading = document.getElementById("wall-title");
    heading?.focus({ preventScroll: true });
    heading?.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" });
  }

  // 路由同步（只认 #home 和 #a/<id>；旧的 #new / #mine 等回首页）
  useEffect(() => {
    const sync = () => setRoute(parseHash(window.location.hash));
    sync();
    window.addEventListener("hashchange", sync);
    window.addEventListener("popstate", sync);
    return () => {
      window.removeEventListener("hashchange", sync);
      window.removeEventListener("popstate", sync);
    };
  }, []);

  const go = useCallback((target: string) => {
    const hash = "#" + target;
    if (window.location.hash !== hash) history.pushState(null, "", hash);
    setRoute(parseHash(hash));
    window.scrollTo(0, 0);
  }, []);

  const refresh = useCallback(async () => {
    try {
      const r = await fetch("/api/requests", { cache: "no-store" });
      if (!r.ok) throw new Error("Feed unavailable");
      const j = (await r.json()) as Feed;
      if (Array.isArray(j.requests)) setRequests(j.requests);
      setMeta({
        sourceError: j.sourceError ?? null,
        githubCount: j.githubCount ?? 0,
        siteCount: j.siteCount ?? 0,
      });
    } catch {
      setMeta((m) => ({ ...m, sourceError: "NETWORK" }));
    } finally {
      setLoaded(true);
    }
  }, []);

  useEffect(() => {
    void refresh();
    const onReturn = () => { if (!document.hidden) void refresh(); };
    document.addEventListener("visibilitychange", onReturn);
    return () => document.removeEventListener("visibilitychange", onReturn);
  }, [refresh]);

  const { statuses, counts, cards, current, pages } = useMemo(
    () => getWallPage(requests, filter, page), [requests, filter, page],
  );

  useEffect(() => {
    if (filter !== "all" && !statuses.includes(filter)) chooseFilter("all");
  }, [filter, statuses]);

  return (
    <>
      <header className="topbar" id="home">
        <div className="header wrap">
          <a className="brand" href="#home" onClick={(e) => { e.preventDefault(); go("home"); }}>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src="/images/logo.svg" width="36" height="36" alt="" />
            算力下乡
          </a>
          <nav className="nav" aria-label="主导航">
            <a href="#home" aria-current={route.page === "home" ? "page" : undefined} onClick={(e) => { e.preventDefault(); go("home"); }}>
              求助墙
            </a>
            <a {...ext(HELP_FORM_URL)}>发起求助</a>
            <a {...ext(CONTRIBUTION_FORM_URL)}>登记贡献</a>
            <a {...ext(CONTRIBUTIONS_URL)}>贡献成果</a>
          </nav>
          <div className="user" id="user">
            <a className="btn github" {...ext(MAIN_REPO_URL)} aria-label={`在 GitHub 打开算力下乡主仓库 ${MAIN_REPO}`}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src="/images/github.svg" alt="" width="20" height="20" />
              主仓库
            </a>
          </div>
        </div>
      </header>

      <main>
        {route.page === "home" ? (
          <>
            <section className="hero" id="hero" aria-labelledby="slogan">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img className="meadow" src="/images/meadow.png" width="480" height="108" alt="" />
              <div className="hero-inner wrap">
                <div className="hero-copy">
                  <h1 id="slogan" tabIndex={-1}>
                    显卡不摸鱼，<span>算力来串门。</span>
                  </h1>
                  <p>用闲着的算力、时间和经验，帮开源项目解决一个小问题。</p>
                  <div className="hero-actions">
                    <button type="button" className="btn primary" onClick={() => showWall(DEFAULT_FILTER)}>
                      我想搭把手
                      <Icon name="down" size={18} />
                    </button>
                    <a className="btn secondary" {...ext(HELP_FORM_URL)}>
                      <Icon name="plus" size={18} />
                      我需要帮助
                    </a>
                  </div>
                </div>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img className="gpu" src="/images/gpu.png" alt="一张带着爱心来串门的像素显卡" width="190" height="108" />
              </div>
            </section>

            <section className="wall wrap" id="wall" aria-labelledby="wall-title">
              <div className="wall-header">
                <h2 id="wall-title" tabIndex={-1}>
                  求助墙
                </h2>
                <div className="filters" role="group" aria-label="按状态筛选">
                  {statuses.map((s) => (
                    <button key={s} type="button" className="filter" aria-pressed={filter === s} onClick={() => chooseFilter(s)}>
                      {STATUS_LABEL[s]} {showCounts && <span>{counts[s]}</span>}
                    </button>
                  ))}
                  <button type="button" className="filter" aria-pressed={filter === "all"} onClick={() => chooseFilter("all")}>
                    全部 {showCounts && <span>{requests.length}</span>}
                  </button>
                </div>
                <button type="button" className="text-link guide-toggle" aria-expanded={showGuide}
                  aria-controls="help-guide" onClick={() => setShowGuide(!showGuide)}>
                  <Icon name="repo" size={17} /> 新手指南 <Icon name="chevron" size={15} />
                </button>
              </div>

              <div className="help-guide" id="help-guide" hidden={!showGuide}>
                <div>
                  <h3>挑一件能帮的事</h3>
                  <p>试用、复现问题、补文档都能帮上忙。先看名额和已有分工。只想补充线索，直接在原帖留言就好。</p>
                </div>
                <div>
                  <h3>在原帖认领</h3>
                  <p>发一条新评论，首行单独写 <code>/认领</code>，第二行说明分工。等名字出现在<a {...ext(CLAIM_BOARD_URL)}>认领看板</a>上再开工。</p>
                </div>
                <div>
                  <h3>把结果带回来</h3>
                  <p>名额保留 72 小时。完成后另发评论，首行写 <code>/完成</code>，下一行附交付链接和验证结果。<a {...ext(`${MAIN_REPO_URL}/blob/main/CONTRIBUTING.md`)}>查看完整规则</a></p>
                </div>
              </div>

              {meta.sourceError ? (
                <div className="panel wall-alert" role="status">
                  {meta.sourceError === "RATE_LIMITED"
                    ? "暂时触发了 GitHub 匿名访问频率限制，求助列表可能未能完整更新。请稍后刷新，或"
                    : "求助列表未能完整加载。请稍后刷新，或"}
                  <a className="text-link" {...ext(`${MAIN_REPO_URL}/issues`)}>直接查看主仓库</a>。
                </div>
              ) : null}

              {!loaded && <p className="wall-note" role="status">正在读取求助…</p>}
              {cards.length > 0 ? (
                <div className="cards od-grid" id="cards">
                  {cards.map((item) => (
                    <article className="card" key={item.id}>
                      <div className="card-top od-row">
                        <p className="repo" title={item.repo || undefined}>
                          <Icon name="repo" size={16} />
                          <span className="od-truncate">{item.repo || "未填项目链接"}</span>
                        </p>
                        <span className={`status ${item.status}`}>{STATUS_LABEL[item.status]}</span>
                      </div>
                      <RequestPreview item={item} onOpen={() => go(`a/${item.id}`)} />
                      <ClaimSlots item={item} />
                      <div className="card-foot">
                        <span className="by">
                          <Avatar login={item.author} image={item.authorImage} />
                          <span className="od-truncate">{item.author}</span>
                        </span>
                        {item.source === "site" && <span className="src-badge site">站内登记</span>}
                        {item.issueUrl && item.source === "github" ? (
                          <a
                            className="issue-link"
                            {...ext(item.issueUrl)}
                            aria-label={`在 GitHub 打开 ${MAIN_REPO} 的原帖 #${item.issueNumber}`}
                          >
                            <span className="src-badge github">主仓库 Issue #{item.issueNumber}</span>
                            <Icon name="external" size={16} />
                          </a>
                        ) : null}
                        <span className="divider" aria-hidden="true" />
                        <a
                          className="comments-link"
                          href={`#a/${item.id}`}
                          aria-label={`查看 ${item.repo || item.title || "这条求助"} 的 ${item.commentCount} 条评论`}
                          onClick={(e) => { e.preventDefault(); go(`a/${item.id}`); }}
                        >
                          <Icon name="comment" size={17} />
                          {item.commentCount}
                        </a>
                      </div>
                    </article>
                  ))}
                </div>
              ) : loaded && !meta.sourceError ? (
                <div className="panel empty" id="no-results">
                  <p role="status">{filter === "all" ? "现在还没有求助，欢迎来发起第一条。" : `暂时没有「${STATUS_LABEL[filter]}」的项目。`}</p>
                  {filter !== "all" ? (
                    <button type="button" className="text-link" onClick={() => showWall("all")}>
                      查看全部
                    </button>
                  ) : null}
                </div>
              ) : null}
              <Pager label="求助墙分页" heading="wall-title" page={current} pages={pages} onChange={setPage} />
              {loaded && requests.length > 0 && (
                <p className="wall-note">
                  求助来自主仓库 <a {...ext(MAIN_REPO_URL)}>{MAIN_REPO}</a> 的 [求助] Issue
                  {meta.siteCount > 0 ? `，另有 ${meta.siteCount} 条站内早期登记` : ""}。认领和讨论请回到原帖。
                </p>
              )}
            </section>

            <section className="wrap source" id="source" aria-labelledby="source-title">
              <div className="panel source-card">
                <div className="source-mark" aria-hidden="true">
                  <Icon name="star" size={26} />
                </div>
                <div className="source-copy">
                  <h2 id="source-title">
                    算力下乡 · 赛博扶贫
                    <span>把闲着的算力、时间和经验，用在真实的开发问题上。</span>
                  </h2>
                  <p className="source-line">
                    <span className="source-tag">主仓库</span>
                    <a className="source-repo" {...ext(MAIN_REPO_URL)}>
                      {MAIN_REPO}
                      <Icon name="external" size={15} />
                    </a>
                    <span className="source-desc">小白龙 Mars 发起 · 求助 / 贡献 / 网站源码（web/）都在这里</span>
                  </p>
                  <p className="source-line">
                    <span className="source-tag secondary">官网</span>
                    <a className="source-repo" {...ext(SITE_URL)}>
                      mutualgrid.online
                      <Icon name="external" size={15} />
                    </a>
                    <span className="source-desc">你正在看的这个网站 · 代码在主仓库 web/ 目录</span>
                  </p>
                  <p className="source-line">
                    <span className="source-tag secondary">群聊</span>
                    <a className="source-repo" href="#join" onClick={(e) => { e.preventDefault(); go("join"); }}>
                      加入算力下乡服务区
                      <Icon name="arrow" size={15} />
                    </a>
                    <span className="source-desc">{"官方" + [...new Set(OFFICIAL_GROUPS.filter((g) => !g.full).map((g) => g.platform + "群"))].join(" · ") + " · 扫码或搜群号"}</span>
                  </p>
                  <p className="source-line">
                    <span className="source-tag secondary">贡献</span>
                    <a className="source-repo" {...ext(CONTRIBUTION_FORM_URL)}>
                      登记贡献
                      <Icon name="external" size={15} />
                    </a>
                    <a className="source-repo" {...ext(CONTRIBUTIONS_URL)}>
                      全体贡献汇总
                      <Icon name="external" size={15} />
                    </a>
                    <a className="source-repo" {...ext(HONOR_WALL_URL)}>
                      志愿者荣誉墙
                      <Icon name="external" size={15} />
                    </a>
                  </p>
                </div>
                <a className="btn star" {...ext(MAIN_REPO_URL)} aria-label={`去 GitHub 给算力下乡主仓库 ${MAIN_REPO} 点个 Star`}>
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src="/images/github.svg" alt="" width="18" height="18" />
                  <Icon name="star" size={16} />
                  给主仓库求 Star
                </a>
              </div>
            </section>
          </>
        ) : route.page === "join" ? (
          <JoinGroups onBack={() => go("home")} />
        ) : (
          <Detail key={route.page === "detail" ? route.id : ""} id={route.page === "detail" ? route.id : ""} listItem={requests.find((r) => r.id === (route.page === "detail" ? route.id : "")) ?? null} onBack={() => go("home")} />
        )}
      </main>

      <noscript>请启用 JavaScript，以便查看求助墙和求助详情。</noscript>
    </>
  );
}

/* ────────────────────────────── 详情 + 原帖评论（只读） ────────────────────────────── */

function Detail({ id, listItem, onBack }: { id: string; listItem: HelpRequest | null; onBack: () => void }) {
  const listItemRef = useRef(listItem);
  listItemRef.current = listItem;

  const [item, setItem] = useState<HelpRequest | null>(
    listItem && listItem.source === "site" ? listItem : null,
  );
  const [loading, setLoading] = useState(!(listItem && listItem.source === "site"));
  const [error, setError] = useState<{ code: string; message: string } | null>(null);
  const [commentPage, setCommentPage] = useState(1);
  const [revision, setRevision] = useState(0);
  useEffect(() => {
    if (!id.startsWith("gh-")) return;
    const onReturn = () => { if (!document.hidden) setRevision(n => n + 1); };
    document.addEventListener("visibilitychange", onReturn);
    return () => document.removeEventListener("visibilitychange", onReturn);
  }, [id]);

  // 直接打开 #a/site-<id> 时，若首页列表先返回，立即可用并解除加载态
  useEffect(() => {
    if (listItem && listItem.source === "site" && !item) {
      setItem(listItem);
      setError(null);
      setLoading(false);
    }
  }, [listItem, item]);

  useEffect(() => {
    let cancelled = false;
    // 主仓库 Issue 的评论只在详情页拉；站内登记列表里已带全量评论
    if (listItemRef.current && listItemRef.current.source === "site") return;
    setLoading(true);
    setError(null);
    fetch(`/api/requests/${id}`, { cache: "no-store" })
      .then(async (r) => {
        let j: { request?: HelpRequest; error?: string } = {};
        try {
          j = (await r.json()) as { request?: HelpRequest; error?: string };
        } catch {
          // 网关返回非 JSON 错误页时按状态码兜底
        }
        if (cancelled) return;
        if (!r.ok) {
          const code = j.error ?? `HTTP_${r.status}`;
          if (code !== "NOT_FOUND" && code !== "BAD_ID" && listItemRef.current) {
            setItem(
              listItemRef.current.source === "github"
                ? { ...listItemRef.current, commentsIncomplete: true }
                : listItemRef.current,
            );
            return;
          }
          setItem(null);
          setError({
            code,
            message:
              code === "NOT_FOUND" || code === "BAD_ID"
                ? "这条求助不存在，或者已经从主仓库删掉了。"
                : code === "RATE_LIMITED"
                  ? "暂时触发了 GitHub 匿名访问频率限制，请稍后重试。"
                  : "加载失败，请稍后重试。",
          });
          return;
        }
        if (j.request) {
          setItem(j.request);
        } else {
          setItem(null);
          setError({ code: "INVALID_RESPONSE", message: "加载失败，请稍后重试。" });
        }
      })
      .catch(() => {
        if (cancelled) return;
        if (listItemRef.current) {
          setItem(
            listItemRef.current.source === "github"
              ? { ...listItemRef.current, commentsIncomplete: true }
              : listItemRef.current,
          );
          return;
        }
        setItem(null);
        setError({ code: "NETWORK", message: "网络错误，请稍后重试。" });
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [id, revision]);

  if (loading && !item) {
    return (
      <section className="wrap subpage" id="detail" aria-label="求助详情">
        <BackLink onBack={onBack} />
        <div className="panel empty">正在加载求助详情…</div>
      </section>
    );
  }

  if (!item) {
    const ghMatch = id.match(/^gh-([1-9]\d*)$/);
    const directIssueUrl =
      ghMatch && error?.code !== "NOT_FOUND" && error?.code !== "BAD_ID"
        ? `${MAIN_REPO_URL}/issues/${ghMatch[1]}`
        : null;
    return (
      <section className="wrap subpage" id="detail" aria-label="求助详情">
        <BackLink onBack={onBack} />
        <div className="panel empty">
          <p>{error?.message ?? "找不到这条求助。"}</p>
          {directIssueUrl ? (
            <a className="text-link" {...ext(directIssueUrl)}>
              直接去 GitHub 查看原帖 #{ghMatch?.[1]}
            </a>
          ) : null}
        </div>
      </section>
    );
  }

  const isGithub = item.source === "github";
  const commentPages = Math.ceil(item.comments.length / COMMENTS_PER_PAGE);
  const currentPage = Math.max(1, Math.min(commentPages, commentPage));
  const replies = item.comments.slice((currentPage - 1) * COMMENTS_PER_PAGE, currentPage * COMMENTS_PER_PAGE);
  const posted = timeAgo(item.createdAt);

  return (
    <section className="wrap subpage" id="detail" aria-label="求助详情">
      <BackLink onBack={onBack} />
      <article className="panel sheet">
        <div className="od-row-top card-top">
          <h1 className="page-heading" id="detail-title" tabIndex={-1}>
            {item.repo || (isGithub ? `主仓库求助 #${item.issueNumber}` : "站内登记")}
          </h1>
          <span className="card-tags">
            <span className={`src-badge ${item.source}`}>{SOURCE_LABEL[item.source]}</span>
            <span className={`status ${item.status}`}>{STATUS_LABEL[item.status]}</span>
          </span>
        </div>
        {item.title ? <p className="detail-title">{item.title}</p> : null}
        <div className="od-cluster posted">
          <Avatar login={item.author} image={item.authorImage} />
          <strong>{item.author}</strong>
          <time dateTime={posted.iso} title={posted.title}>
            {posted.text}
          </time>
        </div>
        <p className="description">{item.summary}</p>
        {item.repro ? (
          <div className="detail-block">
            <h2>复现步骤、环境和已尝试的方法</h2>
            <p>{item.repro}</p>
          </div>
        ) : null}
        {item.goal ? (
          <div className="detail-block">
            <h2>希望得到什么帮助</h2>
            <p>{item.goal}</p>
          </div>
        ) : null}
        <div className="issue-strip od-row">
          <Icon name="issue" />
          <span>
            {isGithub
              ? `主仓库原帖 #${item.issueNumber}`
              : item.issueUrl
                ? `GitHub Issue #${item.issueNumber}`
                : "站内登记（未附 issue）"}
          </span>
          {item.issueUrl ? (
            <a
              className="issue-link"
              {...ext(item.issueUrl)}
              aria-label={isGithub ? `在 GitHub 打开 ${MAIN_REPO} 的原帖 #${item.issueNumber}` : `在 GitHub 打开 Issue`}
            >
              {isGithub ? "看原帖" : "看 issue"}
              <Icon name="external" size={16} />
            </a>
          ) : null}
        </div>

        {isGithub && item.issueUrl ? (
          <>
            <ClaimSlots item={item} detail />
            <div className="detail-cta claim-actions">
              <a className="btn primary" {...ext(item.issueUrl)}>
                <img src="/images/github.svg" alt="" width="18" height="18" />
                去原帖评论 / 更新进度
              </a>
              {item.status !== "closed" && (
                <button type="button" className="btn outline" disabled={loading} onClick={() => setRevision(n => n + 1)}>
                  {loading ? "核对中…" : "刷新名额"}
                </button>
              )}
            </div>
          </>
        ) : (
          <div className="detail-cta">
            <p className="hint">
              这是网站早期的站内登记，现在只读展示；请到主仓库 <a className="text-link" {...ext(HELP_FORM_URL)}>提交求助</a>，或找到对应 Issue 更新进度。
            </p>
          </div>
        )}
      </article>

      <section className="panel sheet conversation">
        <h2 id="discussion" tabIndex={-1}>
          {isGithub ? "原帖评论" : "评论"} <span>{item.commentCount}</span>
        </h2>
        {isGithub ? (
          <p className="conv-note">以下评论读取自主仓库原帖，只读展示。请到 GitHub 原帖回复。</p>
        ) : (
          <p className="conv-note">这条记录是网站早期的站内登记，评论只读展示。</p>
        )}
        {item.commentsIncomplete ? (
          <p className="panel wall-alert" role="status">评论未能完整加载。
            <a className="text-link" {...ext(item.issueUrl ?? MAIN_REPO_URL)}>去原帖查看全部评论</a>
          </p>
        ) : null}
        {item.comments.length > 0 ? (
          <ul className="replies">
            {replies.map((c) => {
              const ta = timeAgo(c.createdAt);
              return (
                <li className="od-row-top reply" key={c.id}>
                  <Avatar login={c.author} image={c.authorImage} size={36} />
                  <div className="od-fill">
                    <div className="od-cluster">
                      <strong>{c.author}</strong>
                      {c.author === item.author ? <span className="author">作者</span> : null}
                      <time dateTime={ta.iso} title={ta.title}>
                        {ta.text}
                      </time>
                    </div>
                    {isGithub ? <CommentMarkdown text={c.text} /> : <p>{c.text}</p>}
                  </div>
                </li>
              );
            })}
          </ul>
        ) : item.commentsIncomplete ? null : item.source === "github" && item.commentCount > 0 ? (
          <div className="panel empty">暂时读不到原帖评论（可能触发了 GitHub 匿名访问频率限制）。<a className="text-link" {...ext(item.issueUrl ?? MAIN_REPO_URL)}>直接去 GitHub 看原帖</a></div>
        ) : (
          <p className="hint conv-empty">还没有评论。</p>
        )}
        <Pager label="评论分页" heading="discussion" page={currentPage} pages={commentPages} onChange={setCommentPage} />
        {isGithub && item.issueUrl ? (
          <div className="conv-foot">
            <a className="btn outline" {...ext(item.issueUrl)}>
              <Icon name="comment" size={17} />
              去原帖参与讨论
            </a>
          </div>
        ) : null}
      </section>
    </section>
  );
}

function BackLink({ onBack }: { onBack: () => void }) {
  return (
    <a
      className="back"
      href="#home"
      onClick={(e) => {
        e.preventDefault();
        onBack();
      }}
    >
      <Icon name="back" />
      返回求助墙
    </a>
  );
}
