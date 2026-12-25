#!/usr/bin/env python3
"""Offline validator for starter-harness SSOT templates, scripts, links, docs, and sibling parity."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from build import ROOT, TEMPLATES_DIR, build_all, validate_out_dir

ALLOWED_TOKENS: dict[str, set[str]] = {
    "minimal": {
        "PROJECT_NAME",
        "PROJECT_DESCRIPTION",
        "OWNER_NAME",
        "PRIMARY_LANGUAGE",
        "DEFAULT_BRANCH",
    },
    "balanced": {
        "PROJECT_NAME",
        "PROJECT_DESCRIPTION",
        "OWNER_NAME",
        "PRIMARY_LANGUAGE",
        "DEFAULT_BRANCH",
        "SECURITY_CONTACT",
    },
    "full": {
        "PROJECT_NAME",
        "PROJECT_DESCRIPTION",
        "OWNER_NAME",
        "PRIMARY_LANGUAGE",
        "DEFAULT_BRANCH",
        "SECURITY_CONTACT",
    },
}

TOKEN_RE = re.compile(r"(?<!\$)\{\{([A-Z0-9_]+)\}\}")
GHA_EXPR_RE = re.compile(r"\$\{\{.*?\}\}", re.DOTALL)
ANY_BRACES_RE = re.compile(r"\{\{[^{}]*\}\}")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")


def list_rel_files(base: Path) -> set[str]:
    return {
        p.relative_to(base).as_posix()
        for p in base.rglob("*")
        if p.is_file() and ".git" not in p.parts
    }


def check_relative_md_links(base: Path, errors: list[str], label: str) -> None:
    resolved_base = base.resolve()
    for md in sorted(base.rglob("*.md")):
        rel_parts = md.relative_to(base).parts
        if ".git" in rel_parts or "templates" in rel_parts or "dist" in rel_parts:
            continue
        text = INLINE_CODE_RE.sub("", FENCE_RE.sub("", md.read_text(encoding="utf-8")))
        for match in MD_LINK_RE.finditer(text):
            raw_target = match.group(1).strip().split()[0]
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = raw_target.split("#", 1)[0].split("?", 1)[0]
            if not target_path or "<" in target_path:
                continue
            resolved = (md.parent / target_path).resolve()
            rel = md.relative_to(base).as_posix()
            if not resolved.is_relative_to(resolved_base):
                errors.append(f"[{label}] Link escapes repo root in {rel}: '{raw_target}'")
            elif not resolved.exists():
                errors.append(f"[{label}] Broken link in {rel}: '{raw_target}'")


def check_yaml_files(base: Path, label: str, errors: list[str], require_tools: bool, skip_subtrees: tuple[str, ...] = ()) -> None:
    try:
        import yaml  # type: ignore
    except ImportError:
        if require_tools:
            errors.append(f"[{label}] PyYAML is required when --require-tools is set")
        return

    for pattern in ("*.yml", "*.yaml"):
        for yml in sorted(base.rglob(pattern)):
            rel_parts = yml.relative_to(base).parts
            if ".git" in rel_parts or any(s in rel_parts for s in skip_subtrees):
                continue
            raw_yml = yml.read_text(encoding="utf-8")
            try:
                doc = yaml.safe_load(raw_yml)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"[{label}] Invalid YAML in {yml.relative_to(base)}: {exc}")
                continue
            # Security & concurrency invariants for GitHub Actions workflows
            if len(rel_parts) >= 3 and rel_parts[0] == ".github" and rel_parts[1] == "workflows" and isinstance(doc, dict):
                rel_s = yml.relative_to(base).as_posix()
                conc = doc.get("concurrency")
                if isinstance(conc, dict) and "github.head_ref" in str(conc.get("group", "")):
                    errors.append(f"[{label}] {rel_s} concurrency.group must not use github.head_ref (use github.ref)")
                jobs = doc.get("jobs")
                if isinstance(jobs, dict):
                    for job_name, job in jobs.items():
                        if not isinstance(job, dict):
                            continue
                        if not job.get("timeout-minutes"):
                            errors.append(f"[{label}] {rel_s} job '{job_name}' must set timeout-minutes")
                        for step in job.get("steps", []) or []:
                            if not isinstance(step, dict):
                                continue
                            uses = step.get("uses")
                            if isinstance(uses, str) and not uses.startswith("./"):
                                if not re.match(r"^[^@\s]+@[0-9a-f]{40}$", uses):
                                    errors.append(f"[{label}] {rel_s} action must be pinned to a 40-char commit SHA: '{uses}'")
                                if uses.startswith("actions/checkout@"):
                                    with_cfg = step.get("with") or {}
                                    if with_cfg.get("persist-credentials") is not False:
                                        errors.append(f"[{label}] {rel_s} actions/checkout must set persist-credentials: false")

    skills_dir = base / ".agents" / "skills"
    if skills_dir.is_dir() and "templates" not in skip_subtrees or (skills_dir.is_dir() and label == "hub"):
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            raw = skill_md.read_text(encoding="utf-8").replace("\r\n", "\n")
            rel_s = skill_md.relative_to(base).as_posix()
            if not raw.startswith("---\n"):
                errors.append(f"[{label}] Missing YAML frontmatter in {rel_s}")
                continue
            parts = raw.split("---\n", 2)
            if len(parts) != 3:
                errors.append(f"[{label}] Unclosed YAML frontmatter in {rel_s}")
                continue
            try:
                fm = yaml.safe_load(parts[1])
            except Exception as exc:  # noqa: BLE001
                errors.append(f"[{label}] Invalid frontmatter in {rel_s}: {exc}")
                continue
            if not isinstance(fm, dict):
                errors.append(f"[{label}] Frontmatter in {rel_s} must be a mapping")
                continue
            name = fm.get("name", "")
            desc = fm.get("description", "")
            if not isinstance(name, str) or not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", name) or len(name) > 64:
                errors.append(f"[{label}] Invalid skill 'name' in {rel_s}: {name!r}")
            elif name != skill_md.parent.name:
                errors.append(f"[{label}] Skill name '{name}' in {rel_s} must match directory '{skill_md.parent.name}'")
            if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
                errors.append(f"[{label}] Skill 'description' in {rel_s} must be non-empty and <= 1024 chars")

    issue_dir = base / ".github" / "ISSUE_TEMPLATE"
    if issue_dir.is_dir():
        for md in sorted(issue_dir.glob("*.md")):
            raw = md.read_text(encoding="utf-8").replace("\r\n", "\n")
            if not raw.startswith("---\n"):
                errors.append(f"[{label}] Missing YAML frontmatter in {md.relative_to(base)}")
                continue
            parts = raw.split("---\n", 2)
            if len(parts) != 3:
                errors.append(f"[{label}] Unclosed YAML frontmatter in {md.relative_to(base)}")
                continue
            try:
                fm = yaml.safe_load(parts[1])
            except Exception as exc:  # noqa: BLE001
                errors.append(f"[{label}] Invalid frontmatter in {md.relative_to(base)}: {exc}")
                continue
            if not isinstance(fm, dict) or not fm.get("name") or not fm.get("about"):
                errors.append(f"[{label}] Frontmatter in {md.relative_to(base)} must define non-empty 'name' and 'about'")


def run_cmd(cmd: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "IS_TEMPLATE"):
        merged_env.pop(key, None)
    merged_env["GITHUB_ACTIONS"] = "false"
    merged_env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    merged_env["GIT_CONFIG_SYSTEM"] = "/dev/null"
    if env:
        merged_env.update(env)
    return subprocess.run(cmd, cwd=cwd, env=merged_env, capture_output=True, text=True)


def check_shell_script(script_rel: str, cwd: Path, label: str, errors: list[str], require_tools: bool) -> bool:
    syn = run_cmd(["sh", "-n", script_rel], cwd=cwd)
    if syn.returncode != 0:
        errors.append(f"[{label}] sh -n failed on {script_rel}: {syn.stderr.strip()}")
        return False
    if shutil.which("shellcheck"):
        sc = run_cmd(["shellcheck", script_rel], cwd=cwd)
        if sc.returncode != 0:
            errors.append(f"[{label}] shellcheck failed on {script_rel}:\n{sc.stdout}{sc.stderr}")
            return False
    elif require_tools:
        errors.append(f"[{label}] shellcheck is required when --require-tools is set")
        return False
    return True


def make_clean_bootstrapped(sim: Path) -> None:
    """Transform a generated repo copy into a cleanly bootstrapped repo keeping MIT-0 LICENSE."""
    if (sim / "BOOTSTRAP.md").exists():
        (sim / "BOOTSTRAP.md").unlink()

    agents_lines = (sim / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    agents_clean = [ln for ln in agents_lines if "First-time setup:" not in ln]
    (sim / "AGENTS.md").write_text("\n".join(agents_clean) + "\n", encoding="utf-8")

    readme_lines = (sim / "README.md").read_text(encoding="utf-8").splitlines()
    readme_clean: list[str] = []
    for ln in readme_lines:
        if ln.startswith(">"):
            continue
        if "BOOTSTRAP.md" in ln:
            continue
        ln = ln.replace("(replace the template `MIT-0` license during bootstrap)", "(MIT-0)")
        readme_clean.append(ln)
    (sim / "README.md").write_text("\n".join(readme_clean) + "\n", encoding="utf-8")

    idx_lines = (sim / "docs" / "INDEX.md").read_text(encoding="utf-8").splitlines()
    idx_clean = [ln for ln in idx_lines if not ln.startswith("| `BOOTSTRAP.md` |")]
    (sim / "docs" / "INDEX.md").write_text("\n".join(idx_clean) + "\n", encoding="utf-8")

    sec_lines = (sim / "SECURITY.md").read_text(encoding="utf-8").splitlines()
    sec_clean = [ln for ln in sec_lines if "Template stub:" not in ln]
    (sim / "SECURITY.md").write_text("\n".join(sec_clean) + "\n", encoding="utf-8")

    replacements = {
        "{{PROJECT_NAME}}": "Demo App",
        "{{PROJECT_DESCRIPTION}}": "Demo description",
        "{{OWNER_NAME}}": "Demo Team",
        "{{PRIMARY_LANGUAGE}}": "TypeScript",
        "{{DEFAULT_BRANCH}}": "main",
        "{{SECURITY_CONTACT}}": "security@demo.test",
    }
    for p in sim.rglob("*"):
        if p.is_file() and ".git" not in p.parts and p.relative_to(sim).as_posix() != "scripts/check-harness.sh":
            txt = p.read_text(encoding="utf-8")
            for k, v in replacements.items():
                txt = txt.replace(k, v)
            p.write_text(txt, encoding="utf-8")


def test_check_harness_behavior(tier_dir: Path, tier: str, errors: list[str], require_tools: bool) -> None:
    script = tier_dir / "scripts" / "check-harness.sh"
    if not script.is_file():
        errors.append(f"[{tier}] Missing scripts/check-harness.sh")
        return
    if not os.access(script, os.X_OK):
        errors.append(f"[{tier}] scripts/check-harness.sh is not executable (+x)")

    # Verify check-harness.sh TOKEN_RE matches ALLOWED_TOKENS[tier]
    script_txt = script.read_text(encoding="utf-8")
    m = re.search(r"TOKEN_RE='\[\{\]\[\{\]\(([A-Z0-9_|]+)\)\[\}\]\[\}\]'", script_txt)
    if not m:
        errors.append(f"[{tier}] Could not locate TOKEN_RE in scripts/check-harness.sh")
    else:
        script_tokens = set(m.group(1).split("|"))
        if script_tokens != ALLOWED_TOKENS[tier]:
            errors.append(f"[{tier}] scripts/check-harness.sh TOKEN_RE mismatch: {sorted(script_tokens)} != {sorted(ALLOWED_TOKENS[tier])}")

    if not check_shell_script("scripts/check-harness.sh", tier_dir, tier, errors, require_tools):
        return

    # Test 1: --template mode and IS_TEMPLATE=true pass cleanly
    t1 = run_cmd(["sh", "scripts/check-harness.sh", "--template"], cwd=tier_dir)
    if t1.returncode != 0:
        errors.append(f"[{tier}] --template mode failed: {t1.stdout}{t1.stderr}")
    t1b = run_cmd(["sh", "scripts/check-harness.sh"], cwd=tier_dir, env={"IS_TEMPLATE": "true"})
    if t1b.returncode != 0:
        errors.append(f"[{tier}] IS_TEMPLATE=true failed: {t1b.stdout}{t1b.stderr}")

    with tempfile.TemporaryDirectory() as tmp:
        # Test 2: Non-git directory genuinely nested inside a parent git repo falls back cleanly
        parent_git = Path(tmp) / "parent_git"
        parent_git.mkdir()
        run_cmd(["git", "init", "-q"], cwd=parent_git)
        nogit = parent_git / "child_nogit"
        shutil.copytree(tier_dir, nogit)
        t_nogit = run_cmd(["sh", "scripts/check-harness.sh"], cwd=nogit)
        if t_nogit.returncode != 0 or "WARN:" not in t_nogit.stdout:
            errors.append(f"[{tier}] Nested non-git dir should exit 0 with warnings, got rc={t_nogit.returncode}: {t_nogit.stdout}{t_nogit.stderr}")

        # Test 3: 0-commit git repo (before initial commit)
        sim = Path(tmp) / "repo"
        shutil.copytree(tier_dir, sim)
        run_cmd(["git", "init", "-q"], cwd=sim)
        t_zero = run_cmd(["sh", "scripts/check-harness.sh"], cwd=sim)
        if t_zero.returncode != 0 or "WARN:" not in t_zero.stdout:
            errors.append(f"[{tier}] 0-commit git repo should exit 0 with warnings, got rc={t_zero.returncode}: {t_zero.stdout}{t_zero.stderr}")

        # Commit initial files
        run_cmd(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "add", "."], cwd=sim)
        run_cmd(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-q", "-m", "init"], cwd=sim)

        # Test 4: Fresh generated repo -> exit 0 with WARN: (incl. pre-bootstrap MIT-0 warn) & ::warning:: in GHA
        t4 = run_cmd(["sh", "scripts/check-harness.sh"], cwd=sim, env={"IS_TEMPLATE": "false"})
        if t4.returncode != 0 or "WARN:" not in t4.stdout or "::warning::" in t4.stdout or "MIT-0 template license" not in t4.stdout:
            errors.append(f"[{tier}] Fresh repo (local) should exit 0 with WARN + MIT-0 notice, got rc={t4.returncode}: {t4.stdout}{t4.stderr}")

        t4_gha = run_cmd(["sh", "scripts/check-harness.sh"], cwd=sim, env={"IS_TEMPLATE": "false", "GITHUB_ACTIONS": "true"})
        if t4_gha.returncode != 0 or "::warning::" not in t4_gha.stdout or "WARN:" in t4_gha.stdout:
            errors.append(f"[{tier}] Fresh repo (GHA) should exit 0 with ::warning::, got rc={t4_gha.returncode}: {t4_gha.stdout}{t4_gha.stderr}")

        # Test 4b: Git worktree (.git is a file, not a dir) behaves identically to a normal repo
        wt = Path(tmp) / "worktree"
        run_cmd(["git", "worktree", "add", "-q", "-b", "wt-test", str(wt)], cwd=sim)
        if not (wt / ".git").is_file():
            errors.append(f"[{tier}] Expected worktree .git to be a file")
        t_wt = run_cmd(["sh", "scripts/check-harness.sh"], cwd=wt, env={"IS_TEMPLATE": "false"})
        if t_wt.returncode != 0 or "WARN:" not in t_wt.stdout:
            errors.append(f"[{tier}] Git worktree check failed: rc={t_wt.returncode}: {t_wt.stdout}{t_wt.stderr}")
        run_cmd(["git", "worktree", "remove", "--force", str(wt)], cwd=sim)

        # Test 5: --strict while unbootstrapped -> exit 1 (and ::error:: in GHA)
        t5 = run_cmd(["sh", "scripts/check-harness.sh", "--strict"], cwd=sim, env={"IS_TEMPLATE": "false", "GITHUB_ACTIONS": "true"})
        if t5.returncode == 0 or "::error::" not in t5.stdout:
            errors.append(f"[{tier}] --strict (GHA) should exit 1 with ::error::, got rc={t5.returncode}: {t5.stdout}{t5.stderr}")

        # Test 6: Untracked file with placeholder token is caught via git grep --untracked
        untracked_tok = sim / "notes.txt"
        untracked_tok.write_text("Hello {{PROJECT_NAME}}\n", encoding="utf-8")
        t6 = run_cmd(["sh", "scripts/check-harness.sh", "--strict"], cwd=sim)
        if "notes.txt" not in t6.stdout:
            errors.append(f"[{tier}] Untracked file with placeholder token was missed: {t6.stdout}{t6.stderr}")
        untracked_tok.unlink()

        # Test 7: Prematurely deleting BOOTSTRAP.md with tokens left -> exit 1
        boot_backup = (sim / "BOOTSTRAP.md").read_text(encoding="utf-8")
        (sim / "BOOTSTRAP.md").unlink()
        t7 = run_cmd(["sh", "scripts/check-harness.sh"], cwd=sim, env={"IS_TEMPLATE": "false"})
        if t7.returncode == 0:
            errors.append(f"[{tier}] Deleting BOOTSTRAP.md with leftover tokens should hard-fail")
        (sim / "BOOTSTRAP.md").write_text(boot_backup, encoding="utf-8")

        # Test 8: Cleanly bootstrapped repo (keeping MIT-0 LICENSE!) -> exit 0 with ZERO warnings
        make_clean_bootstrapped(sim)
        run_cmd(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "add", "-A"], cwd=sim)
        run_cmd(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-q", "-m", "bootstrapped"], cwd=sim)
        t8 = run_cmd(["sh", "scripts/check-harness.sh"], cwd=sim, env={"IS_TEMPLATE": "false"})
        if t8.returncode != 0 or "WARN:" in t8.stdout or "FAIL:" in t8.stdout:
            errors.append(f"[{tier}] Clean bootstrapped repo should pass cleanly, got rc={t8.returncode}: {t8.stdout}{t8.stderr}")

        def expect_fail(desc: str, args: list[str] | None = None) -> None:
            res = run_cmd(["sh", "scripts/check-harness.sh", *(args or [])], cwd=sim, env={"IS_TEMPLATE": "false"})
            if res.returncode == 0:
                errors.append(f"[{tier}] Expected failure for: {desc}")

        def reset_sim() -> None:
            run_cmd(["git", "reset", "--hard", "-q", "HEAD"], cwd=sim)
            run_cmd(["git", "clean", "-fdq"], cwd=sim)

        # Test 9: Tracked .env & non-ASCII path secret
        (sim / ".env").write_text("SECRET=1\n", encoding="utf-8")
        run_cmd(["git", "add", "-f", ".env"], cwd=sim)
        expect_fail("tracked .env")
        reset_sim()

        non_ascii_dir = sim / "café"
        non_ascii_dir.mkdir()
        (non_ascii_dir / ".env").write_text("SECRET=1\n", encoding="utf-8")
        run_cmd(["git", "add", "-f", "café/.env"], cwd=sim)
        expect_fail("tracked non-ASCII café/.env")
        reset_sim()

        # Test 10: Missing .env rule in .gitignore
        (sim / ".gitignore").write_text("*.log\n", encoding="utf-8")
        expect_fail("missing .env rule in .gitignore")
        reset_sim()

        # Test 11: Unindexed doc in docs/
        (sim / "docs" / "ORPHAN.md").write_text("# Orphan\n", encoding="utf-8")
        expect_fail("unindexed docs/ORPHAN.md")
        reset_sim()

        # Test 12: Dead path in docs/INDEX.md
        with (sim / "docs" / "INDEX.md").open("a", encoding="utf-8") as fh:
            fh.write("| `docs/DOES_NOT_EXIST.md` | Stale row |\n")
        expect_fail("stale path in docs/INDEX.md")
        reset_sim()

        # Test 13: Corrupted CLAUDE.md shim
        (sim / "CLAUDE.md").write_text("# Not an import\n", encoding="utf-8")
        expect_fail("corrupted CLAUDE.md line 1")
        reset_sim()

        # Test 14: Uncommented placeholder handles in .github/CODEOWNERS
        for handle in ("@owner-handle", "@maintainer-handle", "@org/team"):
            (sim / ".github" / "CODEOWNERS").write_text(f"* {handle}\n", encoding="utf-8")
            expect_fail(f"uncommented {handle} in CODEOWNERS")
            reset_sim()

        # Test 15: SECURITY.md Template stub: marker
        (sim / "SECURITY.md").write_text("<!-- Template stub: unfinished -->\n# Security\n", encoding="utf-8")
        expect_fail("SECURITY.md Template stub:")
        reset_sim()

        # Test 16: Stale BOOTSTRAP.md setup line in AGENTS.md / README.md post-bootstrap
        (sim / "AGENTS.md").write_text(
            "# AGENTS\n\n> First-time setup: if `BOOTSTRAP.md` exists, do Phase 1.\n",
            encoding="utf-8",
        )
        expect_fail("stale BOOTSTRAP.md setup line in AGENTS.md")
        reset_sim()

        (sim / "README.md").write_text("# Demo\n\n1. Complete BOOTSTRAP.md\n", encoding="utf-8")
        expect_fail("stale BOOTSTRAP.md reference in README.md")
        reset_sim()

        # Test 17: AGENTS.md soft warn (101-150L) and hard fail (>150L even in --template)
        (sim / "AGENTS.md").write_text("line\n" * 120, encoding="utf-8")
        t_warn = run_cmd(["sh", "scripts/check-harness.sh"], cwd=sim)
        if t_warn.returncode != 0 or "WARN:" not in t_warn.stdout:
            errors.append(f"[{tier}] AGENTS.md 120L should warn with exit 0, got rc={t_warn.returncode}: {t_warn.stdout}")
        reset_sim()

        (sim / "AGENTS.md").write_text("line\n" * 155, encoding="utf-8")
        expect_fail("AGENTS.md > 150 lines in --template mode", args=["--template"])
        reset_sim()

        # Test 18: Uncommented <owner>/<repo> in .github/ISSUE_TEMPLATE/config.yml
        (sim / ".github" / "ISSUE_TEMPLATE" / "config.yml").write_text(
            "blank_issues_enabled: true\ncontact_links:\n  - name: Sec\n    url: https://github.com/<owner>/<repo>/security\n",
            encoding="utf-8",
        )
        expect_fail("uncommented <owner>/<repo> in ISSUE_TEMPLATE/config.yml")
        reset_sim()

        # Test 19: CRLF files pass cleanly on bootstrapped repo
        for rel_crlf in (".gitignore", "CLAUDE.md", "AGENTS.md", "README.md", "docs/INDEX.md"):
            p = sim / rel_crlf
            p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
        t_crlf = run_cmd(["sh", "scripts/check-harness.sh"], cwd=sim, env={"IS_TEMPLATE": "false"})
        if t_crlf.returncode != 0 or "WARN:" in t_crlf.stdout:
            errors.append(f"[{tier}] CRLF files caused false positive: rc={t_crlf.returncode}: {t_crlf.stdout}{t_crlf.stderr}")
        reset_sim()

        # Test 20: GHA escaping (%, \r, \n) & set -f glob safety in docs/INDEX.md
        (sim / "docs" / "100%bad.md").write_text("# Unindexed\n", encoding="utf-8")
        t_esc = run_cmd(["sh", "scripts/check-harness.sh"], cwd=sim, env={"IS_TEMPLATE": "false", "GITHUB_ACTIONS": "true"})
        if t_esc.returncode == 0 or "100%25bad.md" not in t_esc.stdout:
            errors.append(f"[{tier}] GHA % escaping failed: {t_esc.stdout}{t_esc.stderr}")
        reset_sim()

        # Direct POSIX awk escaping check for %, \r, and \n (catches mawk/BSD RS="\0" bugs)
        awk_res = run_cmd(
            ["sh", "-c", r"""printf '%s\n' "a%b$(printf '\r')c
d" | awk '{gsub(/%/, "%25"); gsub(/\r/, "%0D"); if (NR > 1) printf "%%0A"; printf "%s", $0}'"""],
            cwd=sim,
        )
        if awk_res.returncode != 0 or awk_res.stdout != "a%25b%0Dc%0Ad":
            errors.append(f"[{tier}] POSIX awk GHA escaper failed: got {awk_res.stdout!r}")

        with (sim / "docs" / "INDEX.md").open("a", encoding="utf-8") as fh:
            fh.write("| `docs/PR?.md` | Glob metachar should not expand to docs/PRD.md |\n")
        expect_fail("glob metachar '?' in docs/INDEX.md should not false-match existing file")
        reset_sim()


def validate(check_siblings: Path | None, require_tools: bool) -> int:
    errors: list[str] = []

    # Verify build.py unsafe --out guards reject /, $HOME, ROOT, templates/, .git/, scripts/
    for unsafe in (Path("/"), Path.home(), ROOT, ROOT.parent, TEMPLATES_DIR, TEMPLATES_DIR / "minimal", ROOT / ".git", ROOT / "scripts"):
        try:
            validate_out_dir(unsafe)
            errors.append(f"[build] validate_out_dir failed to reject unsafe path: {unsafe}")
        except ValueError:
            pass

    # Check hub scripts (+x, git 100755 mode, shellcheck), untracked dist/__pycache__, links, and YAML
    for exec_rel in ("scripts/build.py", "scripts/validate.py", "scripts/sync.sh", "templates/balanced/scripts/check-harness.sh"):
        exec_p = ROOT / exec_rel
        if not exec_p.is_file():
            errors.append(f"[hub] Missing expected executable script: {exec_rel}")
        elif not os.access(exec_p, os.X_OK):
            errors.append(f"[hub] Script is not executable (+x): {exec_rel}")
        elif (ROOT / ".git").exists():
            ls_m = run_cmd(["git", "ls-files", "-s", "--", exec_rel], cwd=ROOT)
            if ls_m.returncode == 0 and ls_m.stdout.strip() and not ls_m.stdout.startswith("100755 "):
                errors.append(f"[hub] Tracked script lacks git mode 100755: {exec_rel} ({ls_m.stdout.strip()})")

    if (ROOT / ".git").exists():
        junk_tracked = run_cmd(["git", "ls-files", "--", "dist/", "scripts/__pycache__/"], cwd=ROOT)
        if junk_tracked.returncode == 0 and junk_tracked.stdout.strip():
            errors.append(f"[hub] Generated artifacts must not be tracked in git: {junk_tracked.stdout.strip()}")

    sync_sh = ROOT / "scripts" / "sync.sh"
    if sync_sh.is_file():
        check_shell_script("scripts/sync.sh", ROOT, "hub", errors, require_tools)
    check_relative_md_links(ROOT, errors, "hub")
    check_yaml_files(ROOT, "hub", errors, require_tools, skip_subtrees=("templates", "dist"))

    # Check zero redundant identical overrides across template layers
    min_dir, bal_dir, full_dir = TEMPLATES_DIR / "minimal", TEMPLATES_DIR / "balanced", TEMPLATES_DIR / "full"
    for p in sorted(bal_dir.rglob("*")):
        if p.is_file():
            rel = p.relative_to(bal_dir)
            base = min_dir / rel
            if base.is_file() and base.read_bytes() == p.read_bytes():
                errors.append(f"[layers] Redundant identical override in templates/balanced/{rel.as_posix()}")
    for p in sorted(full_dir.rglob("*")):
        if p.is_file():
            rel = p.relative_to(full_dir)
            prev = bal_dir / rel if (bal_dir / rel).is_file() else min_dir / rel
            if prev.is_file() and prev.read_bytes() == p.read_bytes():
                errors.append(f"[layers] Redundant identical override in templates/full/{rel.as_posix()}")

    with tempfile.TemporaryDirectory() as tmp:
        built = build_all(Path(tmp) / "dist")
        file_sets = {tier: list_rel_files(path) for tier, path in built.items()}

        # Hub README.md file-count & token-list lock
        hub_readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for tier in ("minimal", "balanced", "full"):
            day0 = len(file_sets[tier])
            steady = day0 - 1  # excluding self-deleting BOOTSTRAP.md
            expected_cell = f"| {day0} / {steady} |"
            if expected_cell not in hub_readme:
                errors.append(f"[hub] README.md file count for '{tier}' missing expected '{expected_cell}'")
        for tok in sorted(ALLOWED_TOKENS["full"]):
            if f"`{{{{{tok}}}}}`" not in hub_readme:
                errors.append(f"[hub] README.md Placeholder Tokens section missing '{{{{{tok}}}}}'")

        # Strict subset invariant
        if not file_sets["minimal"].issubset(file_sets["balanced"]):
            diff = sorted(file_sets["minimal"] - file_sets["balanced"])
            errors.append(f"[subset] minimal not subset of balanced: {diff}")
        if not file_sets["balanced"].issubset(file_sets["full"]):
            diff = sorted(file_sets["balanced"] - file_sets["full"])
            errors.append(f"[subset] balanced not subset of full: {diff}")

        # minimal must stay pure docs + .gitignore
        for rel in sorted(file_sets["minimal"]):
            if rel.startswith((".github/", "scripts/")) or rel == "docs/INDEX.md":
                errors.append(f"[minimal] Forbidden file in minimal tier: {rel}")

        for tier, path in built.items():
            # Line budgets & shim check
            agents_lines = len((path / "AGENTS.md").read_text(encoding="utf-8").splitlines())
            if agents_lines > 100:
                errors.append(f"[{tier}] AGENTS.md is {agents_lines} lines (target <= 100)")
            claude_lines = (path / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
            if not claude_lines or claude_lines[0] != "@AGENTS.md" or len(claude_lines) > 3:
                errors.append(f"[{tier}] CLAUDE.md must be a <=3-line @AGENTS.md shim")

            # License check
            lic = (path / "LICENSE").read_text(encoding="utf-8")
            if "MIT No Attribution" not in lic or "Copyright 2026 Ivan Loh" not in lic:
                errors.append(f"[{tier}] LICENSE must be untokenized MIT-0 (Copyright 2026 Ivan Loh)")

            # Owner spam check
            for md in sorted(path.rglob("*.md")):
                for idx, line in enumerate(md.read_text(encoding="utf-8").splitlines(), start=1):
                    if re.match(r"^>\s*Owner:", line):
                        errors.append(f"[{tier}] Legacy '> Owner:' line in {md.relative_to(path)}:{idx}")

            # Exact token allowlist + malformed {{ ... }} detection
            found_tokens: set[str] = set()
            for f in sorted(path.rglob("*")):
                if not f.is_file():
                    continue
                rel_posix = f.relative_to(path).as_posix()
                txt = f.read_text(encoding="utf-8")
                if rel_posix == "scripts/check-harness.sh":
                    continue
                if rel_posix == "BOOTSTRAP.md":
                    boot_tokens = set(TOKEN_RE.findall(txt))
                    if boot_tokens != ALLOWED_TOKENS[tier]:
                        errors.append(f"[{tier}] BOOTSTRAP.md token list {sorted(boot_tokens)} != {sorted(ALLOWED_TOKENS[tier])}")
                    continue
                for tok in TOKEN_RE.findall(txt):
                    found_tokens.add(tok)
                    if tok not in ALLOWED_TOKENS[tier]:
                        errors.append(f"[{tier}] Disallowed token '{{{{{tok}}}}}' in {rel_posix}")
                stripped_gha = GHA_EXPR_RE.sub("", txt)
                for raw_brace in ANY_BRACES_RE.findall(stripped_gha):
                    inner = raw_brace[2:-2]
                    if inner not in ALLOWED_TOKENS[tier]:
                        errors.append(f"[{tier}] Malformed or disallowed brace expression '{raw_brace}' in {rel_posix}")

            missing_tokens = ALLOWED_TOKENS[tier] - found_tokens
            if missing_tokens:
                errors.append(f"[{tier}] Expected tokens not used in tier: {sorted(missing_tokens)}")

            # Links & YAML
            check_relative_md_links(path, errors, tier)
            check_yaml_files(path, tier, errors, require_tools)

            # Behavioral sensor tests on balanced & full
            if tier in {"balanced", "full"}:
                test_check_harness_behavior(path, tier, errors, require_tools)

            # Optional sibling parity check (files + exact bytes + executable bit)
            if check_siblings is not None:
                sib = check_siblings / f"starter-harness-{tier}"
                if not sib.is_dir():
                    errors.append(f"[siblings] Missing sibling repo directory: {sib}")
                else:
                    sib_files = list_rel_files(sib)
                    if sib_files != file_sets[tier]:
                        only_built = sorted(file_sets[tier] - sib_files)
                        only_sib = sorted(sib_files - file_sets[tier])
                        errors.append(f"[siblings:{tier}] File set mismatch: built_only={only_built}, sibling_only={only_sib}")
                    else:
                        for rel in sorted(file_sets[tier]):
                            bp, sp = path / rel, sib / rel
                            if bp.read_bytes() != sp.read_bytes():
                                errors.append(f"[siblings:{tier}] Byte mismatch: {rel}")
                            elif os.access(bp, os.X_OK) != os.access(sp, os.X_OK):
                                errors.append(f"[siblings:{tier}] Executable bit mismatch: {rel}")

    if errors:
        print(f"Validation FAILED with {len(errors)} error(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("Validation PASSED (all layers, hub docs, links, YAML, tokens, shellcheck, and behavioral sensor tests clean).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate starter-harness SSOT and generated tiers.")
    parser.add_argument(
        "--check-siblings",
        type=Path,
        default=None,
        help="Parent directory containing starter-harness-{minimal,balanced,full} for 0-byte & mode parity check.",
    )
    parser.add_argument(
        "--require-tools",
        action="store_true",
        help="Fail instead of skipping if shellcheck or PyYAML are missing.",
    )
    args = parser.parse_args()
    return validate(args.check_siblings.resolve() if args.check_siblings else None, args.require_tools)


if __name__ == "__main__":
    raise SystemExit(main())
