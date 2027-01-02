# Revisão cruzada entre LLMs

As LLMs conduzem a revisão sozinhas, dentro do repositório. O responsável não precisa dizer branch, foco ou arquivo. Basta pedir, na ferramenta que for revisar, "revise" (ou "continue a revisão"), e o próprio repositório diz o resto. O responsável só entra no fim, para aprovar o resultado, ou se as LLMs não chegarem a acordo.

## Papéis

- **Autor (editor):** quem fez o trabalho. Decide o que aceitar e aplica as mudanças.
- **Revisor:** outra ferramenta ou modelo, em sessão nova. Só sugere e nunca altera código.
- **Responsável (humano):** aprova o resultado final e desempata impasses.

Se o campo `autor` do arquivo de revisão for a sua ferramenta e o seu modelo, você é o autor. Se não for, você é o revisor. Uma LLM não revisa o próprio trabalho: se você for o autor e o estado pedir o revisor, avise o responsável e pare.

## Quando abrir uma revisão

- **Nível 2:** sempre, antes de pedir o merge.
- **Fechamento de marco:** sempre, sobre o intervalo desde o marco anterior.
- **Níveis 0 e 1:** quando o responsável pedir.

Toda revisão acontece numa branch diferente da base, para que `git diff <base>...<branch>` mostre o que se revisa.

- **Trabalho ainda numa branch (níveis 1 e 2):** a revisão fica nela, com `base: main`.
- **Trabalho já na `main` (nível 0 ou marco):** o autor cria a branch `revisao/<assunto>` a partir da `main`. A `base` é o commit ou a tag anterior ao trabalho (por exemplo, `marco-<anterior>` ou `v0.8.1`). As correções entram nessa branch, e ela volta por merge `--no-ff`.

## Como descobrir o que fazer

Rode:

```bash
uv run python -X utf8 scripts/revisao.py
```

O script procura `docs/revisoes/*.md` em todas as branches locais e remotas de `origin` e mostra, para cada revisão aberta:

- a branch e a pasta onde ela está aberta;
- a rodada;
- quem age agora;
- o próximo passo.

Antes de olhar as branches, o script busca e poda referências removidas no remoto (`git fetch --prune`). Se a branch local estiver atrás do remoto (ou só existir em `origin`), ele lê a cópia do remoto e avisa o comando de sincronização antes de agir.

Trabalhe na pasta indicada. Se a branch não estiver aberta em nenhuma pasta, faça `git switch <branch>`.

## O arquivo de revisão

Fica em `docs/revisoes/AAAA-MM-DD_<assunto>.md`, na própria branch revisada, e é criado a partir de `docs/revisoes/_modelo.md`. O cabeçalho guarda o estado:

| Campo | Conteúdo |
| --- | --- |
| `assunto`, `branch`, `base`, `nivel` | O que se revisa: `git diff <base>...<branch>` |
| `autor`, `revisor` | Ferramenta e modelo de cada lado |
| `estado` | De quem é a vez (tabela abaixo) |
| `rodada` | De 1 a 3 |

**Passar a vez é fazer commit e push.** Quem termina sua parte atualiza o `estado`, faz commit na branch com a mensagem `docs(revisao): <assunto>, rodada N, <papel>` (ou `conferência N`), envia a branch ao remoto (`git push`) e para. Autor e revisor podem trabalhar em cópias diferentes do repositório: o que não foi enviado não chega ao outro lado. Ninguém lê mudança não commitada do outro lado, e nada da revisão fica só na conversa de uma ferramenta.

## Fluxo

| Estado | Quem age | O que faz | Próximo estado |
| --- | --- | --- | --- |
| `aguardando-revisor` | Revisor | Lê o pedido do autor, revisa o diff e escreve os achados da rodada | `aguardando-autor` |
| `aguardando-autor` | Autor | Responde a cada achado e aplica o que aceitar, com testes | Veja abaixo |
| `aguardando-responsavel` | Responsável | Lê o Resultado e aprova ou pede ajuste | `aprovado` ou `ajuste-solicitado`, registrado pelo autor |
| `impasse` | Responsável | Decide os pontos em desacordo | `ajuste-solicitado`, registrado pelo autor |
| `ajuste-solicitado` | Autor | Aplica o que está em "Decisões do responsável" e atualiza o Resultado | `aguardando-responsavel` |
| `conferencia-solicitada` | Revisor | Confere só os commits que o pedido indica e escreve os achados na seção da conferência | `aguardando-autor` |
| `aprovado` | — | Revisão encerrada; o autor faz o merge (níveis 0 e 1) ou o merge da PR (nível 2) | — |

Depois que o autor responde:

- **Nova rodada (`aguardando-revisor`, `rodada` + 1)** quando havia achado crítico ou quando o autor recusou achado crítico ou importante. É uma rodada de conferência: o revisor olha só os commits feitos depois da rodada anterior e responde às recusas, aceitando o motivo ou insistindo com evidência nova. Não reabre pontos encerrados.
- **Fechamento (`aguardando-responsavel`)** quando não há nada pendente. O autor escreve o Resultado. No nível 2, abre ou atualiza a PR com esse texto e avisa o responsável.
- **Impasse (`impasse`)** quando o desacordo continua depois da rodada 3. O autor lista no Resultado os dois lados de cada ponto.
- **Depois de uma conferência extra**, volta para `aguardando-responsavel`, com o Resultado atualizado. Se o autor recusar algum achado, o Resultado mostra os dois lados e o responsável decide.

**Por que 3 rodadas.** Cada rodada de conferência olha só o que mudou desde a anterior, e os achados tendem a ficar menores a cada volta. Sem limite, duas LLMs podem seguir trocando pontos cada vez menores, ou insistindo na mesma divergência, sem que ninguém decida. Depois de 3 rodadas, o desacordo vai para o responsável, que é quem decide o que é bom o bastante. Se ele quiser mais uma volta do revisor, pede uma conferência extra (abaixo).

## Achados do revisor

Cada achado leva um identificador `R<rodada>-<n>` e traz:

- **Severidade:** crítico, importante ou menor.
- **Local:** `arquivo:linha`.
- **Problema:** uma frase.
- **Cenário de falha:** entrada ou estado concreto e o resultado errado que ele produz.
- **Sugestão:** o que mudar. Pode trazer um trecho de código, mas o revisor não aplica.

"Nenhum achado relevante" é uma resposta válida: não invente achados. Estilo só entra se ferir uma regra do `AGENTS.md`.

O revisor verifica, no mínimo:

- correção;
- se há testes cobrindo o comportamento, isolados da máquina real do usuário;
- regras de nível 2;
- privacidade, segredos e prontidão de repositório público;
- simplicidade.

**Limites do revisor:** escreve somente no arquivo de revisão, faz commit somente dele e envia somente a branch revisada. Não altera código, não faz merge nem push para a `main`.

## Respostas do autor

Para cada achado:

- **aceito:** com o commit que aplicou a mudança;
- **recusado:** com o motivo;
- **adiado:** e o item vai para o `STATE.md`.

No commit que fecha a revisão (ou no merge), o autor registra o trailer `Revisado-por: <ferramenta (modelo)> (<n> achados, <m> aceitos)`.

## Decisões do responsável

O responsável fala com o autor na conversa. O autor registra cada pedido de ajuste ou decisão de impasse na seção "Decisões do responsável" do arquivo, com a data e as palavras do responsável. Em seguida, muda o estado para `ajuste-solicitado` e faz commit.

Depois de aplicar, o autor atualiza o Resultado e devolve para `aguardando-responsavel`.

- Esses ciclos não contam no limite de 3 rodadas, que vale só para a troca entre autor e revisor.
- Não exigem nova rodada do revisor. No nível 2, se o ajuste alterar código que o revisor não viu, o Resultado diz isso de forma explícita.

### Conferência extra

Depois do fechamento, o responsável pode pedir que o revisor confira commits que ele ainda não viu, por exemplo a correção de um ajuste. O autor:

1. registra o pedido em "Decisões do responsável", com as palavras do responsável e os commits a conferir (do `<sha>` em diante);
2. cria a seção `## Conferência extra N`, com o subtítulo do revisor e o do autor, como numa rodada;
3. muda o estado para `conferencia-solicitada`, faz commit e push.

O revisor confere só esses commits, escreve os achados (`C<N>-<n>`) na seção e devolve para `aguardando-autor`, com commit e push. O autor responde como numa rodada e devolve para `aguardando-responsavel`. A conferência extra não conta no limite de 3 rodadas e só acontece a pedido do responsável.

## Fim

No estado `aguardando-responsavel`, o autor apresenta o Resultado ao responsável. Com o ok, o autor:

1. registra o ok em "Decisões do responsável";
2. muda o estado para `aprovado` e faz commit;
3. segue o fluxo do nível: merge `--no-ff` nos níveis 0 e 1, merge da PR no nível 2;
4. apaga a branch revisada, local e remota, como manda o `AGENTS.md` ("Git e rollback").

O arquivo aprovado fica na `main` como registro. Cópias antigas em outras branches não reabrem a revisão.
