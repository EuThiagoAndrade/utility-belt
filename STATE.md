# Estado atual

Atualizado em 01/01/2027.

## Versão publicada

`v0.8.1` (tag `v0.8.1` na `main`):

- CLI `belt` / `utility-belt` com menus retrô em terminal e modos não interativos (`restic`, `docker`, `markdown`, `dev janitor`, `dev git-tidy`, `doctor`, `update`).
- `v0.8.0`: conferência pré-backup da lista de exclusões do Restic (`belt restic excludes`) e modelo padrão em `src/utility_belt/data/restic_excludes.txt`.
- `v0.8.1`: correção de autoatualização do `belt` no Windows (`updater.py` contornando bloqueio dos executáveis `belt.exe` / `utility-belt.exe`).

## Feito recentemente

- **Governança moderna e regra de `local/` (PR #54, nível 2, revisada por `Codex (GPT-6)`):**
  - Substituído o modelo antigo (`.agent/`, `_project/`, ciclos e `scripts/validate_governance.py`) por `AGENTS.md` único, adaptadores `CLAUDE.md`/`GEMINI.md`, `STATE.md`, `docs/review.md`, `docs/security.md`, `docs/lessons.md` e ADRs enxutos em `docs/decisions/`.
  - Ativados hooks locais em `.githooks/` (`pre-commit` e `pre-push`, modo `100755`), `.gitleaks.toml`, `scripts/bootstrap.py`, `scripts/bootstrap.sh`, `scripts/revisao.py`, job `segredos` no CI e testes de governança/revisão (`tests/conftest.py`, `tests/test_repositorio.py`, `tests/test_revisao.py`).
  - Adicionada a regra da pasta `local/` e `local/tmp/` em `AGENTS.md`, com triagem registrada em `local/triagem-tmp.md` (`local/restic_excludes.txt` mantido por uso ativo).

## Próximos passos

1. Evoluir as ferramentas da CLI seguindo os níveis de risco em `AGENTS.md`, mantendo `README.md`, `STATE.md` e testes sincronizados.
2. Avaliar em tarefa separada a adoção de `ruff format --check` no código existente.

## Pendências do responsável

- *(Opcional)* Se desejar migrar o perfil `padrao` do Restic para o modelo de exclusões da `v0.8.0` (`belt restic excludes`), o arquivo local preservado em `local/restic_excludes.txt` poderá ser movido para `local/tmp/` depois.
