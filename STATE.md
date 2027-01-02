# Estado atual

Atualizado em 01/01/2027.

## Versão publicada

`v0.8.1` (tag `v0.8.1` na `main`):

- CLI `belt` / `utility-belt` com menus retrô em terminal e modos não interativos (`restic`, `docker`, `markdown`, `dev janitor`, `dev git-tidy`, `doctor`, `update`).
- `v0.8.0`: conferência pré-backup da lista de exclusões do Restic (`belt restic excludes`) e modelo padrão em `src/utility_belt/data/restic_excludes.txt`.
- `v0.8.1`: correção de autoatualização do `belt` no Windows (`updater.py` contornando bloqueio dos executáveis `belt.exe` / `utility-belt.exe`).

## Em andamento

- **Branch `chore/governanca-moderna` (nível 2):** migração da governança antiga (`.agent/`, `_project/`, ciclos e `scripts/validate_governance.py`) para o modelo leve por nível de risco (`AGENTS.md` único, `STATE.md`, `.githooks/`, `.gitleaks.toml`, revisão cruzada em `docs/review.md` + `scripts/revisao.py`, testes de repositório em `tests/test_repositorio.py` e `tests/test_revisao.py`), já incluindo a regra da pasta `local/` e `local/tmp/`.

## Próximos passos

1. Concluir revisão cruzada e merge da PR de `chore/governanca-moderna`.
2. Manter `README.md`, `STATE.md` e suíte de testes sincronizados nas próximas evoluções do produto.

## Pendências do responsável

- Aprovar a PR de `chore/governanca-moderna` após a revisão cruzada.
- *(Opcional)* Se desejar migrar o perfil `padrao` do Restic para o modelo de exclusões da `v0.8.0` (`belt restic excludes`), o arquivo local preservado em `local/restic_excludes.txt` poderá ser movido para `local/tmp/` depois.
