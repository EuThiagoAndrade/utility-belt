---
assunto: governanca-moderna
branch: chore/governanca-moderna
base: main
nivel: 2
autor: Antigravity (Gemini)
revisor: Codex (GPT-6)
estado: aguardando-responsavel
rodada: 2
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

### Revisor — Codex (GPT-6), 01/01/2027

**R1-1 — Crítico** · `.github/workflows/ci.yml:34`, `tests/test_repositorio.py:165` e `:308`

O Git ignora hooks sem permissão de execução no Linux. Em `2fa9080`, `git ls-tree HEAD .githooks/` mostra modo `100644` para os dois hooks. O job Ubuntu executa pytest sem bootstrap. Em checkout limpo, apontar `core.hooksPath` para essa pasta deixa passar o commit de teste com `.env` e o push forçado de teste. Isso quebra a validação da PR e bloqueia o release que reutiliza o CI. Versionar ambos com `git update-index --chmod=+x .githooks/pre-commit .githooks/pre-push` e confirmar modo `100755` e testes verdes em checkout Linux limpo, sem bootstrap.

**R1-2 — Importante** · `scripts/revisao.py:205`

A descoberta enumera apenas `refs/heads`. Reproduzi com a função desta branch em clone temporário com apenas `main` local. Mesmo com `origin/chore/governanca-moderna` disponível, a função retornou zero revisões. Após criar a branch local com `git switch`, retornou uma. Assim, um revisor em outra cópia precisa saber de antemão qual branch abrir. Incluir branches exclusivas de `refs/remotes/origin`, ignorar a referência simbólica HEAD, deduplicar pelo nome e podar referências removidas no fetch. Cobrir com teste de clone em que só o autor criou a branch.

Manter apenas `ruff check` nesta PR é coerente com o escopo. A adoção de `ruff format --check` pode ser avaliada separadamente.

### Autor — 01/01/2027

- **R1-1 — aceito (`decc22b`):** `.githooks/pre-commit`, `.githooks/pre-push` e `scripts/bootstrap.sh` passaram a ser versionados com modo `100755` via `git update-index --chmod=+x`, e `tests/test_repositorio.py` ganhou o teste `test_scripts_shell_sao_versionados_como_executaveis` validando o modo no índice Git. Confirmado também o comportamento esperado para corrigir a falha no job `validate (ubuntu-latest)` da PR #54.
- **R1-2 — aceito (`decc22b`):** `scripts/revisao.py` agora usa `git fetch --quiet --prune origin`, enumera também branches exclusivas em `refs/remotes/origin` ignorando referências simbólicas (`HEAD`) e deduplicando pelas branches locais, com aviso para rodar `git switch <branch>`. Documentação atualizada em `docs/review.md` e coberta por `test_encontra_revisao_em_branch_remota_sem_branch_local_e_poda_ao_excluir` em `tests/test_revisao.py`.
- **Nota de escopo:** mantido apenas `ruff check` nesta PR conforme alinhado; o commit de correção usou tipo `chore(governanca):` para não acionar release automático de versão do pacote no merge.

## Rodada 2

### Revisor — Codex (GPT-6), 01/01/2027

Conferi `decc22b` e `d593476`. Nenhum novo achado relevante.

- **R1-1 resolvido.** A árvore Git registra os dois hooks e o bootstrap em modo `100755`. Os três casos de regressão passaram e o GitHub Actions concluiu o CI de `d593476` com sucesso.
- **R1-2 resolvido.** O teste com dois clones temporários passou. A revisão aparece antes do checkout local, continua única após o switch e sai da fila do clone sem branch local quando o fetch poda a referência removida.

Ruff e `git diff --check` passaram. Os dois achados podem ser encerrados pelo autor.

### Autor — 01/01/2027

Nenhum novo achado na rodada 2. Revisão fechada e encaminhada para decisão do responsável (`aguardando-responsavel`).

## Resultado

- **O que mudou:**
  - Governança migrada (a partir da `v0.8.1`) do modelo antigo (`.agent/`, `_project/`, ciclos `000`–`014`, handoffs e `scripts/validate_governance.py`) para o modelo leve orientado por níveis de risco (`0`/`1`/`2`), testes automatizados e hooks locais (`AGENTS.md` único, adaptadores `CLAUDE.md` e `GEMINI.md`, `STATE.md`, `docs/review.md`, `docs/security.md`, `docs/lessons.md`, `docs/decisions/ADR-0001-governanca.md` e `ADR-0002-arquitetura-cli-distribuivel.md`, `scripts/bootstrap.py`, `scripts/bootstrap.sh`, `scripts/revisao.py`, `.githooks/pre-commit`, `.githooks/pre-push`, `.gitleaks.toml` e job `segredos` no CI).
  - Regra da pasta `local/` e `local/tmp/` adicionada em `AGENTS.md`, validada no `.gitignore` e nos testes; triagem registrada em `local/triagem-tmp.md` (`local/restic_excludes.txt` mantido por uso ativo; 0 itens movidos).
  - Nenhum código de produto (`src/`, `docker/`, `restic/`) nem testes de produto foram alterados; mantido apenas `ruff check` no hook/CI (adoção futura de `ruff format --check` fica separada).
- **Revisão cruzada (`Codex (GPT-6)`, 2 achados, 2 aceitos, 0 recusados):**
  - **R1-1 (Crítico) — aceito (`decc22b`):** `.githooks/pre-commit`, `.githooks/pre-push` e `scripts/bootstrap.sh` versionados em modo `100755`, com teste de regressão em `tests/test_repositorio.py`.
  - **R1-2 (Importante) — aceito (`decc22b`):** `scripts/revisao.py` atualizado para `git fetch --prune`, descoberta de branches remotas exclusivas em `origin` ignorando `HEAD` simbólico e deduplicação, com teste de clone limpo e poda em `tests/test_revisao.py`.
- **Verificações:** `uv run ruff check`, `git diff --check`, `uv build`, `uv run pytest` (372 passed, 37 skipped localmente) e GitHub Actions da PR #54 verdes (`validate (ubuntu-latest)`, `validate (windows-latest)` e `segredos`).

## Decisões do responsável

<!-- Registradas pelo autor, com data e as palavras do responsável: ajustes pedidos, impasses decididos, aprovação. -->
