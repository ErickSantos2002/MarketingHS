# Google Ads (só leitura) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** importar todo dia, só leitura, custo/cliques/conversões do Google Ads por campanha e por termo de busca, e mostrar no MarketingHS custo por lead/reunião/venda e o desperdício.

**Architecture:** módulo novo `backend/app/ads/` (cliente REST só-leitura, importação idempotente, consultas do painel), migration 040, um laço diário no worker, um router `/ads` e uma página admin "Google Ads" + card em Configurações. Credenciais em `integration_secrets` com fallback do ambiente (`app/integracoes.ler_segredo`), como Resend/Meta.

**Tech Stack:** FastAPI + asyncpg, `httpx` (já no projeto), pytest; React 18 + TanStack Query + shadcn, tokens do Design System.

**Spec:** `docs/superpowers/specs/2026-12-15-google-ads-design.md`

## Global Constraints

- **Só leitura na conta do Google.** O cliente só chama `POST .../googleAds:search` (e `searchStream` se usado). Nenhum `mutate`, nenhum upload.
- API **v26** (`https://googleads.googleapis.com/v26`), numa constante só. Sem header `developer-token`, sem `login-customer-id` (medido em 15/12).
- Token: `POST https://oauth2.googleapis.com/token` com `grant_type=refresh_token`.
- Segredos: `GOOGLE_ADS_CLIENT_ID`, `GOOGLE_ADS_CLIENT_SECRET`, `GOOGLE_ADS_REFRESH_TOKEN`, `GOOGLE_ADS_CUSTOMER_ID` — declarados em `Settings` (`backend/app/config.py`) e lidos por `integracoes.ler_segredo`. Qualquer um vazio ⇒ integração **desligada**, sem erro.
- Nunca logar nem devolver em rota o valor de segredo, nem o access token.
- Custo vem em **micros** (`cost_micros`); reais = micros / 1.000.000.
- Janela da importação: reescreve os **últimos 30 dias**; a primeira importação traz **365** dias de campanha e **90** de termo de busca.
- Casamento lead↔campanha: `lead_conversions.utm_campaign` = `campaign_id` (texto); se não for número, por nome (sem diferenciar maiúscula). Lead pago sem casamento ⇒ linha "sem campanha".
- **Lead pago Google** = conversão com `canal = 'pago'` e (`utm_source = 'google'` ou gclid/gbraid/wbraid na `page_url`), de lead novo ou da base. `utm_campaign = 'prova-site'` é teste e fica de fora.
- **Reunião** do lead = evento `meeting_scheduled` ou agendamento pela LP (o `event_type` que a 036 grava; confira em `app/agendamento/`) ou status `MQL - Reunião agendada`/`Venda realizada`. **Venda** = status `Venda realizada` ou evento `deal_won`.
- **Período = coorte:** leads cuja conversão paga caiu no período; reunião/venda deles até hoje.
- Rotas de leitura: `admin_ou_leitura`; importar e gravar config: `admin_atual`. Toda rota autoriza sozinha (regra do `CLAUDE.md`).
- Request de usuário usa `sessao(role="authenticated", user_id=...)`; importação do worker usa `role="service_role"`.
- Migration tolera reaplicação; sem `CREATE EXTENSION`.
- Front: nenhuma cor literal — tokens (`bg-surface`, `text-conteudo-muted`…); `npm run guarda:visual -- <pasta>` limpo.
- Frente: n **36** · Vite **8116** · backend **8136** · Postgres local **5456** (`bash scripts/banco-teste-local.sh marketinghs-teste-36 5456`). Worker nunca sobe na frente. Nada de chamar a API real do Google em teste (cliente falso).

## Review Focus

1. **Integração desligada ou sincronização falha/velha** — a tela mostra o estado ("não configurado", "última importação falhou em …", "dados de há mais de 2 dias"), nunca zeros como se fosse mês fraco. → testes na Task 5 (rota de estado) e Task 7 (tela).
2. **Lead pago de campanha que o Google não devolveu** (pausada fora da janela, `prova-site`, `utm_campaign` vazio) — conta no total e aparece como "sem campanha"; não some. → teste na Task 4.
3. **Importação repetida ou concorrente** (botão "Importar agora" + laço diário ao mesmo tempo) — mesmos números, nenhuma linha duplicada. → teste na Task 3 (upsert duas vezes) e trava `pg_try_advisory_lock` na Task 3.
4. **Erro do Google por linha ou 401 de token revogado** — a importação registra `falhou` com mensagem legível em `ads_importacoes` e não apaga dados antigos. → teste na Task 3.
5. **Período sem gasto** (custo 0) — custo por lead mostra "—", não divisão por zero nem "R$ 0,00 por lead". → teste na Task 4.

---

### Task 1: Migration 040 e Settings

**Files:**
- Create: `backend/migrations/040_google_ads.sql`
- Modify: `backend/app/config.py` (só as 4 chaves `GOOGLE_ADS_*`, com comentário no padrão de Meta/IA)
- Test: `backend/tests/test_ads_schema.py`

**Interfaces:**
- Produces: tabelas `public.ads_campanhas(campaign_id text PK, nome text, status text, tipo_canal text, atualizado_em timestamptz)`, `public.ads_custo_diario(data date, campaign_id text, custo_micros bigint, cliques int, impressoes int, conversoes_google numeric, PRIMARY KEY (data, campaign_id))`, `public.ads_termos_diario(data date, campaign_id text, termo text, palavra text, custo_micros bigint, cliques int, conversoes_google numeric, PRIMARY KEY (data, campaign_id, termo, palavra))`, `public.ads_importacoes(id bigint identity PK, inicio timestamptz, fim timestamptz, status text CHECK IN ('rodando','ok','falhou'), erro text, linhas int, de date, ate date, origem text CHECK IN ('agendada','manual'))`. RLS ligado; `SELECT` para `authenticated`, tudo para `service_role` (mesmo padrão da 038).

- [ ] **Step 1:** teste `test_tabelas_ads_existem` (consulta `information_schema` pelas 4 tabelas e PKs acima) e `test_migration_040_reaplica` (aplica o arquivo 2× no banco local sem erro).
- [ ] **Step 2:** rodar `cd backend && DATABASE_URL=<local> ./.venv/bin/pytest tests/test_ads_schema.py -q` → FAIL.
- [ ] **Step 3:** escrever a 040 (`CREATE TABLE IF NOT EXISTS`, políticas com `DROP POLICY IF EXISTS` antes) e as 4 chaves em `Settings`. Aplicar no banco local.
- [ ] **Step 4:** rodar de novo → PASS.
- [ ] **Step 5:** commit `feat(ads): migration 040 e chaves do Google Ads`.

### Task 2: Cliente só-leitura

**Files:**
- Create: `backend/app/ads/__init__.py`, `backend/app/ads/cliente.py`
- Test: `backend/tests/test_ads_cliente.py`

**Interfaces:**
- Produces:
  - `VERSAO_API = "v26"`
  - `@dataclass(frozen=True) class Credenciais: client_id: str; client_secret: str; refresh_token: str; customer_id: str`
  - `async def ler_credenciais() -> Credenciais | None` — `None` se qualquer uma vazia (via `integracoes.ler_segredo`; `customer_id` sem hífens).
  - `class ErroAds(Exception)` com `.status: int | None` e mensagem legível (do `error.message` do Google, sem token).
  - `class ClienteAds: def __init__(self, cred: Credenciais, http: httpx.AsyncClient | None = None)`; `async def consultar(self, gaql: str) -> list[dict]` — renova o access token (cache até `expires_in - 60`), pagina por `nextPageToken`, devolve as `results`.
  - `def reais(micros: int | str | None) -> float`

- [ ] **Step 1:** testes com `httpx.MockTransport`: `test_consultar_pagina` (2 páginas → lista concatenada; 1 chamada ao token), `test_renova_token_expirado`, `test_erro_google_vira_ErroAds` (403 com `error.message` → `ErroAds.status == 403`, mensagem contém o texto do Google e **não** contém o access token), `test_credenciais_incompletas_dao_none`, `test_reais(1040690000) == 1040.69`, e `test_so_leitura` — inspeciona o módulo: nenhuma URL contendo `mutate` ou `upload` e `ClienteAds` sem outro método público além de `consultar`.
- [ ] **Step 2:** rodar `pytest tests/test_ads_cliente.py -q` → FAIL.
- [ ] **Step 3:** implementar em `cliente.py`; URL `f"https://googleads.googleapis.com/{VERSAO_API}/customers/{customer_id}/googleAds:search"`, header só `Authorization: Bearer`.
- [ ] **Step 4:** → PASS.
- [ ] **Step 5:** commit `feat(ads): cliente só leitura da Google Ads API`.

### Task 3: Importação idempotente + laço do worker

**Files:**
- Create: `backend/app/ads/importacao.py`
- Modify: `backend/app/worker.py` (só o `_laco_ads` novo e o `create_task` em `principal`)
- Test: `backend/tests/test_ads_importacao.py`

**Interfaces:**
- Consumes: `ClienteAds`, `ler_credenciais`, `ErroAds` (Task 2); tabelas da Task 1.
- Produces: `async def importar(*, cliente: ClienteAds | None = None, hoje: date | None = None, origem: str = "agendada") -> dict` → `{"status": "ok"|"falhou"|"desligado"|"ocupado", "linhas": int, "de": date, "ate": date, "erro": str | None}`; `async def ultima_importacao() -> dict | None`.
- GAQL (fixos aqui): campanhas `SELECT campaign.id, campaign.name, campaign.status, campaign.advertising_channel_type, segments.date, metrics.cost_micros, metrics.clicks, metrics.impressions, metrics.conversions FROM campaign WHERE segments.date BETWEEN '{de}' AND '{ate}'`; termos `SELECT campaign.id, search_term_view.search_term, segments.keyword.info.text, segments.date, metrics.cost_micros, metrics.clicks, metrics.conversions FROM search_term_view WHERE segments.date BETWEEN '{de}' AND '{ate}' AND metrics.cost_micros > 0`.

- [ ] **Step 1:** testes com cliente falso: `test_primeira_importacao_janela_365_e_90`, `test_reimportacao_janela_30`, `test_upsert_duas_vezes_mesmos_numeros` (rodar 2×; contagem de linhas e soma de custo iguais), `test_erro_registra_falhou_e_preserva_dados` (dados prévios intactos; `ads_importacoes.status='falhou'`, `erro` legível), `test_sem_credencial_desligado` (nenhuma linha em `ads_importacoes`), `test_concorrente_ocupado` (segunda chamada com a trava tomada → `"ocupado"`).
- [ ] **Step 2:** → FAIL.
- [ ] **Step 3:** implementar: trava `pg_try_advisory_lock(hashtext('ads_importacao'))`; janela por existência de importação `ok` anterior; registro `rodando` → `ok`/`falhou`; upsert `ON CONFLICT DO UPDATE` numa transação por tabela, `role="service_role"`. Termo de busca nulo/vazio vira `'(sem termo)'`. No worker, `_laco_ads` no molde de `_laco_avisos`: roda uma vez por dia às **06:00 de Brasília** (e na subida, se a última `ok` tiver mais de 24 h); `UndefinedTableError` → `_registrar_presenca("tabela ads_* (040)", False, "Aplique a migration 040.")`; desligado → presença "GOOGLE_ADS_* (Google Ads)" falsa, logada na mudança, não a cada passada.
- [ ] **Step 4:** → PASS.
- [ ] **Step 5:** commit `feat(ads): importação diária idempotente do Google Ads`.

### Task 4: Consultas do painel

**Files:**
- Create: `backend/app/ads/painel.py`
- Test: `backend/tests/test_ads_painel.py`

**Interfaces:**
- Consumes: tabelas da Task 1; `leads`, `lead_conversions`, `contact_events`.
- Produces: `async def resumo(conn, de: date, ate: date) -> dict` → `{"total": Linha, "campanhas": list[Linha], "sem_campanha": Linha}` onde `Linha = {"campaign_id": str|None, "nome": str, "gasto": float, "cliques": int, "conversoes_google": float, "leads": int, "reunioes": int, "vendas": int, "custo_por_lead": float|None, "custo_por_reuniao": float|None, "custo_por_venda": float|None}`; `async def desperdicio(conn, de: date, ate: date, limite: int = 20) -> dict` → `{"campanhas": list[Linha com leads == 0 e gasto > 0, ordem gasto desc], "termos": list[{"termo","palavra","campaign_id","nome","gasto","cliques","conversoes_google"} com conversoes_google == 0, ordem gasto desc]}`.

- [ ] **Step 1:** testes no banco local, dados semeados na transação: `test_custo_por_lead_por_campanha` (campanha `23883284143` com R$ 536,61 e 2 leads → 268,305), `test_coorte_reuniao_depois_do_periodo_conta` (lead de 10/12 com reunião em 20/12 conta no período 08–14/12), `test_sem_campanha` (lead pago com `utm_campaign` que não está em `ads_campanhas` → `sem_campanha.leads == 1`, entra no total), `test_prova_site_fora`, `test_gasto_zero_custo_none` (Review Focus 5), `test_desperdicio_campanha_sem_lead`, `test_desperdicio_termo_ordem_gasto`, `test_casamento_por_nome_quando_nao_numerico`.
- [ ] **Step 2:** → FAIL.
- [ ] **Step 3:** implementar em SQL agregado no servidor (um CTE de conversões pagas por lead — a primeira conversão paga do lead no período define a campanha; um de desfecho por lead; junção com `ads_custo_diario` agregado). Valores do Global Constraints.
- [ ] **Step 4:** → PASS.
- [ ] **Step 5:** commit `feat(ads): custo por lead, reunião e venda e desperdício`.

### Task 5: Router `/ads`

**Files:**
- Create: `backend/app/routers/ads.py`
- Modify: `backend/app/main.py` (só o `include_router`)
- Test: `backend/tests/test_ads_rotas.py`

**Interfaces:**
- Consumes: `resumo`, `desperdicio` (Task 4); `importar`, `ultima_importacao` (Task 3); `ler_credenciais`, `ClienteAds` (Task 2).
- Produces (JSON):
  - `GET /ads/estado` (admin_ou_leitura) → `{"configurado": bool, "customer_id": str|None, "ultima": {"status","fim","erro","linhas","de","ate"}|None, "atrasado": bool}` — `atrasado` = última `ok` há mais de 48 h.
  - `GET /ads/resumo?de=AAAA-MM-DD&ate=AAAA-MM-DD` (admin_ou_leitura) → `resumo(...)` + `"estado"` acima. Padrão: últimos 30 dias. `de > ate` ou intervalo > 366 dias → 422.
  - `GET /ads/desperdicio?de&ate` (admin_ou_leitura) → `desperdicio(...)`.
  - `POST /ads/importar` (admin_atual) → `importar(origem="manual")`; `"ocupado"` → 409.
  - `POST /ads/testar` (admin_atual) → `{"ok": bool, "erro": str|None, "campanhas": int}` com a consulta `SELECT campaign.id FROM campaign` (usa `consultar`; `campanhas` = quantas voltaram; não grava nada).
  - `PUT /config/google-ads` **não existe**: credenciais entram por script do Erick em `integration_secrets` (decisão da spec; a tela só mostra estado).

- [ ] **Step 1:** testes: `test_leitura_ve_resumo`, `test_leitura_nao_importa` (403), `test_anonimo_401`, `test_estado_desligado` (sem credencial → `configurado False`, resumo vem com `estado` e números do banco), `test_estado_atrasado`, `test_intervalo_invalido_422`, `test_importar_ocupado_409`, `test_nenhuma_rota_devolve_segredo` (corpo de `/ads/estado` não contém nenhum dos valores semeados de segredo).
- [ ] **Step 2:** → FAIL.
- [ ] **Step 3:** implementar; leitura com `sessao(role="authenticated", user_id=usuario.id)`.
- [ ] **Step 4:** → PASS.
- [ ] **Step 5:** commit `feat(ads): rotas do painel do Google Ads`.

### Task 6: Tipos e chamadas no front

**Files:**
- Create: `frontend/src/lib/googleAds.ts`
- Test: `frontend/scripts/google-ads.test.mjs` (só as funções puras)

**Interfaces:**
- Produces: tipos `LinhaAds`, `ResumoAds`, `DesperdicioAds`, `EstadoAds` espelhando a Task 5; `buscarResumo(de, ate)`, `buscarDesperdicio(de, ate)`, `buscarEstado()`, `importarAgora()`, `testarConexao()` pelo cliente de API existente (`frontend/src/lib/api*` — só importar, não editar); funções puras `formatarReais(v: number | null): string` (`null` → `"—"`, `1040.69` → `"R$ 1.040,69"`), `mensagemEstado(e: EstadoAds): string | null` (desligado → "Google Ads não configurado"; `atrasado` → "Dados de mais de 2 dias — última importação em DD/MM HH:mm"; `falhou` → "Última importação falhou: <erro>"; ok e recente → `null`).

- [ ] **Step 1:** testes node das duas funções puras com os valores acima.
- [ ] **Step 2:** `node --test frontend/scripts/google-ads.test.mjs` → FAIL.
- [ ] **Step 3:** implementar.
- [ ] **Step 4:** → PASS; `cd frontend && npx tsc --noEmit` sem erro novo.
- [ ] **Step 5:** commit `feat(ads): tipos e chamadas do Google Ads no front`.

### Task 7: Página "Google Ads" + card em Configurações

**Files:**
- Create: `frontend/src/pages/admin/GoogleAds.tsx`, `frontend/src/components/admin/settings/GoogleAdsCard.tsx`
- Modify: `frontend/src/App.tsx` (só a rota `google-ads`), `frontend/src/components/admin/AdminSidebar.tsx` e `AdminLayout.tsx` (só a entrada/título "Google Ads"), `frontend/src/pages/admin/SettingsPage.tsx` (só montar o card)

**Interfaces:**
- Consumes: `frontend/src/lib/googleAds.ts` (Task 6).

- [ ] **Step 1:** página: seletor de período (padrão 30 dias), faixa de aviso com `mensagemEstado` (quando não `null`, acima de tudo), 6 números (gasto, leads, reuniões, vendas, custo por lead, custo por venda), tabela por campanha (incluindo a linha "sem campanha"), seção "Onde o dinheiro vai sem retorno" com campanhas sem lead e os 20 termos com gasto e zero conversão do Google — e o texto fixo: "A conversão do Google hoje está subcontada (formulários da agência mal configurados); por isso os termos usam só os números do Google." e "Período por coorte: leads que entraram no período e o que viraram até hoje." Botão "Importar agora" só para admin.
- [ ] **Step 2:** card em Configurações → Integrações: configurado sim/não, customer id, última importação (status, quando, erro), botões "Testar conexão" e "Importar agora" (admin). Sem campo de segredo.
- [ ] **Step 3:** `cd frontend && npx tsc --noEmit` e `npm run guarda:visual -- src/pages/admin/GoogleAds.tsx src/components/admin/settings/GoogleAdsCard.tsx` limpos.
- [ ] **Step 4:** conferir no navegador: `node scripts/conferir-telas.mjs --porta 8116 --saida /tmp/claude-1000/ads-telas /google-ads /settings` (backend 8136 no Postgres local com dados semeados) — PNG claro e escuro, 1440 e 390 px; tela com dados e tela "não configurado".
- [ ] **Step 5:** commit `feat(ads): página Google Ads e card em Configurações`.

### Task 8: Script de produção e registro (coordenadora)

**Files:**
- Create: `~/marketinghs-google-ads-producao.sh` (fora do repo)
- Modify: `docs/CONTINUAR-AQUI.md`, `docs/frentes/README.md`

- [ ] **Step 1:** script que aplica a 040 (2×) e grava as 4 chaves de `~/marketinghs-google-ads.env` em `integration_secrets` lendo o arquivo sozinho (sem imprimir valor), via credencial de `~/marketinghs.env`.
- [ ] **Step 2:** registro no `CONTINUAR-AQUI.md`: o que o Erick roda (script + deploy de api, worker e sistema), e a conferência pós-deploy (gasto de 08–14/12 = R$ 1.040,69 na tela).
- [ ] **Step 3:** commit `docs: Google Ads pronto para produção`.
