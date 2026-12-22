# Encerramento documental — Ciclo 014: Atualização Integrada, Ordenação de Backups e Clareza dos Menus

> **Ciclo:** `014`
> **Estado:** `Concluído` (proposta documental, efetiva após integração da PR de closure)
> **Tipo:** `chore`
> **Issue:** — (encerramento sem issue recursiva)
> **Plano:** `_project/executed/014_atualizacao_menus_e_ordenacao_restic/014_plan.md`
> **Branch:** `chore/cycle-014-closure`
> **Worktree:** `c:\Programas\utility-belt`
> **PR:** [#51](https://github.com/EuThiagoAndrade/utility-belt/pull/51)
> **Integração:** verificável no GitHub; não registrar SHA do próprio merge nesta task.
> **Início:** 2026-12-21
> **Última atualização:** 2026-12-21
> **handoff_schema_version:** `1`
> **handoff_id:** `EuThiagoAndrade/utility-belt+014+atualizar_docs+closure+efb26f0`

## Objetivo

Consolidar a entrega integrada do ciclo `014`: subcomando `belt update`, opção de atualização no menu Sistema e limpeza do Sobre, ordenação decrescente e terminologia unificada em **Backup** no Restic, nomes autoexplicativos nos 6 menus, atualização do `README.md`, regeração de `docs/assets/demo.gif` e cobertura de testes. Encerrar o ciclo conforme as autoridades canônicas, preservando evidências e o próximo ciclo `015`.

## Escopo autorizado

Em 2026-12-21, o responsável autorizou a aprovação do plano `v1` com `R1–R3`, a criação da issue `#49`, a implementação até a PR `#50` e, após verificação dos checks, a integração da PR `#50` seguida do encerramento documental do ciclo `014`.

## Execução

- [x] Confirmar CI aprovado da entrega `#50` (`validate (ubuntu-latest)` 52s e `validate (windows-latest)` 1m29s) em [Execução CI #50946660579](https://github.com/EuThiagoAndrade/utility-belt/actions/runs/50946660579).
- [x] Integrar [PR #50](https://github.com/EuThiagoAndrade/utility-belt/pull/50) na `main` com merge commit `efb26f0a737b22f630bbe906d0db2f16d63c8724` e confirmar fechamento da issue [#49](https://github.com/EuThiagoAndrade/utility-belt/issues/49).
- [x] Sincronizar `main` local por fast-forward e criar a branch `chore/cycle-014-closure`.
- [x] Atualizar `014_task_issue-49.md` para `Concluída` com integração e checks remotos verificados.
- [x] Consolidar `014_plan.md` e `_project/cycles.md` como proposta de `Concluído`, efetiva após merge da própria closure; manter próximo ciclo `015`.
- [x] Mover o diretório para `_project/executed/014_atualizacao_menus_e_ordenacao_restic/` e instanciar esta task a partir de `.agent/templates/task.md`, sem issue recursiva.
- [x] Executar os gates locais (`validate_governance.py`, `ruff check`, `git diff --check`) e conferir diff documental.
- [x] Publicar PR documental de encerramento ([PR #51](https://github.com/EuThiagoAndrade/utility-belt/pull/51)).

## Evidências

| Evento/Gate | Resultado |
| :-- | :-- |
| Entrega da feature | [PR #50](https://github.com/EuThiagoAndrade/utility-belt/pull/50) integrada em `efb26f0` |
| Issue | [#49](https://github.com/EuThiagoAndrade/utility-belt/issues/49) fechada por merge na `main` |
| CI da entrega | [Execução CI #50946660579](https://github.com/EuThiagoAndrade/utility-belt/actions/runs/50946660579), `pass` em Ubuntu e Windows |
| Testes da entrega | `uv run pytest`: `294 passed, 36 skipped` (na entrega `#50` e CI) |
| Validação / lint da closure | `validate_governance.py`: `49 verificações \| 49 OK \| 0 Avisos \| 0 Falhas`; `ruff check`: `All checks passed!` |
| `git diff --check` e status | Limpo (exit code `0`); somente `_project/cycles.md` e documentos do ciclo `014` no diff |
| Checks remotos da closure | GitHub é autoridade |

## Decisões incidentais e desvios

- Workflow `.agent/workflows/atualizar_docs.md`, skill `.agent/skills/doc-updater/doc-updater.md`, autoridades canônicas e templates locais lidos e aplicados no ponto de uso.
- Os estados `Concluído` e a movimentação para `executed/` são a proposta deste diff documental; tornam-se canônicos na `main` após integração verificada da closure, conforme `_project/README.md`.
- Sem alteração em código de produto, testes de produção ou arquivos de outros ciclos nesta branch de closure.

## Resultado

### Handoff de execução

- `handoff_schema_version`: `1`
- `handoff_id`: `EuThiagoAndrade/utility-belt+014+atualizar_docs+closure+efb26f0`
- `identity_source`: `repository + cycle + workflow + logical_target + source_revision` = `EuThiagoAndrade/utility-belt + 014 + atualizar_docs + closure + efb26f0a737b22f630bbe906d0db2f16d63c8724`
- `effect_class`: `remote_mutation`
- `state_before`: PR `#50` integrada em `efb26f0` e issue `#49` fechada; ciclo `014` em `drafts/` e `Em execução`.
- `state_after`: documentos reconciliados e proposta de closure em `executed/`; próximo ciclo `015` preservado.
- `next_transition`: `closure validada -> publicação da PR de closure -> integração autorizada`.
- `preconditions`: merge anterior comprovado, escopo exclusivamente documental, gates locais aprovados.
- `authority`: responsável humano autorizou em 2026-12-21 a integração da PR `#50` e o encerramento documental subsequente do ciclo `014`.
- `evidence`: PR `#50` (`MERGED`), commit `efb26f0`, issue `#49` (`CLOSED`), esta task e arquivos do ciclo.
- `acceptance`: histórico preservado, estados e caminhos coerentes, sem issue recursiva, gates aprovados.
- `blockers`: nenhum bloqueador técnico.
- `result`: `executed`
- `next_workflow_recommended`: publicar PR de closure e aguardar checks/autorização de integração.
- `next_workflow_authorized`: publicação da PR documental de encerramento do ciclo `014`.
- `actions_prohibited`: alterar produto, ampliar escopo ou registrar SHA fictício do próprio merge.
- `rejection_rule`: recusar encerramento sem merge comprovado, autorização, gates ou coerência documental.
- `logical_key`: `EuThiagoAndrade/utility-belt+014+atualizar_docs+closure+efb26f0`
- `check_before_mutation`: conferido PR `#50` integrada e ausência de PR de closure duplicada.
- `reconcile_existing`: branch e task únicas para o encerramento.
- `ambiguous_state`: parar se houver conflito entre PR integrada e documentos.
