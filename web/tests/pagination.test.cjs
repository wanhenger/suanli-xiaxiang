const test = require("node:test");
const assert = require("node:assert/strict");
const { fetchMainRepoIssues, fetchIssueComments, listGithubRequests } = require("../build/tests/github-issues.js");
const { DEFAULT_FILTER, getWallPage, cardPreview } = require("../build/tests/wall.js");

const api = "https://api.github.com/repositories/1516612155/issues";

function issue(number, title = "[求助] 卡住了") {
  return { number, title, state: "open", body: null, created_at: "2026-12-30T00:00:00Z" };
}

function page(data, link = "") {
  return Response.json(data, { headers: link ? { Link: link } : {} });
}

function mockPages(t, ...responses) {
  const calls = [];
  t.mock.method(global, "fetch", async (url) => {
    calls.push(url);
    const next = responses.shift();
    if (!next) throw new Error("Unexpected fetch: " + url);
    return next;
  });
  return calls;
}

test("a full page without help posts cannot hide older requests; cursors survive", async (t) => {
  const first = Array.from({ length: 100 }, (_, i) => issue(i + 100, "普通讨论"));
  first[0] = { ...issue(100), pull_request: {} };
  const second = api + "?after=opaque%3D&page=2";
  const third = api + "?after=next%3D&page=3";
  const calls = mockPages(t,
    page(first, '<' + second + '>; rel="next"'),
    page([issue(9), issue(7, "[志愿贡献]")], '<' + api + '>; rel="prev", <' + third + '>; rel="next"'),
    page([issue(9), { ...issue(1), state: "closed" }], '<' + second + '>; rel="prev"'),
  );
  const [a, b] = await Promise.all([fetchMainRepoIssues(true), fetchMainRepoIssues(true)]);
  assert.ok(a.ok && b.ok);
  assert.deepEqual(a.issues.map((x) => x.number), [9, 1]);
  assert.equal((await listGithubRequests()).requests.length, 2);
  assert.deepEqual(calls.slice(1), [second, third]);
});

test("all 101 unique comments are available and the last page is cached", async (t) => {
  const first = Array.from({ length: 100 }, (_, i) => ({ id: i + 1 }));
  const second = api + "/9/comments?page=2";
  const calls = mockPages(t, page(first, '<' + second + '>; rel="next"'), page([{ id: 100 }, { id: 101 }]));
  const result = await fetchIssueComments(9);
  assert.equal(result.comments.length, 101);
  assert.equal(result.comments[100].id, 101);
  await fetchIssueComments(9);
  assert.equal(calls.length, 2);
});

test("a rate-limited page preserves visible comments and can be retried immediately", async (t) => {
  const link = '<' + api + '/3/comments?page=2>; rel="next"';
  const calls = mockPages(t, page([{ id: 1 }], link), new Response(null, { status: 429 }),
    page([{ id: 1 }], link), page([{ id: 2 }]));
  const partial = await fetchIssueComments(3);
  assert.equal(partial.error, "RATE_LIMITED");
  assert.deepEqual(partial.comments, [{ id: 1 }]);
  assert.equal((await fetchIssueComments(3)).comments.length, 2);
  assert.equal(calls.length, 4);
});

test("a failed issue page cannot be mistaken for a complete list", async (t) => {
  mockPages(t, page([issue(17)], '<' + api + '?page=2>; rel="next"'), new Response(null, { status: 503 }));
  const result = await fetchMainRepoIssues(true);
  assert.equal(result.ok, false);
  assert.equal(result.issues[0].number, 17);
  assert.equal(result.error, "HTTP 503");
});

test("stop before a repeated or foreign link and never request another host", async (t) => {
  const loop = '<' + api + '?page=2>; rel="next"';
  const calls = mockPages(t, page([], loop), page([], loop), page([], '<https://example.org/>; rel="next"'));
  for (const id of [11, 12]) assert.equal((await fetchIssueComments(id)).error, "INVALID_PAGINATION");
  assert.equal(calls.length, 3);
  assert.ok(calls.every((url) => new URL(url).origin === "https://api.github.com"));
});

test("the wall filters before paging and keeps unverified open requests visible", () => {
  const open = Array.from({ length: 7 }, (_, id) => ({ id, status: "open" }));
  const requests = [{ status: "closed" }, { status: "paired" }, ...open];
  const first = getWallPage(requests, DEFAULT_FILTER, 1);
  assert.deepEqual(first.cards, open.slice(0, 6));
  assert.equal(first.pages, 2);
  assert.deepEqual(first.statuses, ["open", "paired", "closed"]);
  assert.deepEqual(getWallPage(requests, "open", 2).cards, open.slice(6));
  assert.equal(getWallPage(requests, "closed", 2).current, 1);
  assert.equal(getWallPage(requests, "all", 1).cards[0], requests[0]);
});

test("no open requests leaves the default filter empty until the user chooses all", () => {
  for (const requests of [[], [{ status: "paired" }, { status: "closed" }]]) {
    const wall = getWallPage(requests, DEFAULT_FILTER, 1);
    assert.equal(wall.counts.open, 0);
    assert.deepEqual(wall.cards, []);
    assert.ok(wall.statuses.includes("open") && wall.statuses.includes("closed"));
    assert.deepEqual(getWallPage(requests, "all", 1).cards, requests);
  }
});

test("cards show the requested help and avoid repeating the title on older posts", () => {
  assert.deepEqual(cardPreview({ title: "导出问题", summary: "背景", goal: "- **复测** [日历](https://example.org)" }),
    { title: "导出问题", excerpt: "复测 日历" });
  assert.deepEqual(cardPreview({ title: null, summary: "站内登记", goal: "" }),
    { title: "站内登记", excerpt: "" });
});
