#!/usr/bin/env bash
# Protect main: require a pull request and passing CI (brief §1a).
# Approvals default to 0 because Pilot A is solo and GitHub never lets authors approve their
# own PRs (docs/decisions.md L-01, ADR-0009). Set REQUIRED_REVIEWS=1 once a reviewer joins.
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
REQUIRED_REVIEWS="${REQUIRED_REVIEWS:-0}"
# Must match the job names in .github/workflows/ci.yml.
CHECKS='["lint","secrets","typecheck","unit (3.11)","unit (3.13)","smoke"]'

PAYLOAD="$(cat <<JSON
{
  "required_status_checks": {"strict": true, "contexts": $CHECKS},
  "enforce_admins": true,
  "required_pull_request_reviews": {
    "required_approving_review_count": $REQUIRED_REVIEWS,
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

fallback() {
  cat <<'MSG'
Branch protection is not available for this private repo on its current GitHub plan.
Nothing was changed. The same rules are enforced by process (docs/adr/0009-branch-protection.md):
only merge through pull requests, with CI passing, after the owner has reviewed the diff.
Verified students can get GitHub Pro free via GitHub Education; then re-run this script.
MSG
}

if [[ "$VISIBILITY" == "private" && "$PLAN" == "free" ]]; then
  fallback; exit 0
fi

# The plan is not always readable (needs the `user` scope), so try and interpret the reply.
if OUT="$(gh api -X PUT "repos/$REPO/branches/main/protection" --input - <<<"$PAYLOAD" 2>&1)"; then
  echo "protected main: PR required, checks = $CHECKS, approvals = $REQUIRED_REVIEWS"
elif grep -qiE "upgrade to github pro|not available|403" <<<"$OUT"; then
  fallback
else
  echo "$OUT" >&2; exit 1
fi
