# ADR-0001: Governança leve, agnóstica e por nível de risco

**Status:** aceito em 01/01/2027 pelo responsável (substitui o antigo `ADR-001` de `.agent/` e `_project/`).

## Contexto

O modelo anterior do `utility-belt` mantinha `.agent/` (workflows, templates, skills e contrato formal de handoff de 15 campos), `_project/` (ideações, planos, tasks por issue, closures e registro de ciclos `000`–`014`) e um auditor documental dedicado (`scripts/validate_governance.py`). Essa estrutura documentava bem o histórico, mas gerava atrito desproporcional para um CLI pessoal mantido com agentes de IA, duplicando controles que pertencem a testes automatizados, hooks e histórico Git.

## Decisão

Adotar o modelo de governança leve consolidado em `terra-sinal` e `minhas-skills`, calibrado para um pacote Python público com release automático:

- **Fonte única:** `AGENTS.md` vale para todas as ferramentas; `CLAUDE.md` e `GEMINI.md` são apenas adaptadores (`@AGENTS.md`).
- **Três níveis de risco:**
  - **0:** commit direto na `main` (documentação, `STATE.md`, refatoração interna coberta por testes).
  - **1:** branch curta com merge `--no-ff` e testes verdes (melhorias e correções comuns).
  - **2:** branch, PR, revisão cruzada entre LLMs (`docs/review.md` + `scripts/revisao.py`), ADR quando duradouro e aprovação humana antes do merge (operações destrutivas/arquivos do usuário, subprocessos/runtimes, empacotamento/release/CI, segurança e governança).
- **Controle por testes e hooks, não por documentos:** `.githooks/pre-commit` (segredos + UTF-16 + `.env` + `ruff check`), `.githooks/pre-push` (`main` imutável, tags `v*`/`marco-*` protegidas e `pytest`), `.gitleaks.toml` no CI e testes automatizados em `tests/test_repositorio.py` e `tests/test_revisao.py`.
- **Estado enxuto:** `STATE.md` (máximo 1 página), `docs/lessons.md`, `docs/security.md` e ADRs curtos em `docs/decisions/`.
- **Pasta `local/` governada em `AGENTS.md`:** `local/tmp/` para descartáveis por assunto; o restante de `local/` preservado salvo autorização explícita.
- **Remoção do modelo antigo:** `.agent/`, `_project/`, `scripts/validate_governance.py` e `tests/test_governance.py` saem do working tree; o histórico dos ciclos `000`–`014` permanece preservado no histórico Git da `main`.

## Consequências

Menos cerimônia documental e maior autonomia para os agentes nos níveis 0 e 1, com segurança garantida por testes, hooks, varredura de segredos e revisão cruzada nos pontos de risco real. A interação com o release automático (`.github/workflows/release.yml` + `scripts/release.py`) fica explícita nas regras de commit e sincronização de `main`.
