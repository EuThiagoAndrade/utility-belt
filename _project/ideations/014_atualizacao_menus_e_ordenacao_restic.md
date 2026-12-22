# Ideação — 014: Atualização integrada, ordenação de backups e clareza dos menus

> **Ciclo:** `014`
> **Estado:** `Ideação`
> **Criado em:** 2026-12-21
> **Última atualização:** 2026-12-21

## Problema

O uso cotidiano do Utility Belt revelou três pontos de fricção direta na experiência do usuário:

1. **Atualização manual fora da ferramenta:** para atualizar o Utility Belt instalado via `uv tool`, o usuário precisa consultar a tela **Sobre** e digitar manualmente `uv tool upgrade utility-belt` no terminal. Não existe um comando integrado (`belt update`) nem um item dedicado no menu **Sistema**.
2. **Restauração de backups em ordem inversa e com terminologia mista:** no menu Restic, a ação de criar cópia chama-se `Fazer Backup`, mas a ação seguinte muda para `Restaurar Snapshot`. Além disso, a lista de restauração (e a listagem de arquivos) exibe os backups na ordem padrão do Restic — do mais antigo no topo para o mais recente no fim — obrigando o usuário a percorrer toda a lista quando normalmente deseja restaurar o backup mais recente.
3. **Nomes de menus pouco autoexplicativos e com contradições internas:** diversos rótulos dependem de jargão técnico (`check`, `ls`, `unlock`, `locks obsoletos`, `clipboard`) ou se contradizem dentro do mesmo módulo (por exemplo, `Fazer Backup` vs. `Restaurar Snapshot`; `clipboard` no menu vs. `Área de transferência` no título da tela; `pasta central` vs. `pasta de saída`; `Higienização Completa (Local e Remoto)` sem citar branches Git; cabeçalhos misturando caixa alta `RESTIC`/`DOCKER` com caixa mista `Sistema`).

## Contexto e evidências

- Repositório `EuThiagoAndrade/utility-belt`; revisão local inspecionada: `fa5b4de08fcc`; ciclo `014` livre como próximo ciclo declarado em `_project/cycles.md`.
- `src/utility_belt/menu.py`: `show_system_menu()` possui `doctor`, `sysinfo` e `about`; `_show_about()` exibe a linha `"Para atualizar sua instalação: uv tool upgrade utility-belt"`.
- `src/utility_belt/cli.py`: não declara o subcomando `belt update`.
- `src/utility_belt/ui/restic_menu.py`: `get_snapshots()` retorna o JSON de `restic snapshots --json` sem reordenação; `do_restore()` e `do_ls()` iteram diretamente sobre essa lista (mais antigo primeiro) e utilizam a palavra `"snapshot"` nos prompts e mensagens.
- `src/utility_belt/ui/docker_menu.py`, `src/utility_belt/ui/markdown_menu.py`, `src/utility_belt/ui/dev_menu.py`, `src/utility_belt/ui/restic_menu.py` e `src/utility_belt/menu.py`: inspecionados integralmente para mapear inconsistências de nomenclatura, jargões e capitalização de cabeçalhos.
- `README.md` e `docs/assets/demo.gif` (gerado por `scripts/generate_demo.py`): refletem os rótulos atuais dos menus e a instrução manual de atualização.
- Ambiente Windows verificado com `uv 0.12.13` (`uv tool upgrade <NAME>` disponível).

## Resultado desejado

1. **Autoatualização simples na CLI e no menu:**
   - Novo subcomando `belt update` executando `uv tool upgrade utility-belt` com verificação prévia do `uv` no `PATH` e diagnóstico claro em caso de erro.
   - Nova opção no menu **Sistema e Atualização** (`Atualizar o Utility Belt`), com confirmação prévia antes da execução.
   - Remoção da linha manual de `uv tool upgrade utility-belt` na tela **Sobre o Utility Belt**.
2. **Backups ordenados do mais recente para o mais antigo e vocabulário consistente:**
   - Tanto em **Restaurar um backup** quanto em **Ver arquivos dentro de um backup**, listar sempre o backup mais recente no topo e o mais antigo no fim.
   - Substituir a referência a `Snapshot` por `Backup` nos rótulos, prompts e mensagens voltadas ao usuário no menu Restic.
3. **Menus autoexplicativos e coerentes:**
   - Padronizar nomes, descrições, títulos de tela e breadcrumbs do menu principal e dos 5 submenus (Backups/Restic, Imagens Docker, Converter para Markdown, Ferramentas de Desenvolvimento e Sistema e Atualização), eliminando contradições internas.
4. **Documentação e demonstração sincronizadas:**
   - Atualizar `README.md` (documentando `belt update` e os novos menus) e regerar `docs/assets/demo.gif` com `scripts/generate_demo.py`.

## Hipóteses

- Centralizar a lógica de atualização em um módulo pequeno e dedicado (`src/utility_belt/updater.py`) evita duplicação entre `cli.py` e `menu.py` e facilita testes unitários com mocks sem acionar rede ou modificar a instalação real.
- Ordenar backups via função pura dedicada (parseando o timestamp RFC3339 `time` em ordem decrescente, com fallback determinístico para ordem reversa) dentro do consumo em `do_restore()` e `do_ls()` garante consistência mesmo quando `get_snapshots()` é simulado em testes.
- Manter intactos os valores internos (`value`) das opções dos menus preserva a compatibilidade com o roteiro de captura de `scripts/generate_demo.py` e minimiza impacto em testes existentes.

## Alternativas

1. **Atualização apenas no menu Sistema (sem `belt update`):** descartada pelo responsável, que optou por disponibilizar também o subcomando direto `belt update`.
2. **Ordenar backups apenas em `do_restore()`:** descartada pelo responsável, que confirmou aplicar a ordenação "mais recente primeiro" também em `do_ls()`.
3. **Reescrever a estrutura/navegação dos menus (mudar quantidade de níveis ou agrupar ferramentas de forma diferente):** descartada por simplicidade; o problema reportado é de nomenclatura e clareza dos itens, não da árvore de navegação.
4. **Regerar `demo.gif` apenas em ciclo separado:** descartada pelo responsável, que solicitou atualizar `README.md` e `docs/assets/demo.gif` neste mesmo ciclo para manter a vitrine alinhada aos novos menus.

## Riscos e restrições

- **Bloqueio de arquivo em uso no Windows durante `uv tool upgrade`:** quando `belt` está em execução a partir de uma instalação `uv tool`, o Windows pode bloquear a substituição de `belt.exe` ou arquivos da venv ativa (`Access Denied` / `os error 5` / `os error 32`). O fluxo precisa detectar esse cenário, preservar o erro original e orientar claramente o usuário (sem mascarar falha como sucesso), além de avisar que é necessário reabrir o `belt` após uma atualização bem-sucedida.
- **Execução fora de instalação `uv tool` (ex.: checkout local de desenvolvimento) ou sem `uv` no `PATH`:** o comando não deve quebrar com traceback; deve retornar diagnóstico claro e código de saída apropriado.
- **Preservação de contratos de CLI e testes:** subcomandos existentes (`belt restic restore --snapshot ...`, `belt docker`, `belt markdown`, `belt dev`, `belt doctor`) não devem ter flags ou nomes de subcomandos quebrados; a melhoria de nomenclatura foca nos textos da TUI e na documentação.
- **Limites do validador de `demo.gif`:** `scripts/generate_demo.py` exige duração entre 25 s e 35 s, largura entre 960 e 1280 px e tamanho até 5 MB; a inclusão de um item no menu Sistema e rótulos mais descritivos precisam continuar respeitando esses limites.
- **Sem mutação de instalação real em testes:** toda a suíte de testes deve simular `subprocess.run` e `shutil.which`, jamais executando `uv tool upgrade` real.

## Perguntas em aberto

Nenhuma pergunta pendente. Todas as decisões foram respondidas pelo responsável em 2026-12-21:

1. **Nomes propostos para todos os menus (Principal, Backups/Restic, Imagens Docker, Converter para Markdown, Ferramentas de Desenvolvimento e Sistema e Atualização):** aprovados conforme proposta apresentada.
2. **Exposição da atualização:** incluir tanto no menu **Sistema e Atualização** quanto como subcomando direto `belt update`.
3. **Ordenação de backups no Restic:** aplicar "mais recente primeiro" em **Restaurar um backup** e também em **Ver arquivos dentro de um backup** (`do_ls`).
4. **Documentação e GIF:** atualizar `README.md` e regerar `docs/assets/demo.gif` neste mesmo ciclo.
5. **Próximo passo autorizado:** avançar diretamente para ideação e rascunho de plano (`rascunhar_plano`).

## Fora do escopo

- Alterar nomes ou flags de subcomandos CLI já consolidados (como `belt restic`, `belt restic restore --snapshot`, `belt dev janitor`, `belt dev git-tidy`, `belt markdown clipboard`).
- Implementar verificação automática de novas versões em segundo plano ao abrir o menu ou atualização automática silenciosa sem ação do usuário.
- Alterar o comportamento interno do Restic (`tools/restic_backup/main.py`) para o subcomando `belt restic snapshots` em linha de comando (a ordenação solicitada é nas listagens interativas de seleção de backup no menu).
- Executar `uv tool upgrade` real ou operações contra repositórios Restic reais durante testes automatizados.
- Criar issue, implementar código ou publicar PR antes da revisão formal e aprovação humana pós-revisão do plano.

## Critérios para iniciar o planejamento

- [x] Problema, evidências e decisões do responsável registrados em 2026-12-21.
- [x] Tabela de nomes de menus aprovada pelo responsável.
- [x] Escopo de `belt update`, ordenação em `do_restore`/`do_ls`, `README.md` e `docs/assets/demo.gif` confirmado.
- [x] Autorização explícita recebida para redigir o rascunho de plano (`rascunhar_plano`).
- [ ] Revisão formal (`revisar_plano`) e aprovação humana posterior do plano antes de criar issue ou implementar.

## Handoff de saída

- `handoff_schema_version`: `1`
- `handoff_id`: `EuThiagoAndrade/utility-belt+014+idear+atualizacao-menus-ordenacao-restic+fa5b4de08fcc`
- `identity_source`: `repository + cycle + workflow + logical_target + source_revision` = `EuThiagoAndrade/utility-belt + 014 + idear + atualizacao-menus-ordenacao-restic + fa5b4de08fcc`
- `effect_class`: `local_mutation`
- `state_before`: ciclo `014` livre em `_project/cycles.md`; código e menus atuais inspecionados na revisão `fa5b4de08fcc`; proposta de melhorias e nomes validada pelo responsável.
- `state_after`: ideação registrada em `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md`, decisões do responsável consolidadas e autorização registrada para redigir o rascunho do plano.
- `next_transition`: `ideia -> rascunho de plano`, autorizado pelo responsável em 2026-12-21.
- `preconditions`: contexto identificado, decisões confirmadas pelo responsável, autoridades e template locais lidos.
- `authority`: solicitação explícita do responsável em 2026-12-21 ("Pode avançar direto para ideação + rascunho de plano"); sem autorização para revisar, aprovar ou implementar.
- `evidence`: `_project/ideations/014_atualizacao_menus_e_ordenacao_restic.md`; `_project/cycles.md`; `.agent/templates/ideacao.md`; `src/utility_belt/menu.py`; `src/utility_belt/cli.py`; `src/utility_belt/ui/restic_menu.py`; `src/utility_belt/ui/docker_menu.py`; `src/utility_belt/ui/markdown_menu.py`; `src/utility_belt/ui/dev_menu.py`; `scripts/generate_demo.py`; `README.md`.
- `acceptance`: fatos, hipóteses, riscos, decisões aceitas e escopo delimitados; próximo workflow (`rascunhar_plano`) autorizado sem salto de revisão formal.
- `blockers`: nenhum para `rascunhar_plano`; revisão formal (`revisar_plano`) e aprovação humana pós-revisão seguem como gates obrigatórios antes de issue e implementação.
- `result`: `executed`
- `next_workflow_recommended`: `rascunhar_plano`
- `next_workflow_authorized`: `rascunhar_plano`
- `actions_prohibited`: revisar formalmente sem autorização própria, marcar plano como `Aprovado`, criar issue, alterar código-fonte, publicar branch ou PR.
- `rejection_rule`: o receptor recusa handoff ausente, incompatível, contraditório ou sem evidência material suficiente.
- `logical_key`: `EuThiagoAndrade/utility-belt+014+idear+atualizacao-menus-ordenacao-restic+fa5b4de08fcc`
- `check_before_mutation`: confirmar repositório `EuThiagoAndrade/utility-belt`, revisão `fa5b4de08fcc`, ciclo `014` livre e ausência de ideação duplicada.
- `reconcile_existing`: reutilizar e atualizar este artefato caso haja refinamento compatível, sem duplicar arquivo ou ciclo.
- `ambiguous_state`: interromper mutação se ciclo, revisão ou decisões do responsável apresentarem conflito.
