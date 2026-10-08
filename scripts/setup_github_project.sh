#!/usr/bin/env bash
# Create labels, milestones, the project board and the planned issues for this repo.
#
# Usage:
#   DRY_RUN=1 scripts/setup_github_project.sh OWNER/REPO   # print what would happen
#   scripts/setup_github_project.sh OWNER/REPO             # do it
#
# Needs: gh >= 2.31 logged in with the `project` scope (gh auth refresh -s project), and uv.
# Idempotent: re-running skips anything that already exists (labels are updated in place).
# Source of truth for labels, milestones and issues: scripts/github/issue_plan.yaml.
set -euo pipefail

REPO="${1:?usage: setup_github_project.sh OWNER/REPO}"
OWNER="${REPO%%/*}"
BOARD_TITLE="${BOARD_TITLE:-intention-dynamics pilot}"
DRY_RUN="${DRY_RUN:-0}"
PLAN=(uv run --quiet python scripts/github/plan.py)
DRY_FLAG=()
[[ "$DRY_RUN" == "1" ]] && DRY_FLAG=(--dry-run)

say() { printf '\n==> %s\n' "$*"; }
run() { if [[ "$DRY_RUN" == "1" ]]; then echo "+ $*"; else "$@"; fi; }

# --- 0. Preflight -------------------------------------------------------------------------
say "Preflight"
command -v gh >/dev/null || { echo "gh is not installed"; exit 1; }
command -v uv >/dev/null || { echo "uv is not installed"; exit 1; }
if ! gh auth status >/dev/null 2>&1; then
  echo "gh is not logged in. Run 'gh auth login' in your own terminal, then re-run."; exit 1
fi
if ! gh auth status 2>&1 | grep -q "'project'"; then
  echo "The gh token lacks the 'project' scope. Run 'gh auth refresh -s project', then re-run."
  exit 1
fi
if [[ "$DRY_RUN" != "1" ]]; then
  gh repo view "$REPO" --json visibility --jq '"repo ok, visibility: " + .visibility'
fi

# --- 1. Labels and milestones ---------------------------------------------------------------
say "Labels"
"${PLAN[@]}" labels --repo "$REPO" "${DRY_FLAG[@]}"

say "Milestones"
"${PLAN[@]}" milestones --repo "$REPO" "${DRY_FLAG[@]}"

# --- 2. Project board -----------------------------------------------------------------------
say "Project board '$BOARD_TITLE'"
if [[ "$DRY_RUN" == "1" ]]; then
  echo "+ gh project create --owner $OWNER --title '$BOARD_TITLE'   (if it does not exist)"
  echo "+ gh project link <N> --owner $OWNER --repo $REPO"
  echo "+ gh api graphql updateProjectV2Field: Status options = Backlog, Ready, In progress, In review, Needs decision, Done"
  echo "+ gh api graphql createProjectV2View: layout BOARD_LAYOUT, name 'Board'"
  say "Issues"
  "${PLAN[@]}" issues --repo "$REPO" --dry-run
  exit 0
fi

PROJECT_NUMBER="$(gh project list --owner "$OWNER" --format json --limit 100 \
  --jq ".projects[] | select(.title == \"$BOARD_TITLE\") | .number" | head -n1)"
if [[ -z "$PROJECT_NUMBER" ]]; then
  PROJECT_NUMBER="$(gh project create --owner "$OWNER" --title "$BOARD_TITLE" --format json --jq .number)"
  echo "created project #$PROJECT_NUMBER"
  NEW_PROJECT=1
else
  echo "project #$PROJECT_NUMBER already exists"
  NEW_PROJECT=0
fi
gh project link "$PROJECT_NUMBER" --owner "$OWNER" --repo "$REPO" >/dev/null 2>&1 || true
PROJECT_ID="$(gh project view "$PROJECT_NUMBER" --owner "$OWNER" --format json --jq .id)"
STATUS_FIELD_ID="$(gh project field-list "$PROJECT_NUMBER" --owner "$OWNER" --format json \
  --jq '.fields[] | select(.name == "Status") | .id')"

# Replace the default Status options (Todo / In Progress / Done) with our six columns.
# Only done on a freshly created board: overwriting options on a board that already has
# items would clear their Status values.
if [[ "$NEW_PROJECT" == "1" ]]; then
  if gh api graphql -f fieldId="$STATUS_FIELD_ID" -f query='
    mutation($fieldId: ID!) {
      updateProjectV2Field(input: {
        fieldId: $fieldId,
        singleSelectOptions: [
          {name: "Backlog",        color: GRAY,   description: "Planned, not yet ready"},
          {name: "Ready",          color: BLUE,   description: "Dependencies met; can start"},
          {name: "In progress",    color: YELLOW, description: "Being worked on"},
          {name: "In review",      color: PURPLE, description: "PR open, awaiting review"},
          {name: "Needs decision", color: RED,    description: "Blocked on a human decision"},
          {name: "Done",           color: GREEN,  description: "Merged or decided"}
        ]
      }) { projectV2Field { ... on ProjectV2SingleSelectField { options { name } } } }
    }' --jq '.data.updateProjectV2Field.projectV2Field.options[].name' ; then
    echo "Status columns set"
  else
    echo "WARNING: could not set Status options via the API."
    echo "Set them by hand in the board settings: Backlog, Ready, In progress, In review, Needs decision, Done"
  fi

  if gh api graphql -f projectId="$PROJECT_ID" -f query='
    mutation($projectId: ID!) {
      createProjectV2View(input: {projectId: $projectId, name: "Board", layout: BOARD_LAYOUT}) {
        projectV2View { name layout }
      }
    }' >/dev/null 2>&1; then
    echo "Board view created"
  else
    echo "NOTE: could not create a board view via the API; add one by hand (New view -> Board)."
  fi
fi

# --- 3. Issues ------------------------------------------------------------------------------
say "Issues"
"${PLAN[@]}" issues --repo "$REPO" --project-number "$PROJECT_NUMBER" --project-owner "$OWNER"

say "Done. Board: $(gh project view "$PROJECT_NUMBER" --owner "$OWNER" --format json --jq .url)"
