"""Google Ads, Task 4: custo por lead, reunião e venda, e o desperdício.

Tudo semeado na transação SEMPRE revertida da fixture `conexao`. As datas
ficam em 2030 para não cruzar com dado de verdade (lead, custo) de nenhum
banco. As consultas rodam sob `authenticated`, com um admin criado na mesma
transação — painel zerado por RLS é o modo de falha que o CLAUDE.md avisa,
e só esse papel prova que o painel enxerga as linhas.
"""

from datetime import date, datetime, timedelta, timezone
from uuid import uuid4

import pytest

from app.ads import painel

BRT = timezone(timedelta(hours=-3))
DE, ATE = date(2030, 12, 8), date(2030, 12, 14)
NUMERICA = "23883284143"


def _quando(dia: int, hora: int = 10) -> datetime:
    return datetime(2030, 12, dia, hora, tzinfo=BRT)


async def _campanha(conn, campaign_id: str, nome: str):
    await conn.execute(
        "INSERT INTO ads_campanhas (campaign_id, nome, status) VALUES ($1, $2, 'ENABLED') "
        "ON CONFLICT (campaign_id) DO UPDATE SET nome = EXCLUDED.nome",
        campaign_id, nome)


async def _custo(conn, campaign_id: str, dia: int, reais: float, cliques: int = 0,
                 conversoes: float = 0):
    await conn.execute(
        "INSERT INTO ads_custo_diario (data, campaign_id, custo_micros, cliques, "
        "conversoes_google) VALUES ($1, $2, $3, $4, $5)",
        date(2030, 12, dia), campaign_id, round(reais * 1_000_000), cliques, conversoes)


async def _termo(conn, campaign_id: str, termo: str, reais: float, conversoes: float = 0,
                 palavra: str = "epi", dia: int = 10):
    await conn.execute(
        "INSERT INTO ads_termos_diario (data, campaign_id, termo, palavra, custo_micros, "
        "cliques, conversoes_google) VALUES ($1, $2, $3, $4, $5, 1, $6)",
        date(2030, 12, dia), campaign_id, termo, palavra, round(reais * 1_000_000),
        conversoes)


async def _lead_pago(conn, *, utm_campaign: str | None, quando: datetime | None = None,
                     utm_source: str | None = "google", page_url: str | None = None,
                     canal: str = "pago", status: str = "Lead") -> str:
    lead = await conn.fetchval(
        "INSERT INTO leads (email, tipo, status) VALUES ($1, 'teste', $2) RETURNING id::text",
        f"ads-painel-{uuid4().hex[:10]}@exemplo.invalid", status)
    await conn.execute(
        "INSERT INTO lead_conversions (lead_id, tipo, converted_at, canal, utm_source, "
        "utm_campaign, page_url) VALUES ($1::uuid, 'lead', $2, $3, $4, $5, $6)",
        lead, quando or _quando(10), canal, utm_source, utm_campaign, page_url)
    return lead


async def _evento(conn, lead: str, event_type: str, quando: datetime, metadata=None):
    await conn.execute(
        "INSERT INTO contact_events (lead_id, source_app, event_type, title, metadata, "
        "occurred_at) VALUES ($1::uuid, 'marketinghs', $2, 'teste ads', $3, $4)",
        lead, event_type, metadata or {}, quando)


async def _como_admin(conn, consulta, *args, **kw):
    """Roda a consulta sob `authenticated` com um admin desta transação."""
    uid = await conn.fetchval(
        "INSERT INTO auth.users (email, password_hash) VALUES ($1, 'x') RETURNING id::text",
        f"admin-ads-painel-{uuid4().hex[:10]}@exemplo.invalid")
    await conn.execute(
        "INSERT INTO public.user_roles (user_id, role) VALUES ($1::uuid, 'admin')", uid)
    await conn.execute("SELECT set_config('app.current_user_id', $1, true)", uid)
    await conn.execute("SET LOCAL ROLE authenticated")
    try:
        return await consulta(conn, *args, **kw)
    finally:
        await conn.execute("SET LOCAL ROLE service_role")
        await conn.execute("SELECT set_config('app.current_user_id', '', true)")


def _linha(resultado, campaign_id):
    achadas = [l for l in resultado["campanhas"] if l["campaign_id"] == campaign_id]
    assert len(achadas) == 1, resultado["campanhas"]
    return achadas[0]


async def test_custo_por_lead_por_campanha(conexao):
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    await _custo(conexao, NUMERICA, 9, 300.00, cliques=40, conversoes=1.5)
    await _custo(conexao, NUMERICA, 12, 236.61, cliques=20)
    await _custo(conexao, NUMERICA, 20, 999.00)  # fora do período
    await _lead_pago(conexao, utm_campaign=NUMERICA)
    # Sem utm_source, mas com gclid na URL: também é lead pago Google.
    await _lead_pago(conexao, utm_campaign=NUMERICA, utm_source=None,
                     page_url="https://x.invalid/lp?utm_campaign=1&gclid=abc")
    # Canal orgânico não conta, mesmo com utm de Google.
    await _lead_pago(conexao, utm_campaign=NUMERICA, canal="organico")

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    l = _linha(r, NUMERICA)
    assert l["nome"] == "Pesquisa EPI"
    assert l["gasto"] == pytest.approx(536.61)
    assert l["cliques"] == 60
    assert l["conversoes_google"] == pytest.approx(1.5)
    assert l["leads"] == 2
    assert l["custo_por_lead"] == pytest.approx(268.305)
    assert l["reunioes"] == 0 and l["custo_por_reuniao"] is None
    assert r["total"]["gasto"] == pytest.approx(536.61)
    assert r["total"]["leads"] == 2


async def test_coorte_reuniao_depois_do_periodo_conta(conexao):
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    await _custo(conexao, NUMERICA, 10, 100.0)
    a = await _lead_pago(conexao, utm_campaign=NUMERICA, quando=_quando(10))
    await _evento(conexao, a, "meeting_scheduled", _quando(20))
    # Agendamento pela landing: o form_submitted marcado com `agendamento`.
    b = await _lead_pago(conexao, utm_campaign=NUMERICA, quando=_quando(11))
    await _evento(conexao, b, "form_submitted", _quando(11), {"agendamento": True})
    # Venda por evento depois do período.
    c = await _lead_pago(conexao, utm_campaign=NUMERICA, quando=_quando(12))
    await _evento(conexao, c, "deal_won", _quando(28))
    # Venda por status.
    await _lead_pago(conexao, utm_campaign=NUMERICA, quando=_quando(13),
                     status="Venda realizada")
    # Conversão fora do período: não é desta coorte.
    d = await _lead_pago(conexao, utm_campaign=NUMERICA, quando=_quando(15))
    await _evento(conexao, d, "meeting_scheduled", _quando(16))

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    l = _linha(r, NUMERICA)
    assert l["leads"] == 4
    assert l["reunioes"] == 4  # a, b e as duas vendas
    assert l["vendas"] == 2
    assert l["custo_por_reuniao"] == pytest.approx(25.0)
    assert l["custo_por_venda"] == pytest.approx(50.0)


async def test_sem_campanha(conexao):
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    await _custo(conexao, NUMERICA, 10, 80.0)
    await _lead_pago(conexao, utm_campaign=NUMERICA)
    await _lead_pago(conexao, utm_campaign="99999999990")  # o Google não devolveu

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    assert r["sem_campanha"]["leads"] == 1
    assert r["sem_campanha"]["campaign_id"] is None
    assert r["sem_campanha"]["gasto"] == 0
    assert r["sem_campanha"]["custo_por_lead"] is None
    assert all(l["campaign_id"] is not None for l in r["campanhas"])
    assert r["total"]["leads"] == 2
    assert r["total"]["custo_por_lead"] == pytest.approx(40.0)


async def test_utm_campaign_vazio_cai_em_sem_campanha(conexao):
    await _lead_pago(conexao, utm_campaign=None)
    await _lead_pago(conexao, utm_campaign="  ")
    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    assert r["sem_campanha"]["leads"] == 2
    assert r["total"]["leads"] == 2


async def test_prova_site_fora(conexao):
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    p = await _lead_pago(conexao, utm_campaign="prova-site")
    await _evento(conexao, p, "meeting_scheduled", _quando(11))
    await _lead_pago(conexao, utm_campaign="Prova-Site")

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    assert r["total"]["leads"] == 0
    assert r["total"]["reunioes"] == 0
    assert r["sem_campanha"]["leads"] == 0
    assert r["campanhas"] == []


async def test_gasto_zero_custo_none(conexao):
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    lead = await _lead_pago(conexao, utm_campaign=NUMERICA, status="Venda realizada")
    await _evento(conexao, lead, "meeting_scheduled", _quando(11))

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    l = _linha(r, NUMERICA)
    assert l["gasto"] == 0 and l["leads"] == 1 and l["vendas"] == 1
    assert l["custo_por_lead"] is None
    assert l["custo_por_reuniao"] is None
    assert l["custo_por_venda"] is None
    assert r["total"]["custo_por_lead"] is None


async def test_desperdicio_campanha_sem_lead(conexao):
    await _campanha(conexao, "111", "Display amplo")
    await _campanha(conexao, "222", "Pesquisa boa")
    await _campanha(conexao, "333", "Remarketing caro")
    await _campanha(conexao, "444", "Pausada")
    await _custo(conexao, "111", 10, 50.0)
    await _custo(conexao, "222", 10, 500.0)
    await _custo(conexao, "333", 11, 120.0)
    await _custo(conexao, "444", 11, 0.0)
    await _lead_pago(conexao, utm_campaign="222")

    r = await _como_admin(conexao, painel.desperdicio, DE, ATE)
    assert [l["campaign_id"] for l in r["campanhas"]] == ["333", "111"]
    assert r["campanhas"][0]["nome"] == "Remarketing caro"
    assert r["campanhas"][0]["gasto"] == pytest.approx(120.0)
    assert r["campanhas"][0]["custo_por_lead"] is None

    # E a campanha com gasto e sem lead aparece no resumo (entra no total).
    resumo = await _como_admin(conexao, painel.resumo, DE, ATE)
    assert {l["campaign_id"] for l in resumo["campanhas"]} == {"111", "222", "333"}
    assert resumo["total"]["gasto"] == pytest.approx(670.0)
    assert resumo["total"]["custo_por_lead"] == pytest.approx(670.0)


async def test_desperdicio_termo_ordem_gasto(conexao):
    await _campanha(conexao, "111", "Pesquisa EPI")
    await _termo(conexao, "111", "luva barata", 10.0)
    await _termo(conexao, "111", "luva barata", 5.0, dia=11)  # soma: 15
    await _termo(conexao, "111", "bota gratis", 40.0, palavra="bota")
    await _termo(conexao, "111", "epi nr6", 90.0, conversoes=2)  # converteu: fora
    await _termo(conexao, "111", "capacete", 3.0, dia=20)  # fora do período
    await _termo(conexao, "111", "oculos", 1.0)

    r = await _como_admin(conexao, painel.desperdicio, DE, ATE)
    termos = r["termos"]
    assert [t["termo"] for t in termos] == ["bota gratis", "luva barata", "oculos"]
    assert termos[0] == {"termo": "bota gratis", "palavra": "bota", "campaign_id": "111",
                         "nome": "Pesquisa EPI", "gasto": pytest.approx(40.0),
                         "cliques": 1, "conversoes_google": 0}
    assert termos[1]["gasto"] == pytest.approx(15.0) and termos[1]["cliques"] == 2

    r = await _como_admin(conexao, painel.desperdicio, DE, ATE, limite=1)
    assert [t["termo"] for t in r["termos"]] == ["bota gratis"]


async def test_casamento_por_nome_quando_nao_numerico(conexao):
    await _campanha(conexao, "555", "Campanha EPI SP")
    await _custo(conexao, "555", 10, 30.0)
    await _lead_pago(conexao, utm_campaign="campanha epi sp")
    await _lead_pago(conexao, utm_campaign="Outra que não existe")

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    l = _linha(r, "555")
    assert l["leads"] == 1
    assert l["custo_por_lead"] == pytest.approx(30.0)
    assert r["sem_campanha"]["leads"] == 1
    assert r["total"]["leads"] == 2


async def test_lead_com_duas_conversoes_pagas_conta_uma_vez_na_primeira(conexao):
    outra = "99887766554"
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    await _campanha(conexao, outra, "Display")
    await _custo(conexao, NUMERICA, 9, 10.0)
    await _custo(conexao, outra, 9, 10.0)
    lead = await _lead_pago(conexao, utm_campaign=NUMERICA, quando=_quando(9))
    await conexao.execute(
        "INSERT INTO lead_conversions (lead_id, tipo, converted_at, canal, utm_source, "
        "utm_campaign) VALUES ($1::uuid, 'lead', $2, 'pago', 'google', $3)",
        lead, _quando(11), outra)

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    assert _linha(r, NUMERICA)["leads"] == 1
    assert _linha(r, outra)["leads"] == 0
    assert r["total"]["leads"] == 1


async def test_dois_meeting_scheduled_contam_uma_reuniao(conexao):
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    await _custo(conexao, NUMERICA, 10, 100.0)
    lead = await _lead_pago(conexao, utm_campaign=NUMERICA, quando=_quando(10))
    await _evento(conexao, lead, "meeting_scheduled", _quando(11))
    await _evento(conexao, lead, "meeting_scheduled", _quando(12))

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    assert _linha(r, NUMERICA)["reunioes"] == 1
    assert r["total"]["reunioes"] == 1


async def test_borda_do_periodo_em_brasilia(conexao):
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    await _custo(conexao, NUMERICA, 10, 100.0)
    dentro = await _lead_pago(conexao, utm_campaign=NUMERICA,
                              quando=datetime(2030, 12, 14, 23, 30, tzinfo=BRT))
    fora = await _lead_pago(conexao, utm_campaign=NUMERICA,
                            quando=datetime(2030, 12, 15, 0, 10, tzinfo=BRT))
    assert dentro != fora
    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    assert _linha(r, NUMERICA)["leads"] == 1


async def test_total_arredondado_e_campanha_so_com_conversao(conexao):
    outra = "99887766554"
    await _campanha(conexao, NUMERICA, "Pesquisa EPI")
    await _campanha(conexao, outra, "Display")
    for i in range(3):  # 0.1 + 0.2 + ... acumula erro de float
        await _custo(conexao, NUMERICA, 8 + i, 411.52)
    # sem gasto nem clique, só conversão do Google: precisa aparecer
    await _custo(conexao, outra, 9, 0, conversoes=2.0)

    r = await _como_admin(conexao, painel.resumo, DE, ATE)
    assert r["total"]["gasto"] == 1234.56
    assert _linha(r, outra)["conversoes_google"] == pytest.approx(2.0)
    assert r["total"]["conversoes_google"] == pytest.approx(2.0)
