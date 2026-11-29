#!/usr/bin/env python3
"""Instalador universal multiplataforma do ecossistema `tedjus` (Antigravity + Claude)."""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def get_claude_desktop_config_path() -> Path:
    system = platform.system()
    if system == "Windows":
        appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(appdata) / "Claude" / "claude_desktop_config.json"
    if system == "Darwin":
        return Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    return Path.home() / ".config" / "Claude" / "claude_desktop_config.json"


def detect_environments() -> dict[str, bool]:
    gemini_dir = Path.home() / ".gemini"
    claude_dir = Path.home() / ".claude"
    claude_json = Path.home() / ".claude.json"
    claude_cli = shutil.which("claude") or shutil.which("claude.exe")
    claude_desktop_cfg = get_claude_desktop_config_path()
    return {
        "antigravity": gemini_dir.exists(),
        "claude_code": claude_dir.exists() or claude_json.exists() or bool(claude_cli),
        "claude_desktop": claude_desktop_cfg.parent.exists(),
    }


def check_runtime() -> dict[str, str | None]:
    if sys.version_info < (3, 10):
        raise RuntimeError(
            f"Python >= 3.10 necessário (encontrado {sys.version_info.major}.{sys.version_info.minor})."
        )
    return {
        "python": sys.executable,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "npx": shutil.which("npx") or shutil.which("npx.cmd"),
        "uvx": shutil.which("uvx") or shutil.which("uvx.exe"),
    }


def validate_repo() -> list[str]:
    skills_dir = ROOT / "skills"
    found: list[str] = []
    for sub in sorted(skills_dir.iterdir()):
        if not sub.is_dir():
            continue
        sk = sub / "SKILL.md"
        if not sk.is_file():
            raise RuntimeError(f"SKILL.md ausente em {sub}")
        txt = sk.read_text(encoding="utf-8")
        m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", txt, re.S)
        if not m or "name:" not in m.group(1) or "description:" not in m.group(1):
            raise RuntimeError(f"Frontmatter YAML inválido em {sk}")
        found.append(sub.name)

    for mf in (
        "plugin.json",
        "manifest.json",
        ".mcp.json",
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        "config/mcp_config.template.json",
        "config/claude_desktop_config.template.json",
    ):
        json.loads((ROOT / mf).read_text(encoding="utf-8"))
    return found


def ensure_mcp_dependencies(runtime: dict[str, str | None], skip_community: bool, dry_run: bool) -> None:
    if skip_community or dry_run:
        return
    uvx_bin = runtime.get("uvx")
    if uvx_bin:
        # Pré-baixa o índice SQLite do leis-mcp apenas se ainda não existir em cache
        cache_hint = Path.home() / ".cache" / "leis-mcp"
        if not cache_hint.exists():
            print("[INFO] Pré-indexando leis-mcp via uvx (pode levar alguns segundos na 1ª vez)...")
            subprocess.run([uvx_bin, "leis-mcp", "index"], check=False)


def copy_ecosystem_tree(dest_root: Path, dry_run: bool) -> Path:
    if dry_run:
        return dest_root
    dest_root.mkdir(parents=True, exist_ok=True)
    for item in (
        "plugin.json",
        "manifest.json",
        "README.md",
        "LICENSE",
        "LICENSE-APACHE-2.0",
        "LICENSE-lex-intelligentia",
        "LICENSE-skills-datajud-djen",
        "LICENSE-auditor-estrategico",
        "NOTICE-auditor-estrategico",
        ".env.example",
        ".claude-plugin",
        "skills",
        "agents",
        "profiles",
        "references",
        "scripts",
        "mcp-servers",
        "config",
    ):
        src = ROOT / item
        dst = dest_root / item
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        elif src.is_file():
            shutil.copy2(src, dst)
    return dest_root


def install_claude_skills(dry_run: bool) -> Path:
    dest = Path.home() / ".claude" / "skills"
    if dry_run:
        return dest
    dest.mkdir(parents=True, exist_ok=True)
    for sub in sorted((ROOT / "skills").iterdir()):
        if sub.is_dir() and (sub / "SKILL.md").is_file():
            shutil.copytree(sub, dest / sub.name, dirs_exist_ok=True)
    agents_src = ROOT / "agents"
    if agents_src.is_dir():
        shutil.copytree(agents_src, Path.home() / ".claude" / "agents", dirs_exist_ok=True)
    return dest


def merge_mcp_config(
    cfg_path: Path,
    server_py: Path,
    runtime: dict[str, str | None],
    include_community: bool,
    dry_run: bool,
) -> Path:
    existing = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    if not isinstance(existing, dict):
        existing = {}
    servers = existing.setdefault("mcpServers", {})

    if "precedentes-oficiais-br" not in servers:
        entry: dict[str, object] = {
            "command": runtime["python"],
            "args": [str(server_py.resolve())],
        }
        if os.environ.get("DATAJUD_API_KEY"):
            entry["env"] = {"DATAJUD_API_KEY": os.environ["DATAJUD_API_KEY"]}
        servers["precedentes-oficiais-br"] = entry

    if include_community:
        if runtime.get("npx") and "garimpo" not in servers:
            servers["garimpo"] = {"command": runtime["npx"], "args": ["-y", "garimpo-mcp"]}
        if runtime.get("uvx") and "leis" not in servers:
            servers["leis"] = {"command": runtime["uvx"], "args": ["leis-mcp", "serve"]}
        if runtime.get("uvx") and "juridico-brasil" not in servers:
            servers["juridico-brasil"] = {"command": runtime["uvx"], "args": ["mcp-juridico-brasil"]}

    if not dry_run:
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
        if cfg_path.exists():
            shutil.copy2(cfg_path, cfg_path.with_suffix(cfg_path.suffix + ".bak"))
        cfg_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
    return cfg_path


def verify_mcp_handshake(server_py: Path) -> list[str]:
    reqs = "\n".join([
        json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "tedjus-installer", "version": "1.0"}},
        }),
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
    ]) + "\n"
    proc = subprocess.Popen(
        [sys.executable, str(server_py)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    out, err = proc.communicate(input=reqs.encode("utf-8"), timeout=15)
    if proc.returncode != 0:
        raise RuntimeError(f"Erro no servidor MCP: {err.decode('utf-8', 'ignore')}")
    for ln in out.decode("utf-8", "ignore").splitlines():
        if ln.strip().startswith("{"):
            obj = json.loads(ln)
            if obj.get("id") == 2 and "result" in obj:
                return [t["name"] for t in obj["result"].get("tools", [])]
    raise RuntimeError("Handshake MCP não retornou tools.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Instalador universal `tedjus` (Antigravity + Claude)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--antigravity", action="store_true", help="Instalar apenas para Antigravity")
    group.add_argument("--claude", action="store_true", help="Instalar apenas para Claude Code / Desktop")
    group.add_argument("--all", action="store_true", help="Instalar para Antigravity e Claude")
    parser.add_argument("--target", default="auto", choices=["auto", "antigravity", "claude", "all"])
    parser.add_argument("--skip-community-mcps", action="store_true", help="Registra apenas o MCP nativo precedentes-oficiais-br")
    parser.add_argument("--skip-mcp", action="store_true")
    parser.add_argument("--skip-tests", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    target = args.target
    if args.antigravity:
        target = "antigravity"
    elif args.claude:
        target = "claude"
    elif args.all:
        target = "all"

    detected = detect_environments()
    if target == "auto":
        if detected["antigravity"] and (detected["claude_code"] or detected["claude_desktop"]):
            target = "all"
        elif detected["claude_code"] or detected["claude_desktop"]:
            target = "claude"
        else:
            target = "antigravity"

    runtime = check_runtime()
    skills = validate_repo()
    print(f"[OK] Python {runtime['python_version']} | npx={bool(runtime['npx'])} | uvx={bool(runtime['uvx'])}")
    print(f"[OK] Ambientes detectados: {detected} -> Alvo selecionado: {target}")
    print(f"[OK] Skills validadas ({len(skills)}): {', '.join(skills)}")

    include_community = not args.skip_community_mcps
    ensure_mcp_dependencies(runtime, args.skip_community_mcps, args.dry_run)

    installed_server_py = ROOT / "mcp-servers" / "precedentes-oficiais-br" / "server.py"

    if target in ("antigravity", "all"):
        ag_dir = copy_ecosystem_tree(Path.home() / ".gemini" / "config" / "plugins" / "tedjus", args.dry_run)
        installed_server_py = ag_dir / "mcp-servers" / "precedentes-oficiais-br" / "server.py" if not args.dry_run else installed_server_py
        print(f"[{'DRY-RUN' if args.dry_run else 'OK'}] Plugin Antigravity -> {ag_dir}")
        if not args.skip_mcp:
            ag_mcp = merge_mcp_config(
                Path.home() / ".gemini" / "config" / "mcp_config.json",
                installed_server_py,
                runtime,
                include_community,
                args.dry_run,
            )
            print(f"[{'DRY-RUN' if args.dry_run else 'OK'}] MCP Antigravity -> {ag_mcp}")

    if target in ("claude", "all"):
        c_skills = install_claude_skills(args.dry_run)
        print(f"[{'DRY-RUN' if args.dry_run else 'OK'}] Skills Claude Code -> {c_skills}")
        c_runtime_dir = copy_ecosystem_tree(Path.home() / ".tedjus" / "runtime", args.dry_run)
        claude_server_py = c_runtime_dir / "mcp-servers" / "precedentes-oficiais-br" / "server.py" if not args.dry_run else installed_server_py
        if not args.skip_mcp:
            c_json = merge_mcp_config(
                Path.home() / ".claude.json",
                claude_server_py,
                runtime,
                include_community,
                args.dry_run,
            )
            print(f"[{'DRY-RUN' if args.dry_run else 'OK'}] MCP Claude Code -> {c_json}")
            desktop_cfg = get_claude_desktop_config_path()
            if desktop_cfg.parent.exists() or args.claude or args.all:
                merge_mcp_config(desktop_cfg, claude_server_py, runtime, include_community, args.dry_run)
                print(f"[{'DRY-RUN' if args.dry_run else 'OK'}] MCP Claude Desktop -> {desktop_cfg}")

    tools = verify_mcp_handshake(installed_server_py)
    print(f"[OK] Verificação MCP handshake ({len(tools)} tools): {', '.join(tools)}")

    if not args.skip_tests:
        res = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests")], check=False)
        if res.returncode != 0:
            raise RuntimeError("Falha na suíte de verificação unittest.")
        print("[OK] Todos os testes de verificação passaram.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
