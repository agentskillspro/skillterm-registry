#!/usr/bin/env python3
"""Validate skills and build index.json for the skillterm community registry.

    python3 scripts/registry.py validate          # check every skill (CI on PRs)
    python3 scripts/registry.py build --commit SHA --repo owner/name
                                                  # write index.json pinned to SHA

The index format is read by `skillterm search` and `skillterm install`
(skillterm-registry crate, `index` module). Files are listed with their SHA-256
so installs are verified byte for byte.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
REF_RE = re.compile(r"^references/[a-z0-9_-]+\.md$")
MAX_FILES = 20
MAX_FILE_BYTES = 256 * 1024
MAX_SKILL_LINES = 500
VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


def frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        raise ValueError("SKILL.md must start with YAML frontmatter (---)")
    end = text.find("\n---", 3)
    if end == -1:
        raise ValueError("frontmatter has no closing ---")
    data = yaml.safe_load(text[3:end])
    if not isinstance(data, dict):
        raise ValueError("frontmatter must be a YAML mapping")
    return data


def version_nodes(text: str) -> dict[str, yaml.Node]:
    """Return supported version YAML nodes, preserving quote style."""
    end = text.find("\n---", 3)
    root = yaml.compose(text[3:end])
    if not isinstance(root, yaml.MappingNode):
        return {}
    nodes = {}
    for key_node, value_node in root.value:
        if key_node.value == "version":
            nodes["version"] = value_node
        elif key_node.value == "metadata" and isinstance(value_node, yaml.MappingNode):
            for metadata_key, metadata_value in value_node.value:
                if metadata_key.value == "version":
                    nodes["metadata.version"] = metadata_value
    return nodes


def files_of(skill_dir: Path) -> list[Path]:
    return sorted(p for p in skill_dir.rglob("*") if p.is_file() or p.is_symlink())


def validate_links(source: str, text: str, files: set[str]) -> list[str]:
    problems = []
    linked = set()
    for link in re.findall(r"\]\(\s*<?([^\s()<>?#]+)", text):
        if link.lower().startswith(("http://", "https://", "mailto:", "//")):
            continue
        # Resolve Markdown paths against the files in the skill, without probing outside it.
        target = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(link)))
        if target == ".." or target.startswith(("../", "/")):
            problems.append(f"{source} links outside the skill: {link}")
        elif target not in files:
            problems.append(f"{source} links to missing file {link}")
        else:
            linked.add(target)
    if source == "SKILL.md":
        for path in sorted(files - linked):
            if REF_RE.match(path):
                problems.append(f"{path} is not linked from SKILL.md")
    return problems


def validate_skill(skill_dir: Path) -> list[str]:
    problems: list[str] = []
    name = skill_dir.name
    if not NAME_RE.match(name) or ".." in name:
        problems.append(f"folder name '{name}' must be lowercase letters, digits, '-', '_' or '.'")
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return problems + ["missing SKILL.md"]
    files = files_of(skill_dir)
    paths = {f.relative_to(skill_dir).as_posix() for f in files if not f.is_symlink()}
    if len(files) > MAX_FILES:
        problems.append(f"too many files ({len(files)} > {MAX_FILES})")
    text = None
    for f in files:
        rel = f.relative_to(skill_dir).as_posix()
        if f.is_symlink():
            problems.append(f"{rel}: symlinks are not allowed")
            continue
        if rel != "SKILL.md" and not REF_RE.match(rel):
            problems.append(f"{rel}: only SKILL.md and references/<name>.md are allowed")
        if f.stat().st_size > MAX_FILE_BYTES:
            problems.append(f"{rel}: larger than {MAX_FILE_BYTES // 1024} KB")
        try:
            content = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{rel}: not UTF-8 text")
            continue
        if f == skill_md:
            text = content
        if f == skill_md or REF_RE.match(rel):
            problems.extend(validate_links(rel, content, paths))
    if text is None:
        return problems
    try:
        meta = frontmatter(text)
    except (ValueError, yaml.YAMLError) as e:
        return problems + [f"SKILL.md: {e}"]
    if meta.get("name") != name:
        problems.append(f"frontmatter name '{meta.get('name')}' must equal the folder name '{name}'")
    desc = str(meta.get("description") or "").strip()
    if not desc:
        problems.append("frontmatter description is required")
    elif len(desc) > 1024:
        problems.append(f"description is {len(desc)} characters (max 1024)")
    for field, node in version_nodes(text).items():
        if not isinstance(node, yaml.ScalarNode) or node.style not in ("'", '\"') or not VERSION_RE.fullmatch(str(node.value)):
            problems.append(f"frontmatter {field} must be a quoted MAJOR.MINOR.PATCH string")
    lines = text.count("\n") + 1
    if lines > MAX_SKILL_LINES + 50:
        problems.append(f"SKILL.md is {lines} lines; move detail into references/ (aim for under {MAX_SKILL_LINES})")
    return problems


def entry(skill_dir: Path) -> dict:
    meta = frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    md = meta.get("metadata") or {}
    files = []
    for f in files_of(skill_dir):
        data = f.read_bytes()
        files.append({
            "path": f.relative_to(skill_dir).as_posix(),
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        })
    out = {
        "name": skill_dir.name,
        "description": " ".join(str(meta.get("description", "")).split()),
        "version": str(md.get("version") or meta.get("version") or "1.0.0"),
        "tool": md.get("tool") or skill_dir.name,
        "tags": [str(t) for t in (md.get("tags") or meta.get("tags") or [])],
        "path": f"skills/{skill_dir.name}",
        "files": files,
    }
    for key in ("author", "license"):
        value = md.get(key) or meta.get(key)
        if value:
            out[key] = str(value)
    return out


def skill_dirs() -> list[Path]:
    return sorted(d for d in SKILLS.iterdir() if d.is_dir() and not d.name.startswith("."))


def cmd_validate(_args) -> int:
    failed = 0
    dirs = skill_dirs()
    for d in dirs:
        problems = validate_skill(d)
        if problems:
            failed += 1
            print(f"✗ {d.name}")
            for p in problems:
                print(f"    - {p}")
        else:
            print(f"✓ {d.name}")
    print(f"\n{len(dirs) - failed}/{len(dirs)} skills valid")
    return 1 if failed else 0


def cmd_build(args) -> int:
    if cmd_validate(args):
        return 1
    index = {
        "format": 1,
        "name": "skillterm community registry",
        "skills": [entry(d) for d in skill_dirs()],
    }
    if args.commit:
        index["commit"] = args.commit
        index["files_base_url"] = f"https://raw.githubusercontent.com/{args.repo}/{args.commit}/"
    out = ROOT / "index.json"
    out.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} with {len(index['skills'])} skills")
    update_readme(index["skills"])
    return 0


def update_readme(skills: list[dict]) -> None:
    """Refresh the skills table between the markers in README.md."""
    readme = ROOT / "README.md"
    if not readme.is_file():
        return
    rows = []
    for s in skills:
        first = re.split(r"(?<=\.)\s|\s(?=Use (?:when|to|for)\b)", s["description"], maxsplit=1)[0].rstrip(".")
        rows.append(f"| [`{s['name']}`]({s['path']}/SKILL.md) | {first.replace('|', '/')} |")
    text = readme.read_text(encoding="utf-8")
    head, marker, _ = text.partition("<!-- skills-table -->")
    if not marker:
        return
    tail = text.split("<!-- skills-table -->", 1)[1]
    rest = tail.split("\n## ", 1)
    after = "\n## " + rest[1] if len(rest) == 2 else ""
    readme.write_text(f"{head}{marker}\n" + "\n".join(rows) + "\n" + after, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate", help="validate every skill")
    b = sub.add_parser("build", help="validate and write index.json")
    b.add_argument("--commit", help="pin file URLs to this commit SHA")
    b.add_argument("--repo", default="agentskillspro/skillterm-registry")
    args = ap.parse_args()
    return {"validate": cmd_validate, "build": cmd_build}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
