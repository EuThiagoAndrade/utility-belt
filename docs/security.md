# Segurança e privacidade

Mudanças nesta área ou nos controles abaixo são sempre **nível 2** (`AGENTS.md`). Para reporte público de vulnerabilidades no GitHub, veja `SECURITY.md`.

## Modelo de ameaças

O `utility-belt` é um **repositório público** que distribui uma CLI capaz de executar backups/restaurações (Restic), mover imagens Docker, apagar caches/branches Git e baixar runtimes opcionais de conversão Markdown na máquina do usuário. As superfícies de risco principais são:

1. **Vazamento de segredos ou dados pessoais no histórico Git:** chaves de API, tokens `pst_...` do Proton Pass, `.env*`, caminhos absolutos de perfil do usuário ou listas pessoais de backup entrando num repositório público.
2. **Perda de dados ou corrupção no disco do usuário:** exclusão indevida no `dev janitor`, remoção de branch não integrada ou protegida no `dev git-tidy`, restauração destrutiva no Restic, falha ao atualizar atalhos no Windows (`updater.py`) ou corrupção do `config.toml`.
3. **Injeção de comando ou execução não consentida:** passagem de argumentos via `shell=True`, alteração de política global do PowerShell ou instalação silenciosa de pacotes/binários externos sem consentimento explícito.
4. **Cadeia de suprimentos e release automático:** alteração de dependências (`pyproject.toml` / `uv.lock`), scripts de release (`scripts/release.py`) ou workflows de publicação (`.github/workflows/release.yml`).
5. **Reescrita de histórico na `main` ou alteração de tags publicadas (`v*`, `marco-*`).**

## Controles adotados

- **Segredos e repositório público:**
  - `.gitignore` bloqueia `local/`, `.local/`, `.env`, `.env.*`, `*.pem` e `*.key`.
  - `.githooks/pre-commit` bloqueia `.env*` (exceto `.env.example`), arquivos acima de 2 MB e padrões de segredos (incluindo tokens `pst_...` do Proton Pass e arquivos em UTF-16 gerados no Windows).
  - CI executa `gitleaks` em todo o histórico com `.gitleaks.toml` e normalização de UTF-16, incluindo autoteste de detecção de `pst_...`.
  - Qualquer credencial local futura usa injeção em memória via `pass-cli run --env-file .env.pass -- <comando>` (nunca `pass-cli inject` em disco).
- **Operações seguras na máquina do usuário:**
  - Subprocessos executam com lista de argumentos (`shell=False`) e `cwd = Path.cwd()`.
  - Escrita de `config.toml` é atômica (`tomli-w` + arquivo temporário + `replace`).
  - Runtimes do motor Markdown (`markdown_runtime/`) usam versões travadas em arquivos de requisitos/constraints e só são adquiridos mediante consentimento explícito.
  - `dev/git_tidy.py` protege branches canônicas (`main`, `master`, `develop`), e `updater.py` restaura atalhos anteriores se a atualização no Windows falhar.
  - Conferência de exclusões do Restic (`restic_excludes.py`) usa repositório temporário descartável sem acessar o repositório ou a senha reais.
  - Todos os testes automatizados rodam isolados em `tmp_path` / `tempfile`, sem tocar na configuração real ou nos atalhos da máquina.
- **Integridade do histórico:**
  - `.githooks/pre-push` bloqueia exclusão e push não fast-forward na `main`, impede alteração de tags `marco-*` e `v*`, e exige suíte `pytest` verde antes do envio.

## Checklist de revisão de segurança (nível 2)

- [ ] Nenhum segredo, token, `.env` real ou caminho pessoal de máquina no diff ou em fixtures.
- [ ] Subprocessos sem `shell=True` e sem entrada não sanitizada interpolada em comandos.
- [ ] Operações destrutivas exigem confirmação ou `--dry-run`/guardas explícitas, com testes de falha e rollback/preservação.
- [ ] Nenhum teste toca `config.toml`, atalhos do sistema, repositórios Restic reais ou pastas fora de `tmp_path`.
- [ ] `uv run ruff check`, `uv run pytest`, `git diff --check` e `uv build` verdes.
