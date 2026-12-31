const test = require("node:test");
const assert = require("node:assert/strict");
const {
  splitSections,
  parseHelpBody,
  cleanIssueTitle,
  isHelpIssue,
  issueToRequest,
  fetchMainRepoIssues,
  fetchIssue,
  fetchIssueComments,
} = require("../build/tests/github-issues.js");
const { getFeedItem } = require("../build/tests/feed.js");
const { parseProject, parseIssueUrl } = require("../build/tests/validation.js");
const { OFFICIAL_GROUPS, isGroupQrExpired, formatExpiry } = require("../build/tests/groups.js");

function makeIssue(overrides = {}) {
  return {
    number: 42,
    title: "[求助] 示例问题",
    body: "### 项目或原 Issue 链接\n\nhttps://github.com/foo/bar\n\n### 你卡在哪里？\n\n卡住了",
    state: "open",
    user: { login: "alice", avatar_url: "https://avatars.githubusercontent.com/u/1" },
    html_url: "https://github.com/wanhenger/suanli-xiaxiang/issues/42",
    created_at: "2026-12-30T00:00:00Z",
    updated_at: "2026-12-30T00:00:00Z",
    comments: 0,
    ...overrides,
  };
}

function mockFetchQueue(t, responses) {
  const calls = [];
  t.mock.method(global, "fetch", async (url) => {
    calls.push(String(url));
    const next = responses.shift();
    if (!next) throw new Error("Unexpected fetch: " + url);
    if (next instanceof Error) throw next;
    return next;
  });
  return calls;
}

test("parseProject normalizes GitHub URLs with query/hash/slashes and rejects unsafe input", () => {
  assert.equal(parseProject("https://github.com/foo/bar?tab=readme-ov-file"), "foo/bar");
  assert.equal(parseProject("https://www.github.com/foo/bar#readme"), "foo/bar");
  assert.equal(parseProject("https://github.com/foo/bar.git///"), "foo/bar");
  assert.equal(parseProject("foo/bar"), "foo/bar");
  assert.equal(parseProject("javascript:alert(1)"), "");
  assert.equal(parseProject("https://github.com/foo/.."), "");
  assert.equal(parseProject("foo/bar?tab=1"), "");
  assert.equal(parseIssueUrl("https://www.github.com/foo/bar/issues/12?x=1")?.number, "12");
  assert.equal(parseIssueUrl("https://github.com/foo/bar/issues/0"), null);
});

test("splitSections preserves ### comments inside fenced code blocks and handles CRLF/CR", () => {
  const body = [
    "### 项目或原 Issue 链接",
    "",
    "https://github.com/foo/bar",
    "",
    "### 复现步骤、环境和已尝试的方法",
    "",
    "```bash",
    "### 启动脚本",
    "npm start",
    "```",
    "随后报错",
    "",
    "### 希望得到什么帮助？",
    "",
    "帮定位原因",
  ].join("\r\n");

  const parsed = parseHelpBody(body);
  assert.equal(parsed.repo, "foo/bar");
  assert.match(parsed.repro, /### 启动脚本/);
  assert.match(parsed.repro, /随后报错/);
  assert.equal(parsed.goal, "帮定位原因");

  // Unclosed fence must not swallow subsequent official template headings.
  const unclosed = "### 你卡在哪里？\r\r```js\rconst x = 1;\r### 希望得到什么帮助？\r\r修一下";
  const parsedUnclosed = parseHelpBody(unclosed);
  assert.match(parsedUnclosed.problem, /const x = 1;/);
  assert.equal(parsedUnclosed.goal, "修一下");

  assert.equal(splitSections("").length, 0);
});

test("issueToRequest keeps the three manually written ## fields from a post like #47", () => {
  const body = [
    "Project: Example",
    "**项目或原 Issue 链接**：暂无公开仓库",
    "## 你卡在哪里？",
    "协作过程无法回放。",
    "## 复现步骤、环境和已尝试的方法",
    "三台设备轮流发消息。",
    "## 希望得到什么帮助？",
    "1. 提供模拟器",
    "2. 验证重放",
  ].join("\r\n");
  const item = issueToRequest(makeIssue({ body }));
  assert.equal(item.summary, "协作过程无法回放。");
  assert.equal(item.repro, "三台设备轮流发消息。");
  assert.equal(item.goal, "1. 提供模拟器\n2. 验证重放");
  assert.equal(item.projectUrl, null);
});

test("## fields preserve subheadings and fenced examples alongside standard ### fields", () => {
  const problem = "说明\n### 运行日志\n~~~md\n## 希望得到什么帮助？\n示例\n~~~";
  const repro = "第一步\n## 附注\n第二步";
  const parsed = parseHelpBody([
    "## 项目或原 Issue 链接", "foo/bar",
    "## 你卡在哪里？", problem,
    "### 复现步骤", repro,
    "### 希望得到什么帮助？", "复测",
  ].join("\n"));
  assert.equal(parsed.repo, "foo/bar");
  assert.equal(parsed.problem, problem);
  assert.equal(parsed.repro, repro);
  assert.equal(parsed.goal, "复测");
});

test("parseHelpBody extracts repo from subpaths, queries, backticks, www, and trailing #", () => {
  const urls = [
    ["https://www.github.com/foo/bar", "foo/bar", "https://www.github.com/foo/bar"],
    ["https://github.com/foo/bar?tab=readme-ov-file", "foo/bar", "https://github.com/foo/bar?tab=readme-ov-file"],
    ["https://github.com/foo/bar/tree/main/src", "foo/bar", "https://github.com/foo/bar/tree/main/src"],
    ["https://github.com/foo/bar/blob/main/README.md", "foo/bar", "https://github.com/foo/bar/blob/main/README.md"],
    ["https://github.com/foo/bar/pull/19", "foo/bar", "https://github.com/foo/bar/pull/19"],
    ["https://github.com/foo/bar/issues", "foo/bar", "https://github.com/foo/bar/issues"],
    ["`https://github.com/foo/bar`", "foo/bar", "https://github.com/foo/bar"],
    ["[仓库](https://github.com/foo/bar)", "foo/bar", "https://github.com/foo/bar"],
    ["https://github.com/dkren821/thermoelectric-workbench#", "dkren821/thermoelectric-workbench", "https://github.com/dkren821/thermoelectric-workbench"],
  ];

  for (const [input, expectedRepo, expectedUrl] of urls) {
    const body = `### 项目或原 Issue 链接\n\n${input}\n\n### 你卡在哪里？\n\n问题`;
    const parsed = parseHelpBody(body);
    assert.equal(parsed.repo, expectedRepo, `repo mismatch for ${input}`);
    assert.equal(parsed.projectUrl, expectedUrl, `url mismatch for ${input}`);
  }
});

test("parseHelpBody respects plain owner/repo and ignores main repo or reserved paths in body fallback", () => {
  const plainWithMainRepoInBody = [
    "### 项目或原 Issue 链接",
    "",
    "myorg/myrepo",
    "",
    "### 你卡在哪里？",
    "",
    "参考 https://github.com/wanhenger/suanli-xiaxiang/issues/8",
  ].join("\n");
  assert.equal(parseHelpBody(plainWithMainRepoInBody).repo, "myorg/myrepo");

  const emptyWithMainRepoAndReserved = [
    "### 项目或原 Issue 链接",
    "",
    "_No response_",
    "",
    "### 你卡在哪里？",
    "",
    "延续 https://github.com/wanhenger/suanli-xiaxiang/issues/9 和 https://github.com/orgs/demo/discussions/1",
  ].join("\n");
  const fallbackNone = parseHelpBody(emptyWithMainRepoAndReserved);
  assert.equal(fallbackNone.repo, "");
  assert.equal(fallbackNone.projectUrl, null);

  const emptyWithTargetInBody = [
    "### 项目或原 Issue 链接",
    "",
    "_No response_",
    "",
    "### 你卡在哪里？",
    "",
    "主仓库见 https://github.com/wanhenger/suanli-xiaxiang/issues/9 ，目标项目见 https://github.com/acme/tool/pull/2",
  ].join("\n");
  const fallbackTarget = parseHelpBody(emptyWithTargetInBody);
  assert.equal(fallbackTarget.repo, "acme/tool");
  assert.equal(fallbackTarget.projectUrl, "https://github.com/acme/tool/pull/2");

  const dangerScheme = "### 项目或原 Issue 链接\n\njavascript:alert(1)\n\n### 你卡在哪里？\n\n_No response_";
  const parsedDanger = parseHelpBody(dangerScheme);
  assert.equal(parsedDanger.repo, "");
  assert.equal(parsedDanger.projectUrl, null);
  assert.equal(parsedDanger.problem, "");
});

test("cleanIssueTitle, isHelpIssue, and issueToRequest commentCount boundaries", () => {
  assert.equal(cleanIssueTitle("[求助] 标题"), "标题");
  assert.equal(cleanIssueTitle("[求助]"), "[求助]");
  assert.equal(isHelpIssue({ title: "[求助] hi" }), true);
  assert.equal(isHelpIssue({ title: "[求助] pr", pull_request: {} }), false);

  const raw = makeIssue({ comments: 3 });
  assert.equal(issueToRequest(raw).commentCount, 3);
  // Explicit empty comments array means comments were fetched and there are 0.
  assert.equal(issueToRequest(raw, []).commentCount, 0);
});

test("fetchIssue and getFeedItem distinguish RATE_LIMITED from NOT_FOUND and BAD_ID", async (t) => {
  assert.deepEqual(await getFeedItem("gh-0"), { ok: false, error: "BAD_ID" });
  assert.deepEqual(await getFeedItem("site-0"), { ok: false, error: "BAD_ID" });
  assert.deepEqual(await getFeedItem("gh-999999999999999999999"), { ok: false, error: "BAD_ID" });
  assert.deepEqual(await fetchIssue(0), { ok: false, error: "NOT_FOUND" });

  // Rate limit on list + single issue must return RATE_LIMITED (not NOT_FOUND).
  mockFetchQueue(t, [
    new Response(null, { status: 403 }),
    new Response(null, { status: 429 }),
  ]);
  // Force empty cache first via force=true failure won't overwrite, so expire clock if cached.
  const now = Date.now();
  t.mock.method(Date, "now", () => now + 120_000);
  const limited = await getFeedItem("gh-501");
  assert.deepEqual(limited, { ok: false, error: "RATE_LIMITED" });

  // 410 Gone maps to NOT_FOUND.
  mockFetchQueue(t, [
    Response.json([]),
    new Response(null, { status: 410 }),
  ]);
  t.mock.method(Date, "now", () => now + 240_000);
  const gone = await getFeedItem("gh-502");
  assert.deepEqual(gone, { ok: false, error: "NOT_FOUND" });
});

test("cachedPages falls back to stale cache on page-1 rate limit without refreshing TTL", async (t) => {
  let clock = Date.now() + 600_000;
  t.mock.method(Date, "now", () => clock);

  // 1. Seed fresh cache for issue list.
  mockFetchQueue(t, [Response.json([makeIssue({ number: 77 })])]);
  const fresh = await fetchMainRepoIssues(true);
  assert.equal(fresh.ok, true);
  assert.deepEqual(fresh.issues.map((i) => i.number), [77]);

  // 2. Advance past 60s TTL; page 1 hits 403 rate limit -> keeps cached issue 77 with ok=false.
  clock += 65_000;
  mockFetchQueue(t, [
    new Response(null, { status: 403 }),
    Response.json([makeIssue({ number: 88 })]),
  ]);
  const degraded = await fetchMainRepoIssues();
  assert.equal(degraded.ok, false);
  assert.equal(degraded.error, "RATE_LIMITED");
  assert.deepEqual(degraded.issues.map((i) => i.number), [77]);

  // 3. Immediately retry succeeds because stale fallback did not reset cache TTL.
  const recovered = await fetchMainRepoIssues();
  assert.equal(recovered.ok, true);
  assert.deepEqual(recovered.issues.map((i) => i.number), [88]);
});

test("getFeedItem uses exact 0 commentCount when comments fetch succeeds empty despite stale issue.comments", async (t) => {
  const clock = Date.now() + 900_000;
  t.mock.method(Date, "now", () => clock);

  mockFetchQueue(t, [
    Response.json([makeIssue({ number: 901, comments: 2 })]),
    Response.json([]),
  ]);
  const res = await getFeedItem("gh-901");
  assert.equal(res.ok, true);
  assert.equal(res.request.commentCount, 0);
  assert.equal(res.request.commentsIncomplete, undefined);

  // When comments fetch fails, mark commentsIncomplete and preserve issue.comments count.
  mockFetchQueue(t, [
    new Response(null, { status: 429 }),
  ]);
  const res2 = await fetchIssueComments(902);
  assert.equal(res2.ok, false);
  assert.equal(res2.error, "RATE_LIMITED");
});

test("a deleted thread clears cached comments even if the next retry is rate limited", async (t) => {
  let now = Date.now();
  t.mock.method(Date, "now", () => now);
  for (const status of [404, 410]) {
    const id = 1000 + status;
    mockFetchQueue(t, [
      Response.json([{ id: 1 }]),
      new Response(null, { status }),
      new Response(null, { status: 429 }),
    ]);
    assert.equal((await fetchIssueComments(id)).comments.length, 1);
    now += 61_000;
    const deleted = await fetchIssueComments(id);
    assert.equal(deleted.error, "NOT_FOUND");
    assert.deepEqual(deleted.comments, []);
    assert.deepEqual((await fetchIssueComments(id)).comments, []);
  }
});

test("temporary comment fallback expires five minutes after the last successful read", async (t) => {
  let now = Date.now();
  t.mock.method(Date, "now", () => now);
  mockFetchQueue(t, [Response.json([{ id: 7 }]), new Error("offline"), new Response(null, { status: 503 })]);
  await fetchIssueComments(3010);
  now += 299_999;
  const cached = await fetchIssueComments(3010);
  assert.equal(cached.ok, false);
  assert.deepEqual(cached.comments, [{ id: 7 }]);
  now += 1;
  assert.deepEqual((await fetchIssueComments(3010)).comments, []);
});

test("group QR expiry follows Beijing end-of-day boundary", () => {
  const douyin = OFFICIAL_GROUPS.find((g) => g.platform === "抖音" && !g.full);
  const qq = OFFICIAL_GROUPS.find((g) => g.platform === "QQ");
  assert.ok(douyin && douyin.expiresAt);
  assert.ok(qq && !qq.expiresAt);

  assert.equal(isGroupQrExpired(douyin, new Date(`${douyin.expiresAt}T23:59:59.999+08:00`)), false);
  assert.equal(isGroupQrExpired(douyin, new Date("2027-01-08T00:00:00.000+08:00")), true);
  assert.equal(isGroupQrExpired(qq, new Date("2099-01-01T00:00:00Z")), false);
  assert.equal(formatExpiry("2027-01-07"), "2027 年 1 月 7 日");
  assert.equal(formatExpiry("invalid"), "invalid");
});

test("full douyin group stays listed and the new group is the active one", () => {
  const active = OFFICIAL_GROUPS.filter((g) => g.platform === "抖音" && !g.full);
  const full = OFFICIAL_GROUPS.filter((g) => g.full);
  assert.equal(active.length, 1);
  assert.equal(active[0].number, "933994499860");
  assert.equal(active[0].expiresAt, "2027-01-07");
  assert.equal(active[0].qr, "/images/douyin-group-2.png");
  assert.equal(full.length, 1);
  assert.equal(full[0].number, "699419410852");
  assert.equal(full[0].qr, "/images/douyin-group.png");
});
