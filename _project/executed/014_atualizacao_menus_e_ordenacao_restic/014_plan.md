# Plano de Implementação — Atualização integrada, ordenação de backups e clareza dos menus

> **Ciclo:** `014`
> **Status:** `Concluído` (proposta documental, efetiva após integração da PR de closure)
> **Versão:** `v1`
> **Data de criação:** 2026-12-21
> **Última atualização:** 2026-12-21
> **Tipo:** `feature`
> **Prioridade:** `P2`
> **Revisão formal:** `Concluída`
> **Veredito da revisão:** `APTO COM RESSALVAS`
> **Aprovação humana pós-revisão:** `Aprovada em 2026-12-21`

## Objetivo

Tornar o Utility Belt mais simples de manter e mais claro de operar no dia a dia por meio de três entregas coesas: (1) autoatualização integrada via `uv tool upgrade utility-belt` acessível pelo menu **Sistema e Atualização** e pelo subcomando `belt update`, limpando a instrução manual da tela **Sobre**; (2) ordenação dos backups do Restic do mais recente para o mais antigo nas telas de restauração e listagem de arquivos, com vocabulário unificado em **Backup**; e (3) revisão completa dos rótulos e cabeçalhos de todos os menus interativos para que cada opção seja autoexplicativa, com `README.md` e `docs/assets/demo.gif` atualizados.

## Contexto e baseline

- Repositório `EuThiagoAndrade/utility-belt`; revisão local inspecionada: `fa5b4de08fcc`; branch `main` limpa.
- Ideação registrada e aprovada pelo responsável em `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md`, com autorização explícita em 2026-12-21 para redigir este rascunho de plano.
- **Menu Sistema e Sobre (`src/utility_belt/menu.py`):** `show_system_menu()` possui 3 opções (`doctor`, `sysinfo`, `about`); `_show_about()` inclui a instrução `"Para atualizar sua instalação: uv tool upgrade utility-belt"`.
- **CLI (`src/utility_belt/cli.py`):** não possui subcomando `belt update`.
- **Restic interativo (`src/utility_belt/ui/restic_menu.py`):** `get_snapshots()` retorna o JSON de `restic -r <repo> snapshots --json` na ordem cronológica crescente (mais antigo primeiro). Tanto `do_restore()` quanto `do_ls()` montam a lista nessa ordem e usam o termo `"snapshot"` nos rótulos e mensagens.
- **Menus interativos (`menu.py`, `restic_menu.py`, `docker_menu.py`, `markdown_menu.py`, `dev_menu.py`):** apresentam jargões de terminal (`check`, `ls`, `unlock`, `clipboard`), inconsistências de vocabulário dentro do mesmo submenu (`Fazer Backup` vs. `Restaurar Snapshot`, `clipboard` vs. `Área de transferência`, `pasta central` vs. `pasta de saída`, `Higienização Completa` sem menção ao Git) e capitalização divergente nos cabeçalhos (`RESTIC`/`DOCKER`/`MARKDOWN`/`DESENVOLVIMENTO` vs. `Sistema`).
- **Demonstração e testes existentes:**
  - `scripts/generate_demo.py` navega os menus reais pelos valores internos (`value`) das opções e valida o GIF gerado (duração entre 25.000 ms e 35.000 ms, largura entre 960 e 1280 px, tamanho ≤ 5 MB).
  - `tests/test_ui_experience.py` verifica a lista exata de valores do menu Sistema (`["doctor", "sysinfo", "about", "exit"]`) e a versão em `_show_about()`.
  - `tests/test_interactive_menus.py` e `tests/test_restic_menu.py` verificam os argumentos exatos passados a `render_header(...)` e `run_dedicated_screen(...)`.

## Escopo

### Dentro do escopo

- Criar helper dedicado `src/utility_belt/updater.py` para executar `uv tool upgrade utility-belt` de forma segura, verificar disponibilidade do `uv`, preservar saída útil e diagnosticar cenários conhecidos (ausência de `uv`, bloqueio de arquivo em uso no Windows, ferramenta não instalada como `uv tool`, cancelamento e falhas genéricas).
- Expor o subcomando `belt update` em `src/utility_belt/cli.py` (execução direta e scriptável, preservando código de saída).
- Adicionar a opção `[3] Atualizar o Utility Belt` (`value="update"`) ao submenu **Sistema e Atualização** em `src/utility_belt/menu.py`, com confirmação explícita antes da execução e orientação pós-atualização.
- Remover a linha `"Para atualizar sua instalação: uv tool upgrade utility-belt"` de `_show_about()` em `src/utility_belt/menu.py`.
- Ordenar backups do Restic do **mais recente para o mais antigo** em `do_restore()` e `do_ls()` (`src/utility_belt/ui/restic_menu.py`), usando ordenação por data/hora (`time`) com tratamento seguro de fuso horário e fallback determinístico.
- Trocar a terminologia voltada ao usuário de `Snapshot` para `Backup` no menu Restic (`do_restore`, `do_ls` e item do menu).
- Atualizar os nomes, descrições, prompts e breadcrumbs do menu principal e dos 5 submenus (Backups/Restic, Imagens Docker, Converter para Markdown, Ferramentas de Desenvolvimento e Sistema e Atualização) conforme a tabela aprovada pelo responsável, mantendo inalterados os valores internos (`value`) de navegação.
- Atualizar `README.md` (documentando `belt update`, a opção no menu Sistema e a nova nomenclatura dos menus) e regerar `docs/assets/demo.gif` com `scripts/generate_demo.py` (incluindo `--self-check`).
- Criar e atualizar testes unitários com mocks cobrindo atualização, ordenação de backups, limpeza do Sobre e contratos de navegação/cabeçalhos dos menus.

### Fora do escopo

- Alterar nomes ou flags de subcomandos CLI existentes (`belt restic`, `belt restic restore --snapshot`, `belt docker`, `belt markdown`, `belt dev janitor`, `belt dev git-tidy`, `belt doctor`).
- Modificar `src/utility_belt/tools/restic_backup/main.py` ou a saída bruta de `belt restic snapshots` na CLI direta.
- Implementar checagem automática de atualizações em segundo plano ou atualização silenciosa sem acionamento do usuário.
- Substituir o mecanismo oficial de distribuição/atualização (`uv tool upgrade utility-belt`) por instalador próprio ou auto-updater customizado fora do `uv`.
- Alterar `tests/ui_smoke.py` fora do necessário para os gates do ciclo (script de QA manual desatualizado desde a adição do menu `Desenvolvimento` em ciclo anterior; relatar separadamente se necessário).
- Executar `uv tool upgrade` real ou comandos contra repositórios Restic reais na suíte de testes.

## Decisões e autoridades

- Autoridades e templates lidos: `.agent/ai_behavior.md`, `_project/README.md`, `_project/cycles.md`, `.agent/workflows/idear.md`, `.agent/workflows/rascunhar_plano.md`, `.agent/workflows/revisar_plano.md`, `.agent/templates/ideacao.md` e `.agent/templates/plano_implementacao.md`.
- Ideação `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md` consolidada com as decisões explícitas do responsável em 2026-12-21:
  1. Tabela de novos rótulos de todos os menus aprovada integralmente.
  2. Autoatualização disponível no menu **Sistema e Atualização** e no subcomando `belt update`.
  3. Ordenação "mais recente primeiro" aplicada em `do_restore()` e `do_ls()`.
  4. `README.md` atualizado e `docs/assets/demo.gif` regerado no mesmo ciclo.
  5. Avanço autorizado até `idear` + `rascunhar_plano`; `revisar_plano`, aprovação pós-revisão, `criar_issues` e `implementar_issue` aguardam seus respectivos gates.
- **Confirmação na atualização:** no menu interativo, perguntar antes de disparar `uv tool upgrade utility-belt` (padrão explícito com descrição do comando que será executado); no subcomando CLI `belt update`, executar diretamente sem prompt interativo, garantindo uso seguro em scripts/automação.
- **Padronização de breadcrumbs:** adotar capitalização natural em todos os submenus (`Backups (Restic)`, `Imagens Docker`, `Converter para Markdown`, `Ferramentas de Desenvolvimento`, `Sistema e Atualização`), eliminando a divergência atual entre CAIXA ALTA e caixa mista.
- **Preservação dos valores (`value`) dos menus:** manter os identificadores internos (`restic`, `docker`, `markdown`, `dev`, `system`, `sair`, `wizard`, `backup`, `restore`, `check`, `ls`, `unlock`, `config`, `export`, `import`, `convert`, `batch`, `watch`, `clipboard`, `janitor`, `git_local`, `git_remote`, `git_all`, `doctor`, `sysinfo`, `about`, `exit`), acrescentando apenas `"update"` em Sistema.

## Estratégia de testes

- **Novos testes de atualização (`tests/test_updater.py`):**
  - `uv` ausente no `PATH` → retorna código `2` e diagnóstico com orientação de instalação do `uv`, sem chamar `subprocess.run`.
  - Atualização bem-sucedida (`returncode == 0`) → executa `["uv", "tool", "upgrade", "utility-belt"]`, retorna código `0` e informa conclusão (com aviso para reabrir o `belt` no menu).
  - Erro de arquivo bloqueado/acesso negado no Windows (`os error 5` / `os error 32` / `Access is denied`) → preserva código de saída não zero, mantém saída original e exibe orientação explícita para fechar o `belt` e rodar `uv tool upgrade utility-belt` no terminal.
  - Ferramenta não instalada como `uv tool` → preserva código não zero e explica que o comando requer instalação via `uv tool install`.
  - Falha genérica e `KeyboardInterrupt` (`130`) → preservam retorno e mensagem limpa sem traceback.
  - CLI `belt update` via `CliRunner` (com mock de `run_upgrade`) → retorna o mesmo código de saída e não abre prompts.
  - Menu `_run_update()` → cancela sem executar `uv` quando o usuário recusa a confirmação; executa quando confirmado.
- **Testes do menu Restic (`tests/test_restic_menu.py`):**
  - `sort_snapshots_newest_first()` com múltiplas datas (incluindo fusos horários distintos e sufixo `Z`, além de fallback para itens sem `time` ou timestamp inválido).
  - `do_restore()` apresenta as opções em `questionary.select` do backup mais recente no topo para o mais antigo no fim, mesmo quando `get_snapshots()` retorna lista crescente, e usa prompts com `"backup"`.
  - `do_ls()` apresenta os backups do mais recente para o mais antigo e usa prompts com `"backup"`.
  - `test_show_restic_menu_routes_to_unlock` atualizado para os novos breadcrumbs e rótulos.
- **Testes de menus e UI (`tests/test_ui_experience.py`, `tests/test_interactive_menus.py`, `tests/test_cli.py`):**
  - `test_system_routes_and_returns` atualizado para `["doctor", "sysinfo", "update", "about", "exit"]`.
  - `test_about_uses_package_version` ampliado para garantir que `"uv tool upgrade"` não aparece mais na tela Sobre.
  - Verificação dos novos cabeçalhos/breadcrumbs e ausência de contradições (`"Snapshot"` ausente no menu Restic; `"clipboard"` e `"pasta central"` ausentes no menu Markdown; `"Higienização Completa"` ausente no menu Desenvolvimento).
  - `test_cli.py` cobrindo `belt update --help`.
- **Validação da demonstração:**
  - `uv run --with pyte --with pillow python scripts/generate_demo.py --self-check`
  - `uv run --with pyte --with pillow python scripts/generate_demo.py` (verificando duração 25–35 s, largura 960–1280 px, tamanho ≤ 5 MB e `blocked_attempts: 0`).
- **Gates mínimos obrigatórios antes de publicar PR:**
  - `uv run python scripts/validate_governance.py`
  - `uv run ruff check`
  - `uv run pytest`
  - `git diff --check`
  - `git status --short`

## Itens de implementação

### Item 1 — Autoatualização (`belt update`, menu Sistema e limpeza do Sobre)

**Contexto:** Hoje a atualização depende de o usuário ler a dica na tela Sobre e digitar `uv tool upgrade utility-belt` manualmente. O usuário quer executar a atualização diretamente tanto pelo menu Sistema quanto pelo comando `belt update`, limpando a dica manual do Sobre.

**Ação técnica:**
1. Criar `src/utility_belt/updater.py` contendo uma dataclass de resultado (`UpgradeResult`) e a função `run_upgrade(interactive: bool = False) -> UpgradeResult` que:
   - verifica `shutil.which("uv")`; se ausente, retorna `returncode=2` com orientação objetiva;
   - executa `subprocess.run([uv_exe, "tool", "upgrade", "utility-belt"], stdout=None, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")` e reemite `stderr` em `sys.stderr` (preservando progresso em tempo real e saída original);
   - diagnostica em português claro: sucesso (`returncode == 0`, lembrando de reabrir o `belt` caso tenha havido atualização em sessão interativa), bloqueio de arquivo no Windows (`os.name == "nt"` com indícios de acesso negado/arquivo em uso no `stderr`), ferramenta não gerenciada por `uv tool` (`is not installed`), interrupção por `KeyboardInterrupt` (`130`) e erro genérico;
   - nunca mascara retorno não zero como sucesso.
2. Em `src/utility_belt/cli.py`, registrar `@app.command(name="update", help="Atualiza a instalação do Utility Belt via uv tool upgrade.")`, invocando `run_upgrade(interactive=False)`, exibindo a orientação final quando aplicável e encerrando com `raise typer.Exit(code=result.returncode)`.
3. Em `src/utility_belt/menu.py`:
   - incluir `[3] Atualizar o Utility Belt` (`value="update"`) em `show_system_menu()` e a função `_run_update()` com mensagem explicando que será executado `uv tool upgrade utility-belt`, confirmação explícita via `prompt(questionary.confirm, "Deseja executar a atualização agora?", default=False)` e apresentação do resultado via `message(...)`;
   - remover a linha `"Para atualizar sua instalação: uv tool upgrade utility-belt"` de `_show_about()`.

**Critérios de aceite:**

- [ ] `belt update` executa `uv tool upgrade utility-belt` sem exigir interação e propaga o código de saída real (`0` no sucesso, `2` quando `uv` não está no `PATH`, `130` em `KeyboardInterrupt`, ou código real do `uv` em falha).
- [ ] No menu **Sistema e Atualização**, a opção `[3] Atualizar o Utility Belt` informa o comando, pede confirmação (com padrão negativo `default=False`), não executa nada se cancelada e executa o upgrade se confirmada.
- [ ] Em falha por arquivo bloqueado no Windows ou ferramenta não instalada via `uv tool`, a saída original do `uv` é preservada e é exibida orientação acionável.
- [ ] A tela **Sobre o Utility Belt** exibe a versão e descrição sem mencionar `uv tool upgrade utility-belt`.

### Item 2 — Ordenação de backups mais recentes primeiro e vocabulário unificado no Restic

**Contexto:** Em `src/utility_belt/ui/restic_menu.py`, `get_snapshots()` preserva a ordem cronológica crescente do Restic (mais antigo primeiro), obrigando o usuário a rolar até o fim para escolher o último backup em `do_restore()` e `do_ls()`. Além disso, o texto alterna entre "Backup" e "Snapshot".

**Ação técnica:**
1. Em `src/utility_belt/ui/restic_menu.py`, criar o helper puro `sort_snapshots_newest_first(snapshots: list[dict[str, Any]]) -> list[dict[str, Any]]`:
   - converte `snap.get("time")` via `datetime.fromisoformat(...)` (normalizando fusos horários para UTC quando tz-aware e tratando ausência/erro de parse com fallback determinístico pela ordem reversa da lista de entrada);
   - retorna nova lista ordenada do timestamp mais recente para o mais antigo (sem mutar a lista original).
2. Aplicar `sort_snapshots_newest_first()` em `do_restore()` e `do_ls()` antes de montar as `choices` do `questionary.select`.
3. Atualizar textos visíveis ao usuário em `do_restore()` e `do_ls()`:
   - `do_restore()`: `"Nenhum backup encontrado ou erro ao carregar backups."`, `"Selecione o backup para restaurar (mais recente primeiro):"`.
   - `do_ls()`: `"Nenhum backup encontrado."`, `"Selecione o backup para ver os arquivos (mais recente primeiro):"`, `"Listando arquivos do backup {snap_id[:8]}..."`.

**Critérios de aceite:**

- [ ] `do_restore()` lista sempre o backup mais recente na primeira posição e o mais antigo na última, inclusive quando os backups têm fusos horários distintos.
- [ ] `do_ls()` lista sempre o backup mais recente na primeira posição e o mais antigo na última.
- [ ] A função de ordenação não falha quando um item tem campo `time` ausente ou malformado, aplicando fallback determinístico em ordem reversa.
- [ ] Os rótulos, prompts e mensagens de `do_restore()` e `do_ls()` usam consistentemente o termo **backup** em vez de **snapshot**.

### Item 3 — Padronização e nomes autoexplicativos para todos os menus

**Contexto:** Os rótulos atuais nos cinco menus contêm jargões, contradições entre menu e título de tela e inconsistência de capitalização nos breadcrumbs. O responsável validou a tabela abaixo como padrão definitivo do ciclo.

**Ação técnica:** Atualizar textos, descrições, títulos de prompts e breadcrumbs preservando todos os identificadores internos (`value`) existentes:

1. **Menu Principal (`src/utility_belt/menu.py`):**
   - `[1] Backups (Restic)` — `Criar, restaurar e verificar backups` (`restic`)
   - `[2] Imagens Docker` — `Exportar e importar imagens em arquivos .tar` (`docker`)
   - `[3] Converter para Markdown` — `Converter arquivos, pastas, URLs e área de transferência` (`markdown`)
   - `[4] Ferramentas de Desenvolvimento` — `Limpar caches de projetos e branches Git antigas` (`dev`)
   - `[5] Sistema e Atualização` — `Diagnóstico, informações do computador e atualização` (`system`)
   - `[0] Sair` (`sair`)
2. **Submenu Backups (Restic) (`src/utility_belt/ui/restic_menu.py`):**
   - Header: `["UTILITY BELT", "Backups (Restic)"]` · Prompt: `"Backups (Restic) — Escolha uma opção:"`
   - `[1] Configuração inicial guiada (criar repositório de backup)` (`wizard`)
   - `[2] Criar novo backup` (`backup`)
   - `[3] Restaurar um backup` (`restore`)
   - `[4] Verificar integridade dos backups` (`check`)
   - `[5] Ver arquivos dentro de um backup` (`ls`)
   - `[6] Destravar repositório de backup (remover travas antigas)` (`unlock`)
   - `[7] Alterar pastas e arquivo de exclusões` (`config`)
   - `[0] Voltar ao menu principal` (`exit`)
   - Breadcrumbs de telas dedicadas alinhados a `["UTILITY BELT", "Backups (Restic)", "<Título legível>"]`.
3. **Submenu Imagens Docker (`src/utility_belt/ui/docker_menu.py`):**
   - Header: `["UTILITY BELT", "Imagens Docker"]` · Prompt: `"Imagens Docker — Escolha uma opção:"`
   - `[1] Exportar imagens Docker para arquivo (.tar)` (`export`)
   - `[2] Importar imagens Docker de arquivo (.tar)` (`import`)
   - `[0] Voltar ao menu principal` (`exit`)
   - Breadcrumbs de telas dedicadas alinhados a `["UTILITY BELT", "Imagens Docker", "Exportar imagens"]` / `"Importar imagens"`.
4. **Submenu Converter para Markdown (`src/utility_belt/ui/markdown_menu.py`):**
   - Header: `["UTILITY BELT", "Converter para Markdown"]` · Prompt: `"Converter para Markdown — Escolha uma opção:"`
   - `[1] Converter um arquivo ou URL para Markdown` (`convert`)
   - `[2] Converter todos os arquivos de uma pasta` (`batch`)
   - `[3] Monitorar pasta e converter novos arquivos automaticamente` (`watch`)
   - `[4] Converter caminho ou URL da área de transferência` (`clipboard`)
   - `[5] Configurar pasta de saída dos arquivos convertidos` (`config`)
   - `[0] Voltar ao menu principal` (`exit`)
   - Breadcrumbs de telas dedicadas alinhados a `["UTILITY BELT", "Converter para Markdown", "<Título legível>"]`.
5. **Submenu Ferramentas de Desenvolvimento (`src/utility_belt/ui/dev_menu.py`):**
   - Header: `["UTILITY BELT", "Ferramentas de Desenvolvimento"]` · Prompt: `"Ferramentas de Desenvolvimento — Escolha uma opção:"`
   - `[1] Limpar caches e pastas temporárias de projetos (Janitor)` (`janitor`)
   - `[2] Apagar branches Git locais já mescladas ou órfãs` (`git_local`)
   - `[3] Apagar branches Git remotas já mescladas (origin)` (`git_remote`)
   - `[4] Apagar branches Git locais e remotas já mescladas` (`git_all`)
   - `[0] Voltar ao menu principal` (`exit`)
   - Breadcrumbs de telas dedicadas alinhados a `["UTILITY BELT", "Ferramentas de Desenvolvimento", "<Título legível>"]`.
6. **Submenu Sistema e Atualização (`src/utility_belt/menu.py`):**
   - Header: `["UTILITY BELT", "Sistema e Atualização"]` · Prompt: `"Sistema e Atualização — Escolha uma opção:"`
   - `[1] Diagnosticar dependências e ambiente (Doctor)` (`doctor`)
   - `[2] Ver informações do computador e do Python` (`sysinfo`)
   - `[3] Atualizar o Utility Belt` (`update`)
   - `[4] Sobre o Utility Belt` (`about`)
   - `[0] Voltar ao menu principal` (`exit`)

**Critérios de aceite:**

- [ ] Todos os 6 menus (principal + 5 submenus) exibem exatamente os rótulos e descrições acordados, sem contradições entre item de menu e título da tela dedicada.
- [ ] Todos os breadcrumbs seguem capitalização consistente e cabem confortavelmente em terminal de 96 colunas sem quebra inesperada.
- [ ] Nenhum valor interno (`value`) de navegação pré-existente foi renomeado, preservando o roteiro de `scripts/generate_demo.py`.

### Item 4 — Documentação, GIF de demonstração e cobertura de testes

**Contexto:** Com o novo subcomando `belt update`, o novo item no menu Sistema e a renovação dos nomes de todos os menus, `README.md`, `docs/assets/demo.gif` e os testes de interface precisam refletir o estado real do produto.

**Ação técnica:**
1. Atualizar `README.md`:
   - Seção **Instalação e Atualização**: documentar `belt update` junto ao comando `uv tool upgrade utility-belt` e mencionar a opção no menu **Sistema e Atualização**.
   - Seção **Experiência Interativa (TUI)**: atualizar os nomes dos menus e itens descritos em prosa.
   - Seção **Referência da CLI**: documentar o comando `belt update`.
2. Regerar `docs/assets/demo.gif` via `uv run --with pyte --with pillow python scripts/generate_demo.py` e executar `--self-check`, confirmando que os limites de duração (25–35 s), dimensões (960–1280 px), tamanho (≤ 5 MB) e zero tentativas bloqueadas passam integralmente.
3. Criar `tests/test_updater.py` e atualizar `tests/test_restic_menu.py`, `tests/test_ui_experience.py`, `tests/test_interactive_menus.py` e `tests/test_cli.py` conforme a seção **Estratégia de testes**.

**Critérios de aceite:**

- [ ] `README.md` documenta `belt update` e reflete os novos nomes dos menus sem referências desatualizadas.
- [ ] `scripts/generate_demo.py --self-check` e a regeração de `docs/assets/demo.gif` passam integralmente dentro dos limites técnicos do gerador.
- [ ] A suíte completa (`uv run pytest`), `uv run ruff check`, `uv run python scripts/validate_governance.py` e `git diff --check` passam sem erros.

## Arquivos afetados

- Planejamento: `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md`, `_project/drafts/014_atualizacao_menus_e_ordenacao_restic/014_plan.md` e `_project/cycles.md`.
- Implementação futura:
  - `src/utility_belt/updater.py` (novo)
  - `src/utility_belt/cli.py`
  - `src/utility_belt/menu.py`
  - `src/utility_belt/ui/restic_menu.py`
  - `src/utility_belt/ui/docker_menu.py`
  - `src/utility_belt/ui/markdown_menu.py`
  - `src/utility_belt/ui/dev_menu.py`
  - `README.md`
  - `docs/assets/demo.gif`
- Testes futuros:
  - `tests/test_updater.py` (novo)
  - `tests/test_restic_menu.py`
  - `tests/test_ui_experience.py`
  - `tests/test_interactive_menus.py`
  - `tests/test_cli.py`
- Execução futura: task persistente da issue em `_project/drafts/014_atualizacao_menus_e_ordenacao_restic/`.

## Decomposição em issues e PRs

- **Issue de implementação:** [#49](https://github.com/EuThiagoAndrade/utility-belt/issues/49) (`feature`, rótulo `enhancement`), cobrindo os 4 itens deste plano e as ressalvas vinculantes `R1–R3`.
- **Justificativa da granularidade:** os itens compartilham os mesmos arquivos de menu (`menu.py`, `restic_menu.py`), a mesma bateria de testes de UI e culminam em uma única regeração consistente de `docs/assets/demo.gif` e `README.md`. Dividir em múltiplas PRs causaria conflitos desnecessários no GIF e em `menu.py`.
- **Branch planejada:** `feature/issue-49`; commit semântico: `feat(issue-49): adicionar belt update, ordenar backups e clarificar menus`.

## Dependências e blockers

- Nenhuma dependência Python nova de produção.
- Para regerar `docs/assets/demo.gif`, utiliza-se o padrão já consolidado no ciclo `012`: `uv run --with pyte --with pillow python scripts/generate_demo.py` (dependências efêmeras fora do pacote) e fonte monospace do sistema (`Consolas` no Windows / `DejaVu Sans Mono` no Linux).
- Em tempo de execução, `belt update` depende do executável `uv` no `PATH` (já listado como pré-requisito no `README.md`); ausência é tratada com código `2` e mensagem orientativa.
- Nenhum bloqueio técnico impede a revisão deste rascunho. Revisão formal, aprovação humana pós-revisão, criação de issue e autorização de implementação permanecem pendentes.

## Riscos, suposições e rollback

- **Bloqueio de arquivo no Windows durante `uv tool upgrade utility-belt`:** se o `belt.exe` ativo impedir a substituição do executável pelo `uv`, o diagnóstico deve preservar o erro do `uv`, não reportar sucesso e orientar o usuário a fechar o `belt` e executar `uv tool upgrade utility-belt` diretamente no shell.
- **Execução de `belt update` em ambiente de desenvolvimento (`uv run belt`):** se `utility-belt` não estiver instalado via `uv tool install`, o `uv` retornará erro; o helper deve explicar claramente essa condição.
- **Regressão nos limites do `demo.gif`:** a adição de 1 item ao menu Sistema aumenta o percurso em 1 seta (~140 ms sobre os ~33,5 s atuais, permanecendo dentro do limite de 35 s), e o rótulo mais longo (62 caracteres) cabe nas 96 colunas. Caso a duração fique próxima de 35.000 ms, verificar o relatório JSON emitido por `scripts/generate_demo.py` antes de qualquer ajuste.
- **Isolamento da suíte de testes:** nenhum teste pode disparar `uv tool upgrade` real nem Restic real; todos os subprocessos externos são simulados via mock.
- **Rollback:** reverter exclusivamente a PR da issue correspondente; não altera arquivos de configuração do usuário (`config.toml`), repositórios Restic, imagens Docker ou estado local da instalação `uv`.

## Sequência recomendada

1. Apresentar este `Rascunho` ao responsável e solicitar autorização explícita para executar `revisar_plano`.
2. Executar a revisão crítica formal (`Rascunho` → `Em Revisão`), emitir parecer canônico e resolver eventuais bloqueios.
3. Aguardar aprovação humana posterior ao parecer para promover o plano a `Aprovado`.
4. Com autorização explícita, criar a issue única no GitHub (`criar_issues`).
5. Com issue criada e autorização explícita de implementação (`implementar_issue`), abrir branch `feature/issue-N`, criar task persistente, implementar os Itens 1 a 4, regerar `demo.gif`, rodar todos os gates e abrir PR revisável.
6. Após merge autorizado, executar o encerramento documental do ciclo `014` (`014_task_closure.md` e movimentação para `_project/executed/`).

## Referências

- Ideação do ciclo: `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md`.
- Governança: `.agent/ai_behavior.md`, `_project/README.md`, `_project/cycles.md`, `.agent/workflows/rascunhar_plano.md`, `.agent/workflows/revisar_plano.md`, `.agent/templates/plano_implementacao.md`.
- Código-fonte inspecionado: `src/utility_belt/cli.py`, `src/utility_belt/menu.py`, `src/utility_belt/ui/restic_menu.py`, `src/utility_belt/ui/docker_menu.py`, `src/utility_belt/ui/markdown_menu.py`, `src/utility_belt/ui/dev_menu.py`, `scripts/generate_demo.py`, `README.md`.
- Testes inspecionados: `tests/test_cli.py`, `tests/test_interactive_menus.py`, `tests/test_ui_experience.py`, `tests/test_restic_menu.py`.

## Rastreabilidade

| Campo | Valor |
| :-- | :-- |
| Issue(s) | [#49](https://github.com/EuThiagoAndrade/utility-belt/issues/49) |
| PR(s) | [#50](https://github.com/EuThiagoAndrade/utility-belt/pull/50) |
| Branch(es) | `feature/issue-49` (integrada na main em `efb26f0`) |
| `handoff_schema_version` | `1` |
| `handoff_id` | `EuThiagoAndrade/utility-belt+014+implementar_issue+issue-49+fa5b4de08fcc/integrado-efb26f0` |
| Destino após conclusão | `_project/executed/014_atualizacao_menus_e_ordenacao_restic/014_plan.md` |

## Handoff de saída

- `handoff_schema_version`: `1`
- `handoff_id`: `EuThiagoAndrade/utility-belt+014+revisar_plano+atualizacao-menus-ordenacao-restic+fa5b4de08fcc/v1`
- `identity_source`: `repository + cycle + workflow + logical_target + source_revision` = `EuThiagoAndrade/utility-belt + 014 + revisar_plano + atualizacao-menus-ordenacao-restic + fa5b4de08fcc/v1`
- `effect_class`: `local_mutation`
- `state_before`: plano v1 em `Rascunho`, handoff de `rascunhar_plano` íntegro e revisão formal autorizada pelo responsável em 2026-12-21; baseline `fa5b4de08fcc` e ciclo `014` em `Planejamento`.
- `state_after`: plano v1 em `Em Revisão`, parecer formal `APTO COM RESSALVAS` (R1–R3) registrado e `Aprovação humana pós-revisão: Pendente`; sem criação de issue, branch de implementação ou mutação remota.
- `next_transition`: `parecer -> aprovação humana pós-revisão`.
- `preconditions`: decisão humana explícita, posterior a este parecer, aprovando o plano v1 com as ressalvas vinculantes R1–R3; posteriormente, issue vinculada e autorização explícita antes de implementar.
- `authority`: responsável humano aprova ou solicita ajustes após conhecer este parecer; a autorização recebida em 2026-12-21 cobriu exclusivamente `revisar_plano`.
- `evidence`: este plano (seção `Revisão crítica`); `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md`; `_project/cycles.md`; `.agent/templates/plano_implementacao.md`; `.agent/workflows/revisar_plano.md`; `.agent/lessons_learned.md`; arquivos inspecionados e resultados reais dos gates de baseline (`validate_governance.py`, `ruff`, `pytest`).
- `acceptance`: parecer explícito (`APTO COM RESSALVAS`), ressalvas vinculantes R1–R3 classificadas, bloqueadores técnicos de planejamento ausentes e aprovação humana pós-revisão mantida como `Pendente`.
- `blockers`: nenhum bloqueador técnico de planejamento; aprovação humana pós-revisão, criação de issue e autorização de implementação permanecem pendentes.
- `result`: `executed`
- `next_workflow_recommended`: após aprovação humana pós-revisão, registrar `Aprovado` e seguir com `criar_issues` conforme autorização explícita.
- `next_workflow_authorized`: `nenhum` (aguardando manifestação humana pós-revisão).
- `actions_prohibited`: marcar `Aprovado`, criar issue, implementar, regerar `demo.gif`, publicar branch/PR ou integrar PR sem os gates próprios.
- `rejection_rule`: o receptor recusa handoff ausente, incompatível, contraditório, sem parecer formal ou que trate aptidão técnica ou pedido de revisão como aprovação humana pós-revisão.
- `logical_key`: `EuThiagoAndrade/utility-belt+014+revisar_plano+atualizacao-menus-ordenacao-restic+fa5b4de08fcc/v1`
- `check_before_mutation`: plano v1 em `Rascunho` sem parecer anterior para `fa5b4de08fcc/v1`, handoff predecessor íntegro e autorização explícita de revisão verificados antes da transição para `Em Revisão`.
- `reconcile_existing`: atualizar este parecer apenas com nova evidência ou revisão, preservando o histórico e sem duplicar artefatos.
- `ambiguous_state`: parar quando o plano mudar durante a revisão, a baseline divergir ou houver decisões humanas conflitantes.

### Handoff da redação v1 (histórico)

- `handoff_schema_version`: `1`
- `handoff_id`: `EuThiagoAndrade/utility-belt+014+rascunhar_plano+atualizacao-menus-ordenacao-restic+fa5b4de08fcc/v1`
- `identity_source`: `repository + cycle + workflow + logical_target + source_revision` = `EuThiagoAndrade/utility-belt + 014 + rascunhar_plano + atualizacao-menus-ordenacao-restic + fa5b4de08fcc/v1`
- `effect_class`: `local_mutation`
- `state_before`: ciclo `014` com ideação registrada e decisões aceitas pelo responsável em 2026-12-21; plano ainda inexistente; código inspecionado na revisão `fa5b4de08fcc`.
- `state_after`: plano v1 criado em `_project/drafts/014_atualizacao_menus_e_ordenacao_restic/014_plan.md` com `Status: Rascunho`, ciclo `014` registrado como `Planejamento` em `_project/cycles.md`; sem revisão formal, aprovação, issue ou alteração de código.
- `next_transition`: `rascunho -> revisão formal`.
- `preconditions`: autoridades e template lidos; ideação do ciclo `014` conciliada; autorização explícita do responsável para iniciar `revisar_plano`.
- `authority`: responsável autorizou em 2026-12-21 "ideação + rascunho de plano"; a revisão formal requer autorização explícita seguinte.
- `evidence`: este plano; `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md`; `_project/cycles.md`; `.agent/workflows/rascunhar_plano.md`; `.agent/templates/plano_implementacao.md`; arquivos e testes citados em "Contexto e baseline".
- `acceptance`: todas as seções do template instanciadas; status mantido em `Rascunho`; decisões do responsável refletidas nos 4 itens; revisão e implementação não executadas.
- `blockers`: nenhum bloqueio técnico para o rascunho; revisão formal (`revisar_plano`) e aprovação humana posterior seguem como gates obrigatórios.
- `result`: `executed`
- `next_workflow_recommended`: `revisar_plano`
- `next_workflow_authorized`: `nenhum` (aguardando autorização explícita do responsável para iniciar a revisão formal).
- `actions_prohibited`: iniciar `revisar_plano` automaticamente, escrever `Aprovado`, criar issue, alterar código-fonte, regerar `demo.gif`, publicar branch ou PR.
- `rejection_rule`: o receptor recusa handoff ausente, incompatível, contraditório, com status promovido sem revisão formal ou sem evidência material suficiente.
- `logical_key`: `EuThiagoAndrade/utility-belt+014+rascunhar_plano+atualizacao-menus-ordenacao-restic+fa5b4de08fcc/v1`
- `check_before_mutation`: verificar ausência de plano concorrente para o ciclo `014` e compatibilidade com `_project/cycles.md` e revisão `fa5b4de08fcc`.
- `reconcile_existing`: atualizar este rascunho v1 sem duplicar artefato ou ciclo, registrando revisões subsequentes quando aplicável.
- `ambiguous_state`: parar se houver segundo plano canônico, ciclo ou revisão divergente, ou mudança conflitante de escopo.

## Revisão crítica

- **Data:** 2026-12-21
- **Versão revisada:** `v1`, baseline `fa5b4de08fcc`.
- **Veredito:** `APTO COM RESSALVAS`
- **Bloqueios remanescentes:** nenhum bloqueador técnico de planejamento; aprovação humana posterior registrada abaixo.
- **Aprovação humana pós-revisão:** `Aprovada em 2026-12-21`
- **Correções materiais:** transição `Rascunho` → `Em Revisão` aplicada; após aprovação humana pós-revisão, promovido a `Aprovado` incorporando as ressalvas vinculantes R1–R3.
- **Ressalvas:** R1–R3 abaixo, vinculantes para a implementação.

### Parecer v1

#### Autorização e aceite do predecessor

- Solicitação humana de revisão: "Sim" (em resposta explícita ao pedido de autorização para iniciar a revisão formal do plano `014`), em 2026-12-21.
- Handoff recebido: `EuThiagoAndrade/utility-belt+014+rascunhar_plano+atualizacao-menus-ordenacao-restic+fa5b4de08fcc/v1`. Aceito: identidade, revisão de origem (`fa5b4de08fcc`), ciclo `014`, template e decisões da ideação são compatíveis e sem conflitos.
- Transição de entrada: `Rascunho` → `Em Revisão` aplicada antes da emissão deste parecer, mantendo `Aprovação humana pós-revisão: Pendente`.

#### Evidências e itens atendidos

- Estrutura canônica conferida contra `.agent/templates/plano_implementacao.md`: todas as 16 seções de nível 2 e os 10 metadados de cabeçalho estão presentes e preenchidos.
- Alinhamento integral com `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md` e com as decisões do responsável em 2026-12-21 (`belt update`, item no menu Sistema com confirmação, limpeza do Sobre, ordenação mais recente primeiro em `do_restore` e `do_ls`, vocabulário unificado em Backup, tabela completa dos 6 menus, atualização do `README.md` e regeração de `docs/assets/demo.gif`).
- Compatibilidade dos novos rótulos com `src/utility_belt/ui/screen.py` (`tool_choice`, largura de 96 colunas) e `scripts/generate_demo.py` (`COLUMNS = 96`, `ROWS = 38`, preservação de todos os `value` de roteamento) verificada por inspeção direta do código.
- Decomposição em 1 issue `feature` única é proporcional e evita conflitos concorrentes em `menu.py`, `restic_menu.py` e `docs/assets/demo.gif`.

#### Bloqueadores

- Nenhum bloqueador técnico ou de governança no plano.

#### Ressalvas vinculantes

- **R1 — Canal de saída do `uv`, distinção entre "já atualizado" e "atualizado" e guardas defensivas (`src/utility_belt/updater.py`).** O `uv tool upgrade` emite sua saída principal de progresso e status (`Updated ...`, `Nothing to upgrade`, erros) em `stderr`. Na implementação: (a) informar no terminal que `uv tool upgrade utility-belt` está sendo iniciado antes de chamar `subprocess.run`; (b) proteger `sys.stderr.write(...)` com `isinstance(res.stderr, str)` para compatibilidade estrita com mocks nos testes (lição aprendida do ciclo `013`); (c) tratar `FileNotFoundError`/`OSError` defensivamente em torno de `subprocess.run`; e (d) quando `returncode == 0`, distinguir saída contendo `"nothing to upgrade"` (informando que o Utility Belt já está na versão mais recente, sem pedir reinício) de uma atualização efetiva (orientando reabrir o `belt` no modo interativo para carregar a nova versão).
- **R2 — Normalização segura de timestamps mistos (tz-aware vs. tz-naive) em `sort_snapshots_newest_first()` (`src/utility_belt/ui/restic_menu.py`).** Comparar instâncias `datetime` com e sem fuso horário lança `TypeError` em Python. A função pura deve normalizar todo timestamp válido para UTC (`.astimezone(timezone.utc)` quando tz-aware; `.replace(tzinfo=timezone.utc)` quando tz-naive) e ordenar por chave composta `(has_valid_time, utc_datetime, original_index)` com `reverse=True`, garantindo ordenação estável em empates e fallback determinístico sem exceção quando `time` estiver ausente ou inválido.
- **R3 — Sanitização ANSI nos testes de CLI e validação integral de `demo.gif` (`tests/test_cli.py`, `tests/test_updater.py`, `scripts/generate_demo.py`).** Conforme `.agent/lessons_learned.md` (2026-10-17), asserções sobre saídas de `--help` do Typer/Rich via `CliRunner` devem sanitizar sequências ANSI (`re.compile(r"\x1b\[[0-9;]*[mK]")`) para portabilidade entre Windows e Ubuntu no CI. Além disso, a implementação deve registrar na task as evidências reais de `scripts/generate_demo.py --self-check` e da regeração de `docs/assets/demo.gif` confirmando `25_000 <= duration_ms <= 35_000`, largura `960–1280 px`, `<= 5 MB` e `blocked_attempts == 0`.

#### Verificações executadas

- `uv run python scripts/validate_governance.py`: `48 verificações | 47 OK | 1 Avisos | 0 Falhas` (o único aviso refere-se ao cálculo do próximo ciclo `015` sobre o último concluído `013` enquanto `014` está em `Planejamento`).
- `uv run ruff check`: `All checks passed!`.
- `uv run pytest -q`: `275 passed, 36 skipped in 52.02s` (baseline limpa em `fa5b4de08fcc`).
- `git diff --check`: passou sem erros de formatação ou espaços finais.

### Aprovação humana pós-revisão

- Em 2026-12-21, após apresentação do parecer `APTO COM RESSALVAS`, o responsável autorizou em sequência: aprovação do plano `v1` com as ressalvas vinculantes `R1–R3`, criação da issue `feature` única no GitHub e implementação na branch `feature/issue-N` até a abertura da PR revisável (sem merge automático).
- Transição registrada: `Em Revisão` → `Aprovado`, com `Aprovação humana pós-revisão: Aprovada em 2026-12-21`.

## Pós-mortem

- **Data de conclusão:** 2026-12-21
- **Desvios:**
  - `github-mcp-server` retornou `401 Bad credentials`; utilizou-se a CLI `gh` autenticada localmente para criação da issue `#49`, abertura e integração da PR `#50`, seguindo o padrão já utilizado no ciclo `013`.
  - Pequeno ajuste de ordenação de imports em `src/utility_belt/menu.py` apontado pelo `ruff` antes do commit final.
- **Lições comprovadas:**
  - Normalizar timestamps RFC3339 para UTC (tratando tz-aware e tz-naive) evita `TypeError` em misturas de formatos e mantém ordenação decrescente determinística nos menus do Restic.
  - Preservar os valores internos (`value`) das opções de menu permite reformular completamente os rótulos e cabeçalhos sem quebrar o roteiro automatizado de captura de `scripts/generate_demo.py`.
