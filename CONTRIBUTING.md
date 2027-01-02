# Guia de Contribuição — Utility Belt

Obrigado pelo interesse em contribuir com o **Utility Belt**! Este projeto usa uma governança leve, agnóstica de ferramentas e orientada por testes automatizados, descrita em [`AGENTS.md`](AGENTS.md).

---

## Primeiros Passos e Ambiente Local

O projeto usa Python 3.11+ e [`uv`](https://docs.astral.sh/uv/) para gerenciar ambiente e dependências.

```bash
git clone https://github.com/EuThiagoAndrade/utility-belt.git
cd utility-belt

# Sincroniza dependências e ativa os hooks locais (.githooks/)
uv run python -X utf8 scripts/bootstrap.py

# Executa a CLI em desenvolvimento
uv run belt --help
```

---

## Verificações Mínimas

Antes de abrir uma Pull Request ou integrar mudanças:

```bash
uv run ruff check
uv run pytest
git diff --check
uv build
```

Os hooks locais em `.githooks/` também bloqueiam `.env*`, arquivos grandes, segredos (inclusive UTF-16 no Windows) e reescrita da `main` ou de tags publicadas.

---

## Fluxo, Branches e Commits

As regras completas de níveis de risco (0, 1 e 2), rollback e revisão cruzada estão em [`AGENTS.md`](AGENTS.md) e [`docs/review.md`](docs/review.md).

- **Branches:** `feat/<assunto>`, `fix/<assunto>`, `chore/<assunto>` ou `docs/<assunto>`.
- **Commits convencionais** (consumidos pelo release automático em `.github/workflows/release.yml` + `scripts/release.py`):
  - `feat(escopo): resumo` → incrementa versão MINOR (`0.8.x` → `0.9.0`)
  - `fix(escopo): resumo` → incrementa versão PATCH (`0.8.1` → `0.8.2`)
  - `docs(...)`, `test(...)`, `refactor(...)`, `chore(...)`, `sec(...)` → não alteram versão
- **Pull Requests:** abra contra `main`, aguarde os checks do GitHub Actions (`validate` em Ubuntu/Windows e `segredos` com `gitleaks`). PRs de nível 2 ou de contribuidores externos exigem revisão antes do merge.

---

## Referências

- [Regras de governança (`AGENTS.md`)](AGENTS.md)
- [Estado atual (`STATE.md`)](STATE.md)
- [Protocolo de revisão cruzada (`docs/review.md`)](docs/review.md)
- [Segurança técnica (`docs/security.md`)](docs/security.md) e [Política de reporte (`SECURITY.md`)](SECURITY.md)
- [Decisões de arquitetura (`docs/decisions/`)](docs/decisions/)
