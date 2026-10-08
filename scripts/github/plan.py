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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("command", choices=["markdown", "labels", "milestones", "issues", "sync"])
    ap.add_argument("--repo", help="OWNER/REPO")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--project-number")
    ap.add_argument("--project-owner")
    args = ap.parse_args()

    plan = load_plan()
    if args.command == "markdown":
        sys.stdout.write(render_markdown(plan))
        return 0
    if not args.repo:
        ap.error("--repo is required")
    if args.command == "labels":
        apply_labels(plan, args.repo, args.dry_run)
    elif args.command == "milestones":
        apply_milestones(plan, args.repo, args.dry_run)
    elif args.command == "sync":
        sync_issues(plan, args.repo, args.dry_run)
    else:
        board = None
        if args.project_number and args.project_owner and not args.dry_run:
            board = ProjectBoard(args.project_number, args.project_owner)
        apply_issues(plan, args.repo, args.dry_run, board)
    return 0


if __name__ == "__main__":
    sys.exit(main())
