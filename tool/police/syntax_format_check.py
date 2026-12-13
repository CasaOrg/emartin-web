#!/usr/bin/env python3
"""Police: Python syntax plus optional npm lint / format:check.

Does not write .pyc (uses compile(), not py_compile). Does not run `npm run format`
because that script usually rewrites files. Missing npm scripts stay silent.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

_SECRET = re.compile(
    r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
_SKIP_PARTS = {"node_modules", ".venv", "venv", "__pycache__", ".git"}


def finding(severity: str, text: str) -> str:
    return f"<!-- police:{severity} -->\n- **{severity}** · {text}\n"


def redact(text: str) -> str:
    return _SECRET.sub("[redacted]", text)


def check_python(root: Path, chunks: list[str]) -> None:
    py_files: list[Path] = []
    for base in (root / "tool", root / "packages"):
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.py")):
            if _SKIP_PARTS.intersection(path.parts):
                continue
            py_files.append(path)
    bad: list[str] = []
    for path in py_files:
        rel = path.relative_to(root)
        try:
            source = path.read_text(encoding="utf-8")
        except UnicodeError:
            bad.append(f"`{rel}` no es UTF-8.")
            continue
        try:
            compile(source, str(rel), "exec")
        except SyntaxError as exc:
            bad.append(f"`{rel}`:{exc.lineno}: {exc.msg}")
    if not bad:
        return
    shown = bad[:20]
    tail = f"\n- …y {len(bad) - 20} más." if len(bad) > 20 else ""
    chunks.append(finding("blocker", "errores de sintaxis Python:\n- " + "\n- ".join(shown) + tail))


def load_package(root: Path, chunks: list[str]) -> dict | None:
    pkg_path = root / "package.json"
    if not pkg_path.exists():
        return None
    try:
        data = json.loads(pkg_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        chunks.append(finding("blocker", f"`package.json` no es JSON válido ({exc.msg})."))
        return None
    if not isinstance(data, dict):
        chunks.append(finding("blocker", "`package.json` no es un objeto JSON."))
        return None
    return data


def npm_run(root: Path, script: str, severity: str, chunks: list[str]) -> None:
    try:
        proc = subprocess.run(
            ["npm", "run", script],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=900,
        )
    except subprocess.TimeoutExpired:
        chunks.append(finding("warning", f"`npm run {script}` superó el tiempo (900s)."))
        return
    except FileNotFoundError:
        chunks.append(finding("warning", f"`npm` no está en PATH; omití `npm run {script}`."))
        return
    if proc.returncode == 0:
        return
    log = redact(((proc.stdout or "") + (proc.stderr or "")).strip())
    if len(log) > 1000:
        log = log[-1000:]
    chunks.append(
        finding(
            severity,
            f"`npm run {script}` falló (exit {proc.returncode}).\n```\n{log}\n```",
        )
    )


def check_node(root: Path, chunks: list[str], pkg: dict | None) -> None:
    if pkg is None:
        chunks.append(finding("warning", "perfil `node` sin `package.json`."))
        return
    scripts = pkg.get("scripts") or {}
    if not isinstance(scripts, dict):
        chunks.append(finding("blocker", "`package.json` `scripts` no es un objeto."))
        return
    wants_lint = "lint" in scripts
    wants_fmt = "format:check" in scripts
    has_writer = "format" in scripts and not wants_fmt
    if not wants_lint and not wants_fmt and not has_writer:
        return
    if not shutil.which("npm"):
        chunks.append(finding("warning", "`npm` no está en PATH; omití lint/format."))
        return
    if not (root / "node_modules").is_dir():
        chunks.append(
            finding(
                "warning",
                "falta `node_modules`. Omití lint/format hasta `npm ci` (evita un fallo falso).",
            )
        )
        return
    if wants_lint:
        npm_run(root, "lint", "warning", chunks)
    if wants_fmt:
        npm_run(root, "format:check", "warning", chunks)
    elif has_writer:
        chunks.append(
            finding(
                "warning",
                "hay script `format` y no `format:check`. No ejecuté `npm run format` porque suele reescribir archivos.",
            )
        )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument(
        "--profile",
        choices=("auto", "hub", "node"),
        default="auto",
        help="hub = solo Python; node = Python + npm lint/format:check; auto = node si hay package.json",
    )
    args = ap.parse_args()
    root = args.root.resolve()
    chunks: list[str] = []
    profile = args.profile
    if profile == "auto":
        profile = "node" if (root / "package.json").exists() else "hub"
    check_python(root, chunks)
    if profile == "node":
        if (root / "package.json").exists():
            pkg = load_package(root, chunks)
            if pkg is not None:
                check_node(root, chunks, pkg)
        else:
            check_node(root, chunks, None)
    sys.stdout.write("".join(chunks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())