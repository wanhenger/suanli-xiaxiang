"""Sync public upstream PRs from profiles, registrations and help replies."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
import json
import os
from pathlib import Path
import re
import subprocess

REPO = "wanhenger/suanli-xiaxiang"
HOME = f"https://github.com/{REPO}"
ROOT = Path(__file__).resolve().parents[1]
REPORT = "贡献成果汇总.md"
PROFILES = "志愿者档案"
WALL = "志愿者荣誉墙.md"
LABEL = "志愿贡献"
PULL_BATCH_SIZE = 25
STATES = {"MERGED": "已合并", "MANUAL": "手动采纳", "OPEN": "开放",
          "CLOSED": "关闭未采纳", "PENDING": "采纳待核对"}
LOGIN = r"[A-Za-z0-9][A-Za-z0-9-]{0,38}"
PROJECT = rf"https://github\.com/({LOGIN}/[A-Za-z0-9_.-]{{1,100}})"
PR = re.compile(PROJECT + r"/pull/([1-9][0-9]{0,9})(?![a-zA-Z0-9_-])", re.I)
COMMENT = re.compile(PROJECT + r"/issues/[1-9][0-9]{0,9}#issuecomment-([1-9][0-9]{0,19})(?![\w-])", re.I)
CREDIT = re.compile(r"^### 希望怎样署名[？?][ \t]*\n\s*([^#\n]+)", re.M)
PROJECT_FIELD = re.compile(r"^### 项目或原 Issue 链接[ \t]*\n(.*?)(?=^### |\Z)", re.M | re.S)


def help_project(body):
    """Only the explicit project field can establish the scope of a help request."""
    field = PROJECT_FIELD.search((body or "").replace("\r", ""))
    if not field:
        return None
    value = field[1].strip().strip("`")
    project = re.search(PROJECT + r"(?=[/?#\s)]|$)", value, re.I)
    if not project:
        project = re.fullmatch(rf"({LOGIN}/[A-Za-z0-9_.-]{{1,100}})", value)
    return project[1].lower().removesuffix(".git") if project else None


def links(text):
    for project, number in PR.findall(text):
        if project.lower() != REPO and int(number) <= 2147483647:
            yield (project.lower(), int(number))


def feedback_ids(text):
    return {(repo.lower(), cid) for repo, cid in COMMENT.findall(text)}


def pr_cell(value):
    url = re.split(r"[?#]", value, 1)[0].rstrip("/")
    return next(links(url), None) if PR.fullmatch(url) else None


def registration_lines(text, person):
    """Keep the original PR as the only claim. All evidence is untrusted."""
    evidence = False
    previous = None
    for line in text.splitlines():
        if line.startswith("### "):
            evidence = line.strip() == "### 替代 PR 采纳证据"
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if evidence or cells[0] == "采纳证据":
            if cells[0] == "采纳证据":
                cells = cells[1:]
            original = pr_cell(cells[0]) if cells else None
            if original:
                other = pr_cell(cells[1]) if len(cells) > 1 else None
                valid = other and other[0] == original[0] and other != original
                person.replacements[original].add(other[1] if valid else 0)
                yield f"https://github.com/{original[0]}/pull/{original[1]}"
        elif previous and cells[0] == "当前状态" and "采纳证据" in line:
            # Older two-row forms give the replacement as a local #number.
            hint = re.search(r"维护者在\s*`?#([1-9][0-9]{0,9})(?![0-9])", line)
            number = int(hint[1]) if hint else 0
            person.replacements[previous].add(number if number <= 2147483647 else 0)
        else:
            yield line
        previous = pr_cell(cells[1]) if len(cells) == 2 and cells[0] == "成果链接" else None


def nickname(text, login):
    name = text.strip()
    if name != "_No response_" and re.fullmatch(r"[\w .·-]{1,40}", name):
        return name
    return login


@dataclass
class Volunteer:
    name: str
    profile: str = ""
    issues: list = field(default_factory=list)
    claims: set = field(default_factory=set)
    coauthored: set = field(default_factory=set)
    hidden: bool = False
    recorded: set = field(default_factory=set)
    replies: dict = field(default_factory=lambda: defaultdict(set))
    replacements: dict = field(default_factory=lambda: defaultdict(set))


class Registry:
    def __init__(self):
        self.people = {}
        self.manual = set()
        self.adoptions = {}
        self.pending = set()
        self.review = set()
        self.feedback = defaultdict(set)
        self.archives = {}

    def profile(self, path):
        user = path.stem.lower()
        if not re.fullmatch(LOGIN, user) or path.is_symlink():
            raise ValueError(f"Unexpected profile filename: {path.name}")
        if user in self.archives and self.archives[user][0] != path.name:
            raise ValueError(f"Duplicate profile for {user}")
        original = path.read_text(encoding="utf-8")
        self.archives[user] = (path.name, original)
        # Generated links must not become independent sources after a correction.
        manual = without_registration(original)
        if not manual.strip():
            return
        lines = manual.splitlines()
        person = Volunteer(nickname(lines[0].lstrip("# "), user), path.name)
        self.people[user] = person
        # Only the first cell of a PR table identifies a contribution.
        in_table = False
        for line in lines:
            if not line.startswith("|"):
                in_table = False
                continue
            cell = line.split("|")[1].strip()
            if cell == "上游 PR":
                in_table = True
            if not in_table:
                continue
            for key in links(cell):
                person.claims.add(key)
                person.recorded.add(key)
                if "<!-- coauthor -->" in line:
                    person.coauthored.add(key)
                if "<!-- manual-adoption -->" in line:
                    if not re.search(r"/commit/[0-9a-f]{7,40}|#issuecomment-\d+", line):
                        raise ValueError(f"Missing adoption evidence: {key}")
                    self.manual.add((user, key))

    def issue(self, issue, comments):
        login = (issue.get("user") or {}).get("login", "")
        if not re.fullmatch(LOGIN, login) or issue["user"].get("type") == "Bot":
            return
        user = login.lower()
        body = (issue.get("body") or "").replace("\r", "")
        credit = CREDIT.search(body)
        name = credit.group(1).strip() if credit else ""
        person = self.people.setdefault(user, Volunteer(nickname(name, login)))
        person.hidden |= "不展示" in name
        number = int(issue["number"])
        person.issues.append(number)
        # Exclude the optional story field, which can refer to other people's work.
        parts = [body.split("\n### 最想分享的一件事")[0]]
        for comment in comments:
            if (comment.get("user") or {}).get("login", "").lower() == user:
                parts.append(comment.get("body") or "")
        text = "\n".join(line for part in parts for line in registration_lines(part, person))
        claims = set(links(text))
        # Evidence on a PR row is often repeated in a follow-up comment.
        feedback, supporting = set(), set()
        for line in text.splitlines():
            if not line.lstrip().startswith(">"):
                target = supporting if PR.search(line) else feedback
                target.update(feedback_ids(line))
        feedback.difference_update(supporting)
        if feedback:
            self.feedback[user, "登记", number].update(feedback)
        elif not claims and not person.hidden:
            self.review.add(f"[登记 #{number}]({HOME}/issues/{number}) 需要人工核对清单或非 PR 贡献。")
        person.claims.update(claims)

    def help_replies(self, issue, comments):
        project = help_project(issue.get("body"))
        if not project or project == REPO:
            return
        for comment in comments:
            account = comment.get("user") or {}
            login = account.get("login") or ""
            if account.get("type") == "Bot" or not re.fullmatch(LOGIN, login):
                continue
            body = "\n".join(line for line in (comment.get("body") or "").splitlines()
                             if not line.lstrip().startswith(">"))
            delivered = {key for key in links(body) if key[0] == project}
            number = int(issue["number"])
            command, _, note = body.strip().partition("\n")
            if command.strip() == "/完成" and note.strip() and not delivered:
                self.feedback[login.lower(), "求助", number].add((REPO, str(comment["id"])))
            for key in delivered:
                person = self.people.setdefault(login.lower(), Volunteer(login))
                person.replies[key].add((number, int(comment["id"])))

    def collect(self, root):
        for path in sorted((root / PROFILES).glob("*.md")):
            if path.name != "个人档案模板.md":
                self.profile(path)
        # Registration comes first so that a chosen nickname or opt-out applies
        # even if the volunteer answered a help request before registering.
        registrations, help_posts = [], []
        for issue in pages("issues?state=all&sort=created&direction=asc"):
            if "pull_request" in issue:
                continue
            title = (issue.get("title") or "").strip()
            labels = {label["name"] for label in issue.get("labels", [])}
            if LABEL in labels or title.startswith(f"[{LABEL}]"):
                registrations.append(issue)
            elif title.startswith("[求助]") and issue["comments"]:
                help_posts.append(issue)
        # One paginated traversal across all threads, including closed requests.
        threads = {int(i["number"]): [] for i in registrations + help_posts if i["comments"]}
        if threads:
            for comment in pages("issues/comments?sort=created&direction=asc"):
                number = int(comment["issue_url"].rsplit("/", 1)[1])
                if number in threads:
                    threads[number].append(comment)
        for issue in registrations:
            self.issue(issue, threads.get(int(issue["number"]), []))
        for issue in help_posts:
            self.help_replies(issue, threads[int(issue["number"])])

    def keys(self):
        return sorted({key for p in self.people.values() for key in p.claims | p.replies.keys()})


def api(endpoint, *args, data=None):
    # No shell. Neither registration text nor tokens are passed as arguments.
    cmd = [os.environ.get("GH_BIN", "gh"), "api", "--hostname", "github.com", endpoint, *args]
    result = subprocess.run(cmd, input=data, text=True, capture_output=True, timeout=120)
    try:
        payload = json.loads(result.stdout)
    except ValueError:
        raise RuntimeError(f"GitHub API request failed: {endpoint} ({result.returncode})") from None
    if result.returncode and not (endpoint == "graphql" and payload.get("errors")):
        raise RuntimeError(f"GitHub API request failed: {endpoint} ({result.returncode})")
    return payload


def pages(endpoint):
    separator = "&" if "?" in endpoint else "?"
    data = api(f"repos/{REPO}/{endpoint}{separator}per_page=100", "--paginate", "--slurp")
    for page in data:
        yield from page


@dataclass(frozen=True)
class Pull:
    project: str
    number: int
    author: str
    state: str
    closed_by: int = 0
    adopted_by: int = 0

    @property
    def key(self):
        return self.project.lower(), self.number

    def link(self):
        return f"[{self.project} #{self.number}](https://github.com/{self.project}/pull/{self.number})"


def pull_data(keys, fields):
    """Batch public metadata requests. Never translate an API failure to CLOSED."""
    for start in range(0, len(keys), PULL_BATCH_SIZE):
        batch = keys[start:start + PULL_BATCH_SIZE]
        queries = []
        for i, (repo, number) in enumerate(batch):
            owner, name = repo.split("/")
            queries.append(
                f'p{i}:repository(owner:{json.dumps(owner)},name:{json.dumps(name)})'
                '{isPrivate nameWithOwner '
                f'pullRequest(number:{number}){{author{{login}} state {fields}}}}}'
            )
        payload = api("graphql", "--input", "-", data=json.dumps({"query": "query {" + "\n".join(queries) + "}"}))
        for error in payload.get("errors", []):
            if error.get("type") != "NOT_FOUND" or not error.get("path"):
                raise RuntimeError(f"GitHub GraphQL error: {error.get('type', 'unknown')}")
        for i, key in enumerate(batch):
            repo = payload["data"][f"p{i}"]
            if not repo or repo["isPrivate"] or not repo["pullRequest"]:
                continue
            pr = repo["pullRequest"]
            if pr["state"] not in ("OPEN", "CLOSED", "MERGED"):
                raise ValueError("Unknown upstream PR state")
            yield key, repo["nameWithOwner"], pr


def lookup(keys):
    found = {}
    fields = """timelineItems(last:1,itemTypes:[CLOSED_EVENT]){
        nodes{... on ClosedEvent{closer{... on PullRequest{number repository{nameWithOwner}}}}}}"""
    for key, project, pr in pull_data(keys, fields):
        events = pr["timelineItems"]["nodes"]
        closer = (events[0].get("closer") or {}) if events else {}
        same_repo = closer.get("repository", {}).get("nameWithOwner") == project
        author = (pr["author"] or {}).get("login", "").lower()
        found[key] = Pull(project, key[1], author, pr["state"], closer["number"] if same_repo else 0)
    return found


def text_patch(key, pr):
    """Compare complete small text patches, ignoring only hunk start positions."""
    if not 0 < pr["changedFiles"] <= 100:
        return None
    files = api(f"repos/{key[0]}/pulls/{key[1]}/files?per_page=100")
    if len(files) != pr["changedFiles"]:
        return None
    result = {}
    for f in files:
        patch = f.get("patch") or ""
        if f["status"] not in ("added", "modified", "removed") or not patch.startswith("@@ "):
            return None
        if not (f["additions"] or f["deletions"]):
            return None
        if patch.count("\n+") != f["additions"] or patch.count("\n-") != f["deletions"]:
            return None
        normalized = re.sub(r"^@@ -\d+(,\d+)? \+\d+(,\d+)? @@", r"@@ -\1 +\2 @@", patch, flags=re.M)
        result[f["filename"]] = (f["status"], normalized)
    return result


def matches_replacement(original, other, data):
    source, target = data.get(original.key), data.get(other)
    if not source or not target or source["state"] != "CLOSED" or target["state"] != "MERGED":
        return False
    if (source["baseRefName"] != target["baseRefName"] or target["createdAt"] < source["createdAt"]
            or (source["author"] or {}).get("login", "").lower() != original.author):
        return False

    # Check every original commit, not just a shared base or one matching author.
    def commits(pr):
        items = pr["commits"]
        if len(items["nodes"]) != items["totalCount"]:
            return []
        return [node["commit"] for node in items["nodes"]]

    def owned(commit):
        author = (commit["author"] or {}).get("user") or {}
        return author.get("login", "").lower() == original.author

    before, after = commits(source), commits(target)
    if not before or not after or not all(map(owned, before)):
        return False
    if {c["oid"] for c in before} <= {c["oid"] for c in after if owned(c)}:
        return True
    if len(before) == len(after) == 1 and owned(after[0]):
        patch = text_patch(original.key, source)
        return bool(patch and patch == text_patch(other, target))
    return False


def replacement_data(keys):
    """Keep optional evidence failures local to one repository and batch."""
    fields = """baseRefName createdAt changedFiles
        commits(first:20){totalCount nodes{commit{oid author{user{login}}}}}"""
    grouped = defaultdict(list)
    for key in sorted(keys):
        grouped[key[0]].append(key)
    data, failed = {}, set()
    for group in grouped.values():
        for start in range(0, len(group), PULL_BATCH_SIZE):
            batch = group[start:start + PULL_BATCH_SIZE]
            try:
                for key, name, pr in pull_data(batch, fields):
                    if key[0] == name.lower():
                        data[key] = pr
            except (RuntimeError, subprocess.TimeoutExpired):
                failed.update(set(batch) - data.keys())
    return data, failed


def check_replacements(candidates, total, known=None, unavailable=None):
    """Fetch evidence only for verified, closed originals. Never register the replacement."""
    pairs = {}
    for key, numbers in candidates.items():
        numbers = numbers - {0, key[1]}
        if len(numbers) == 1:
            pairs[key] = (key[0], next(iter(numbers)))
    data, failed = replacement_data(set(pairs) | set(pairs.values()))
    verified = {}
    for key, other in pairs.items():
        if other in total and total[other].author == total[key].author:
            continue  # The same author already has credit for the merged PR.
        try:
            match = (None if key in failed or other in failed
                     else matches_replacement(total[key], other, data))
        except (RuntimeError, subprocess.TimeoutExpired):
            match = None
        if match is None:
            # Only an outage can reuse the same author's verified pair. A
            # successful query with conflicting evidence must supersede it.
            if unavailable is not None:
                unavailable.add(key)
            prior = (known or {}).get((total[key].author, key))
            match = prior and prior.state == "MANUAL" and prior.adopted_by == other[1]
        if match:
            verified[key] = other
    uses = Counter((total[key].author, other) for key, other in verified.items())
    return {key: other for key, other in verified.items() if uses[total[key].author, other] == 1}


def section(text, name, replacement=None):
    begin, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if text.count(begin) != 1 or text.count(end) != 1 or text.index(begin) > text.index(end):
        raise ValueError(f"Missing, duplicated or reversed markers: {name}")
    before, _, tail = text.partition(begin)
    body, _, after = tail.partition(end)
    if replacement is None:
        return body
    return before + begin + "\n" + replacement + "\n" + end + after


REG_START = "<!-- registration:start -->"
REG_END = "<!-- registration:end -->"


def without_registration(text):
    if REG_START not in text and REG_END not in text:
        return text
    section(text, "registration")  # Validate both markers before editing.
    before, _, rest = text.partition(REG_START)
    after = rest.partition(REG_END)[2]
    if not after.strip():
        return before.removesuffix("\n")
    return before + after


def sync_archives(registry, by_user, upstream):
    """Write only verified issue registrations not already covered by a curated row."""
    changes = {}
    for user in sorted(set(registry.archives) | set(by_user)):
        filename, original = registry.archives.get(user, (user + ".md", ""))
        person = registry.people.get(user)
        manual = without_registration(original)
        updated = manual
        if person and not person.hidden and (person.issues or person.replies):
            recorded = {upstream[k].key if k in upstream else k for k in person.recorded}
            extra = [pr for key, pr in sorted(by_user.get(user, {}).items()) if key not in recorded]
            if extra:
                rows = [REG_START]
                if not manual.strip():
                    rows += [f"# {person.name}", "", f"[GitHub · {user}](https://github.com/{user}) · "
                             f"[查看贡献汇总](../{REPORT}#prs-{user})", ""]
                sources = " · ".join(f"[登记帖 #{n}]({HOME}/issues/{n})" for n in person.issues)
                rows += ["## 自动收录的登记", ""]
                if sources:
                    rows += [sources, ""]
                rows += ["| 上游 PR | 进度 |", "| --- | --- |"]
                refs = defaultdict(set)
                for key, comments in person.replies.items():
                    refs[upstream[key].key if key in upstream else key].update(comments)
                for pr in extra:
                    # Link to the first delivery in each thread, even after follow-ups.
                    first = {}
                    for n, cid in sorted(refs[pr.key]):
                        first.setdefault(n, cid)
                    evidence = "".join(
                        f" · [求助 #{n}]({HOME}/issues/{n}#issuecomment-{cid})"
                        for n, cid in first.items()
                    )
                    rows.append(f"| {pr.link()} | {STATES[pr.state]}{evidence} |")
                rows.append(REG_END)
                block = "\n".join(rows) + "\n"
                if REG_START in original:
                    updated = section(original, "registration", "\n".join(rows[1:-1]))
                else:
                    updated = (manual + "\n" if manual else "") + block
                person.profile = filename
        if "<!-- totals:" in manual:
            records = by_user.get(user, {})
            totals = Counter(pr.state for pr in records.values())
            line = ""
            if records and person and not person.hidden:
                detail = " · ".join(f"{totals[k]} 份{label}" for k, label in STATES.items() if totals[k])
                line = f"> [最新进度](../{REPORT}#prs-{user}) · {len(records)} 份上游 PR · {detail}"
            updated = section(updated, "totals", line)
        if updated != original:
            # Only a file consisting entirely of generated text can disappear.
            changes[f"{PROFILES}/{filename}"] = updated or None
    return changes


def last_known(report):
    """Join verified pairs to generated progress, never to stories or pending links."""
    adopted = {}
    rows = section(report, "stats").partition("### 已核实的替代 PR\n")[2].split("\n### ", 1)[0]
    for line in rows.splitlines():
        refs = list(links(line))
        if len(refs) == 2 and refs[0][0] == refs[1][0] and " 经 [#" in line:
            adopted[refs[0]] = refs[1][1]
    known = {}
    user = None
    for line in section(report, "progress").splitlines():
        match = re.fullmatch(rf'<a id="prs-({LOGIN})"></a>', line)
        if match:
            user = match.group(1)
        for state, name in STATES.items():
            if user and line.startswith(f"- **{name}（"):
                for project, number in PR.findall(line):
                    pull = Pull(project, int(number), user, state)
                    if state == "MANUAL" and pull.key in adopted:
                        pull = replace(pull, adopted_by=adopted[pull.key])
                    known[user, pull.key] = pull
    return known


def verify(registry, upstream, known):
    by_user, total = defaultdict(dict), {}
    manual, candidates = set(), defaultdict(set)
    for user, person in registry.people.items():
        for key in sorted(person.claims | person.replies.keys()):
            pr = upstream.get(key)
            # Mentioning someone else's PR in a discussion is not a claim.
            if key not in person.claims:
                if pr is None and (user, key) not in known:
                    continue
                if pr is not None and pr.author != user:
                    continue
            if pr is None:
                pr = known.get((user, key))
                note = "暂时无法查询，保留上次状态" if pr else "未找到公开 PR，暂未计入"
            elif pr.author != user and key not in person.coauthored:
                note, pr = "提交账号不匹配，待核对协作署名", None
            else:
                note = ""
            if note and not person.hidden:
                registry.review.add(f"{user} · {key[0]} #{key[1]}，{note}。")
            if pr and pr.key[0] != REPO:
                if (user, key) in registry.manual and pr.state != "MERGED":
                    manual.add(pr.key)
                if pr.state == "CLOSED" and key in upstream and pr.author == user:
                    if pr.closed_by:
                        candidates[pr.key].add(pr.closed_by)
                    elif key in person.replacements:
                        candidates[pr.key].update(person.replacements[key])
                by_user[user][pr.key] = total[pr.key] = pr
    for key in manual:
        candidates.pop(key, None)
    unavailable = set()
    registry.adoptions = check_replacements(candidates, total, known, unavailable)
    registry.pending.clear()
    for key, pr in total.items():
        if pr.adopted_by and key not in manual:
            # The base lookup also keeps last-known PRs during an outage.
            registry.adoptions[key] = (key[0], pr.adopted_by)
    for key in manual | candidates.keys():
        pr = total[key]
        if key in unavailable and not registry.people[pr.author].hidden:
            status = "保留上次已核实的采纳" if key in registry.adoptions else "暂未确认采纳"
            registry.pending.add(f"{pr.link()} 采纳证据暂时无法查询，{status}，下次同步重试。")
        if key in manual or key in registry.adoptions:
            total[key] = replace(pr, state="MANUAL")
            continue
        total[key] = replace(pr, state="PENDING")
        person = registry.people[pr.author]
        if not person.hidden:
            refs = [f"[替代 PR #{n}](https://github.com/{key[0]}/pull/{n})"
                    for n in sorted(candidates[key] - {0, key[1]})]
            refs += [f"[登记 #{n}]({HOME}/issues/{n})" for n in person.issues]
            registry.pending.add(f"{pr.link()} 采纳待核对。{' · '.join(refs)}")
    for records in by_user.values():
        for key in records:
            records[key] = total[key]
    return by_user, total


def other_rows(report):
    rows = report.split("## 通过其他方式交付的贡献\n", 1)[1].split("\n## ", 1)[0]
    for line in rows.splitlines():
        if not line.startswith("| ["):
            continue
        _, who, record, *_ = line.split("|")
        user = re.search(rf"{PROFILES}/({LOGIN})\.md", who)
        project = re.search(PROJECT, record)
        if not user or not project:
            raise ValueError("Check the contributor and upstream links in the non-PR table")
        if project.group(1).lower() == REPO:
            raise ValueError("List main repository work under 社区建设")
        yield user.group(1).lower(), project.group(1).lower(), line


def other_contributions(report):
    for user, project, _ in other_rows(report):
        yield user, project


def review_notes(registry, report):
    """Only curated records resolve prompts. A link alone never grants credit."""
    notes = registry.review | registry.pending
    known = defaultdict(set)
    for user, (_, text) in registry.archives.items():
        known[user].update(feedback_ids(without_registration(text)))
    for user, _, line in other_rows(report):
        known[user].update(feedback_ids(line))
    pending = defaultdict(set)
    for (user, kind, number), evidence in registry.feedback.items():
        person = registry.people.get(user)
        if person and person.hidden:
            continue
        pending[kind, number].update(evidence - known[user])
    for (kind, number), ids in pending.items():
        if ids:
            notes.add(f"[{kind} #{number}]({HOME}/issues/{number}) 有 {len(ids)} 条非 PR 交付线索待核对。")
    return notes


def community_contributions(report):
    """Read curated local PR credits separately from upstream submissions."""
    _, heading, body = report.partition("## 社区建设\n")
    if not heading:
        return
    for row in body.split("\n## ", 1)[0].splitlines():
        if not row.startswith("| ["):
            continue
        _, who, record, *_ = row.split("|")
        user = re.search(rf"{PROFILES}/({LOGIN})\.md", who)
        pr = re.search(rf"\({re.escape(HOME)}/pull/([1-9]\d*)\)", record)
        if not user or not pr:
            raise ValueError("Check the profile and main repository PR links in 社区建设")
        yield user.group(1).lower(), int(pr.group(1))


def counts(records):
    values = Counter(p.state for p in records.values())
    return " | ".join(map(str, [len(records)] + [values[s] for s in STATES]))


def progress(user, person, records):
    rows = [f'<a id="prs-{user}"></a>', "<details>", f"<summary>{person.name} · {len(records)} 份 PR</summary>", ""]
    for state, title in STATES.items():
        items = [pr.link() for _, pr in sorted(records.items()) if pr.state == state]
        if items:
            rows.append(f"- **{title}（{len(items)}）** " + " · ".join(items))
    return "\n".join(rows + ["", "</details>"])


def honor_wall(wall, people, users):
    """Show verified volunteers once, preserving the individually written stories."""
    manual = section(wall, "newcomers", "")
    featured = {name.lower() for name in re.findall(
        rf"^### .*?\({PROFILES}/({LOGIN})\.md\)", manual, re.M
    )}
    entries = []
    for user in sorted(users - featured):
        person = people.get(user)
        if person and person.profile and not person.hidden:
            entries.append(f"- [{person.name}]({PROFILES}/{person.profile}) · [@{user}](https://github.com/{user})")
    intro = ["## 欢迎新伙伴", "", "点击名字可以查看已核实的贡献。", ""] if entries else []
    return section(wall, "newcomers", "\n".join(intro + entries))


def render(registry, upstream, report, readme, wall=None):
    by_user, total = verify(registry, upstream, last_known(report))
    archives = sync_archives(registry, by_user, upstream)
    other = list(other_contributions(report))
    community = set(community_contributions(report))
    builders = {user for user, _ in community}
    other_users = {user for user, _ in other}
    upstream_users = set(by_user) | other_users
    users = upstream_users | builders
    projects = {repo for repo, _ in total}
    all_projects = projects | {repo for _, repo in other}
    c = Counter(pr.state for pr in total.values())
    headline = (
        f"算力下乡已有 **{len(users)} 位志愿者**。其中 {len(upstream_users)} 位参与了 **{len(all_projects)} 个上游项目**，"
        f"向其中 {len(projects)} 个项目提交 **{len(total)} 份 PR**，"
        f"已有 **{c['MERGED'] + c['MANUAL']} 份获采纳**。"
    )
    local_count = len({number for _, number in community})
    community_note = f"[**{local_count} 项社区建设**]"
    local_report = f"、{community_note}(#社区建设)" if community else ""
    local_home = f"和{community_note}({REPORT}#社区建设)" if community else ""
    overview = [
        headline + f"另有 [**{len(other)} 项其他贡献**](#通过其他方式交付的贡献){local_report}。",
        "", "| 上游 PR | 已合并 | 手动采纳 | 开放 | 关闭未采纳 | 采纳待核对 |",
        "| ---: | ---: | ---: | ---: | ---: | ---: |", f"| {counts(total)} |", "",
        "## 按志愿者查明细", "",
        "| 志愿者 | 贡献记录 | 上游 PR | 已合并 | 手动采纳 | 开放 | 关闭未采纳 | 采纳待核对 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    details = []
    for user, person in registry.people.items():
        if person.hidden or user not in users:
            continue
        refs = []
        if by_user[user]:
            refs.append(f"[进度](#prs-{user})")
            details.append(progress(user, person, by_user[user]))
        if person.profile:
            refs.append(f"[档案]({PROFILES}/{person.profile})")
        if user in other_users:
            refs.append("[其他贡献](#通过其他方式交付的贡献)")
        if user in builders:
            refs.append("[社区建设](#社区建设)")
        refs.extend(f"[#{n}]({HOME}/issues/{n})" for n in person.issues)
        stats = counts(by_user[user]) if by_user[user] else " | ".join(["—"] * (1 + len(STATES)))
        overview.append(f"| [{person.name}](https://github.com/{user}) | {' · '.join(refs)} | {stats} |")
    notes = review_notes(registry, report)
    visible = {key for user, records in by_user.items() if not registry.people[user].hidden for key in records}
    adopted = []
    for key in sorted(visible & registry.adoptions.keys()):
        repo, number = registry.adoptions[key]
        adopted.append(f"- {total[key].link()} 经 [#{number}](https://github.com/{repo}/pull/{number}) 采纳。")
    if adopted:
        overview.extend(["", "### 已核实的替代 PR", ""] + adopted)
    if notes:
        overview.extend(["", "### 待人工核对", ""] + ["- " + item for item in sorted(notes)])
    report = section(report, "stats", "\n".join(overview))
    report = section(report, "progress", "\n\n".join(details))
    intro = (
        headline + f"其中 {c['MERGED']} 份已合并、{c['MANUAL']} 份由维护者手动采纳，"
        f"另有 {c['OPEN']} 份开放、{c['CLOSED']} 份关闭未采纳、{c['PENDING']} 份采纳待核对。"
        f"另记录了 {len(other)} 项补丁、复现、测试与评审等贡献{local_home}。"
        f"[查看明细和统计说明]({REPORT})"
    )
    readme = section(readme, "stats", intro)

    def update_example(row):
        key = next(links(row[1].split("|")[1]), None)
        if key not in total:
            return row[0]
        return row[1] + " " + STATES[total[key].state] + " |"

    readme = re.sub(r"^(\| [^|\n]+ \| [^|\n]+ \|) [^|\n]* \|$", update_example, readme, flags=re.M)
    files = {REPORT: report, "README.md": readme, **archives}
    if wall is not None:
        files[WALL] = honor_wall(wall, registry.people, users)
    return files, headline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="exit 1 for stale reports, without writing")
    args = parser.parse_args()
    current = {name: (ROOT / name).read_text(encoding="utf-8") for name in (REPORT, "README.md", WALL)}
    registry = Registry()
    registry.collect(ROOT)
    upstream = lookup(registry.keys())
    output, headline = render(registry, upstream, current[REPORT], current["README.md"], current[WALL])
    changed = [name for name in output if name not in current or output[name] != current[name]]
    result = "、".join(changed) if changed else "汇总已是最新，无需提交"
    summary = [headline, result, *sorted(review_notes(registry, current[REPORT]))]
    print("\n".join(summary))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write("\n\n".join(summary) + "\n")
    if args.check:
        return int(bool(changed))
    for name in changed:
        path = ROOT / name
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError(f"Unexpected symlink: {name}")
        if output[name] is None:
            path.unlink()
        else:
            path.write_text(output[name], encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
