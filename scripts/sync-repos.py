#!/usr/bin/env python3
"""Apply the shared repository policy (standards/settings.json) to every repository in standards/repos.json.

    python3 scripts/sync-repos.py                      # dry run: show what would change, change nothing
    python3 scripts/sync-repos.py --apply              # apply to every listed repository
    python3 scripts/sync-repos.py --apply --repo EchoWise

What it sets on each repository:
  - merge settings (squash only, PR title as the commit, delete branches after merge, auto-merge allowed)
  - a branch ruleset on the default branch: pull request required, required CI checks, no force-push or deletion,
    linear history, review rules (approvals switch from 0 to 1 by themselves once a second developer has write access)
  - a tag ruleset: release tags (v1.2.3, v0.02) can be created but never moved or deleted
  - removes old-style branch protection once the ruleset is in place, so there is one source of rules

A repository that has not adopted the shared CI yet (no workflow calling northmanor/.github's ci.yml, or no
scripts/ci.sh) gets everything except the required checks, so its pull requests are not blocked by checks that
never run. Run the sync again after it adopts the CI.

Private repositories on the free plan cannot have rulesets (GitHub returns 403): their merge settings are still
applied and the report says protection is unavailable.

Needs: gh, logged in with the repo scope; python3.
"""
import argparse
import base64
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GITHUB_ACTIONS_APP_ID = 15368  # required checks must come from GitHub Actions, not from any status poster


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(f"HTTP {status}: {message}")
        self.status, self.message = status, message


def gh(method, path, body=None):
    cmd = ["gh", "api", "-X", method, path, "-H", "Accept: application/vnd.github+json"]
    if body is not None:
        cmd += ["--input", "-"]
    p = subprocess.run(cmd, input=json.dumps(body) if body is not None else None, capture_output=True, text=True)
    if p.returncode != 0:
        m = re.search(r"\(HTTP (\d+)\)", p.stderr)
        try:
            msg = json.loads(p.stdout).get("message", "")
        except ValueError:
            msg = (p.stderr or p.stdout).strip()
        raise ApiError(int(m.group(1)) if m else 0, msg)
    return json.loads(p.stdout) if p.stdout.strip() else None


def deep_merge(base, over):
    out = dict(base)
    for k, v in (over or {}).items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def strip_comments(d):
    if isinstance(d, dict):
        return {k: strip_comments(v) for k, v in d.items() if not k.startswith("$")}
    return d


# ---------------------------------------------------------------- what each repository should look like

def writers(full):
    try:
        people = gh("GET", f"repos/{full}/collaborators?affiliation=all&per_page=100")
    except ApiError:
        return 1
    return sum(1 for c in people if c.get("permissions", {}).get("push") and c.get("type") != "Bot")


def onboarded(full, repo_name):
    """(adopted shared CI?, reason) -- a workflow calls the shared ci.yml and scripts/ci.sh exists."""
    try:
        files = gh("GET", f"repos/{full}/contents/.github/workflows")
    except ApiError:
        return False, "no .github/workflows"
    calls = False
    for f in files:
        if not f["name"].endswith((".yml", ".yaml")):
            continue
        body = base64.b64decode(gh("GET", f"repos/{full}/contents/{f['path']}")["content"]).decode("utf-8", "replace")
        if re.search(r"uses:\s*northmanor/\.github/\.github/workflows/ci\.yml@", body) or (
                repo_name == ".github" and re.search(r"uses:\s*\./\.github/workflows/ci\.yml", body)):
            calls = True
            break
    if not calls:
        return False, "no workflow calls northmanor/.github/.github/workflows/ci.yml"
    try:
        gh("GET", f"repos/{full}/contents/scripts/ci.sh")
    except ApiError:
        return False, "scripts/ci.sh is missing"
    return True, ""


def branch_ruleset(cfg, approvals, with_checks):
    pr = {
        "required_approving_review_count": approvals,
        "dismiss_stale_reviews_on_push": cfg["dismiss_stale_reviews_on_push"],
        # Code owner review only means something once someone other than the author can approve.
        "require_code_owner_review": bool(cfg["require_code_owner_review"] and approvals > 0),
        "require_last_push_approval": False,
        "required_review_thread_resolution": cfg["required_review_thread_resolution"],
        "allowed_merge_methods": ["squash"],
    }
    rules = [{"type": "deletion"}, {"type": "non_fast_forward"}, {"type": "pull_request", "parameters": pr}]
    if cfg.get("require_linear_history"):
        rules.append({"type": "required_linear_history"})
    if with_checks and cfg["required_checks"]:
        rules.append({"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": cfg["strict_checks"],
            "do_not_enforce_on_create": False,
            "required_status_checks": [{"context": c, "integration_id": GITHUB_ACTIONS_APP_ID}
                                       for c in cfg["required_checks"]],
        }})
    return {"name": cfg["name"], "target": "branch", "enforcement": "active", "bypass_actors": [],
            "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}}, "rules": rules}


def tag_ruleset(cfg):
    return {"name": cfg["name"], "target": "tag", "enforcement": "active", "bypass_actors": [],
            "conditions": {"ref_name": {"include": cfg["include"], "exclude": []}},
            "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}, {"type": "update"}]}


def normalize(rs, like):
    """The parts of a ruleset this script manages, in comparable form (`like` = the desired ruleset)."""
    want_params = {r["type"]: set(r.get("parameters", {})) for r in like["rules"]}
    rules = {}
    for r in rs.get("rules", []):
        params = {k: v for k, v in (r.get("parameters") or {}).items() if k in want_params.get(r["type"], set())}
        if "required_status_checks" in params:
            params["required_status_checks"] = sorted((c["context"], c.get("integration_id"))
                                                      for c in params["required_status_checks"])
        if "allowed_merge_methods" in params:
            params["allowed_merge_methods"] = sorted(params["allowed_merge_methods"])
        rules[r["type"]] = params
    ref = rs.get("conditions", {}).get("ref_name", {})
    return {"name": rs["name"], "target": rs["target"], "enforcement": rs["enforcement"],
            "bypass": len(rs.get("bypass_actors") or []), "include": sorted(ref.get("include", [])),
            "exclude": sorted(ref.get("exclude", [])), "rules": rules}


# ---------------------------------------------------------------- applying

def sync_ruleset(full, desired, apply, log):
    """Create or update one ruleset by name. Returns True when it is (or would be) in place."""
    existing = gh("GET", f"repos/{full}/rulesets?includes_parents=false&per_page=100") or []
    match = next((r for r in existing if r["name"] == desired["name"] and r["target"] == desired["target"]), None)
    if match:
        current = gh("GET", f"repos/{full}/rulesets/{match['id']}")
        if normalize(current, desired) == normalize(desired, desired):
            log(f"ok      ruleset '{desired['name']}'")
            return True
        log(f"update  ruleset '{desired['name']}'")
        if apply:
            gh("PUT", f"repos/{full}/rulesets/{match['id']}", desired)
    else:
        log(f"create  ruleset '{desired['name']}'")
        if apply:
            gh("POST", f"repos/{full}/rulesets", desired)
    return True


def sync_repo(owner, entry, settings, apply):
    name = entry["name"]
    full = f"{owner}/{name}"
    cfg = strip_comments(deep_merge(settings, entry.get("overrides")))
    lines, problems = [], []
    log = lambda s: lines.append("  " + s)  # noqa: E731

    info = gh("GET", f"repos/{full}")
    default = info["default_branch"]

    # 1. merge settings
    want = cfg["repository"]
    diff = {k: v for k, v in want.items() if info.get(k) != v}
    if diff:
        log("set     " + ", ".join(f"{k}={json.dumps(v)}" for k, v in diff.items()))
        if apply:
            gh("PATCH", f"repos/{full}", diff)
    else:
        log("ok      merge settings")

    # 2. rulesets
    br = cfg["branch_ruleset"]
    n_writers = writers(full)
    approvals = br["required_approvals"]
    if approvals == "auto":
        approvals = 1 if n_writers > 1 else 0
    ready, why = onboarded(full, name)
    if not ready:
        problems.append(f"required checks NOT enforced yet: {why}. Adopt the shared CI, then sync again.")
    protected = False
    try:
        sync_ruleset(full, branch_ruleset(br, approvals, ready), apply, log)
        sync_ruleset(full, tag_ruleset(cfg["tag_ruleset"]), apply, log)
        protected = True
        log(f"info    {n_writers} developer(s) with write access -> {approvals} approval(s) required")
    except ApiError as e:
        if e.status == 403 and info.get("private"):
            problems.append("branch/tag protection unavailable: private repository on the free plan "
                            "(make it public or upgrade to GitHub Pro)")
        else:
            problems.append(f"ruleset: {e}")

    # 3. one source of rules: drop old-style branch protection once the ruleset exists
    if protected:
        try:
            gh("GET", f"repos/{full}/branches/{default}/protection")
            log(f"remove  classic branch protection on {default} (replaced by the ruleset)")
            if apply:
                gh("DELETE", f"repos/{full}/branches/{default}/protection")
        except ApiError as e:
            if e.status not in (403, 404):
                problems.append(f"classic protection: {e}")
    return lines, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="make the changes (default: dry run)")
    ap.add_argument("--repo", action="append", help="only this repository (repeatable)")
    args = ap.parse_args()

    settings = json.loads((ROOT / "standards/settings.json").read_text(encoding="utf-8"))
    repos = json.loads((ROOT / "standards/repos.json").read_text(encoding="utf-8"))
    entries = [r for r in repos["repos"] if not args.repo or r["name"] in args.repo]
    unknown = set(args.repo or []) - {r["name"] for r in entries}
    if unknown:
        sys.exit(f"not in standards/repos.json: {', '.join(sorted(unknown))} (add it there first)")

    print(("APPLY" if args.apply else "DRY RUN (nothing changes; add --apply)") + f" -- {len(entries)} repositories")
    failed = 0
    for entry in entries:
        print(f"\n{repos['owner']}/{entry['name']}")
        try:
            lines, problems = sync_repo(repos["owner"], entry, settings, args.apply)
        except ApiError as e:
            lines, problems = [], [str(e)]
        print("\n".join(lines))
        for p in problems:
            print("  WARN    " + p)
        failed += any(p.startswith("ruleset:") or p.startswith("HTTP") for p in problems)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
