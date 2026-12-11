#!/usr/bin/env python3
"""Isolated smoke test for BOTH npx installation paths of affiliate-image-prompt:
1. npx --yes skills@1.10.1 add (global & project scopes for codex, claude-code, antigravity)
2. npm pack tarball cleanliness + bin/affiliate-image-prompt.mjs (--project, --global, --copy,
   --dry-run, --list, --version, --uninstall, CODEX_HOME set vs unset, and standalone
   execution of installed check_image_prompt.py outside the repo tree).

Never touches the user's real HOME or agent configuration directories.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "affiliate-image-prompt"
SOURCE_SKILL_DIR = ROOT / "skills" / SKILL_NAME
CLI_PKG = "skills@1.10.1"


def list_clean_files(base: Path) -> set[Path]:
    return {
        p.relative_to(base)
        for p in base.rglob("*")
        if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".pyo")
    }


def make_isolated_env(home: Path, npm_cache: Path, set_codex_home: bool = True) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        in (
            "PATH",
            "TMPDIR",
            "SYSTEMROOT",
            "HTTPS_PROXY",
            "HTTP_PROXY",
            "ALL_PROXY",
            "NO_PROXY",
            "SSL_CERT_FILE",
            "NODE_EXTRA_CA_CERTS",
        )
    }
    env.update(
        HOME=str(home),
        USERPROFILE=str(home),
        XDG_CONFIG_HOME=str(home / ".config"),
        CLAUDE_CONFIG_DIR=str(home / ".claude"),
        npm_config_cache=str(npm_cache),
        DISABLE_TELEMETRY="1",
        DO_NOT_TRACK="1",
        CI="1",
        NODE_DISABLE_COMPILE_CACHE="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    if set_codex_home:
        env["CODEX_HOME"] = str(home / ".codex")
    return env


def verify_exact_payload(installed_dir: Path, expected_files: set[Path], label: str) -> None:
    actual = list_clean_files(installed_dir)
    assert actual == expected_files, (label, installed_dir, actual ^ expected_files)
    for rel in expected_files:
        assert (installed_dir / rel).read_bytes() == (SOURCE_SKILL_DIR / rel).read_bytes(), (
            label,
            installed_dir,
            rel,
        )


def test_npx_skills_add(scratch: Path, expected_files: set[Path], local_cli: Path | None) -> None:
    runner = ["node", str(local_cli)] if local_cli else ["npx", "--yes", CLI_PKG]
    npm_cache = scratch / "npm-cache"

    for scope in ("global", "project"):
        home = scratch / f"skills-{scope}"
        home.mkdir()
        project = home / "empty-project"
        project.mkdir()

        sentinel = home / ".agents" / "skills" / "keep-me" / "SKILL.md"
        if scope == "project":
            sentinel.parent.mkdir(parents=True)
            sentinel.write_text("preserve me\n", encoding="utf-8")

        env = make_isolated_env(home, npm_cache, set_codex_home=True)
        cmd = [
            *runner,
            "add",
            str(ROOT),
            "--agent",
            "codex",
            "claude-code",
            "antigravity",
            "--skill",
            SKILL_NAME,
            "--yes",
        ]
        if scope == "global":
            cmd.append("--global")

        proc = subprocess.run(cmd, cwd=project, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        if proc.returncode != 0:
            raise RuntimeError(f"npx skills add ({scope}) failed:\n{proc.stdout}")

        for agent_label in ("Codex", "Claude Code", "Antigravity"):
            assert agent_label in proc.stdout, (scope, agent_label, proc.stdout)

        if scope == "global":
            for target_base in (home / ".agents" / "skills", home / ".claude" / "skills", home / ".gemini" / "config" / "skills"):
                verify_exact_payload(target_base / SKILL_NAME, expected_files, f"skills-{scope}")
            assert not list(project.iterdir()), "Global install must not touch empty project"
        else:
            for target_base in (project / ".agents" / "skills", project / ".claude" / "skills"):
                verify_exact_payload(target_base / SKILL_NAME, expected_files, f"skills-{scope}")
            assert sentinel.read_text(encoding="utf-8") == "preserve me\n"

        print(f"PASS npx-skills/{scope}: exact payload & scope isolation verified", flush=True)


def test_direct_npx_tarball_cli(scratch: Path, expected_files: set[Path]) -> None:
    pack_dir = scratch / "npm-pack"
    pack_dir.mkdir()
    npm_cache = scratch / "npm-cache"
    env = make_isolated_env(scratch / "pack-home", npm_cache, set_codex_home=True)

    pack_proc = subprocess.run(
        ["npm", "pack", "--pack-destination", str(pack_dir), "--json"],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        timeout=60,
    )
    if pack_proc.returncode != 0:
        raise RuntimeError(f"npm pack failed:\n{pack_proc.stdout}\n{pack_proc.stderr}")

    tarball = pack_dir / json.loads(pack_proc.stdout)[0]["filename"]
    assert tarball.is_file(), f"Tarball not found: {tarball}"

    extracted = scratch / "extracted-pkg"
    extracted.mkdir()
    with tarfile.open(tarball, "r:gz") as tf:
        for name in tf.getnames():
            for forbidden in ("package/tests/", "package/dist/", "package/.github/", "__pycache__", ".pyc"):
                assert forbidden not in name, f"Disallowed file in npm tarball: {name}"
        if sys.version_info >= (3, 12):
            tf.extractall(extracted, filter="data")
        else:
            tf.extractall(extracted)

    cli = extracted / "package" / "bin" / f"{SKILL_NAME}.mjs"
    assert cli.is_file(), f"bin/{SKILL_NAME}.mjs missing from tarball"

    home = scratch / "cli-home"
    home.mkdir()
    project = home / "demo-project"
    project.mkdir()
    cli_env = make_isolated_env(home, npm_cache, set_codex_home=True)

    expected_version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
    ver_out = subprocess.run(["node", str(cli), "--version"], cwd=project, env=cli_env, text=True, capture_output=True, check=True)
    assert ver_out.stdout.strip() == expected_version

    list_out = subprocess.run(["node", str(cli), "--list"], cwd=project, env=cli_env, text=True, capture_output=True, check=True)
    assert "SKILL.md" in list_out.stdout and "references/styles-catalog.md" in list_out.stdout

    dry_out = subprocess.run(["node", str(cli), "--project", "--dry-run"], cwd=project, env=cli_env, text=True, capture_output=True, check=True)
    assert "[dry-run]" in dry_out.stdout
    assert not list(project.iterdir())

    subprocess.run(["node", str(cli), "install", "--project", "--agent", "agents", "claude-code"], cwd=project, env=cli_env, text=True, capture_output=True, check=True)
    verify_exact_payload(project / ".agents" / "skills" / SKILL_NAME, expected_files, "cli-project")
    verify_exact_payload(project / ".claude" / "skills" / SKILL_NAME, expected_files, "cli-project-link")

    installed_checker = project / ".agents" / "skills" / SKILL_NAME / "scripts" / "check_image_prompt.py"
    sample_obj = {
        "style": "Natural Thai UGC smartphone photo, authentic everyday scale proof",
        "camera": {"framing": "medium close-up", "angle": "35-deg", "lens": "35mm", "dof": "shallow"},
        "scene": {"setting": "clean wooden table", "lighting": "daylight", "foreground": "wood", "background": "wall"},
        "props": ["1x exact product from attached product reference image"],
        "characterCount": 0,
        "avoid": "duplicate product, baked-in text, watermark, logo",
    }
    sample_json = "{\n" + ",\n".join(
        f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False, separators=(",", ":"))}'
        for k, v in sample_obj.items()
    ) + "\n}"
    chk_proc = subprocess.run(
        [sys.executable, str(installed_checker), "-", "--raw", "--preset", "SCALE_HAND_PROOF", "--aspect-ratio", "4:5", "--target", "gemini-api", "--strict"],
        input=sample_json,
        cwd=project,
        env=cli_env,
        text=True,
        capture_output=True,
        check=False,
    )
    assert chk_proc.returncode == 0, f"Installed checker failed:\n{chk_proc.stdout}\n{chk_proc.stderr}"

    subprocess.run(["node", str(cli), "--global", "--copy", "--agent", "codex", "claude-code", "antigravity", "gemini-cli"], cwd=project, env=cli_env, text=True, capture_output=True, check=True)
    for target_base in (home / ".codex" / "skills", home / ".claude" / "skills", home / ".gemini" / "config" / "skills", home / ".gemini" / "skills"):
        verify_exact_payload(target_base / SKILL_NAME, expected_files, "cli-global-codex-home-set")

    cli_env_unset = make_isolated_env(home, npm_cache, set_codex_home=False)
    subprocess.run(["node", str(cli), "--global", "--copy", "--agent", "codex"], cwd=project, env=cli_env_unset, text=True, capture_output=True, check=True)
    verify_exact_payload(home / ".agents" / "skills" / SKILL_NAME, expected_files, "cli-global-codex-home-unset")

    subprocess.run(["node", str(cli), "--global", "--uninstall", "--agent", "codex", "claude-code", "antigravity", "gemini-cli"], cwd=project, env=cli_env, text=True, capture_output=True, check=True)
    subprocess.run(["node", str(cli), "--global", "--uninstall", "--agent", "codex"], cwd=project, env=cli_env_unset, text=True, capture_output=True, check=True)
    for target_base in (home / ".codex" / "skills", home / ".agents" / "skills", home / ".claude" / "skills", home / ".gemini" / "config" / "skills", home / ".gemini" / "skills"):
        assert not (target_base / SKILL_NAME).exists()

    print("PASS direct-npx-cli: tarball hygiene + project/global/CODEX_HOME/installed-checker/uninstall verified", flush=True)


def main(local_cli: Path | None = None) -> int:
    expected_files = list_clean_files(SOURCE_SKILL_DIR)
    assert Path("SKILL.md") in expected_files
    with tempfile.TemporaryDirectory(prefix="affiliate-image-prompt-smoke-") as tmp:
        scratch = Path(tmp)
        test_npx_skills_add(scratch, expected_files, local_cli)
        test_direct_npx_tarball_cli(scratch, expected_files)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", type=Path)
    args = parser.parse_args()
    raise SystemExit(main(args.cli.resolve() if args.cli else None))
