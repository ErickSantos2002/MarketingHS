# Frente `motivo-perda` (15/12/2026)

n 38 · Vite 8118 · backend local 8138 (só para a conferência) · Postgres
local 5458 (`marketinghs-teste-38`). Plano/design
`docs/superpowers/plans/2026-12-15-motivo-da-perda.md` (Tasks 1–3). A 041
NÃO foi aplicada em produção; nunca falou com o GrowthHS real.

## Estado

Pronta para merge (Tasks 1–3). Revisão por tarefa e revisão final da branch
feitas; as correções da final estão em `ec8f8cb`.

Portão local (Postgres 5458): pytest **1639 passed, 10 skipped** (7
`base_real` + 2 da 032 + 1 da 040 sem `MKT_TESTE_ADMIN_URL`); `tsc` 0; node
149 (148 pass, 1 skip); `guarda:visual` 0 em `StatusBadge.tsx`,
`statusRotulo.ts`, `ContactsTable.tsx`, `DetailSections.tsx`, `useLeads.tsx`;
`vite build` ok.

Telas conferidas na pilha local (4 leads semeados — perdido com motivo,
perdido com motivo longo, reaberto com motivo, perdido sem motivo — e um
admin descartável só GET; tudo apagado antes do portão), claro/escuro,
1440/390, lista e ficha. A conferência achou o motivo longo estourando a
ficha a 390 px (consertado em `ba43b38`: quebra linha).

| Item | Commit |
|---|---|
| Task 1 — 041 + pendência no `deal_lost` | `3894a37` |
| Task 2 — laço do worker | `88532d5`, `ac5ade1` |
| Task 3 — etiqueta na lista e na ficha | `a5fcb53`, `ba43b38` |
| Correções da revisão final | `ec8f8cb` |

## ⚠️ Ordem do deploy

**Aplicar a 041 em produção ANTES do deploy de api e worker.** Sem a 041, o
`COLUNAS_LEAD` pede `motivo_perda` e `/contatos` (lista e ficha) quebra para
todo mundo; e o `deal_lost` do webhook falha inteiro (o enfileirar roda na
mesma transação) e se perde. A 041 é aditiva: aplicar antes é seguro. Ela
também semeia a fila com os perdidos de hoje (os ~42); o worker busca os
motivos na primeira passada depois do deploy.

## Decisões

- O enfileirar mora em `retorno.aplicar_evento` e tira `card_id`/`ambiente`
  do `metadata` que `volta.aplicar` já monta — o toque em `retorno.py` é só a
  chamada.

## Fora do território (para a coordenadora)

- Tocado: `frontend/src/hooks/useLeads.tsx` (só `motivo_perda` no tipo e no
  `LEAD_COLUMNS`) e `frontend/src/components/admin/contacts/statusRotulo.ts`
  (novo, puro).
- Não tocado: a marcação manual de "Negócio perdido" no painel
  (`routers/escrita_contatos.py`) não enfileira busca nem zera o motivo — um
  lead perdido à mão depois de reaberto mostraria o motivo antigo.
  Sugestão: zerar `motivo_perda` ali ao mudar o status.

- `routers/publico.py:_evento_do_growthhs` (o `/publico/evento-de-contato`)
  tem cópia própria da aplicação do evento: um `deal_lost` que chegue por lá
  **não** enfileira a busca do motivo. Hoje os 42 perdidos vieram todos pelo
  webhook (volta), então o caminho coberto é o que existe; replicar lá é
  decisão da coordenadora.

- A pendência conta a tentativa na reivindicação (reserva de 10 min): processo
  que morre no meio gasta uma das 6 tentativas. Defeito inesperado também
  conta para o teto (senão voltaria a cada 10 min para sempre).
- O motivo é gravado mesmo se o lead foi reaberto antes da busca; a etiqueta
  só mostra com status "Negócio perdido". Nova perda (`deal_lost`) zera o
  `motivo_perda` ao enfileirar, para não mostrar o motivo antigo.
- `rotuloDoStatus` mora num arquivo puro novo
  `frontend/src/components/admin/contacts/statusRotulo.ts` (o node dos testes
  não importa `.tsx`). A `ContactsTable` não usa o `StatusBadge`: usa o mesmo
  `rotuloDoStatus`, cortado com `truncate` e `title`. Na ficha, motivo longo
  quebra linha.
- O tipo `Lead` e `LEAD_COLUMNS` moram em `frontend/src/hooks/useLeads.tsx`, não
  em `lib/leitura.ts`: o campo foi acrescentado lá (só ele).

## Perguntas abertas

- Credencial do GrowthHS errada (401/403) conta como tentativa: com ela
  quebrada por ~4,5 h, as pendências (inclusive a semente) esgotam e o motivo
  fica vazio, só com log. Assumido: deixar (seguro e reversível — dá para
  ressemear rodando a 041 de novo, que é reaplicável).
- Segmentos (`SegmentContactsDrawer`) mostram o status sem o motivo. O pedido
  era lista e ficha; estender é uma linha se o Nicholson quiser.
