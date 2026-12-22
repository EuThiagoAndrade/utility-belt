# Task — Issue #49: Adicionar belt update, ordenar backups e clarificar menus

> **Ciclo:** `014`
> **Estado:** `Concluída`
> **Tipo:** `feature`
> **Issue:** [#49](https://github.com/EuThiagoAndrade/utility-belt/issues/49)
> **Plano:** `_project/executed/014_atualizacao_menus_e_ordenacao_restic/014_plan.md`
> **Branch:** `feature/issue-49`
> **Worktree:** `c:\Programas\utility-belt`
> **PR:** [#50](https://github.com/EuThiagoAndrade/utility-belt/pull/50)
> **Integração:** `Integrada na main em efb26f0`
> **Início:** 2026-12-21
> **Última atualização:** 2026-12-21
> **handoff_schema_version:** `1`
> **handoff_id:** `EuThiagoAndrade/utility-belt+014+implementar_issue+issue-49+fa5b4de08fcc`

## Objetivo

Implementar os 4 itens e as 3 ressalvas vinculantes (`R1–R3`) do plano aprovado do ciclo `014`: autoatualização (`belt update` + menu **Sistema e Atualização** + limpeza do **Sobre**), ordenação decrescente e terminologia unificada em **Backup** no Restic (`do_restore` e `do_ls`), padronização dos nomes autoexplicativos dos 6 menus interativos, e atualização de testes, `README.md` e `docs/assets/demo.gif`.

## Escopo autorizado

- Plano `_project/drafts/014_atualizacao_menus_e_ordenacao_restic/014_plan.md` (`v1`, `APTO COM RESSALVAS`, aprovado pelo responsável em 2026-12-21 com ressalvas `R1–R3`).
- Issue [#49](https://github.com/EuThiagoAndrade/utility-belt/issues/49) (`enhancement`).
- Autorização explícita do responsável para implementar na branch `feature/issue-49` e publicar PR revisável, sem merge automático.

## Execução

- [x] Item 1 + R1: criar `src/utility_belt/updater.py`, adicionar `belt update` em `src/utility_belt/cli.py`, adicionar `[3] Atualizar o Utility Belt` em `src/utility_belt/menu.py` e limpar `_show_about()`.
- [x] Item 2 + R2: implementar `sort_snapshots_newest_first()` em `src/utility_belt/ui/restic_menu.py`, aplicar em `do_restore()` e `do_ls()` e trocar terminologia para **backup**.
- [x] Item 3: padronizar rótulos, descrições, prompts e breadcrumbs em `menu.py`, `restic_menu.py`, `docker_menu.py`, `markdown_menu.py` e `dev_menu.py`, preservando todos os `value`.
- [x] Item 4 + R3: criar `tests/test_updater.py`, atualizar `tests/test_restic_menu.py`, `tests/test_ui_experience.py`, `tests/test_interactive_menus.py` e `tests/test_cli.py`, atualizar `README.md` e regerar `docs/assets/demo.gif` com `--self-check`.
- [x] Executar gates mínimos (`validate_governance.py`, `ruff check`, `pytest`, `git diff --check`) e registrar evidências reais.
- [x] Fazer staging seletivo, commit semântico `feat(issue-49): ...`, push da branch e abrir PR revisável.

## Evidências

| Gate | Resultado |
| :-- | :-- |
| Testes (`uv run pytest`) | `294 passed, 36 skipped in 50.37s` (mais revalidação focada pós-ajuste de import em `menu.py`) |
| Lint (`uv run ruff check`) | `All checks passed!` |
| Governança (`validate_governance.py`) | `48 verificações \| 47 OK \| 1 Avisos \| 0 Falhas` (aviso esperado para próximo ciclo `015` enquanto `014` está `Em execução`) |
| Demo GIF (`generate_demo.py --self-check` e regeração) | `Self-check OK`; `duration_ms: 33780`, `dimensions: [1104, 776]`, `bytes: 562802`, `frames: 48`, `blocked_attempts: 0` |
| `git diff --check` | Limpo (exit code `0`) |
| Checks remotos | [CI #50946660579](https://github.com/EuThiagoAndrade/utility-belt/actions/runs/50946660579): `validate (ubuntu-latest)` pass (52s) e `validate (windows-latest)` pass (1m29s) |

## Decisões incidentais e desvios

- `github-mcp-server` retornou `401 Bad credentials`; utilizada a CLI oficial `gh` autenticada localmente como `EuThiagoAndrade` para criação e verificação da issue `#49` (mesmo padrão adotado no ciclo `013`).

## Resultado

Entrega integrada na `main` via [PR #50](https://github.com/EuThiagoAndrade/utility-belt/pull/50) (merge commit `efb26f0a737b22f630bbe906d0db2f16d63c8724`), com a issue [#49](https://github.com/EuThiagoAndrade/utility-belt/issues/49) fechada automaticamente e ambos os checks remotos aprovados. Encerramento documental consolidado em `014_task_closure.md`.

### Handoff de execução

- `handoff_schema_version`: `1`
- `handoff_id`: `EuThiagoAndrade/utility-belt+014+implementar_issue+issue-49+fa5b4de08fcc`
- `identity_source`: `repository + cycle + workflow + logical_target + source_revision` = `EuThiagoAndrade/utility-belt + 014 + implementar_issue + issue-49 + fa5b4de08fcc`
- `effect_class`: `local_mutation -> remote_mutation`
- `state_before`: plano `014` aprovado com `R1–R3`, issue `#49` aberta no GitHub, base `main` em `fa5b4de08fcc`.
- `state_after`: todos os 4 itens e ressalvas `R1–R3` implementados em `feature/issue-49`, `docs/assets/demo.gif` regerado e gates locais aprovados (`294 passed`, `ruff` limpo, `validate_governance.py` sem falhas).
- `next_transition`: `PR -> revisão/checks -> integração autorizada`.
- `preconditions`: PR publicada com checks verdes e autorização humana explícita para merge.
- `authority`: autorização explícita recebida em 2026-12-21 até a publicação da PR revisável (sem merge automático).
- `evidence`: issue `#49`, plano `014`, esta task, `294 passed, 36 skipped`, `ruff check` limpo, `validate_governance.py` (`47 OK | 0 Falhas`), `generate_demo.py` (`33780 ms`, `1104x776`, `562802 bytes`, `blocked_attempts: 0`).
- `acceptance`: todos os critérios de aceite da issue `#49` e ressalvas `R1–R3` atendidos e validados.
- `blockers`: nenhum bloqueio técnico; revisão e autorização humana para merge permanecem pendentes.
- `result`: `executed`
- `next_workflow_recommended`: revisão da PR, verificação de checks remotos e, somente após autorização humana, integração e encerramento documental do ciclo `014`.
- `next_workflow_authorized`: `nenhum` (merge exige autorização humana separada).
- `actions_prohibited`: integrar PR sem autorização explícita, mover ciclo `014` para `executed/` antes do merge verificado, ampliar escopo.
- `rejection_rule`: recusar handoff sem evidência real dos gates ou fora do escopo aprovado.
- `logical_key`: `EuThiagoAndrade/utility-belt+014+implementar_issue+issue-49+fa5b4de08fcc`
- `check_before_mutation`: verificada ausência de branch/PR/task prévia para issue `#49`.
- `reconcile_existing`: atualizar esta task com evidências reais e URL da PR ao concluir.
- `ambiguous_state`: parar em caso de conflito de branch, falha não resolvida nos gates ou divergência com o plano aprovado.
