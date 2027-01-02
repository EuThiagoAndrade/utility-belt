# ADR-0002: Arquitetura CLI distribuível e isolamento de ferramentas

**Status:** aceito em 13/09/2026 (migrado de `_project/decisions/ADR-002_arquitetura_cli_distribuivel.md`).

## Contexto

O `utility-belt` funciona como canivete suíço de terminal para Windows e Linux, instalável e atualizável em múltiplas máquinas via `uv tool` sem depender de clonar repositórios ou gerenciar venvs manualmente. As ferramentas combinam Python, scripts PowerShell e binários externos (Restic, Docker).

## Decisão

1. **Empacotamento e distribuição:** pacote Python com `pyproject.toml`, layout `src/` e build `hatchling`; entry points `belt` e `utility-belt` instaláveis via `uv tool install` e atualizáveis via `belt update` / `uv tool upgrade`.
2. **CLI e menus:** `typer` para subcomandos e validação tipada; `questionary` para menus interativos abertos somente em TTY, preservando modo não interativo previsível para scripts e CI.
3. **Catálogo de ferramentas:** ferramentas declaradas em `src/utility_belt/tools/*/tool.toml` e descobertas exclusivamente via `importlib.resources.files("utility_belt.tools")`, nunca varrendo diretórios arbitrários no disco.
4. **Execução segura de subprocessos:** `cwd` do processo filho sempre fixado em `Path.cwd()` do usuário; argumentos em lista com `shell=False`; scripts `.ps1` no Windows executados com `-NoProfile -ExecutionPolicy Bypass -File` no escopo do processo.
5. **Configuração e dados locais:** caminhos resolvidos por `platformdirs` (convenções Windows/XDG) e gravação atômica de `config.toml` via `tomli-w`.

## Consequências

Instalação e atualização simples entre Windows e Linux, sem acoplar novas ferramentas ao núcleo da CLI e preservando resolução de caminhos relativos na pasta do usuário. A execução por subprocessos traz pequena sobrecarga em troca de isolamento e previsibilidade.
