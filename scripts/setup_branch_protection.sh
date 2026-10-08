#!/usr/bin/env bash
# Protect main: require a pull request, passing CI and one approving review (brief §1a).
#
# Usage:
#   DRY_RUN=1 scripts/setup_branch_protection.sh OWNER/REPO
#   scripts/setup_branch_protection.sh OWNER/REPO
#
# GitHub offers branch protection on private repos only on paid plans (Pro, Team, ...).
# On the Free plan this script stops and points to ADR-0009, which enforces the same rules
# by process. GitHub Education gives verified students GitHub Pro for free.
set -euo pipefail

REPO="${1:?usage: setup_branch_protection.sh OWNER/REPO}"
DRY_RUN="${DRY_RUN:-0}"
# Must match the job names in .github/workflows/ci.yml.
CHECKS='["lint","secrets","typecheck","unit (3.11)","unit (3.13)","smoke"]'

PAYLOAD="$(cat <<JSON
{
  "required_status_checks": {"strict": true, "contexts": $CHECKS},
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": 1,
    "dismiss_stale_reviews": true,
    "require_code_owner_reviews": false
  },
  "restrictions": null,
  "required_linear_history": true,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "required_conversation_resolution": true
}
JSON
)"

if [[ "$DRY_RUN" == "1" ]]; then
  echo "+ gh api -X PUT repos/$REPO/branches/main/protection --input - <<< '$PAYLOAD'"
  exit 0
fi

OWNER_TYPE="$(gh api "repos/$REPO" --jq .owner.type)"
VISIBILITY="$(gh api "repos/$REPO" --jq .visibility)"
if [[ "$OWNER_TYPE" == "User" ]]; then
  PLAN="$(gh api user --jq '.plan.name // "unknown"')"
else
  PLAN="$(gh api "orgs/${REPO%%/*}" --jq '.plan.name // "unknown"')"
fi
echo "owner type: $OWNER_TYPE, plan: $PLAN, visibility: $VISIBILITY"

if [[ "$VISIBILITY" == "private" && "$PLAN" == "free" ]]; then
  cat <<'MSG'
Branch protection is not available for private repos on the GitHub Free plan.
Nothing was changed. The same rules are enforced by process (docs/adr/0009-branch-protection.md):
only merge through pull requests, with CI passing and one approving review.
Verified students can get GitHub Pro free via GitHub Education; then re-run this script.
MSG
  exit 0
fi

gh api -X PUT "repos/$REPO/branches/main/protection" --input - <<<"$PAYLOAD" \
  --jq '"protected: required checks = " + (.required_status_checks.contexts | join(", "))'
