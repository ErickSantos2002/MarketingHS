"""Google Ads, Task 4: as consultas do painel — custo por lead, reunião e venda,
e o desperdício (campanha que gasta sem lead, termo que gasta sem conversão).

Recebe a `conn` já dentro de `sessao(role="authenticated", user_id=...)` —
quem abre é a rota (Task 5). Tudo agregado no servidor, em SQL.

As definições (global.md da frente):

- **Lead pago Google**: conversão com `canal = 'pago'` e (`utm_source =
  'google'` ou gclid/gbraid/wbraid na `page_url`), de lead novo ou da base.
  `utm_campaign = 'prova-site'` é teste e fica de fora — a conversão inteira.
  Lead excluído (`deleted_at`) fica de fora: é o que o leitor já não vê
  (política `leitor_sem_excluidos`, 035), e assim admin e leitor veem o mesmo
  número.
- **Período = coorte**: o lead entra se a sua conversão paga caiu no período
  (datas inclusivas, dia de Brasília). A PRIMEIRA conversão paga dele no
  período define a campanha. Reunião e venda contam até hoje — evento a partir
  do início do período, ou status atual.
- **Casamento**: `utm_campaign` numérico ⇒ `campaign_id`; senão, pelo nome em
  `ads_campanhas`, sem diferenciar maiúscula. Sem casamento (inclusive
  `utm_campaign` vazio, ou id que o Google não devolveu) ⇒ "sem campanha",
  que entra no total — o lead não some.
- **Reunião**: `meeting_scheduled`/`scheduling_widget_booked`, ou o
  `form_submitted` marcado com `agendamento` (036: o gatilho grava `'true'`
  texto, a reconversão grava `true` boolean — `->>` dá `'true'` nos dois), ou
  status `MQL - Reunião agendada`/`Venda realizada`. **Venda**: status `Venda
  realizada` ou evento `deal_won`. Venda conta também como reunião (o funil
  não encolhe para cima).
- Custo em micros; reais = micros / 1.000.000. Custo por X é `None` quando X
  é zero OU o gasto é zero (Review Focus 5: a tela mostra "—", não "R$ 0,00").
"""

from datetime import date

_SQL_RESUMO = r"""
WITH periodo AS (
    SELECT ($1::date::timestamp AT TIME ZONE 'America/Sao_Paulo')       AS inicio,
           (($2::date + 1)::timestamp AT TIME ZONE 'America/Sao_Paulo') AS fim
),
conversao AS (
    -- A primeira conversão paga Google de cada lead no período.
    SELECT DISTINCT ON (lc.lead_id)
           lc.lead_id, btrim(coalesce(lc.utm_campaign, '')) AS utm
      FROM lead_conversions lc
      JOIN leads l ON l.id = lc.lead_id AND l.deleted_at IS NULL
     CROSS JOIN periodo p
     WHERE lc.canal = 'pago'
       AND (lower(btrim(coalesce(lc.utm_source, ''))) = 'google'
            OR coalesce(lc.page_url, '') ~* '[?&](gclid|gbraid|wbraid)=')
       AND lower(btrim(coalesce(lc.utm_campaign, ''))) <> 'prova-site'
       AND lc.converted_at >= p.inicio AND lc.converted_at < p.fim
     ORDER BY lc.lead_id, lc.converted_at, lc.id
),
casado AS (
    SELECT c.lead_id,
           CASE WHEN c.utm ~ '^[0-9]+$'
                THEN (SELECT a.campaign_id FROM ads_campanhas a
                       WHERE a.campaign_id = c.utm)
                WHEN c.utm <> ''
                THEN (SELECT min(a.campaign_id) FROM ads_campanhas a
                       WHERE lower(btrim(a.nome)) = lower(c.utm))
           END AS campaign_id
      FROM conversao c
),
desfecho AS (
    SELECT k.lead_id, k.campaign_id, v.venda,
           v.venda OR l.status = 'MQL - Reunião agendada' OR EXISTS (
               SELECT 1 FROM contact_events e
                WHERE e.lead_id = k.lead_id
                  AND e.occurred_at >= p.inicio
                  AND (e.event_type IN ('meeting_scheduled', 'scheduling_widget_booked')
                       OR (e.event_type = 'form_submitted'
                           AND e.metadata->>'agendamento' = 'true'))
           ) AS reuniao
      FROM casado k
      JOIN leads l ON l.id = k.lead_id
     CROSS JOIN periodo p
     CROSS JOIN LATERAL (
         SELECT l.status = 'Venda realizada' OR EXISTS (
                    SELECT 1 FROM contact_events e
                     WHERE e.lead_id = k.lead_id
                       AND e.event_type = 'deal_won'
                       AND e.occurred_at >= p.inicio) AS venda
     ) v
),
por_campanha AS (
    SELECT campaign_id,
           count(*)                            AS leads,
           count(*) FILTER (WHERE reuniao)     AS reunioes,
           count(*) FILTER (WHERE venda)       AS vendas
      FROM desfecho
     GROUP BY campaign_id
),
custo AS (
    SELECT campaign_id,
           sum(custo_micros)      AS micros,
           sum(cliques)           AS cliques,
           sum(conversoes_google) AS conversoes_google
      FROM ads_custo_diario
     WHERE data BETWEEN $1::date AND $2::date
     GROUP BY campaign_id
)
SELECT coalesce(c.campaign_id, pc.campaign_id)       AS campaign_id,
       a.nome,
       coalesce(c.micros, 0)::numeric / 1000000      AS gasto,
       coalesce(c.cliques, 0)::bigint                AS cliques,
       coalesce(c.conversoes_google, 0)              AS conversoes_google,
       coalesce(pc.leads, 0)                         AS leads,
       coalesce(pc.reunioes, 0)                      AS reunioes,
       coalesce(pc.vendas, 0)                        AS vendas
  FROM custo c
  FULL JOIN por_campanha pc ON pc.campaign_id = c.campaign_id
  LEFT JOIN ads_campanhas a ON a.campaign_id = coalesce(c.campaign_id, pc.campaign_id)
 WHERE coalesce(c.micros, 0) > 0 OR coalesce(c.cliques, 0) > 0
   OR coalesce(c.conversoes_google, 0) > 0
    OR coalesce(pc.leads, 0) > 0
"""

_SQL_TERMOS = r"""
SELECT t.termo, t.palavra, t.campaign_id, a.nome,
       sum(t.custo_micros)::numeric / 1000000 AS gasto,
       sum(t.cliques)::bigint                 AS cliques,
       sum(t.conversoes_google)               AS conversoes_google
  FROM ads_termos_diario t
  LEFT JOIN ads_campanhas a ON a.campaign_id = t.campaign_id
 WHERE t.data BETWEEN $1::date AND $2::date
 GROUP BY t.termo, t.palavra, t.campaign_id, a.nome
HAVING sum(t.conversoes_google) = 0 AND sum(t.custo_micros) > 0
 ORDER BY gasto DESC, t.termo, t.palavra, t.campaign_id
 LIMIT $3
"""


def _custo_por(gasto: float, quantidade: int) -> float | None:
    if not quantidade or not gasto:
        return None
    return gasto / quantidade


def _linha(campaign_id: str | None, nome: str, gasto: float, cliques: int,
           conversoes_google: float, leads: int, reunioes: int, vendas: int) -> dict:
    return {
        "campaign_id": campaign_id,
        "nome": nome,
        "gasto": gasto,
        "cliques": cliques,
        "conversoes_google": conversoes_google,
        "leads": leads,
        "reunioes": reunioes,
        "vendas": vendas,
        "custo_por_lead": _custo_por(gasto, leads),
        "custo_por_reuniao": _custo_por(gasto, reunioes),
        "custo_por_venda": _custo_por(gasto, vendas),
    }


def _somar(linhas: list[dict], campaign_id: str | None, nome: str) -> dict:
    return _linha(
        campaign_id, nome,
        round(sum(l["gasto"] for l in linhas), 2),
        sum(l["cliques"] for l in linhas),
        round(sum(l["conversoes_google"] for l in linhas), 2),
        sum(l["leads"] for l in linhas),
        sum(l["reunioes"] for l in linhas),
        sum(l["vendas"] for l in linhas))


async def resumo(conn, de: date, ate: date) -> dict:
    """`{"total", "campanhas", "sem_campanha"}` do período `de..ate` (inclusivo).

    `campanhas`: toda campanha com gasto/clique no período ou com lead da
    coorte, por gasto decrescente. `sem_campanha`: os leads pagos Google sem
    casamento (gasto 0). `total` = campanhas + sem_campanha.
    """
    registros = await conn.fetch(_SQL_RESUMO, de, ate)
    campanhas, sem = [], []
    for r in registros:
        linha = _linha(r["campaign_id"], r["nome"] or r["campaign_id"] or "Sem campanha",
                       float(r["gasto"]), int(r["cliques"]),
                       float(r["conversoes_google"]), int(r["leads"]),
                       int(r["reunioes"]), int(r["vendas"]))
        (campanhas if r["campaign_id"] is not None else sem).append(linha)
    campanhas.sort(key=lambda l: (-l["gasto"], -l["leads"], l["nome"]))
    sem_campanha = _somar(sem, None, "Sem campanha")
    return {
        "total": _somar(campanhas + [sem_campanha], None, "Total"),
        "campanhas": campanhas,
        "sem_campanha": sem_campanha,
    }


async def desperdicio(conn, de: date, ate: date, limite: int = 20) -> dict:
    """Campanhas com gasto e sem lead, e termos de busca com gasto e sem
    conversão no Google — os dois por gasto decrescente.

    `limite` vale para os termos (podem ser milhares); campanha com gasto e
    sem lead é lista curta e vai inteira — cortar ali esconderia gasto.
    """
    base = await resumo(conn, de, ate)
    campanhas = sorted(
        (l for l in base["campanhas"] if l["leads"] == 0 and l["gasto"] > 0),
        key=lambda l: -l["gasto"])
    termos = [
        {"termo": t["termo"], "palavra": t["palavra"], "campaign_id": t["campaign_id"],
         "nome": t["nome"] or t["campaign_id"], "gasto": float(t["gasto"]),
         "cliques": int(t["cliques"]), "conversoes_google": float(t["conversoes_google"])}
        for t in await conn.fetch(_SQL_TERMOS, de, ate, limite)
    ]
    return {"campanhas": campanhas, "termos": termos}
