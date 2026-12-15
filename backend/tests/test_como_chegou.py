"""O "como chegou" do contato (frente como-chegou, Task 1).

A função pura `frase_da_origem` é testada frase por frase da spec
(`docs/superpowers/specs/2026-12-15-como-chegou-design.md`, item 1); a
montagem `como_chegou` é testada no banco, dentro da transação revertida da
fixture `conexao` — nada fica para trás.
"""

import json
import uuid
from datetime import datetime, timedelta, timezone

from app.origem.como_chegou import _sem_clique, como_chegou, frase_da_origem

DIRETO = ("Acesso direto (digitou o endereço, favorito, ou link sem rastreio — "
          "WhatsApp, e-mail de fora)")


def _frase(canal, **kw):
    base = dict(referrer=None, utm_source=None, utm_campaign=None, utm_term=None,
                nome_campanha_ads=None, nome_campanha_email=None)
    base.update(kw)
    return frase_da_origem(canal, **base)


# ── A frase, pura ────────────────────────────────────────────────────────────

def test_pago_com_nome_do_ads_e_palavra():
    assert _frase("pago", utm_source="google", utm_campaign="123",
                  utm_term="bafometro", nome_campanha_ads="Pesquisa Bafômetro") == \
        "Anúncio no Google — campanha Pesquisa Bafômetro, palavra bafometro"


def test_pago_sem_nome_do_ads_mostra_o_id():
    assert _frase("pago", utm_campaign="987654", utm_term="etilometro") == \
        "Anúncio no Google — campanha 987654, palavra etilometro"


def test_pago_sem_campanha_nem_palavra():
    assert _frase("pago") == "Anúncio no Google"


def test_organico_google_e_bing():
    assert _frase("organico", referrer="https://www.google.com.br/") == "Busca no Google"
    assert _frase("organico", referrer="https://www.bing.com/search?q=x") == "Busca no Bing"
    assert _frase("organico", referrer="https://duckduckgo.com/") == "Busca no DuckDuckGo"


def test_organico_sem_referrer_nao_inventa_buscador():
    assert _frase("organico") == "Busca orgânica"


def test_referencia_com_dominio():
    assert _frase("referencia", referrer="https://www.parceiro.com.br/artigo") == \
        "Link em outro site — parceiro.com.br"


def test_social_pelo_referrer_e_pela_fonte():
    assert _frase("social", referrer="https://l.instagram.com/") == "Rede social — Instagram"
    assert _frase("social", utm_source="linkedin") == "Rede social — LinkedIn"
    assert _frase("social", referrer="https://lnkd.in/abc") == "Rede social — LinkedIn"


def test_campanha_com_e_sem_nome_de_email():
    assert _frase("campanha", utm_campaign="abc-uuid", nome_campanha_email="Newsletter Dez") == \
        "E-mail/campanha — Newsletter Dez"
    assert _frase("campanha", utm_campaign="black-friday") == "E-mail/campanha — black-friday"
    assert _frase("email", utm_campaign="news") == "E-mail/campanha — news"


def test_direto():
    assert _frase("direto") == DIRETO


def test_sem_canal_sem_dado():
    assert _frase(None) == "Origem não registrada"


def test_sem_canal_com_dado_classifica():
    assert _frase(None, referrer="https://www.google.com/") == "Busca no Google"


# ── A montagem, no banco ─────────────────────────────────────────────────────

T0 = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)


async def _lead(conn, **utm):
    email = f"sonda-como-chegou-{uuid.uuid4().hex[:10]}@exemplo.invalid"
    return str(await conn.fetchval(
        """INSERT INTO leads (email, tipo, utm_source, utm_medium, utm_campaign)
           VALUES ($1, 'teste', $2, $3, $4) RETURNING id""",
        email, utm.get("utm_source"), utm.get("utm_medium"), utm.get("utm_campaign")))


async def _conversao(conn, lead_id, quando, *, visitor_id=None, canal=None,
                     page_url=None, form_id=None, **utm):
    await conn.execute(
        """INSERT INTO lead_conversions (lead_id, converted_at, tipo, visitor_id, canal,
                                         page_url, page_path, form_id, utm_source,
                                         utm_medium, utm_campaign, utm_term)
           VALUES ($1::uuid, $2, 'teste', $3, $4, $5, '/contato', $6, $7, $8, $9, $10)""",
        lead_id, quando, visitor_id, canal, page_url, form_id,
        utm.get("utm_source"), utm.get("utm_medium"), utm.get("utm_campaign"),
        utm.get("utm_term"))


async def _visita(conn, visitor_id, quando, path, *, referrer=None, gclid=None,
                  canal="direto", url=None, titulo=None):
    await conn.execute(
        """INSERT INTO visitas (visitor_id, criado_em, page_slug, path, titulo, url,
                                referrer, gclid, canal)
           VALUES ($1, $2, 'sonda-como-chegou', $3, $4, $5, $6, $7, $8)""",
        visitor_id, quando, path, titulo,
        url or f"https://healthsafety.com.br{path}", referrer, gclid, canal)


def _vid():
    return f"vid-como-chegou-{uuid.uuid4().hex[:12]}"


async def test_trilha_so_ate_a_conversao(conexao):
    vid = _vid()
    lead = await _lead(conexao)
    await _visita(conexao, vid, T0, "/", referrer="https://www.google.com.br/",
                  canal="organico", titulo="Início")
    await _visita(conexao, vid, T0 + timedelta(minutes=5), "/produtos", titulo="Produtos")
    await _visita(conexao, vid, T0 + timedelta(minutes=10), "/contato", titulo="Contato")
    await _conversao(conexao, lead, T0 + timedelta(minutes=12), visitor_id=vid,
                     canal="organico", page_url="https://healthsafety.com.br/contato",
                     form_id="form-contato")
    await _visita(conexao, vid, T0 + timedelta(minutes=20), "/obrigado")
    await _visita(conexao, vid, T0 + timedelta(days=1), "/blog")

    r = await como_chegou(conexao, lead)
    c = r["conversao"]
    assert c["frase"] == "Busca no Google"
    assert [p["path"] for p in c["caminho"]] == ["/", "/produtos", "/contato"]
    assert c["caminho"][0]["titulo"] == "Início"
    assert c["paginas_omitidas"] == 0
    assert c["sem_trilha"] is False
    assert c["segundos_ate_converter"] == 12 * 60
    assert c["entrada"]["url"] == "https://healthsafety.com.br/"
    assert c["entrada"]["quando"] == T0.isoformat()
    assert c["formulario"] == "form-contato"
    assert c["quando"] == (T0 + timedelta(minutes=12)).isoformat()
    assert r["anteriores"] == []
    json.dumps(r)  # serializável


async def test_trinta_paginas_e_o_resto_omitido(conexao):
    vid = _vid()
    lead = await _lead(conexao)
    for i in range(35):
        await _visita(conexao, vid, T0 + timedelta(minutes=i), f"/p{i}")
    await _conversao(conexao, lead, T0 + timedelta(hours=2), visitor_id=vid, canal="direto")

    c = (await como_chegou(conexao, lead))["conversao"]
    assert len(c["caminho"]) == 30
    assert c["paginas_omitidas"] == 5
    # as 30 mais recentes antes da conversão, em ordem
    assert c["caminho"][0]["path"] == "/p5"
    assert c["caminho"][-1]["path"] == "/p34"
    # a entrada continua sendo a primeira de todas
    assert c["entrada"]["url"].endswith("/p0")
    assert c["segundos_ate_converter"] == 2 * 3600


async def test_conversao_sem_visitante(conexao):
    lead = await _lead(conexao)
    await _conversao(conexao, lead, T0, canal="pago", utm_source="google",
                     utm_campaign="555", utm_term="bafometro")
    c = (await como_chegou(conexao, lead))["conversao"]
    assert c["sem_trilha"] is True
    assert c["caminho"] == []
    assert c["entrada"] is None
    assert c["segundos_ate_converter"] is None
    assert c["frase"].startswith("Anúncio no Google — campanha ")


async def test_lead_sem_conversao(conexao):
    lead = await _lead(conexao)
    assert await como_chegou(conexao, lead) == {"conversao": None, "anteriores": []}


async def test_gclid_booleano_e_valor_ausente(conexao):
    vid = _vid()
    valor = "GCLIDsonda" + uuid.uuid4().hex
    lead = await _lead(conexao)
    await _visita(conexao, vid, T0, "/", gclid=valor, canal="pago",
                  url=f"https://healthsafety.com.br/?gclid={valor}")
    await _conversao(conexao, lead, T0 + timedelta(minutes=1), visitor_id=vid, canal="pago",
                     page_url=f"https://healthsafety.com.br/contato?gclid={valor}&x=1")
    r = await como_chegou(conexao, lead)
    assert r["conversao"]["tecnico"]["tinha_gclid"] is True
    assert valor not in json.dumps(r)


async def test_campanha_desconhecida_mostra_o_id(conexao):
    lead = await _lead(conexao)
    await _conversao(conexao, lead, T0, canal="pago", utm_campaign="99999999999")
    c = (await como_chegou(conexao, lead))["conversao"]
    assert c["frase"] == "Anúncio no Google — campanha 99999999999"
    assert "None" not in c["frase"]


async def test_campanha_conhecida_no_ads(conexao):
    lead = await _lead(conexao)
    await conexao.execute(
        "INSERT INTO ads_campanhas (campaign_id, nome) VALUES ('sonda-777', 'Sonda Ads')")
    await _conversao(conexao, lead, T0, canal="pago", utm_campaign="sonda-777",
                     utm_term="etilometro")
    c = (await como_chegou(conexao, lead))["conversao"]
    assert c["frase"] == "Anúncio no Google — campanha Sonda Ads, palavra etilometro"


async def test_nome_da_campanha_de_email(conexao):
    lead = await _lead(conexao)
    await conexao.execute(
        "INSERT INTO campaigns (name, channel) VALUES ('Sonda Newsletter', 'email')")
    await _conversao(conexao, lead, T0, canal="email", utm_medium="email",
                     utm_campaign="sonda newsletter")
    c = (await como_chegou(conexao, lead))["conversao"]
    assert c["frase"] == "E-mail/campanha — Sonda Newsletter"


async def test_referrer_do_proprio_site_usa_o_canal(conexao):
    vid = _vid()
    lead = await _lead(conexao)
    await _visita(conexao, vid, T0, "/", canal="direto")
    await _visita(conexao, vid, T0 + timedelta(minutes=1), "/contato",
                  referrer="https://healthsafety.com.br/", canal="direto")
    await _conversao(conexao, lead, T0 + timedelta(minutes=2), visitor_id=vid,
                     canal="direto", page_url="https://healthsafety.com.br/contato")
    c = (await como_chegou(conexao, lead))["conversao"]
    assert c["frase"] == DIRETO
    assert c["tecnico"]["referrer"] is None


async def test_so_a_mais_recente_e_as_anteriores(conexao):
    lead = await _lead(conexao, utm_source="google", utm_medium="cpc")
    await _conversao(conexao, lead, T0, canal="pago", utm_campaign="111", form_id="f-a")
    await _conversao(conexao, lead, T0 + timedelta(days=3), canal="direto", form_id="f-b")
    r = await como_chegou(conexao, lead)
    assert r["conversao"]["formulario"] == "f-b"
    assert r["conversao"]["frase"] == DIRETO
    assert r["conversao"]["tecnico"]["utm_lead"]["utm_source"] == "google"
    assert r["anteriores"] == [{"quando": T0.isoformat(),
                                "frase": "Anúncio no Google — campanha 111",
                                "formulario": "f-a"}]


# ── Correções da revisão final ───────────────────────────────────────────────

def test_pago_com_fonte_desconhecida_nao_inventa_o_google():
    assert _frase("pago", utm_source="rdstation", utm_campaign="x") == \
        "Anúncio — rdstation — campanha x"


def test_sem_canal_so_com_campanha_e_campanha_nao_direto():
    assert _frase(None, utm_campaign="black-friday") == "E-mail/campanha — black-friday"


def test_sem_clique_limpa_o_fragmento():
    assert "SEGREDO" not in _sem_clique("https://a.com/x#gclid=SEGREDO")
    assert "SEGREDO" not in _sem_clique("https://a.com/x?r=%3Fgclid%3DSEGREDO")
    assert _sem_clique("https://a.com/x?utm_source=g#topo") == "https://a.com/x?utm_source=g#topo"
