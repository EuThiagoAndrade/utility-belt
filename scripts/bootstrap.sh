#!/usr/bin/env bash
# Prepara o ambiente de desenvolvimento: dependências e hooks de git.
set -euo pipefail
cd "$(dirname "$0")/.."

uv sync
git config core.hooksPath .githooks
chmod +x .githooks/* 2>/dev/null || true

echo "Ambiente pronto. Hooks ativos em .githooks/."
