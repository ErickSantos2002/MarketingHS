# "Como chegou" Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a ficha do contato mostra, para a conversão mais recente, como a pessoa chegou: frase da origem, página de entrada → formulário, caminho de páginas e tempo até converter.

**Architecture:** módulo `backend/app/origem/como_chegou.py` (montagem pura + consulta), rota `GET /contatos/{lead_id}/como-chegou` em `leitura_contatos.py`, componente `ComoChegou.tsx` que substitui a seção "Origem Atual".

**Tech Stack:** FastAPI + asyncpg, pytest; React + TanStack Query, tokens do Design System.

**Spec:** `docs/superpowers/specs/2026-12-15-como-chegou-design.md`

## Global Constraints

- Só leitura; sem migration.
- `admin_ou_leitura`; `sessao(role="authenticated", user_id=usuario.id)` (ver a exceção na spec).
- Nunca devolver o valor de `gclid`/`gbraid`/`wbraid`/`fbclid` — só booleano.
- Caminho: até **30** páginas; o resto vira `paginas_omitidas: int`.
- Frases exatamente como na spec, seção "O que fazer", item 1.
- Front: tokens; `npm run guarda:visual` limpo; claro/escuro, 1440 e 390 px.
- Frente: n **37** · Vite **8117** · backend **8137** · Postgres local **5457**.

## Review Focus

1. **Conversão sem `visitor_id`** (LP da agência, importação) — mostra a frase da origem e a linha "sem trilha", nunca seção vazia. → teste na Task 1.
2. **Lead sem nenhuma conversão** (importado) — a rota devolve `{"conversao": null}` e a tela diz "Sem conversão registrada"; não quebra. → Task 2.
3. **Visitante com centenas de visitas** (bot, volta diária) — só as visitas até o momento da conversão, teto 30. → Task 1.
4. **`utm_campaign` numérico que não está em `ads_campanhas`** — mostra o id, não "None". → Task 1.
5. **Referrer do próprio site** (`healthsafety.com.br` navegando para si) — não vira "Link em outro site"; usa o canal gravado. → Task 1.

---

### Task 1: Montagem da origem (backend)

**Files:**
- Create: `backend/app/origem/__init__.py`, `backend/app/origem/como_chegou.py`
- Test: `backend/tests/test_como_chegou.py`

**Interfaces:**
- Produces: `def frase_da_origem(canal: str | None, *, referrer: str | None, utm_source: str | None, utm_campaign: str | None, utm_term: str | None, nome_campanha_ads: str | None, nome_campanha_email: str | None) -> str` (pura) e `async def como_chegou(conn, lead_id: str) -> dict` → `{"conversao": {"quando": iso, "frase": str, "canal": str|None, "formulario": str|None, "pagina_conversao": str|None, "entrada": {"url": str|None, "quando": iso|None}|None, "caminho": [{"quando": iso, "path": str, "titulo": str|None}], "paginas_omitidas": int, "segundos_ate_converter": int|None, "sem_trilha": bool, "tecnico": {"utm_conversao": dict, "utm_lead": dict, "referrer": str|None, "tinha_gclid": bool, "form_id": str|None}} | None, "anteriores": [{"quando": iso, "frase": str, "formulario": str|None}]}`.

- [ ] **Step 1:** testes da função pura com cada frase da spec (pago com e sem nome do Ads; orgânico Google/Bing; referência com domínio; social; campanha com e sem nome de e-mail; direto) e testes no banco local para `como_chegou`: trilha de 3 visitas antes e 2 depois da conversão (só as 3), 35 visitas (30 + `paginas_omitidas == 5`), conversão sem visitante (`sem_trilha True`, `caminho == []`), lead sem conversão (`conversao is None`), `tinha_gclid` booleano e ausência do valor no JSON, id de campanha desconhecido.
- [ ] **Step 2:** `cd backend && DATABASE_URL=<local> ./.venv/bin/pytest tests/test_como_chegou.py -q` → FAIL.
- [ ] **Step 3:** implementar; buscador/rede pelas listas de `app/captura/canal.py`; nome de campanha de e-mail por `campaigns.id::text = utm_campaign` ou nome igual (sem diferenciar maiúscula).
- [ ] **Step 4:** → PASS.
- [ ] **Step 5:** commit `feat(origem): montagem do "como chegou" do contato`.

### Task 2: Rota

**Files:**
- Modify: `backend/app/routers/leitura_contatos.py` (só a rota nova, antes de `/{lead_id}/eventos`), `backend/tests/test_papel_leitura.py` (só acrescentar `("GET", "/contatos/{lead_id}/como-chegou")` ao inventário — confira o prefixo real do router)
- Test: `backend/tests/test_como_chegou_rota.py`

- [ ] **Step 1:** testes: leitura vê (200), anônimo 401, lead inexistente 404, lead sem conversão → `{"conversao": null, "anteriores": []}`.
- [ ] **Step 2:** → FAIL. **Step 3:** implementar. **Step 4:** → PASS.
- [ ] **Step 5:** commit `feat(origem): rota como-chegou na leitura de contatos`.

### Task 3: Tela

**Files:**
- Create: `frontend/src/components/admin/contacts/ComoChegou.tsx`
- Modify: `frontend/src/lib/leitura.ts` (só `comoChegou(leadId)` e o tipo), `frontend/src/components/admin/LeadDetailSheet.tsx` (troca a seção "Origem Atual" por `<Section icon={Globe} title="Como chegou"><ComoChegou leadId={lead.id} /></Section>` e a posiciona antes de "Histórico de Interações")
- Test: `frontend/scripts/como-chegou.test.mjs` (função pura `formatarDuracao(segundos)`: 2520 → "42 min", 90 → "1 min", 259200 → "3 dias", null → "—")

- [ ] **Step 1:** teste node → FAIL. **Step 2:** implementar `formatarDuracao` (arquivo puro sem alias `@/`) e o componente: frase em destaque; linha "Entrou em <página> · converteu em <formulário> · <duração>"; lista do caminho (hora + título ou path); aviso "sem trilha"; "ver conversões anteriores" e "ver detalhes técnicos" recolhidos; carregando e erro legíveis.
- [ ] **Step 3:** `npx tsc --noEmit`, teste node, `npm run guarda:visual -- src/components/admin/contacts/ComoChegou.tsx` limpos.
- [ ] **Step 4:** conferir no navegador local (`node scripts/conferir-telas.mjs`, dados semeados: um lead orgânico com trilha, um pago sem trilha) — claro/escuro, 1440/390.
- [ ] **Step 5:** commit `feat(origem): seção "Como chegou" na ficha`.
