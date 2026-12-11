#!/usr/bin/env python3
"""Validate affiliate-image-prompt package metadata, writing-skills rules, links, and stdlib compliance."""

from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import sysconfig

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "affiliate-image-prompt"
SKILL_DIR = ROOT / "skills" / SKILL_NAME
SKILL_MD = SKILL_DIR / "SKILL.md"
EXPECTED_REFS = (
    "references/aspect-ratios-and-safe-zones.md",
    "references/policy-and-compliance.md",
    "references/prompt-schema-and-adapter.md",
    "references/styles-catalog.md",
)
ALLOWED_TOP_YAML_KEYS = {"name", "description", "license", "metadata"}
FORBIDDEN_TOP_YAML_KEYS = {"allowed-tools", "version", "compatibility"}


def fail(msg: str) -> None:
    raise SystemExit(f"VALIDATION FAILED: {msg}")


def get_stdlib_modules() -> set[str]:
    names = getattr(sys, "stdlib_module_names", None)
    if names is not None:
        return set(names)
    fallback = set(sys.builtin_module_names)
    fallback.update({"__future__", "typing", "pathlib", "dataclasses", "json", "re", "ast", "sysconfig"})
    stdlib_dir = sysconfig.get_paths().get("stdlib")
    if stdlib_dir:
        base = Path(stdlib_dir)
        if base.is_dir():
            for entry in base.iterdir():
                if entry.name == "site-packages":
                    continue
                if entry.suffix == ".py":
                    fallback.add(entry.stem)
                elif entry.is_dir() and (entry / "__init__.py").is_file():
                    fallback.add(entry.name)
    return fallback


def parse_frontmatter(text: str) -> tuple[str, dict[str, str]]:
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail("SKILL.md must start with YAML frontmatter delimited by ---")
    fm = m.group(1)
    top_keys: list[str] = []
    for line in fm.splitlines():
        km = re.match(r"^([A-Za-z0-9_-]+):", line)
        if km:
            top_keys.append(km.group(1))
    for k in top_keys:
        if k in FORBIDDEN_TOP_YAML_KEYS:
            fail(f"Unsupported top-level YAML key in SKILL.md: {k}")
        if k not in ALLOWED_TOP_YAML_KEYS:
            fail(f"Unexpected top-level YAML key in SKILL.md: {k}")
    for req in ("name", "description"):
        if req not in top_keys:
            fail(f"Missing required YAML key in SKILL.md: {req}")

    name_m = re.search(r"(?m)^name:\s*(\S+)\s*$", fm)
    if not name_m or name_m.group(1) != SKILL_NAME:
        fail(f"SKILL.md name must be '{SKILL_NAME}'")

    desc_block = re.search(r"(?m)^description:\s*[>|]-?\n((?:  .*\n)+)", fm + "\n")
    if desc_block:
        desc = " ".join(line.strip() for line in desc_block.group(1).splitlines())
    else:
        desc_line = re.search(r"(?m)^description:\s*(.+)$", fm)
        if not desc_line:
            fail("Cannot parse description in SKILL.md frontmatter")
        desc = desc_line.group(1).strip().strip("'\"")

    ver_m = re.search(r'(?m)^  version:\s*["\']?([0-9]+\.[0-9]+\.[0-9]+)["\']?\s*$', fm)
    if not ver_m:
        fail("SKILL.md must declare metadata.version as X.Y.Z")

    return fm, {"name": name_m.group(1), "description": desc, "version": ver_m.group(1)}


def count_intl_segmenter_words(skill_path: Path) -> int:
    js = (
        "const fs = require('node:fs');"
        "const text = fs.readFileSync(process.argv[1], 'utf8');"
        "const seg = new Intl.Segmenter('th', { granularity: 'word' });"
        "let n = 0;"
        "for (const s of seg.segment(text)) { if (s.isWordLike) n += 1; }"
        "console.log(n);"
    )
    proc = subprocess.run(["node", "-e", js, str(skill_path)], text=True, capture_output=True, check=False, timeout=15)
    if proc.returncode != 0:
        fail(f"Node Intl.Segmenter('th') check failed: {proc.stderr.strip()}")
    return int(proc.stdout.strip())


def check_skill_budget(text: str) -> dict[str, float | int]:
    utf8_bytes = len(text.encode("utf-8"))
    ws_words = len(text.split())
    thai_base = sum(1 for ch in text if ("\u0e01" <= ch <= "\u0e2e") or ("\u0e40" <= ch <= "\u0e44"))
    latin_words = len(re.findall(r"[A-Za-z0-9_]+", text))
    effective_words = round(thai_base / 3.8 + latin_words, 1)
    intl_words = count_intl_segmenter_words(SKILL_MD)

    for label, count in (("whitespace", ws_words), ("effective", effective_words), ("Intl.Segmenter", intl_words)):
        if count > 1400:
            fail(f"SKILL.md {label} words ({count}) exceed 1,400")
    if utf8_bytes >= 12000:
        fail(f"SKILL.md UTF-8 size ({utf8_bytes} bytes) must be strictly < 12,000 bytes")
    return {"utf8_bytes": utf8_bytes, "ws_words": ws_words, "effective_words": effective_words, "intl_words": intl_words}


def check_links_and_references(skill_text: str) -> None:
    ref_dir = SKILL_DIR / "references"
    if not ref_dir.is_dir():
        fail(f"Missing skills/{SKILL_NAME}/references directory")
    ref_files = sorted(p.relative_to(SKILL_DIR).as_posix() for p in ref_dir.glob("*.md"))
    if tuple(ref_files) != EXPECTED_REFS:
        fail(f"Expected references {list(EXPECTED_REFS)}, found {ref_files}")

    skill_root_resolved = SKILL_DIR.resolve()
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", skill_text)
    linked_refs: set[str] = set()
    for target in links:
        if target.startswith(("http://", "https://", "#")):
            continue
        clean_target = target.split("#", 1)[0]
        if clean_target.startswith("scripts/") or "/scripts/" in clean_target:
            fail(f"Do not use Markdown hyperlink to scripts/ in SKILL.md: {target}")
        resolved = (SKILL_DIR / clean_target).resolve()
        if not resolved.is_file() or not resolved.is_relative_to(skill_root_resolved):
            fail(f"Broken or escaping relative link in SKILL.md: {target}")
        if clean_target.startswith("references/"):
            linked_refs.add(clean_target)

    if set(ref_files) - linked_refs:
        fail(f"Unreferenced files in references/: {sorted(set(ref_files) - linked_refs)}")

    for ref in ref_files:
        if not re.search(rf"Read \[[^\]]+\]\({re.escape(ref)}\) when ", skill_text):
            fail(f"SKILL.md must link {ref} using 'Read [...]({ref}) when ...'")

    if "`scripts/check_image_prompt.py`" not in skill_text:
        fail("SKILL.md must reference `scripts/check_image_prompt.py` with inline code backticks")

    for ref_path in sorted(ref_dir.glob("*.md")):
        ref_text = ref_path.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", ref_text):
            if target.startswith(("http://", "https://", "#")):
                continue
            clean_target = target.split("#", 1)[0]
            if "scripts/" in clean_target:
                fail(f"Do not hyperlink scripts/ inside {ref_path.name}: {target}")
            resolved = (ref_path.parent / clean_target).resolve()
            if not resolved.is_file() or not resolved.is_relative_to(skill_root_resolved):
                fail(f"Broken or escaping relative link in {ref_path.name}: {target}")


def check_manifests_and_versions(skill_meta: dict[str, str]) -> None:
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    claude_plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    claude_mkt = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    cursor_plugin = json.loads((ROOT / ".cursor-plugin" / "plugin.json").read_text(encoding="utf-8"))
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

    cl_ver_m = re.search(r"(?m)^## ([0-9]+\.[0-9]+\.[0-9]+)\b", changelog)
    if not cl_ver_m:
        fail("CHANGELOG.md must contain a '## X.Y.Z' heading")

    versions = {
        "SKILL.md": skill_meta["version"],
        "package.json": str(pkg.get("version", "")),
        ".claude-plugin/plugin.json": str(claude_plugin.get("version", "")),
        ".claude-plugin/marketplace.json (metadata)": str(claude_mkt.get("metadata", {}).get("version", "")),
        ".claude-plugin/marketplace.json (plugin)": str(claude_mkt.get("plugins", [{}])[0].get("version", "")),
        ".cursor-plugin/plugin.json": str(cursor_plugin.get("version", "")),
        "CHANGELOG.md": cl_ver_m.group(1),
    }
    if len(set(versions.values())) != 1:
        fail(f"Version mismatch across manifests: {versions}")

    if pkg.get("dependencies") or pkg.get("devDependencies"):
        fail("package.json must have zero runtime/dev dependencies")
    if pkg.get("bin", {}).get(SKILL_NAME) != f"./bin/{SKILL_NAME}.mjs":
        fail(f"package.json bin.{SKILL_NAME} must point to './bin/{SKILL_NAME}.mjs'")
    if f"skills/{SKILL_NAME}/**" not in pkg.get("files", []):
        fail(f"package.json files must include 'skills/{SKILL_NAME}/**'")

    first_sentence = skill_meta["description"].split(" Use when ")[0].strip()
    for label, d in (
        ("package.json", pkg.get("description", "")),
        (".claude-plugin/plugin.json", claude_plugin.get("description", "")),
        (".claude-plugin/marketplace.json (metadata)", claude_mkt.get("metadata", {}).get("description", "")),
        (".claude-plugin/marketplace.json (plugin)", claude_mkt.get("plugins", [{}])[0].get("description", "")),
        (".cursor-plugin/plugin.json", cursor_plugin.get("description", "")),
    ):
        if d != first_sentence:
            fail(f"{label} description must match first sentence of SKILL.md description")

    openai_yaml = SKILL_DIR / "agents" / "openai.yaml"
    if not openai_yaml.is_file():
        fail(f"Missing {openai_yaml.relative_to(ROOT)}")
    oa_text = openai_yaml.read_text(encoding="utf-8")
    for req_field in ("display_name:", "short_description:", "default_prompt:"):
        if req_field not in oa_text:
            fail(f"agents/openai.yaml missing required field '{req_field}'")
    if f"${SKILL_NAME}" not in oa_text:
        fail(f"agents/openai.yaml default_prompt should reference '${SKILL_NAME}'")


def check_license() -> None:
    root_lic = (ROOT / "LICENSE").read_bytes()
    skill_lic = (SKILL_DIR / "LICENSE").read_bytes()
    if root_lic != skill_lic:
        fail(f"Root LICENSE and skills/{SKILL_NAME}/LICENSE must be byte-identical")
    lic_text = root_lic.decode("utf-8")
    for req in ("MIT License", "Copyright (c) 2026 LeanForgeTH"):
        if req not in lic_text:
            fail(f"LICENSE missing required text: {req}")


def check_py39_syntax(py_file: Path, tree: ast.AST) -> None:
    for node in ast.walk(tree):
        if type(node).__name__ == "Match":
            fail(f"Python 3.10+ match/case syntax not allowed in {py_file.relative_to(ROOT)}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("isinstance", "issubclass"):
            if len(node.args) >= 2 and isinstance(node.args[1], ast.BinOp) and isinstance(node.args[1].op, ast.BitOr):
                fail(f"Python 3.10+ runtime union (A | B) in {py_file.relative_to(ROOT)}")


def check_stdlib_and_hygiene() -> None:
    found_skills = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("SKILL.md"))
    expected_skill_rel = f"skills/{SKILL_NAME}/SKILL.md"
    if SKILL_MD.is_symlink() or found_skills != [expected_skill_rel]:
        fail(f"Expected single regular SKILL.md at {expected_skill_rel}, found: {found_skills}")

    bad_artifacts = [
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*")
        if ".git" not in p.parts and (p.name == ".DS_Store" or "__pycache__" in p.parts or p.suffix in (".pyc", ".pyo"))
    ]
    if bad_artifacts:
        fail(f"Clean stray artifacts from repo: {bad_artifacts}")

    stdlib = get_stdlib_modules()
    local_modules = {p.stem for p in ROOT.rglob("*.py") if ".git" not in p.parts}
    for py_file in sorted(ROOT.rglob("*.py")):
        if ".git" in py_file.parts:
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        check_py39_syntax(py_file, tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top not in stdlib and top not in local_modules:
                        fail(f"Non-stdlib import '{top}' in {py_file.relative_to(ROOT)}")
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                top = node.module.split(".")[0]
                if top not in stdlib and top not in local_modules:
                    fail(f"Non-stdlib import '{top}' in {py_file.relative_to(ROOT)}")

    cli_path = ROOT / "bin" / f"{SKILL_NAME}.mjs"
    if not cli_path.is_file():
        fail(f"Missing CLI entrypoint {cli_path.relative_to(ROOT)}")
    if not (os.stat(cli_path).st_mode & stat.S_IXUSR):
        fail(f"{cli_path.relative_to(ROOT)} must have executable permission (+x)")
    cli_text = cli_path.read_text(encoding="utf-8")
    if not cli_text.startswith("#!/usr/bin/env node\n"):
        fail(f"bin/{SKILL_NAME}.mjs must start with '#!/usr/bin/env node'")
    for m in re.finditer(r'(?m)^import\s+.*?\s+from\s+["\']([^"\']+)["\']', cli_text):
        if not m.group(1).startswith("node:"):
            fail(f"bin/{SKILL_NAME}.mjs must only import Node built-ins (node:*); found {m.group(1)}")


def main() -> int:
    skill_text = SKILL_MD.read_text(encoding="utf-8")
    _, meta = parse_frontmatter(skill_text)
    if len(meta["description"]) >= 260:
        fail(f"SKILL.md description must be < 260 chars; got {len(meta['description'])}")
    if "Use when " not in meta["description"]:
        fail("SKILL.md description must contain 'Use when '")

    budget = check_skill_budget(skill_text)
    check_links_and_references(skill_text)
    check_manifests_and_versions(meta)
    check_license()
    check_stdlib_and_hygiene()

    print(
        f"{SKILL_NAME} v{meta['version']} valid: "
        f"desc={len(meta['description'])}c, "
        f"ws_words={budget['ws_words']}, "
        f"effective_words={budget['effective_words']}, "
        f"intl_words={budget['intl_words']}, "
        f"bytes={budget['utf8_bytes']}, "
        f"refs={len(EXPECTED_REFS)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
