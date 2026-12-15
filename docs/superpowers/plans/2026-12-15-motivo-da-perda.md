# Motivo da perda ao lado de "Negócio perdido" — design curto + plano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development. Steps use checkbox (`- [ ]`) syntax.

**Pedido (Nicholson, 15/12; aprovado pelo Erick):** onde aparece "Negócio
perdido", mostrar o motivo: **"Negócio perdido · Lead fora do ICP"**.

**Fatos (medidos 15/12):** 42 contatos em "Negócio perdido", todos pelo
`deal_lost` do GrowthHS. O GrowthHS guarda `cards.loss_reason` (texto, até
200; ex.: "Lead fora do ICP", "Sem interesse ou sem timing"), mas o webhook
(`send_webhook`) **não** leva o campo, e `mark_card_lost` grava o motivo
**depois** de `move_card` disparar a automação (síncrona): no momento do
webhook o motivo ainda está vazio. `GET /api/v1/cards/{id}` devolve
`loss_reason`. O `Cliente` daqui já tem `ler_card(card_id)`.

**Abordagens:** (A, escolhida) buscar o motivo depois, pelo `ler_card`, numa
fila com atraso; (B) pedir ao GrowthHS para incluir e reordenar — outro
repositório, depende deles; (C) só na ficha, consultando ao abrir — lento e
não serve para a lista.

**Goal:** guardar `leads.motivo_perda` buscando o card ~2 min depois do
`deal_lost`, recuperar os 42 existentes, e mostrar o motivo na etiqueta.

**Spec:** este documento.

## Global Constraints

- Migration **041**, reaplicável, sem `CREATE EXTENSION`: `ALTER TABLE leads ADD COLUMN IF NOT EXISTS motivo_perda text`; tabela `public.motivos_perda_pendentes(lead_id uuid PRIMARY KEY, card_id bigint NOT NULL, ambiente text NOT NULL, buscar_em timestamptz NOT NULL, tentativas int NOT NULL DEFAULT 0, ultimo_erro text)` com RLS ligado e acesso só de `service_role`; a 041 **semeia** a fila com os leads hoje em "Negócio perdido" que têm card conhecido (mesma fonte que `volta.lead_do_card` usa: `crm_handoffs` entregue / `ecosystem_identities`), `buscar_em = now()`, `ON CONFLICT DO NOTHING`.
- Atraso: `buscar_em = now() + 2 min` no `deal_lost`. Repetir até **6** tentativas com recuo (2, 5, 15, 60, 180 min); motivo vazio no card conta como tentativa (o vendedor pode demorar). Esgotou: apaga da fila, loga, `motivo_perda` fica NULL.
- O `deal_lost` grava a pendência **na mesma transação** de `retorno.aplicar_evento` (só quando o evento é `deal_lost` e há card id). Repetido: `ON CONFLICT (lead_id) DO UPDATE` com o card e `buscar_em` novos.
- Ao gravar o motivo: `UPDATE leads SET motivo_perda = <texto cortado em 200>`, e um `contact_events` `crm_loss_reason` (`source_app='growthhs'`, título "Motivo da perda: <texto>") para o histórico.
- Ambiente: só lê o card se o ambiente da pendência for o **ativo** hoje (mesma regra da volta); senão descarta.
- Só leitura no GrowthHS (`ler_card`). Testes com `GrowthHSFalso` (já existe nos testes) — nunca o GrowthHS real.
- A etiqueta mostra o motivo **só** quando `status == 'Negócio perdido'`; contato reaberto não mostra (o valor fica no banco e no histórico).
- Lista e ficha recebem `motivo_perda` nas respostas de leitura existentes.
- Front: tokens; motivo longo cortado na lista com `title` (tooltip) com o texto inteiro; `guarda:visual` limpo.
- Frente n **38** · Vite **8118** · backend **8138** · Postgres local **5458**.

## Review Focus

1. **Motivo ainda vazio na 1ª leitura** (vendedor não escolheu) — tenta de novo, não grava vazio. → Task 2.
2. **Card de outro ambiente / GrowthHS fora do ar / 404** — não derruba o laço; tentativa conta, erro guardado. → Task 2.
3. **Contato reaberto depois de perdido** — etiqueta sem motivo. → Task 3.
4. **Motivo com mais de 200 caracteres ou quebra de linha** — cortado e numa linha. → Task 2.
5. **Dois `deal_lost` seguidos do mesmo lead** — uma pendência, card mais novo. → Task 1.

---

### Task 1: Migration 041 + pendência no `deal_lost`

**Files:** Create `backend/migrations/041_motivo_perda.sql`, `backend/app/crm/motivo_perda.py`; Modify `backend/app/crm/retorno.py` (só a chamada de enfileirar no `deal_lost`); Test `backend/tests/test_motivo_perda.py`.

**Interfaces — Produces:** `async def enfileirar(conn, lead_id: str, card_id: int, ambiente: str) -> None`; `def limpar_motivo(texto: str | None) -> str | None` (trim, uma linha, 200 chars, vazio → None).

- [ ] testes: `test_041_reaplica`, `test_semeia_perdidos_com_card` (lead perdido com `crm_handoffs` entregue → 1 pendência), `test_deal_lost_enfileira_na_transacao`, `test_deal_lost_repetido_uma_pendencia`, `test_outros_eventos_nao_enfileiram`, `test_limpar_motivo` (vazio/None → None; `"a\nb"` → `"a b"`; 250 chars → 200).
- [ ] FAIL → implementar → PASS → commit `feat(crm): pendência do motivo da perda (041)`.

### Task 2: Laço do worker que busca o motivo

**Files:** Modify `backend/app/crm/motivo_perda.py` (`async def rodar(*, cliente_factory=None, agora=None) -> dict`), `backend/app/worker.py` (só `_laco_motivos_perda` no molde de `_laco_avisos`, intervalo 60 s, `UndefinedTableError` → presença "Aplique a migration 041."); Test `backend/tests/test_motivo_perda.py`.

- [ ] testes com `GrowthHSFalso`: `test_grava_motivo_e_evento`, `test_motivo_vazio_reagenda` (tentativas+1, `buscar_em` pelo recuo), `test_esgota_apos_6`, `test_404_ou_erro_reagenda_com_erro`, `test_ambiente_inativo_descarta`, `test_ainda_nao_venceu_nao_le`, `test_motivo_longo_cortado`. `FOR UPDATE SKIP LOCKED` na reivindicação.
- [ ] FAIL → implementar → PASS → commit `feat(crm): worker busca o motivo da perda no GrowthHS`.

### Task 3: Mostrar o motivo

**Files:** Modify `backend/app/routers/leitura_contatos.py` (só incluir `motivo_perda` nas colunas/modelos da lista e do detalhe), `frontend/src/components/admin/contacts/StatusBadge.tsx` (prop opcional `motivo?: string | null`), os pontos que renderizam o `StatusBadge` de **contato** com o dado disponível (`ContactsTable.tsx`, `DetailSections.tsx`/ficha), e o tipo do contato em `frontend/src/lib/leitura.ts` (só o campo); Test `backend/tests/test_motivo_perda_leitura.py`, `frontend/scripts/status-motivo.test.mjs` (função pura `rotuloDoStatus(status, motivo)`: perdido+motivo → "Negócio perdido · X"; perdido sem motivo → "Negócio perdido"; outro status com motivo → o status sozinho).

- [ ] testes → FAIL → implementar → PASS.
- [ ] `npx tsc --noEmit`, node, `guarda:visual` nos arquivos tocados; conferir no navegador local (lista e ficha; claro/escuro; 1440/390).
- [ ] commit `feat(contatos): motivo da perda ao lado de "Negócio perdido"`.
