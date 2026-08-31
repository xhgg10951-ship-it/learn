#!/usr/bin/env python3
"""Minimal runtime checks for V0.6.4.4.1-alpha runnable learning claims."""

from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import learning_data as ld


MAX_CAPTURE_CHARACTERS = 8000


def emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def clipped(text: str) -> str:
    if len(text) <= MAX_CAPTURE_CHARACTERS:
        return text
    return text[:MAX_CAPTURE_CHARACTERS] + "\n...[truncated]"


def installed_version(distribution: str | None) -> str | None:
    if not distribution:
        return None
    try:
        return importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        return None


def verify_python_import(
    module_name: str,
    *,
    symbol: str | None = None,
    distribution: str | None = None,
) -> dict[str, Any]:
    if not module_name or not module_name.strip():
        raise ld.LearnDataError("Python module name must be non-empty")
    module_name = module_name.strip()
    version = installed_version(distribution)
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        root_name = module_name.split(".", 1)[0]
        status = "unavailable" if exc.name == root_name else "failed"
        return {
            "status": status,
            "check": "python-import",
            "module": module_name,
            "symbol": symbol,
            "distribution": distribution,
            "installed_version": version,
            "checked_at": ld.iso_now(),
            "error": f"{type(exc).__name__}: {exc}",
        }
    except Exception as exc:  # Import-time errors are runtime evidence.
        return {
            "status": "failed",
            "check": "python-import",
            "module": module_name,
            "symbol": symbol,
            "distribution": distribution,
            "installed_version": version,
            "checked_at": ld.iso_now(),
            "error": f"{type(exc).__name__}: {exc}",
        }

    if symbol and not hasattr(module, symbol):
        return {
            "status": "failed",
            "check": "python-import",
            "module": module_name,
            "symbol": symbol,
            "distribution": distribution,
            "installed_version": version,
            "checked_at": ld.iso_now(),
            "error": f"AttributeError: module {module_name!r} has no symbol {symbol!r}",
        }
    return {
        "status": "passed",
        "check": "python-import",
        "module": module_name,
        "symbol": symbol,
        "distribution": distribution,
        "installed_version": version,
        "checked_at": ld.iso_now(),
        "error": None,
    }


def verify_python_file(
    learn_root: Path,
    relative_path: str,
    *,
    mode: str,
    timeout_seconds: int,
) -> dict[str, Any]:
    if mode not in {"compile", "run"}:
        raise ld.LearnDataError(f"Unsupported Python verification mode: {mode}")
    target = ld.resolve_learn_relative(learn_root, relative_path, ".py")
    if not target.is_file():
        return {
            "status": "unavailable",
            "check": f"python-{mode}",
            "path": relative_path.replace("\\", "/"),
            "checked_at": ld.iso_now(),
            "exit_code": None,
            "stdout": "",
            "stderr": "",
            "error": "Python file does not exist",
        }
    if mode == "compile":
        try:
            source = target.read_text(encoding="utf-8-sig")
            compile(source, str(target), "exec")
        except (OSError, UnicodeDecodeError, SyntaxError) as exc:
            return {
                "status": "failed",
                "check": "python-compile",
                "path": relative_path.replace("\\", "/"),
                "checked_at": ld.iso_now(),
                "exit_code": None,
                "stdout": "",
                "stderr": "",
                "error": f"{type(exc).__name__}: {exc}",
            }
        return {
            "status": "passed",
            "check": "python-compile",
            "path": relative_path.replace("\\", "/"),
            "checked_at": ld.iso_now(),
            "exit_code": 0,
            "stdout": "",
            "stderr": "",
            "error": None,
        }
    command = [sys.executable, str(target)]
    try:
        completed = subprocess.run(
            command,
            cwd=str(target.parent),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        return {
            "status": "failed",
            "check": f"python-{mode}",
            "path": relative_path.replace("\\", "/"),
            "checked_at": ld.iso_now(),
            "exit_code": None,
            "stdout": clipped(exc.stdout or ""),
            "stderr": clipped(exc.stderr or ""),
            "error": f"Timed out after {timeout_seconds} seconds",
        }
    return {
        "status": "passed" if completed.returncode == 0 else "failed",
        "check": f"python-{mode}",
        "path": relative_path.replace("\\", "/"),
        "checked_at": ld.iso_now(),
        "exit_code": completed.returncode,
        "stdout": clipped(completed.stdout),
        "stderr": clipped(completed.stderr),
        "error": None if completed.returncode == 0 else "Process exited non-zero",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    import_parser = subparsers.add_parser(
        "python-import", help="Import one module and optionally verify one symbol"
    )
    import_parser.add_argument("--module", required=True)
    import_parser.add_argument("--symbol")
    import_parser.add_argument("--distribution")

    file_parser = subparsers.add_parser(
        "python-file", help="Compile or run one Python file inside a .learn package"
    )
    file_parser.add_argument("--learn-root", required=True)
    file_parser.add_argument("--path", required=True)
    file_parser.add_argument("--mode", choices=("compile", "run"), default="run")
    file_parser.add_argument("--timeout", type=int, default=30, choices=range(1, 301))
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "python-import":
            result = verify_python_import(
                args.module,
                symbol=args.symbol,
                distribution=args.distribution,
            )
        else:
            learn_root = ld.resolve_explicit_learn_root(args.learn_root)
            result = verify_python_file(
                learn_root,
                args.path,
                mode=args.mode,
                timeout_seconds=args.timeout,
            )
        emit(result)
        return 0 if result["status"] == "passed" else 1
    except ld.LearnDataError as exc:
        emit({"status": "unavailable", "error": str(exc), "checked_at": ld.iso_now()})
        return 2


if __name__ == "__main__":
    sys.exit(main())
