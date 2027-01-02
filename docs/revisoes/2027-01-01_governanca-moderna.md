---
assunto: governanca-moderna
branch: chore/governanca-moderna
base: main
nivel: 2
autor: Antigravity (Gemini)
revisor: -
estado: aguardando-revisor
rodada: 1
---

# Revisão: governanca-moderna

## Pedido do autor

- **O que mudou e por quê:** Migração completa da governança do `utility-belt` (base `v0.8.1`) do modelo documental antigo (`.agent/`, `_project/`, ciclos, handoffs e `scripts/validate_governance.py`) para o modelo leve orientado por níveis de risco, testes automatizados e hooks locais adotado em `terra-sinal` e `minhas-skills`, incluindo a nova regra de governança para a pasta `local/` e `local/tmp/` em `AGENTS.md`. Nenhum código de produto em `src/`, `docker/` ou `restic/` foi alterado.
- **Onde olhar primeiro:**
  - `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `STATE.md`
  - `.githooks/pre-commit`, `.githooks/pre-push`, `.gitleaks.toml`, `.gitattributes`, `.gitignore`
  - `.github/workflows/ci.yml`
  - `docs/review.md`, `docs/security.md`, `docs/lessons.md`, `docs/decisions/ADR-0001-governanca.md`, `docs/decisions/ADR-0002-arquitetura-cli-distribuivel.md`
  - `scripts/bootstrap.py`, `scripts/bootstrap.sh`, `scripts/revisao.py`
  - `tests/conftest.py`, `tests/test_repositorio.py`, `tests/test_revisao.py`
  - `CONTRIBUTING.md`, `README.md` e templates em `.github/`
- **Foco da revisão:**
  - Consistência da régua de risco (0/1/2) com o release automático (`.github/workflows/release.yml` + `scripts/release.py`) e com a natureza pública do repositório.
  - Robustez dos hooks `.githooks/pre-commit` e `.githooks/pre-push` (segredos, UTF-16 no Windows, LF, limpeza de `GIT_*`, proteção de `main` e tags `v*`/`marco-*`).
  - Integração do job `segredos` (gitleaks + UTF-16) em `.github/workflows/ci.yml` sem quebrar o `workflow_call` do `release.yml`.
  - Fidelidade da regra de `local/` / `local/tmp/` em `AGENTS.md` e isolamento dos testes novos (`tests/conftest.py`, `tests/test_repositorio.py`, `tests/test_revisao.py`).
  - Ausência de referências mortas a `.agent/`, `_project/` ou `scripts/validate_governance.py`.
- **Como testar:**
  - `uv run python -X utf8 scripts/bootstrap.py --no-sync`
  - `uv run ruff check`
  - `uv run pytest`
  - `uv run python -X utf8 scripts/revisao.py`
  - `git diff --check`
  - `uv build`
- **Dúvidas para o revisor:**
  - O `.githooks/pre-commit` e o CI rodam apenas `ruff check` (sem `ruff format --check`) porque o código existente em `src/`/`tests/` não está formatado com `ruff format` e o escopo veda tocar código de produto. Faz sentido manter assim nesta PR?

## Rodada 1

### Revisor — <ferramenta (modelo)>, <data>

<!-- Um achado por item: R1-1, R1-2... -->

### Autor — <data>

<!-- Uma resposta por achado: aceito (commit), recusado (motivo) ou adiado (STATE.md). -->

## Resultado

<!-- Escrito pelo autor ao fechar: o que mudou, o que foi recusado e por quê, testes. -->

## Decisões do responsável

<!-- Registradas pelo autor, com data e as palavras do responsável: ajustes pedidos, impasses decididos, aprovação. -->
