"""Apply scripts/github/issue_plan.yaml to a GitHub repo, or render it as Markdown.

Subcommands (all idempotent; ``--dry-run`` prints what would happen):
    markdown                         print the plan as Markdown (for docs/plan.md)
    labels     --repo OWNER/REPO     create or update labels
    milestones --repo OWNER/REPO     create missing milestones
    issues     --repo OWNER/REPO [--project-number N --project-owner OWNER]
                                     create missing issues and put them on the board:
                                     decisions in "Needs decision", everything else in
                                     "Backlog"
    sync       --repo OWNER/REPO     update the title, body and labels of existing issues
                                     to match the plan (milestones and state are untouched)
    fields     --project-number N --project-owner OWNER
                                     create the plan's custom project fields and views when
                                     missing. The API cannot set a view's grouping, so the
                                     command prints that step for doing by hand
    set-fields --repo OWNER/REPO --project-number N --project-owner OWNER
                                     set Arm, Phase and Part on every issue on the board,
                                     from the plan's field_rules

Existing issues are matched by the plan key in their footer, falling back to the exact
title, so retitling an issue in the plan never creates a duplicate.

Dependencies are rendered as issue numbers. Issues are created in plan order, and the
loader checks that every dependency appears earlier in the plan.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

PLAN = Path(__file__).with_name("issue_plan.yaml")
PLAN_KEY_RE = re.compile(r"plan key: `([^`]+)`")


def load_plan() -> dict[str, Any]:
    plan: dict[str, Any] = yaml.safe_load(PLAN.read_text(encoding="utf-8"))
    label_names = {lab["name"] for lab in plan["labels"]}
    milestones = {m["title"] for m in plan["milestones"]}
    keys: set[str] = set()
    for issue in plan["issues"]:
        key = issue["key"]
        if key in keys:
            raise SystemExit(f"duplicate key {key!r}")
        for dep in issue.get("depends_on", []):
            if dep not in keys:
                raise SystemExit(f"{key}: dependency {dep!r} must appear earlier in the plan")
        if issue["milestone"] not in milestones:
            raise SystemExit(f"{key}: unknown milestone {issue['milestone']!r}")
        unknown = set(issue["labels"]) - label_names
        if unknown:
            raise SystemExit(f"{key}: unknown labels {sorted(unknown)}")
        keys.add(key)
    return plan


def gh(*args: str, dry_run: bool = False) -> str:
    if dry_run:
        flat = [a.replace("\n", " ") for a in args]
        shown = " ".join(a if len(a) < 60 else a[:57] + "..." for a in flat)
        print(f"+ gh {shown}")
        return ""
    result = subprocess.run(["gh", *args], check=True, capture_output=True, text=True)
    return result.stdout.strip()


# --- rendering ------------------------------------------------------------------------------


def render_body(issue: dict[str, Any], numbers: dict[str, str]) -> str:
    deps = [numbers.get(d, f"`{d}`") for d in issue.get("depends_on", [])]
    lines = ["## Goal", "", issue["goal"].strip(), "", "## Acceptance criteria", ""]
    lines += [f"- [ ] {item}" for item in issue["acceptance"]]
    lines += ["", "## Dependencies", "", ", ".join(deps) if deps else "None", ""]
    lines += ["## Estimate", "", str(issue["estimate"]), ""]
    if issue.get("notes"):
        lines += ["## Notes", "", issue["notes"].strip(), ""]
    lines.append(f"<sub>plan key: `{issue['key']}`</sub>")
    return "\n".join(lines)


def render_markdown(plan: dict[str, Any]) -> str:
    out = [
        "# Issue and milestone plan",
        "",
        "Generated from `scripts/github/issue_plan.yaml` by",
        "`uv run python scripts/github/plan.py markdown > docs/plan.md`.",
        "Edit the YAML, not this file. Estimates are engineering effort (d = person-day),",
        "not compute time. M0-M2 are detailed; later milestones are refined at each stop point.",
        "",
    ]
    for ms in plan["milestones"]:
        out += [f"## {ms['title']}", "", ms["description"].strip(), ""]
        out += ["| Key | Issue | Labels | Depends on | Estimate |", "|---|---|---|---|---|"]
        for issue in plan["issues"]:
            if issue["milestone"] != ms["title"]:
                continue
            deps = ", ".join(f"`{d}`" for d in issue.get("depends_on", [])) or "-"
            labels = ", ".join(issue["labels"])
            row = (
                f"| `{issue['key']}` | {issue['title']} | {labels} | {deps} | {issue['estimate']} |"
            )
            out.append(row)
        out.append("")
    return "\n".join(out).rstrip() + "\n"


# --- GitHub operations ----------------------------------------------------------------------


def apply_labels(plan: dict[str, Any], repo: str, dry_run: bool) -> None:
    for lab in plan["labels"]:
        gh("label", "create", lab["name"], "--repo", repo, "--color", lab["color"],
           "--description", lab["description"], "--force", dry_run=dry_run)  # fmt: skip
        if not dry_run:
            print(f"label    {lab['name']}")


def apply_milestones(plan: dict[str, Any], repo: str, dry_run: bool) -> None:
    existing: set[str] = set()
    if not dry_run:
        raw = gh("api", f"repos/{repo}/milestones?state=all&per_page=100")
        existing = {m["title"] for m in json.loads(raw)}
    for ms in plan["milestones"]:
        if ms["title"] in existing:
            print(f"exists   {ms['title']}")
            continue
        gh("api", f"repos/{repo}/milestones", "-f", f"title={ms['title']}",
           "-f", f"description={ms['description']}", dry_run=dry_run)  # fmt: skip
        if not dry_run:
            print(f"created  {ms['title']}")


class ProjectBoard:
    """Adds issues to a Projects (v2) board and sets their Status column."""

    def __init__(self, number: str, owner: str) -> None:
        self.number, self.owner = number, owner
        view = json.loads(gh("project", "view", number, "--owner", owner, "--format", "json"))
        self.project_id: str = view["id"]
        fields = json.loads(
            gh("project", "field-list", number, "--owner", owner, "--format", "json")
        )["fields"]
        status = next(f for f in fields if f["name"] == "Status")
        self.status_field_id: str = status["id"]
        self.options = {o["name"]: o["id"] for o in status.get("options", [])}

    def add(self, url: str, status: str) -> None:
        item = json.loads(gh("project", "item-add", self.number, "--owner", self.owner,
                             "--url", url, "--format", "json"))  # fmt: skip
        option = self.options.get(status)
        if option is None:
            print(f"         (board has no Status option {status!r}; left unset)")
            return
        gh("project", "item-edit", "--id", item["id"], "--project-id", self.project_id,
           "--field-id", self.status_field_id, "--single-select-option-id", option)  # fmt: skip


def existing_issues(plan: dict[str, Any], repo: str) -> dict[str, dict[str, Any]]:
    """Map plan key -> existing issue, matched by footer plan key, else by exact title."""
    raw = gh("issue", "list", "--repo", repo, "--state", "all", "--limit", "1000",
             "--json", "number,title,body,labels")  # fmt: skip
    items = json.loads(raw)
    by_key: dict[str, dict[str, Any]] = {}
    for item in items:
        match = PLAN_KEY_RE.search(item.get("body") or "")
        if match:
            by_key[match.group(1)] = item
    by_title = {item["title"]: item for item in items}
    for issue in plan["issues"]:
        if issue["key"] not in by_key and issue["title"] in by_title:
            by_key[issue["key"]] = by_title[issue["title"]]
    return by_key


def apply_issues(
    plan: dict[str, Any], repo: str, dry_run: bool, board: ProjectBoard | None
) -> None:
    found = {} if dry_run else existing_issues(plan, repo)
    numbers: dict[str, str] = {}
    for issue in plan["issues"]:
        title = issue["title"]
        if issue["key"] in found:
            numbers[issue["key"]] = f"#{found[issue['key']]['number']}"
            print(f"exists   {numbers[issue['key']]:>5}  {title}")
            continue
        body = render_body(issue, numbers)
        cmd = ["issue", "create", "--repo", repo, "--title", title, "--body", body,
               "--milestone", issue["milestone"]]  # fmt: skip
        for label in issue["labels"]:
            cmd += ["--label", label]
        url = gh(*cmd, dry_run=dry_run)
        if dry_run:
            numbers[issue["key"]] = f"<{issue['key']}>"
            continue
        numbers[issue["key"]] = "#" + url.rstrip("/").rsplit("/", 1)[-1]
        print(f"created  {numbers[issue['key']]:>5}  {title}")
        if board is not None:
            board.add(url, "Needs decision" if "type:decision" in issue["labels"] else "Backlog")


def _normalise(text: str) -> str:
    return text.replace("\r\n", "\n").strip()


def sync_issues(plan: dict[str, Any], repo: str, dry_run: bool) -> None:
    found = existing_issues(plan, repo)
    numbers = {key: f"#{item['number']}" for key, item in found.items()}
    for issue in plan["issues"]:
        current = found.get(issue["key"])
        if current is None:
            print(f"missing  {issue['key']} (run the 'issues' command to create it)")
            continue
        body = render_body(issue, numbers)
        want = set(issue["labels"])
        have = {label["name"] for label in current["labels"]}
        args: list[str] = []
        if current["title"] != issue["title"]:
            args += ["--title", issue["title"]]
        if _normalise(current.get("body") or "") != _normalise(body):
            args += ["--body", body]
        for label in sorted(want - have):
            args += ["--add-label", label]
        for label in sorted(have - want):
            args += ["--remove-label", label]
        if not args:
            continue
        gh("issue", "edit", str(current["number"]), "--repo", repo, *args, dry_run=dry_run)
        if not dry_run:
            print(f"updated  #{current['number']:>4}  {issue['title']}")


# --- project fields --------------------------------------------------------------------------


def _graphql(query: str, dry_run: bool, **variables: str) -> dict[str, Any]:
    args = ["api", "graphql", "-f", f"query={query}"]
    for key, value in variables.items():
        args += ["-f", f"{key}={value}"]
    out = gh(*args, dry_run=dry_run)
    return json.loads(out) if out else {}


def apply_fields(plan: dict[str, Any], number: str, owner: str, dry_run: bool) -> None:
    view = json.loads(gh("project", "view", number, "--owner", owner, "--format", "json"))
    fields = json.loads(gh("project", "field-list", number, "--owner", owner, "--format", "json"))
    existing = {f["name"]: f for f in fields["fields"]}
    for name, options in plan.get("project_fields", {}).items():
        if name not in existing:
            gh("project", "field-create", number, "--owner", owner, "--name", name,
               "--data-type", "SINGLE_SELECT", "--single-select-options", ",".join(options),
               dry_run=dry_run)  # fmt: skip
            print(f"created  field {name}")
            continue
        have = {o["name"] for o in existing[name].get("options", [])}
        missing = [o for o in options if o not in have]
        print(f"exists   field {name}" + (f" (missing options {missing})" if missing else ""))
    query = (
        "query($id: ID!) { node(id: $id) { ... on ProjectV2 { views(first: 50) "
        "{ nodes { name } } } } }"
    )
    views = _graphql(query, False, id=view["id"])
    have_views = {v["name"] for v in views["data"]["node"]["views"]["nodes"]}
    for spec in plan.get("project_views", []):
        if spec["name"] not in have_views:
            _graphql(
                "mutation($p: ID!, $n: String!, $l: ProjectV2ViewLayout!) { createProjectV2View("
                "input: {projectId: $p, name: $n, layout: $l}) { projectV2View { name } } }",
                dry_run, p=view["id"], n=spec["name"], l=spec["layout"],
            )  # fmt: skip
            print(f"created  view {spec['name']}")
        else:
            print(f"exists   view {spec['name']}")
        if spec.get("group_by"):
            print(f"         by hand: open the view, View options, Group by: {spec['group_by']}")


def wanted_fields(plan: dict[str, Any], milestone: str, labels: set[str]) -> dict[str, str]:
    """Field values for one issue: every matching rule applies in plan order."""
    out: dict[str, str] = {}
    for rule in plan.get("field_rules", []):
        if rule.get("milestone") not in (None, milestone):
            continue
        if rule.get("label") and rule["label"] not in labels:
            continue
        out.update(rule["set"])
    return out


def apply_field_values(
    plan: dict[str, Any], repo: str, number: str, owner: str, dry_run: bool
) -> None:
    board = ProjectBoard(number, owner)
    fields = json.loads(gh("project", "field-list", number, "--owner", owner, "--format", "json"))
    options = {
        f["name"]: {o["name"]: o["id"] for o in f.get("options", [])}
        for f in fields["fields"] if f["name"] in plan.get("project_fields", {})
    }  # fmt: skip
    ids = {f["name"]: f["id"] for f in fields["fields"]}
    issues = json.loads(gh("issue", "list", "--repo", repo, "--state", "all", "--limit", "1000",
                           "--json", "number,milestone,labels"))  # fmt: skip
    meta = {
        i["number"]: ((i.get("milestone") or {}).get("title", ""), {x["name"] for x in i["labels"]})
        for i in issues
    }
    items = json.loads(gh("project", "item-list", number, "--owner", owner, "--format", "json",
                          "--limit", "1000"))["items"]  # fmt: skip
    changed = 0
    for item in items:
        content = item.get("content", {})
        if content.get("type") != "Issue" or content.get("number") not in meta:
            continue
        milestone, labels = meta[content["number"]]
        for field, value in wanted_fields(plan, milestone, labels).items():
            if item.get(field.lower()) == value:
                continue
            gh("project", "item-edit", "--id", item["id"], "--project-id", board.project_id,
               "--field-id", ids[field], "--single-select-option-id", options[field][value],
               dry_run=dry_run)  # fmt: skip
            changed += 1
    print(f"set {changed} field values")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument(
        "command",
        choices=["markdown", "labels", "milestones", "issues", "sync", "fields", "set-fields"],
    )
    ap.add_argument("--repo", help="OWNER/REPO")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--project-number")
    ap.add_argument("--project-owner")
    args = ap.parse_args()

    plan = load_plan()
    if args.command == "markdown":
        sys.stdout.write(render_markdown(plan))
        return 0
    if args.command == "fields":
        apply_fields(plan, args.project_number, args.project_owner, args.dry_run)
        return 0
    if not args.repo:
        ap.error("--repo is required")
    if args.command == "labels":
        apply_labels(plan, args.repo, args.dry_run)
    elif args.command == "milestones":
        apply_milestones(plan, args.repo, args.dry_run)
    elif args.command == "sync":
        sync_issues(plan, args.repo, args.dry_run)
    elif args.command == "set-fields":
        apply_field_values(plan, args.repo, args.project_number, args.project_owner, args.dry_run)
    else:
        board = None
        if args.project_number and args.project_owner and not args.dry_run:
            board = ProjectBoard(args.project_number, args.project_owner)
        apply_issues(plan, args.repo, args.dry_run, board)
    return 0


if __name__ == "__main__":
    sys.exit(main())
