# Lições aprendidas

Registro de aprendizados comprovados e reutilizáveis do `utility-belt`. Estado corrente vai em `STATE.md`, não aqui.

## Registros

### 2026-09-11 — `cwd` do subprocesso deve sempre apontar para o diretório do usuário

Na execução via `uv tool`, mudar o `cwd` do subprocesso para o diretório interno do script faz caminhos relativos (ex.: `--output ./imagens.tar`) serem gravados dentro de `site-packages`. O `runner` deve sempre manter `cwd = Path.cwd()` e injetar a pasta da ferramenta no `PYTHONPATH` do processo filho.

### 2026-09-11 — Subprocessos PowerShell no Windows exigem `ExecutionPolicy Bypass`

No Windows padrão, a política de execução costuma ser `Restricted`. Para rodar scripts `.ps1` empacotados sem alterar a política global da máquina, passe `-NoProfile -ExecutionPolicy Bypass -File` diretamente nos argumentos do subprocesso.

### 2026-09-11 — `tomllib` é somente leitura; escrita atômica exige `tomli-w`

No Python 3.11+, `tomllib` só lê TOML. Para gravar perfis em `config.toml`, use `tomli-w` escrevendo em arquivo temporário no mesmo diretório e substituindo atomicamente (`replace`), evitando corrupção em falhas de E/S.

### 2026-09-13 — Menus interativos devem ser condicionais ao TTY

Comandos chamados sem argumentos só abrem menus `questionary` quando conectados a um terminal interativo (`sys.stdin.isatty()`). Em scripts, CI ou com `--non-interactive`, a CLI deve exibir ajuda ou sair com código 2, sem travar aguardando entrada.

### 2026-10-12 — Seleção de clipboard deve considerar a sessão local

`pyperclip` 1.11.0 detectou kernel Microsoft em container Linux e tentou usar `powershell.exe` ausente em vez do X11 disponível. Priorize o backend gráfico disponível da sessão local; leitura não exige escrita no clipboard, e testes devem validar também ambientes headless sem destruir o clipboard do usuário.

### 2026-10-12 — Resolver symlink de Python pode escapar da venv

No Linux, `Path.resolve()` sobre o Python de uma venv apontou para o intérprete base e perdeu os pacotes instalados. Ao executar uma venv pelo seu Python, preserve o caminho absoluto de invocação sem resolver o symlink para o binário global.

### 2026-10-12 — Suítes concorrentes podem disputar runtime compartilhado

Duas suítes simultâneas disputaram o lock do mesmo ambiente do motor Markdown e excederam o timeout do monitor. Rode serialmente quando houver runtime compartilhado; paralelismo exige ambientes isolados.

### 2026-10-17 — Testes de CLI com Rich/Typer devem sanitizar sequências ANSI

Asserções em saídas de `--help` via `CliRunner` falharam no Ubuntu do GitHub Actions porque Rich/Typer renderizaram códigos de escape ANSI. Sanitizar com regex (`re.compile(r"\x1b\[[0-9;]*[mK]")`) mantém os testes determinísticos entre Windows e Linux.
