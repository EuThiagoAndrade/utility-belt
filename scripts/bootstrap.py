"""Prepara o ambiente de desenvolvimento e ativa os hooks locais (.githooks/).

Uso: uv run python -X utf8 scripts/bootstrap.py
"""

from __future__ import annotations

import argparse
import os
import stat
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepara ambiente e ativa hooks locais de Git.")
    parser.add_argument("--no-sync", action="store_true", help="Não executa 'uv sync'; apenas ativa os hooks.")
    args = parser.parse_args(argv)

    if not args.no_sync:
        subprocess.run(["uv", "sync"], cwd=RAIZ, check=True)

    subprocess.run(
        ["git", "config", "core.hooksPath", ".githooks"],
        cwd=RAIZ,
        check=True,
    )
    pasta_hooks = RAIZ / ".githooks"
    if os.name != "nt" and pasta_hooks.is_dir():
        for hook in pasta_hooks.iterdir():
            if hook.is_file():
                modo = hook.stat().st_mode
                hook.chmod(modo | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print("Ambiente pronto. Hooks ativos em .githooks/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
