from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import contributions as sync


URL = "https://github.com/Org/Project/pull/12"
KEY = ("org/project", 12)
REPORT = """# Contributions
<!-- stats:start -->
<!-- stats:end -->

## 通过其他方式交付的贡献

| [Ann](志愿者档案/ann.md) | [test](https://github.com/Org/Project/issues/3) | preserved |
| [Ann](志愿者档案/ann.md) | [test](https://github.com/Org/Other/issues/2) | another |

## 上游 PR 进度
<!-- progress:start -->
<!-- progress:end -->

## 活动足迹
historical text
"""
HOME = f"""<!-- stats:start -->
<!-- stats:end -->

| [Project]({URL}) | example | 开放 |
| [Review](https://github.com/Org/Project/issues/3) | see {URL} | 待确认 |
"""


def issue(body=URL, number=3, login="Ann"):
    return {"user": {"login": login}, "number": number, "body": body, "comments": 0}


def live(state="OPEN", author="ann"):
    return {KEY: sync.Pull("Org/Project", 12, author, state)}


def proof(state, *commits, author="ann", **fields):
    nodes = [{"commit": {"oid": oid, "author": {"user": {"login": user}}}} for oid, user in commits]
    return {"state": state, "author": {"login": author}, "baseRefName": "main",
            "createdAt": "2026-12-31T08:00:00Z", "changedFiles": 1,
            "commits": {"nodes": nodes, "totalCount": len(nodes)}, **fields}


def file_change(start=1, name="app.py"):
    return {"filename": name, "status": "modified", "additions": 1, "deletions": 1,
            "patch": f"@@ -{start},2 +{start},2 @@ def run():\n context\n-old\n+new"}


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.r = sync.Registry()

    def profile(self, row, name="ann"):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / f"{name}.md"
            path.write_text(f"# {name}\n\n| 上游 PR | 说明 |\n| --- | --- |\n{row}\n\n", encoding="utf-8")
            self.r.profile(path)

    def test_issue_edits_author_comments_and_profile_deduplicate(self):
        self.profile(f"| [Original]({URL}) | unrelated {URL}3 |")
        self.r.issue(issue(f"{URL.lower()}/files\n{sync.HOME}/pull/5"), [
            issue(URL + "#comment"), issue(URL + "4", login="other"), issue(URL + "5"),
        ])
        self.assertEqual(self.r.keys(), [KEY, ("org/project", 125)])
        self.r = sync.Registry()
        self.r.issue(issue(URL + "6"), [])
        self.assertEqual(self.r.keys(), [("org/project", 126)])

    def test_label_and_title_fallback_closed_issues_and_pagination(self):
        with TemporaryDirectory() as tmp, patch.object(sync, "api") as api:
            api.side_effect = [
                [[dict(issue(), state="closed", comments=1, labels=[{"name": sync.LABEL}])],
                 [dict(issue(URL + "2"), title="[志愿贡献]", pull_request={}),
                  dict(issue(URL + "3", number=29), title="[志愿贡献] 测试", comments=1),
                  dict(issue(URL + "8", number=32), title="[交流]")]],
                [[], [dict(issue(URL + "1"), issue_url="https://api.github.com/repos/org/x/issues/3"),
                      dict(issue(URL + "4"), issue_url="https://api.github.com/repos/org/x/issues/29"),
                      dict(issue(URL + "6"), issue_url="https://api.github.com/repos/org/x/issues/32")]],
            ]
            self.r.collect(Path(tmp))
        self.assertEqual([n for _, n in self.r.keys()], [12, 121, 123, 124])
        self.assertIn("state=all", api.call_args_list[0].args[0])
        self.assertNotIn("labels=", api.call_args_list[0].args[0])
        self.assertIn("--paginate", api.call_args_list[0].args)
        self.assertIn("/issues/comments?", api.call_args_list[1].args[0])
        self.assertIn("--paginate", api.call_args_list[1].args)

    def test_help_replies_are_scoped_and_author_verified(self):
        thread = issue("### 项目或原 Issue 链接\n\nhttps://github.com/Org/Project#\n### 你卡在哪里？\n")
        self.r.help_replies(thread, [
            dict(issue(URL + " " + URL + "3"), id=42),
            dict(issue(URL), id=46),
            dict(issue(URL, login="Bob"), id=43),
            dict(issue("> " + URL + "7\nhttps://github.com/Org/Other/pull/9"), id=44),
            dict(issue(URL + "4"), id=45, user={"login": "worker", "type": "Bot"}),
        ])
        self.assertEqual([k[1] for k in self.r.keys()], [12, 123])
        out, _ = sync.render(self.r, live("MERGED"), REPORT, HOME)
        self.assertIn("issues/3#issuecomment-42", out["志愿者档案/ann.md"])
        self.assertNotIn("issuecomment-46", out["志愿者档案/ann.md"])
        self.assertNotIn("志愿者档案/bob.md", out)
        self.assertNotIn("bob", out[sync.REPORT])
        self.assertFalse(self.r.review)

    def test_closed_help_replies_deduplicate_and_honor_registration_credit(self):
        help_post = dict(issue("### 项目或原 Issue 链接\nOrg/Project", number=1),
                         title="[求助] 旧需求", comments=1, state="closed")
        for credit in ("匿名甲", "不展示"):
            registry = sync.Registry()
            form = dict(issue(URL + "\n### 希望怎样署名？\n" + credit), title="[志愿贡献]")
            with TemporaryDirectory() as tmp, patch.object(sync, "pages") as pages:
                pages.side_effect = [[help_post, form], [dict(issue(), id=77, issue_url="https://api.github.com/repos/org/x/issues/1")]]
                registry.collect(Path(tmp))
            out, intro = sync.render(registry, live(), REPORT, HOME)
            self.assertIn("1 份 PR", intro)
            if credit == "不展示":
                self.assertNotIn("志愿者档案/ann.md", out)
                self.assertNotIn(URL, out[sync.REPORT])
            else:
                self.assertIn(credit, out[sync.REPORT])
                self.assertEqual(out["志愿者档案/ann.md"].count(URL), 1)

    def test_help_reply_withdrawal_does_not_reuse_generated_proof(self):
        self.r.help_replies(issue("### 项目或原 Issue 链接\nOrg/Project"), [dict(issue(), id=91)])
        out, _ = sync.render(self.r, live(), REPORT, HOME)
        name = "志愿者档案/ann.md"
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "ann.md"
            p.write_text(out[name], encoding="utf-8")
            fresh = sync.Registry()
            fresh.profile(p)
            after, _ = sync.render(fresh, {}, out[sync.REPORT], HOME)
            self.assertIsNone(after[name])
            self.assertNotIn(URL, after[sync.REPORT])

    def test_wall_follows_new_profiles_without_overwriting_stories(self):
        wall = "# 荣誉墙\n<!-- newcomers:start -->\n<!-- newcomers:end -->\n"
        self.r.issue(issue(), [])
        out, _ = sync.render(self.r, live(), REPORT, HOME, wall)
        first = out[sync.WALL]
        self.assertEqual(first.count("志愿者档案/ann.md"), 1)
        self.assertEqual(sync.honor_wall(first, self.r.people, {"ann"}), first)
        story = "### [Ann](志愿者档案/ann.md)\n手写故事\n"
        new = sync.honor_wall(story + first, self.r.people, {"ann"})
        self.assertEqual(new.count("志愿者档案/ann.md"), 1)
        self.assertIn(story, new)
        self.r.people["ann"].hidden = True
        self.assertNotIn("ann.md", sync.honor_wall(first, self.r.people, {"ann"}))

    def test_live_totals_preserve_historical_notes(self):
        self.profile(f"| {URL} | 最初登记时开放 |\n\n<!-- totals:start -->\n旧状态\n<!-- totals:end -->")
        out, _ = sync.render(self.r, live("MERGED"), REPORT, HOME)
        body = out["志愿者档案/ann.md"]
        self.assertIn("1 份已合并", body)
        self.assertIn("最初登记时开放", body)
        self.assertNotIn("旧状态", body)

    def test_optional_story_and_issue_markers_are_not_authority(self):
        self.r.issue(issue(URL + " <!-- manual-adoption -->\n### 最想分享的一件事\n" + URL + "2"), [])
        self.assertEqual(self.r.keys(), [KEY])
        self.assertFalse(self.r.manual)
        _, total = sync.verify(self.r, live("CLOSED"), {})
        self.assertEqual(total[KEY].state, "CLOSED")

    def test_wrong_author_and_missing_new_pull_wait_for_review(self):
        self.r.issue(issue(f"{URL}\n{URL}3 <!-- coauthor -->"), [])
        _, total = sync.verify(self.r, live(author="other"), {})
        self.assertFalse(total)
        self.assertEqual(len(self.r.review), 2)

    def test_coauthors_count_only_once_globally(self):
        self.r.issue(issue(), [])
        self.profile(f"| {URL} | proof <!-- coauthor --> |", "bob")
        users, total = sync.verify(self.r, live(), {})
        self.assertEqual(set(users), {"ann", "bob"})
        self.assertEqual(len(total), 1)

    def test_manual_adoption_needs_evidence_and_merge_wins(self):
        with self.assertRaises(ValueError):
            self.profile(f"| {URL} | <!-- manual-adoption --> |")
        self.profile(f"| {URL} | {URL}#issuecomment-111 <!-- manual-adoption --> |")
        for upstream, expected in [("CLOSED", "MANUAL"), ("MERGED", "MERGED")]:
            _, total = sync.verify(self.r, live(upstream), {})
            self.assertEqual(total[KEY].state, expected)

    def test_existing_batch_evidence_matches_exact_and_rebased_commits(self):
        # Public PR numbers and commit IDs, with synthetic file contents.
        login = "MingTao-James"
        drop = "martinfrancois/dropbox-duplicate-file-finder"
        whisper = "martinfrancois/whisper-job-server"
        rows, upstream = [], {}
        for repo, old, new, sha in [
            (drop, 59, 63, "93d2c9204aac93c5f8fee509f4487c62abd365b9"),
            (whisper, 124, 127, "11e3d96e76cceaaf8998c9bc4056a9aa3706b08e"),
        ]:
            rows.extend([f"| 成果链接 | https://github.com/{repo}/pull/{old} |",
                         f"| 当前状态 | 原 PR `#{old}` 关闭。维护者在 `#{new}` 保留署名。"
                         f" 采纳证据 https://github.com/{repo}/commit/{sha} |"])
            upstream[repo, old] = sync.Pull(repo, old, login.lower(), "CLOSED")
        original = ("afc76889bf7a1877707ae730fe589e132b29cd04", login)
        rebased = ("d86800f3d39df865487a9ce007c00fa3f3c32698", login)
        data = [
            ((drop, 59), drop, proof("CLOSED", original, author=login)),
            ((drop, 63), drop, proof("MERGED", original, ("follow-up", "maintainer"), author="maintainer")),
            ((whisper, 124), whisper, proof("CLOSED", ("be6edf7111cf32540d76d739a816c8ff9bdf69c5", login),
                                           author=login, changedFiles=2)),
            ((whisper, 127), whisper, proof("MERGED", rebased, author="maintainer", changedFiles=2)),
        ]
        self.r.issue(issue("\n".join(rows), 45, login), [])
        self.assertEqual(self.r.keys(), sorted(upstream))
        files = [[file_change(430), file_change(223, "tests/test_app.py")],
                 [file_change(432), file_change(357, "tests/test_app.py")]]
        with patch.object(sync, "pull_data", return_value=data), patch.object(sync, "api", side_effect=files):
            out, headline = sync.render(self.r, upstream, REPORT, HOME)
        self.assertIn("2 份 PR", headline)
        self.assertIn("2 份获采纳", headline)
        self.assertIn("手动采纳（2）", out[sync.REPORT])
        self.assertEqual({k for _, k in sync.last_known(out[sync.REPORT])}, set(upstream))
        self.assertEqual(out["志愿者档案/mingtao-james.md"].count("手动采纳"), 2)
        self.assertIn(f"{drop}/pull/63", out[sync.REPORT])
        self.assertNotIn(f"{drop}/pull/63", out["志愿者档案/mingtao-james.md"])

    def test_closed_event_recovers_an_original_without_registration_evidence(self):
        original = proof("CLOSED", ("abc", "ann"))
        other = proof("MERGED", ("abc", "ann"), author="bob")
        original["timelineItems"] = {"nodes": [{"closer": {"number": 15, "repository": {
            "nameWithOwner": "Org/Project"}}}]}
        repo = {"isPrivate": False, "nameWithOwner": "Org/Project", "pullRequest": original}
        self.r.issue(issue(), [])
        with patch.object(sync, "api", side_effect=[
            {"data": {"p0": repo}}, {"data": {"p0": repo, "p1": dict(repo, pullRequest=other)}},
        ]):
            _, total = sync.verify(self.r, sync.lookup(self.r.keys()), {})
        self.assertEqual(total[KEY].state, "MANUAL")
        self.assertEqual(len(total), 1)

    def test_replacement_is_never_an_extra_claim_and_merge_wins(self):
        line = f"采纳证据 | {URL.lower()}?ref=1 | {URL}3#discussion | {URL}3#issuecomment-42"
        self.r.issue(issue(URL + "\n### 替代 PR 采纳证据\n" + line), [issue(line)])
        self.r.issue(issue(line, 5), [])
        self.assertEqual(self.r.keys(), [KEY])
        self.assertEqual(self.r.people["ann"].replacements[KEY], {123})
        with patch.object(sync, "api") as api:
            _, total = sync.verify(self.r, live("MERGED"), {})
            self.assertEqual(total[KEY].state, "MERGED")
            _, total = sync.verify(self.r, live("CLOSED", "other"), {})
            self.assertFalse(total)
            api.assert_not_called()

    def test_unverified_evidence_waits_for_review_and_curated_marker_resolves(self):
        self.r.issue(issue(f"采纳证据 | {URL} | https://github.com/Other/Repo/pull/12 | "
                           f"{URL}#issuecomment-1 <!-- manual-adoption -->"), [])
        out, headline = sync.render(self.r, live("CLOSED"), REPORT, HOME)
        self.assertIn("0 份获采纳", headline)
        self.assertIn("采纳待核对（1）", out[sync.REPORT])
        self.assertIn("待人工核对", out[sync.REPORT])
        self.assertNotIn("Other/Repo", out[sync.REPORT])
        self.profile(f"| {URL} | {URL}#issuecomment-1 <!-- manual-adoption --> |")
        final, _ = sync.render(self.r, live("CLOSED"), out[sync.REPORT], HOME)
        self.assertIn("手动采纳（1）", final[sync.REPORT])
        self.assertNotIn("待人工核对", final[sync.REPORT])

    def test_unrelated_or_incomplete_patches_are_not_proof(self):
        other = ("org/project", 13)
        original = live("CLOSED")[KEY]
        before = proof("CLOSED", ("old", "ann"))
        after = proof("MERGED", ("new", "ann"), author="bob")
        for record in [proof("OPEN", ("old", "ann")), proof("MERGED", ("old", "bob")),
                       dict(after, baseRefName="other"), dict(after, createdAt="2020"),
                       dict(after, commits={"nodes": [], "totalCount": 21})]:
            with self.subTest(record=record), patch.object(sync, "api") as api:
                self.assertFalse(sync.matches_replacement(original, other, {KEY: before, other: record}))
                api.assert_not_called()
        change = file_change()
        for bad in [[], [dict(change, patch=None)], [dict(change, filename="other.py")],
                    [dict(change, additions=2)], [dict(change, patch=change["patch"] + " ")]]:
            with self.subTest(files=bad), patch.object(sync, "api", side_effect=[[change], bad]):
                self.assertFalse(sync.matches_replacement(original, other, {KEY: before, other: after}))

    def test_same_number_different_repositories_and_opt_out(self):
        second = URL.replace("Org/Project", "Org/Another")
        self.r.issue(issue(f"{URL}\n采纳证据 | {second} | - | 待补\n### 希望怎样署名？\n不展示"), [])
        pr = sync.Pull("Org/Another", 12, "ann", "CLOSED")
        out, headline = sync.render(self.r, {**live("CLOSED"), pr.key: pr}, REPORT, HOME)
        self.assertIn("2 份 PR", headline)
        self.assertIn("| 2 | 0 | 0 | 0 | 1 | 1 |", out[sync.REPORT])
        self.assertNotIn("待人工核对", out[sync.REPORT])
        self.assertNotIn("Another", out[sync.REPORT])

    def test_conflicting_registrations_and_comments_cannot_grant_credit(self):
        other = URL + "3"
        line = f"采纳证据 | {URL} | {other} | {other}#issuecomment-1"
        self.r.issue(issue(URL), [issue(line, login="Bob")])
        self.r.issue(issue(f"{URL}\n### 最想分享的一件事\n{line}", 4), [])
        _, total = sync.verify(self.r, live("CLOSED"), {})
        self.assertEqual(total[KEY].state, "CLOSED")
        self.r.issue(issue(URL, 5), [issue(line), issue(line.replace(other, URL + "4"))])
        with patch.object(sync, "api") as api:
            out, _ = sync.render(self.r, live("CLOSED"), REPORT, HOME)
            api.assert_not_called()
        self.assertIn("采纳待核对（1）", out[sync.REPORT])
        self.assertIn("[登记 #5]", out[sync.REPORT])
        self.assertEqual(self.r.keys(), [KEY])

    def test_automatic_adoption_is_idempotent_and_does_not_override_curated_records(self):
        other = ("org/project", 13)
        line = f"{URL} | https://github.com/org/project/pull/13 | -"
        self.r.issue(issue(f"{URL}\n### 替代 PR 采纳证据\n{line}"), [])
        self.r.issue(issue("采纳证据 | " + line, 9), [])
        source = proof("CLOSED", ("abc", "ann"))
        target = proof("MERGED", ("abc", "ann"), author="bob")
        data = [(KEY, KEY[0], source), (other, other[0], target)]
        with patch.object(sync, "pull_data", return_value=data):
            out, _ = sync.render(self.r, live("CLOSED"), REPORT, HOME)
            again, _ = sync.render(self.r, live("CLOSED"), out[sync.REPORT], out["README.md"])
        self.assertEqual(out, again)
        self.assertEqual(out["志愿者档案/ann.md"].count(URL), 1)
        self.assertIn("手动采纳（1）", out[sync.REPORT])
        self.profile(f"| {URL} | {URL}#issuecomment-1 <!-- manual-adoption --> |")
        with patch.object(sync, "api") as api:
            _, total = sync.verify(self.r, live("CLOSED"), {})
            api.assert_not_called()
        self.assertEqual(total[KEY].state, "MANUAL")

    def test_incomplete_or_reused_replacement_does_not_grant_extra_credit(self):
        second, other = ("org/project", 13), ("org/project", 14)
        both = {**live("CLOSED"), second: sync.Pull("Org/Project", 13, "ann", "CLOSED")}
        source = proof("CLOSED", ("abc", "ann"))
        target = proof("MERGED", ("abc", "ann"), author="bob")
        data = [(key, key[0], source) for key in both] + [(other, other[0], target)]
        with patch.object(sync, "pull_data", return_value=data):
            self.assertFalse(sync.check_replacements({KEY: {14}, second: {14}}, both))
            target["commits"]["totalCount"] = 21
            self.assertFalse(sync.check_replacements({KEY: {14}}, both))
            target["commits"]["totalCount"] = 1
            both[other] = sync.Pull("Org/Project", 14, "ann", "MERGED")
            self.assertFalse(sync.check_replacements({KEY: {14}}, both))

    def test_evidence_graphql_failures_do_not_stop_other_repositories_or_base_stats(self):
        for error in (RuntimeError("query failed"), subprocess.TimeoutExpired("gh", 10)):
            repo = "org/another"
            second = sync.Pull(repo, 12, "ann", "CLOSED", 13)
            first = sync.Pull("Org/Project", 12, "ann", "CLOSED", 13)
            merged = sync.Pull("Org/Project", 17, "ann", "MERGED")
            r = sync.Registry()
            r.issue(issue(f"{URL}\n{URL.replace('Project', 'Another')}\n{URL[:-2]}17"), [])

            def evidence(keys, fields):
                if second.key in keys:
                    raise error
                return [(k, k[0], proof("CLOSED" if k == KEY else "MERGED", ("abc", "ann"))) for k in keys]

            with self.subTest(error=error), patch.object(sync, "pull_data", side_effect=evidence):
                upstream = {p.key: p for p in (first, second, merged)}
                _, total = sync.verify(r, upstream, {})
                self.assertEqual({k: p.state for k, p in total.items()},
                                 {KEY: "MANUAL", second.key: "PENDING", merged.key: "MERGED"})

    def test_failed_evidence_batch_does_not_skip_later_batches_in_same_repository(self):
        originals = [(KEY[0], n) for n in range(1, 30, 2)]
        total = {k: sync.Pull(k[0], k[1], "ann", "CLOSED") for k in originals}
        candidates = {k: {k[1] + 1} for k in originals}

        def evidence(keys, fields):
            if originals[0] in keys:
                raise RuntimeError("batch unavailable")
            return [(k, k[0], proof("CLOSED" if k in total else "MERGED", ("abc", "ann"))) for k in keys]

        with patch.object(sync, "pull_data", side_effect=evidence):
            result = sync.check_replacements(candidates, total)
        self.assertNotIn(originals[0], result)
        self.assertIn(originals[-1], result)

    def test_replacement_outages_keep_only_matching_verified_evidence_and_recheck(self):
        other = (KEY[0], 13)
        data = [(KEY, KEY[0], proof("CLOSED", ("old", "ann"))),
                (other, KEY[0], proof("MERGED", ("new", "ann"), author="bob"))]

        def refresh(report, files, number=13, graphql=None):
            r = sync.Registry()
            evidence = f"采纳证据 | {URL} | https://github.com/org/project/pull/{number} | -"
            r.issue(issue(URL + "\n" + evidence), [issue(evidence)])
            r.issue(issue(evidence, 9), [])
            with patch.object(sync, "pull_data", return_value=data, side_effect=graphql), \
                    patch.object(sync, "api", side_effect=files):
                out, headline = sync.render(r, live("CLOSED"), report, HOME)
            self.assertIn("1 份 PR", headline)
            self.assertEqual(out["志愿者档案/ann.md"].count(URL), 1)
            self.assertEqual(set(sync.last_known(out[sync.REPORT])), {("ann", KEY)})
            return out[sync.REPORT]

        valid = refresh(REPORT, [[file_change()], [file_change(50)]])
        self.assertIn("手动采纳（1）", valid)
        timeout = subprocess.TimeoutExpired("gh", 10)
        failed = refresh(valid, [[file_change()], RuntimeError("REST unavailable")])
        again = refresh(failed, None, graphql=timeout)
        for report in (failed, again):
            self.assertIn("手动采纳（1）", report)
            self.assertIn("保留上次已核实的采纳", report)
            self.assertIn("[#13](https://github.com/org/project/pull/13)", report)
            self.assertIn("1 份获采纳", report)
        first = refresh(REPORT, timeout)
        changed = refresh(valid, None, number=15, graphql=timeout)
        unlinked = refresh(valid.replace("### 已核实的替代 PR", "### 待人工核对"), timeout)
        conflict = refresh(again, [[file_change()], [file_change(name="other.py")]])
        for report in (first, changed, unlinked, conflict):
            self.assertIn("采纳待核对（1）", report)
            self.assertIn("0 份获采纳", report)
            self.assertNotIn("### 已核实的替代 PR", report)
        self.assertEqual(refresh(conflict, [[file_change()], [file_change(50)]]), valid)

    def test_outage_evidence_survives_base_unavailability_but_cannot_transfer_between_users(self):
        self.r.issue(issue(f"采纳证据 | {URL} | {URL}3 | -"), [])
        data = [(key, KEY[0], proof(state, ("abc", "ann")))
                for key, state in ((KEY, "CLOSED"), ((KEY[0], 123), "MERGED"))]
        with patch.object(sync, "pull_data", return_value=data):
            out, _ = sync.render(self.r, live("CLOSED"), REPORT, HOME)
        missing, _ = sync.render(self.r, {}, out[sync.REPORT], HOME)
        self.assertIn("[#123](https://github.com/org/project/pull/123)", missing[sync.REPORT])
        other = sync.Registry()
        other.issue(issue(f"采纳证据 | {URL} | {URL}3 | -", login="Bob"), [])
        with patch.object(sync, "pull_data", side_effect=RuntimeError("query failed")):
            changed, _ = sync.render(other, live("CLOSED", "bob"), missing[sync.REPORT], HOME)
        self.assertIn("采纳待核对（1）", changed[sync.REPORT])
        self.assertNotIn("### 已核实的替代 PR", changed[sync.REPORT])

    def test_rename_old_and_new_urls(self):
        self.r.issue(issue(URL + "\n" + URL.replace("Org/", "New/")), [])
        pr = sync.Pull("New/Project", 12, "ann", "MERGED")
        _, total = sync.verify(self.r, {KEY: pr, pr.key: pr}, {})
        self.assertEqual(list(total), [pr.key])

    def test_preserve_stories_idempotence_and_project_union(self):
        self.r.issue(issue(), [])
        out, text = sync.render(self.r, live("MERGED"), REPORT, HOME)
        self.assertIn("2 个上游项目", text)
        self.assertIn("1 份获采纳", text)
        self.assertIn("preserved", out[sync.REPORT])
        self.assertIn("historical text", out[sync.REPORT])
        self.assertIn("example | 已合并", out["README.md"])
        self.assertIn("待确认", out["README.md"])
        again, _ = sync.render(self.r, live("MERGED"), out[sync.REPORT], out["README.md"])
        self.assertEqual(out, again)

    def test_not_found_preserves_last_known_then_recovers(self):
        self.r.issue(issue(), [])
        first, _ = sync.render(self.r, live(), REPORT, HOME)
        missing, _ = sync.render(self.r, {}, first[sync.REPORT], HOME)
        self.assertIn("保留上次状态", missing[sync.REPORT])
        self.assertIn("开放（1）", missing[sync.REPORT])
        fresh = sync.Registry()
        fresh.issue(issue(), [])
        final, _ = sync.render(fresh, live("MERGED"), missing[sync.REPORT], HOME)
        self.assertIn("已合并（1）", final[sync.REPORT])
        self.assertNotIn("保留上次状态", final[sync.REPORT])

    def test_credit_privacy_and_untrusted_text(self):
        for credit in ("不展示", "![x](https://example.org) | spam", "_No response_"):
            registry = sync.Registry()
            registry.issue(issue(f"{URL}\r\n### 希望怎样署名？\r\n\r\n{credit}\r\n"), [])
            out, text = sync.render(registry, live(), REPORT, HOME)
            self.assertIn("1 份 PR", text)
            self.assertNotIn(credit, out[sync.REPORT])
            self.assertEqual(URL in out[sync.REPORT], credit != "不展示")

    def test_community_credit_counts_people_without_inflating_upstream_totals(self):
        self.profile("# Website contributor", "bob")
        self.r.issue(issue(), [])
        local = f"[官网]({sync.HOME}/pull/19)"
        report = REPORT + (
            "\n## 社区建设\n\n"
            f"| [Bob](志愿者档案/bob.md) | {local} | Website |\n"
            f"| [Ann](志愿者档案/ann.md) | {local} | Testing |\n"
        )
        out, title = sync.render(self.r, live("MERGED"), report, HOME)
        self.assertIn("2 位志愿者", title)
        self.assertIn("1 位参与了", title)
        self.assertIn("2 个上游项目", title)
        self.assertIn("1 份 PR", title)
        self.assertIn("1 份获采纳", title)
        self.assertIn("1 项社区建设", out[sync.REPORT])
        self.assertIn("[档案](志愿者档案/bob.md)", out[sync.REPORT])
        self.assertNotIn("prs-bob", out[sync.REPORT])
        self.assertIn("贡献成果汇总.md#社区建设", out["README.md"])
        self.assertEqual(sync.last_known(out[sync.REPORT]), {("ann", KEY): live("MERGED")[KEY]})

    def test_no_pr_registration_visible_for_review(self):
        self.r.issue(issue("https://github.com/Org/Project/issues/1"), [])
        self.assertTrue(self.r.review)

    def test_mixed_registration_only_prompts_for_separate_author_evidence(self):
        link = "https://github.com/org/project/issues/3#issuecomment-"
        form = issue(f"{URL} {link}1\n{link}2\n### 最想分享的一件事\n{link}3")
        replies = [issue(f"{link}1\n{link}2\n{link}4\n> {link}5"), issue(link + "6", login="Bob")]
        self.r.issue(form, replies)
        out, _ = sync.render(self.r, live(), REPORT, HOME)
        text = out[sync.REPORT]
        self.assertIn("[登记 #3]", text)
        self.assertIn("2 条非 PR 交付线索", text)
        self.assertIn("2 项其他贡献", text)
        self.assertNotIn(link, text)
        self.assertEqual(self.r.keys(), [KEY])
        recorded = REPORT.replace("/issues/3)", "/issues/3#issuecomment-2)")
        self.r = sync.Registry()
        self.profile(f"| 复测 | {link}4 |")
        self.r.issue(form, replies)
        out, _ = sync.render(self.r, live(), recorded, HOME)
        self.assertNotIn("待人工核对", out[sync.REPORT])

    def test_help_completion_prompts_without_granting_credit(self):
        thread = issue("### 项目或原 Issue 链接\nOrg/Project", number=8)
        self.r.help_replies(thread, [
            dict(issue("/完成\r\n实测记录"), id=11),
            dict(issue("/完成\n> 引用"), id=12),
            dict(issue("/完成\n" + URL), id=13),
            dict(issue("/完成\n记录"), id=14, user={"login": "worker", "type": "Bot"}),
            dict(issue("已完成测试"), id=15),
        ])
        out, _ = sync.render(self.r, live(), REPORT, HOME)
        self.assertIn("[求助 #8]", out[sync.REPORT])
        self.assertIn("1 条非 PR 交付线索", out[sync.REPORT])
        self.assertNotIn("实测记录", out[sync.REPORT])
        proof = f"{sync.HOME}/issues/8#issuecomment-11"
        recorded = REPORT.replace("preserved", proof)
        out, _ = sync.render(self.r, live(), recorded, HOME)
        self.assertNotIn("待人工核对", out[sync.REPORT])

    def test_feedback_respects_credit_and_opt_out(self):
        link = "https://github.com/Org/Project/issues/3#issuecomment-42"
        self.r.issue(issue(link, login="Bob"), [])
        out, _ = sync.render(self.r, {}, REPORT.replace("preserved", link), HOME)
        self.assertIn("1 条非 PR 交付线索", out[sync.REPORT])
        self.r.issue(issue("### 希望怎样署名？\n不展示", login="Bob"), [])
        out, _ = sync.render(self.r, {}, REPORT, HOME)
        self.assertNotIn("待人工核对", out[sync.REPORT])

    def test_verified_registration_creates_a_profile_only_once(self):
        self.r.issue(issue(URL + "\n### 希望怎样署名？\n\nAnn Lee"), [])
        out, _ = sync.render(self.r, live(), REPORT, HOME)
        name = "志愿者档案/ann.md"
        self.assertIn("# Ann Lee", out[name])
        self.assertIn("[档案](" + name + ")", out[sync.REPORT])
        self.assertEqual(out[name].count(URL), 1)
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "ann.md"
            p.write_text(out[name], encoding="utf-8")
            r = sync.Registry()
            r.profile(p)
            self.assertEqual(r.keys(), [])
            r.issue(issue(URL + "\n### 希望怎样署名？\n\nAnn Lee"), [])
            again, _ = sync.render(r, live(), out[sync.REPORT], out["README.md"])
            self.assertNotIn(name, again)
            self.assertEqual(again[sync.REPORT], out[sync.REPORT])
            merged, _ = sync.render(r, live("MERGED"), out[sync.REPORT], HOME)
            self.assertIn("已合并", merged[name])

    def test_addition_and_withdrawal_preserve_curated_rows(self):
        self.profile(f"| {URL} | testing notes |")
        self.r.issue(issue(URL + "\n" + URL + "3"), [])
        extra = sync.Pull("Org/Project", 123, "ann", "OPEN")
        out, _ = sync.render(self.r, {**live(), extra.key: extra}, REPORT, HOME)
        name = "志愿者档案/ann.md"
        self.assertIn("testing notes", out[name])
        self.assertIn(extra.link(), out[name])
        self.assertNotIn(live()[KEY].link(), out[name])
        original = self.r.archives["ann"][1]
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "ann.md"
            p.write_text(out[name], encoding="utf-8")
            r = sync.Registry()
            r.profile(p)
            self.assertEqual(r.keys(), [KEY])
            after, _ = sync.render(r, live(), out[sync.REPORT], HOME)
            self.assertEqual(after[name], original)

    def test_no_public_profile_for_hidden_or_unmatched_registration(self):
        for body, author in [(URL, "bob"), (URL + "\n### 希望怎样署名？\n不展示", "ann")]:
            r = sync.Registry()
            r.issue(issue(body), [])
            out, _ = sync.render(r, live(author=author), REPORT, HOME)
            self.assertNotIn("志愿者档案/ann.md", out)

    def test_corrected_registration_cannot_retain_generated_evidence(self):
        self.r.issue(issue(), [])
        out, _ = sync.render(self.r, live(), REPORT, HOME)
        name = "志愿者档案/ann.md"
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "ann.md"
            p.write_text(out[name], encoding="utf-8")
            r = sync.Registry()
            r.profile(p)
            r.issue(issue(URL + "\n### 希望怎样署名？\n不展示"), [])
            private, _ = sync.render(r, live(), out[sync.REPORT], HOME)
            self.assertIsNone(private[name])
            self.assertNotIn(URL, private[sync.REPORT])

    def test_malformed_markers_fail_closed(self):
        for text in ["", REPORT * 2, REPORT.replace("stats:start", "missing")]:
            with self.assertRaises(ValueError):
                sync.render(self.r, {}, text, HOME)

    def test_graphql_partial_data_and_private_repo(self):
        valid = {"isPrivate": False, "nameWithOwner": "Org/Project",
                 "pullRequest": {"author": {"login": "Ann"}, "state": "OPEN", "timelineItems": {"nodes": []}}}
        with patch.object(sync, "api", return_value={
            "data": {"p0": valid, "p1": None, "p2": dict(valid, isPrivate=True)},
            "errors": [{"type": "NOT_FOUND", "path": ["p1"]}],
        }):
            self.assertEqual(sync.lookup([KEY, ("x/y", 1), ("a/b", 2)]), live())

    def test_rate_limit_cannot_generate_false_closures(self):
        with patch.object(sync, "api", return_value={"errors": [{"type": "RATE_LIMITED"}]}):
            with self.assertRaises(RuntimeError):
                sync.lookup([KEY])


if __name__ == "__main__":
    unittest.main()
