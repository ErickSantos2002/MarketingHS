# Frente `google-ads` (15/12/2026)

n 36 · Vite 8116 · backend local 8136 (só para a conferência) · Postgres
local 5456 (`marketinghs-teste-36`). Spec
`docs/superpowers/specs/2026-12-15-google-ads-design.md`, plano
`docs/superpowers/plans/2026-12-15-google-ads.md` (Tasks 1–7; a 8 é da
coordenadora). Só leitura do Google Ads; a API real nunca é chamada (cliente
falso nos testes); nada em produção.

## Estado

Pronta para merge (Tasks 1–7). Revisão por tarefa e revisão final da
branch feitas; correções da revisão final em `14827bc`.

Portão local (Postgres 5456, com `MKT_TESTE_ADMIN_URL`): pytest **1577
passed, 9 skipped, 1 failed** — a falha é o inventário
`test_papel_leitura::test_inventario_das_rotas_de_leitura` (ver "Fora do
território"); os 9 pulos são os de sempre (7 `base_real` + 2 da 032).
`tsc` 0; node 136 pass, 1 skipped; `guarda:visual` 0 nos 4 arquivos novos;
build ok.

Telas conferidas na pilha local (backend 8136, Vite 8116, dados semeados e
apagados depois), claro/escuro, 1440/390: `/tmp/claude-1000/ads-telas`
(não configurado) e `/tmp/claude-1000/ads-telas-configurado`. A conta do
Claude não existe no banco local: a conferência usou uma cópia do
`conferir-telas.mjs` no scratchpad com token do admin descartável local (só
GET, como o original).

| Item | Commit |
|---|---|
| 1. Migration 040 e chaves `GOOGLE_ADS_*` | `47f2bfb` |
| 2. Cliente só leitura (`ads/cliente.py`) | `45763d1` |
| 3. Importação idempotente + `_laco_ads` | `de27c36`, `c519dd2` |
| 4. Consultas do painel (`ads/painel.py`) | `a130dd8` |
| 5. Router `/ads` | `e45249a` |
| 6. Tipos e chamadas no front (`lib/googleAds.ts` + `googleAdsPuro.ts`) | `98bcb9a`, `9f8c93c` |
| 7. Página "Google Ads" + card em Configurações | `5ee2701` |
| Correções da revisão final | `14827bc` |

## Decisões tomadas pela frente

- Granularidade por **campanha** e **termo de busca** (como o plano); sem
  `ad_group_id` em `ads_custo_diario` (a spec citava). Reversível: coluna
  nova depois.
- Consulta pela `googleAds:search` paginada (plano), não `searchStream`
  (spec). As duas são só leitura.
- O teste de reaplicação da 040 precisa de superusuário: lê
  `MKT_TESTE_ADMIN_URL` e pula sem ela (o portão local roda com ela).
- `test_tabelas_ads_existem` **falha** (não pula) em banco sem a 040: rodar
  a suíte em produção só depois de aplicar a 040.
- Janela: reescreve `hoje-29..hoje` (Brasília), apagando a janela antes do
  upsert na mesma transação — o que o Google deixou de devolver some. A
  primeira importação traz 365 dias de campanha e 90 de termo; a tela avisa
  que os termos cobrem só 90 dias quando o período passa disso.
- Laço do worker: 06:00 de Brasília, e na subida se a última `ok` tiver
  mais de 24 h; depois de falha/ocupado/exceção espera 1 h.
- Período por coorte em dia de Brasília (início inclusivo, fim exclusivo em
  `ate+1`); a campanha do lead é a da **primeira** conversão paga Google no
  período; venda conta também como reunião; leads excluídos ficam fora.
- `limite` (20) só nos termos; campanhas com gasto e sem lead vão inteiras.
- `/ads/estado` devolve também `ultima_ok_fim`; "atrasado" (48 h) e a
  mensagem usam a última `ok`, nunca uma `rodando`/`falhou` mais nova.
- `/ads/importar` devolve 200 com `status` (`ok`/`falhou`/`desligado`) e 409
  se ocupado; a tela mostra falhou/desligado como tal.
- `/google-ads` entrou em `HIDE_GLOBAL_FILTERS` do `AdminLayout` (a barra de
  filtros do painel não faz nada nesta página).

## Perguntas abertas

- **Fuso da conta no card** (spec, decisão 7): o plano não guarda o fuso e
  a importação grava a data como o Google devolve. Assumido: não mostrar o
  fuso por enquanto.
- **Reunião/venda pelo status atual do lead** (sem data): um lead da base
  que já estava em `MQL - Reunião agendada` ou `Venda realizada` antes de
  converter pelo Google conta como reunião/venda da campanha. Segue a
  definição do plano (status entra); a alternativa é contar só por evento
  datado depois da conversão.
- **gbraid/wbraid sem UTM** (achado da revisão final, fora do território):
  `app/captura/canal.py` só marca `canal = 'pago'` por `gclid` ou meio
  pago. Um clique de iOS que chega só com `gbraid`/`wbraid` e sem UTM não
  vira pago, então não entra no painel. Conserto em `captura/canal.py`
  (outra frente/coordenadora).

## Limitações conhecidas (aceitas)

- **"Importar agora" roda dentro do request.** A primeira importação (365
  dias de campanha, 90 de termo) pode passar do timeout do proxy: a tela diz
  que falhou enquanto a importação segue no servidor; um segundo clique
  recebe 409. Depois da primeira, a janela é de 30 dias.
- **Linha `rodando` órfã** se o processo morrer no meio: nada a limpa; o
  "atrasado" e a mensagem usam a última `ok` (`ultima_ok_fim`), então ela
  não esconde dado velho.
- **Erro técnico na tela:** falha que não vem do Google grava
  `Tipo: mensagem` em `ads_importacoes.erro`, e o leitor vê isso.
- `importacao.ultima_importacao()` e o `_ultima` do router fazem a mesma
  leitura (o router precisa da sessão `authenticated`).

## Fora do território

- **`backend/tests/test_papel_leitura.py::test_inventario_das_rotas_de_leitura`**
  é um inventário fechado das rotas de leitura e falha com o router novo.
  Precisa de três linhas em `ROTAS_DE_LEITURA` (para a coordenadora, no
  merge):

  ```python
  ("GET", "/ads/estado"),
  ("GET", "/ads/resumo"),
  ("GET", "/ads/desperdicio"),
  ```
