#!/usr/bin/env python3
"""Validate the local structure and internal references of this skill/plugin."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class PackageIssue:
    severity: str
    code: str
    path: str
    message: str


FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
PATH_REF_RE = re.compile(r"`((?:references|scripts|assets)/[^`\s]+)`")


def _parse_simple_frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER_RE.search(text)
    if not match:
        return {}
    out: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        out[key.strip()] = value.strip().strip('"\'')
    return out


def validate_skill(root: Path) -> list[PackageIssue]:
    issues: list[PackageIssue] = []
    skill_md = root / "SKILL.md"
    if not skill_md.exists():
        return [PackageIssue("high", "MISSING_SKILL_MD", str(skill_md), "SKILL.md is required.")]

    text = skill_md.read_text(encoding="utf-8")
    fm = _parse_simple_frontmatter(text)
    if not fm.get("name"):
        issues.append(PackageIssue("high", "MISSING_NAME", "SKILL.md", "Frontmatter must include name."))
    elif not re.fullmatch(r"[a-z0-9][a-z0-9-]*", fm["name"]):
        issues.append(PackageIssue("high", "INVALID_NAME", "SKILL.md", "Skill name should use lowercase letters, numbers, and hyphens."))
    if len(fm.get("description", "")) < 40:
        issues.append(PackageIssue("high", "WEAK_DESCRIPTION", "SKILL.md", "Description is missing or too short for reliable invocation."))

    for ref in sorted(set(PATH_REF_RE.findall(text))):
        candidate = root / ref
        if not candidate.exists():
            issues.append(PackageIssue("high", "BROKEN_REFERENCE", ref, "Referenced path does not exist."))

    required = [
        "agents/openai.yaml",
        "references/core-system.md",
        "references/short-form-video.md",
        "references/long-form-video.md",
        "references/visual-hooks-and-packaging.md",
        "references/measurement-and-learning.md",
        "scripts/score_hook.py",
        "scripts/validate_copy.py",
    ]
    for rel in required:
        if not (root / rel).exists():
            issues.append(PackageIssue("high", "MISSING_REQUIRED_FILE", rel, "Required production component is missing."))

    forbidden = ["README.md", "CHANGELOG.md", "INSTALL.md"]
    for rel in forbidden:
        if (root / rel).exists():
            issues.append(PackageIssue("low", "AUXILIARY_DOC_IN_SKILL", rel, "Keep user-facing package documentation outside the skill directory."))

    yaml_path = root / "agents/openai.yaml"
    if yaml_path.exists():
        yaml_text = yaml_path.read_text(encoding="utf-8")
        for field in ("display_name:", "short_description:", "default_prompt:"):
            if field not in yaml_text:
                issues.append(PackageIssue("medium", "INCOMPLETE_OPENAI_YAML", "agents/openai.yaml", f"Missing {field}"))

    # Ensure Python scripts at least compile.
    for script in (root / "scripts").glob("*.py") if (root / "scripts").exists() else []:
        try:
            compile(script.read_text(encoding="utf-8"), str(script), "exec")
        except SyntaxError as exc:
            issues.append(PackageIssue("high", "PYTHON_SYNTAX", str(script.relative_to(root)), str(exc)))

    return sorted(issues, key=lambda issue: ({"high": 0, "medium": 1, "low": 2}.get(issue.severity, 9), issue.path, issue.code))


def validate_plugin(root: Path) -> list[PackageIssue]:
    issues: list[PackageIssue] = []
    manifest = root / ".codex-plugin" / "plugin.json"
    if not manifest.exists():
        return [PackageIssue("high", "MISSING_PLUGIN_MANIFEST", str(manifest), "Plugin manifest is required.")]
    try:
        payload = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [PackageIssue("high", "INVALID_PLUGIN_JSON", str(manifest), str(exc))]

    for field in ("name", "version", "description", "skills"):
        if not payload.get(field):
            issues.append(PackageIssue("high", "MISSING_PLUGIN_FIELD", str(manifest), f"Missing manifest field: {field}"))
    skills_path = payload.get("skills")
    if isinstance(skills_path, str):
        resolved = (root / skills_path).resolve()
        if not resolved.exists() or not resolved.is_dir():
            issues.append(PackageIssue("high", "BROKEN_SKILLS_PATH", str(manifest), f"Skills path does not exist: {skills_path}"))
        else:
            skill_dirs = [item for item in resolved.iterdir() if item.is_dir() and (item / "SKILL.md").exists()]
            if not skill_dirs:
                issues.append(PackageIssue("high", "NO_BUNDLED_SKILLS", str(resolved), "No skill directories with SKILL.md were found."))
            for skill_dir in skill_dirs:
                for issue in validate_skill(skill_dir):
                    issues.append(PackageIssue(issue.severity, issue.code, f"{skill_dir.relative_to(root)}/{issue.path}", issue.message))
    return sorted(issues, key=lambda issue: ({"high": 0, "medium": 1, "low": 2}.get(issue.severity, 9), issue.path, issue.code))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--plugin", action="store_true", help="Validate a plugin wrapper instead of a standalone skill.")
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--strict", action="store_true", help="Treat medium issues as failure too.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.root).resolve()
    if not root.exists():
        raise SystemExit(f"Path not found: {root}")
    issues = validate_plugin(root) if args.plugin else validate_skill(root)

    if args.as_json:
        print(json.dumps({"root": str(root), "issues": [asdict(issue) for issue in issues]}, ensure_ascii=False, indent=2))
    elif not issues:
        print(f"{root}: package validation passed.")
    else:
        print(f"{root}: {len(issues)} issue(s)")
        for issue in issues:
            print(f"\n{issue.severity.upper()} {issue.code} — {issue.path}\n  {issue.message}")

    failing = {"high", "medium"} if args.strict else {"high"}
    return 1 if any(issue.severity in failing for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
