"""O "como chegou" do contato — frente como-chegou, 15/12/2026.

Para a conversão mais recente do lead: uma frase da origem, a página de
entrada, o caminho de páginas até o formulário e o tempo até converter. As
conversões anteriores vêm só com a frase. Spec:
`docs/superpowers/specs/2026-12-15-como-chegou-design.md`.

Decisões:

- **A frase sai do canal gravado na conversão.** O canal é do último toque
  (`captura/canal.py`); o referrer só nomeia o buscador, a rede ou o site.
  `lead_conversions` não guarda referrer, então ele vem da trilha do
  visitante: o referrer externo mais recente até a conversão (é o que mais se
  parece com o último toque), senão o `referrer` do `primeiro_toque`.
  Referrer do próprio site (mesmo host da página) é descartado — navegar de
  uma página para outra não é "Link em outro site".
- **Canal `email`** (existe em `canal.py`, não na spec) tem a frase de
  "E-mail/campanha".
- **Sem canal** (conversão anterior ao 027, importação): se há UTM ou
  referrer, classifica com `canal_do_toque`; sem nada, "Origem não
  registrada" — dizer "Acesso direto" de um lead importado seria inventar.
- **Caminho:** as visitas do mesmo `visitor_id` com `criado_em <=
  converted_at`, em ordem. Passando de 30, ficam as **30 mais recentes**
  (são as que levaram à conversão) e o resto vira `paginas_omitidas`; a
  `entrada` continua sendo a primeira visita de todas.
- **Clique pago nunca sai:** o valor de `gclid`/`gbraid`/`wbraid`/`fbclid`
  não entra no dict — só `tecnico.tinha_gclid`, e as URLs devolvidas saem
  sem esses parâmetros.
"""

import re
from datetime import datetime
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from app.captura.canal import (BUSCADORES, FONTES_SOCIAIS, REDES_SOCIAIS, _buscador,
                               _casa_dominio, _host, canal_do_toque)

TETO_DO_CAMINHO = 30
TETO_DE_ANTERIORES = 20  # cada anterior custa até 5 queries (trilha + nome)
UTMS = ("utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content")
CLIQUE_DO_GOOGLE = frozenset({"gclid", "gbraid", "wbraid"})
PARAMETROS_DE_CLIQUE = CLIQUE_DO_GOOGLE | {"fbclid"}
# O nome do parâmetro de clique dentro de um valor ou do fragmento (`#gclid=`,
# `?r=...%3Fgclid%3D...`) — a revisão final achou os dois escapando.
_CLIQUE_EMBUTIDO = re.compile(r"(?i)(gclid|gbraid|wbraid|fbclid)(=|%3D)")

DIRETO = ("Acesso direto (digitou o endereço, favorito, ou link sem rastreio — "
          "WhatsApp, e-mail de fora)")
SEM_ORIGEM = "Origem não registrada"

# Só o nome bonito; as listas que decidem o que é buscador/rede são as de
# `canal.py`. Entrada sem nome aqui cai no domínio.
_NOME_BUSCADOR = {"google.": "Google", "bing.com": "Bing", "yahoo.": "Yahoo",
                  "duckduckgo.com": "DuckDuckGo", "ecosia.org": "Ecosia",
                  "yandex.": "Yandex", "baidu.com": "Baidu", "search.brave.com": "Brave"}
_NOME_REDE = {"facebook.com": "Facebook", "fb.com": "Facebook", "fb.me": "Facebook",
              "instagram.com": "Instagram", "linkedin.com": "LinkedIn", "lnkd.in": "LinkedIn",
              "t.co": "X (Twitter)", "twitter.com": "X (Twitter)", "x.com": "X (Twitter)",
              "youtube.com": "YouTube", "youtu.be": "YouTube", "tiktok.com": "TikTok",
              "pinterest.com": "Pinterest", "whatsapp.com": "WhatsApp", "wa.me": "WhatsApp",
              "threads.net": "Threads"}
_NOME_FONTE = {"facebook": "Facebook", "fb": "Facebook", "meta": "Facebook",
               "instagram": "Instagram", "ig": "Instagram", "linkedin": "LinkedIn",
               "twitter": "X (Twitter)", "x": "X (Twitter)", "youtube": "YouTube",
               "tiktok": "TikTok", "pinterest": "Pinterest", "whatsapp": "WhatsApp",
               "threads": "Threads"}
_NOME_ANUNCIANTE = {**_NOME_FONTE, "google": "Google", "bing": "Bing",
                    "microsoft": "Bing"}


def _limpo(valor) -> str | None:
    if valor is None:
        return None
    texto = str(valor).strip()
    return texto or None


def _sem_www(host: str) -> str:
    return host[4:] if host.startswith("www.") else host


def _casa_buscador(host: str, entrada: str) -> bool:
    # A mesma regra de `canal._buscador`, entrada por entrada.
    if entrada.endswith("."):
        return host.startswith(entrada) or ("." + entrada) in host
    return _casa_dominio(host, entrada)


def _nome_buscador(referrer: str | None) -> str | None:
    host = _host(referrer)
    if not host or not _buscador(host):
        return None
    for entrada in BUSCADORES:
        if _casa_buscador(host, entrada):
            return _NOME_BUSCADOR.get(entrada) or _sem_www(host)
    return _sem_www(host)


def _nome_rede(referrer: str | None, utm_source: str | None) -> str | None:
    host = _host(referrer)
    if host:
        for dominio in REDES_SOCIAIS:
            if _casa_dominio(host, dominio):
                return _NOME_REDE.get(dominio) or _sem_www(host)
    fonte = (utm_source or "").strip().lower()
    if fonte in FONTES_SOCIAIS:
        return _NOME_FONTE.get(fonte) or utm_source.strip()
    return None


def frase_da_origem(canal: str | None, *, referrer: str | None, utm_source: str | None,
                    utm_campaign: str | None, utm_term: str | None,
                    nome_campanha_ads: str | None, nome_campanha_email: str | None) -> str:
    """A frase da origem de um toque, em texto simples (o negrito da spec é
    da tela). `referrer` já deve vir sem o do próprio site."""
    referrer, utm_source = _limpo(referrer), _limpo(utm_source)
    utm_campaign, utm_term = _limpo(utm_campaign), _limpo(utm_term)
    canal = _limpo(canal)
    if canal is None:
        if not (referrer or utm_source or utm_campaign or utm_term):
            return SEM_ORIGEM
        canal = canal_do_toque(utm_source=utm_source, utm_medium=None, referrer=referrer,
                               gclid=None, fbclid=None, host_da_pagina=None)
        if canal == "direto" and (utm_campaign or utm_term):
            # UTM marcada de propósito não é acesso direto (régua de canal.py).
            canal = "campanha"

    if canal == "pago":
        # Sem `utm_source` é o gclid sozinho: Google. Fonte desconhecida não
        # vira "Google" — aparece como veio.
        anunciante = _NOME_ANUNCIANTE.get((utm_source or "google").lower())
        frase = f"Anúncio no {anunciante}" if anunciante else f"Anúncio — {utm_source}"
        campanha = _limpo(nome_campanha_ads) or utm_campaign
        if campanha:
            frase += f" — campanha {campanha}"
            if utm_term:
                frase += f", palavra {utm_term}"
        elif utm_term:
            frase += f" — palavra {utm_term}"
        return frase
    if canal == "organico":
        buscador = _nome_buscador(referrer)
        return f"Busca no {buscador}" if buscador else "Busca orgânica"
    if canal == "referencia":
        host = _host(referrer)
        return f"Link em outro site — {_sem_www(host)}" if host else "Link em outro site"
    if canal == "social":
        rede = _nome_rede(referrer, utm_source)
        return f"Rede social — {rede}" if rede else "Rede social"
    if canal in ("campanha", "email"):
        nome = _limpo(nome_campanha_email) or utm_campaign
        return f"E-mail/campanha — {nome}" if nome else "E-mail/campanha"
    if canal == "direto":
        return DIRETO
    return SEM_ORIGEM


# ── A montagem ───────────────────────────────────────────────────────────────

def _iso(valor: datetime | None) -> str | None:
    return valor.isoformat() if valor is not None else None


def _sem_clique(url: str | None) -> str | None:
    """A URL sem `gclid`/`gbraid`/`wbraid`/`fbclid` — o valor nunca sai."""
    if not url:
        return url
    try:
        partes = urlsplit(url)
        query = [(k, v) for k, v in parse_qsl(partes.query, keep_blank_values=True)
                 if k.lower() not in PARAMETROS_DE_CLIQUE and not _CLIQUE_EMBUTIDO.search(v)]
        fragmento = "" if _CLIQUE_EMBUTIDO.search(partes.fragment) else partes.fragment
        return urlunsplit(partes._replace(query=urlencode(query), fragment=fragmento))
    except ValueError:
        return None


def _tem_clique(url: str | None) -> bool:
    if not url:
        return False
    try:
        return any(k.lower() in CLIQUE_DO_GOOGLE and v
                   for k, v in parse_qsl(urlsplit(url).query))
    except ValueError:
        return False


def _host_base(url: str | None) -> str:
    return _sem_www(_host(url))


async def _trilha(conn, visitor_id: str | None, ate: datetime) -> dict:
    """Total, primeira visita e as 30 mais recentes até `ate`, em ordem."""
    if not visitor_id:
        return {"total": 0, "primeira": None, "ultimas": [], "tinha_clique": False}
    resumo = await conn.fetchrow(
        """SELECT count(*) AS total,
                  bool_or(coalesce(gclid, '') <> ''
                          OR coalesce(primeiro_toque->>'gclid', '') <> ''
                          OR coalesce(url, '') ~* '[?&](gclid|gbraid|wbraid)=')
                      AS tinha_clique
             FROM visitas WHERE visitor_id = $1 AND criado_em <= $2""",
        visitor_id, ate)
    primeira = await conn.fetchrow(
        """SELECT criado_em, url, path, page_slug, primeiro_toque->>'url' AS url_toque
             FROM visitas WHERE visitor_id = $1 AND criado_em <= $2
            ORDER BY criado_em, id LIMIT 1""",
        visitor_id, ate)
    ultimas = await conn.fetch(
        """SELECT criado_em, path, page_slug, titulo, url, referrer,
                  primeiro_toque->>'referrer' AS referrer_toque
             FROM visitas WHERE visitor_id = $1 AND criado_em <= $2
            ORDER BY criado_em DESC, id DESC LIMIT $3""",
        visitor_id, ate, TETO_DO_CAMINHO)
    return {"total": resumo["total"], "primeira": primeira,
            "ultimas": list(reversed(ultimas)), "tinha_clique": bool(resumo["tinha_clique"])}


def _referrer_externo(trilha: dict, pagina: str | None) -> str | None:
    """O referrer externo mais recente da trilha; senão o do `primeiro_toque`.
    Externo = host diferente do da página visitada e do da conversão."""
    proprio = _host_base(pagina)

    def externo(ref, url):
        host = _host_base(ref)
        return bool(host) and host != proprio and host != _host_base(url)

    for v in reversed(trilha["ultimas"]):
        if externo(v["referrer"], v["url"]):
            return v["referrer"]
    for v in reversed(trilha["ultimas"]):
        if externo(v["referrer_toque"], v["url"]):
            return v["referrer_toque"]
    return None


def _caminho_da_visita(v) -> str:
    if v["path"]:
        return v["path"]
    if v["page_slug"]:
        return "/" + v["page_slug"]
    return _sem_clique(v["url"]) or ""


async def _nome_ads(conn, campanha: str | None) -> str | None:
    if not campanha:
        return None
    return await conn.fetchval(
        "SELECT nome FROM ads_campanhas WHERE campaign_id = $1", campanha)


async def _nome_email(conn, campanha: str | None) -> str | None:
    if not campanha:
        return None
    return await conn.fetchval(
        """SELECT name FROM campaigns
            WHERE id::text = $1 OR lower(name) = lower($1)
            ORDER BY (id::text = $1) DESC LIMIT 1""",
        campanha)


async def _frase(conn, conv, referrer: str | None) -> str:
    canal = conv["canal"]
    if canal is None and (conv["utm_source"] or conv["utm_medium"] or referrer):
        canal = canal_do_toque(utm_source=conv["utm_source"], utm_medium=conv["utm_medium"],
                               referrer=referrer, gclid=None, fbclid=None,
                               host_da_pagina=_host(conv["page_url"]) or None)
    campanha = _limpo(conv["utm_campaign"])
    return frase_da_origem(
        canal, referrer=referrer, utm_source=conv["utm_source"], utm_campaign=campanha,
        utm_term=conv["utm_term"],
        nome_campanha_ads=await _nome_ads(conn, campanha) if canal == "pago" else None,
        nome_campanha_email=(await _nome_email(conn, campanha)
                             if canal in ("campanha", "email") else None))


def _formulario(conv) -> str | None:
    return conv["form_id"] or conv["page_slug"]


async def como_chegou(conn, lead_id: str) -> dict:
    """A origem do lead, conversão mais recente em detalhe. Lead sem conversão:
    `{"conversao": None, "anteriores": []}`. Só leitura; quem chama escolhe o
    papel da conexão."""
    conversoes = await conn.fetch(
        """SELECT converted_at, tipo, source, page_slug, form_id, visitor_id, page_url,
                  page_path, canal, utm_source, utm_medium, utm_campaign, utm_term,
                  utm_content
             FROM lead_conversions WHERE lead_id = $1::uuid
            ORDER BY converted_at DESC, id DESC""",
        lead_id)
    if not conversoes:
        return {"conversao": None, "anteriores": []}

    lead = await conn.fetchrow(
        f"SELECT {', '.join(UTMS)} FROM leads WHERE id = $1::uuid", lead_id)

    anteriores = []
    for conv in conversoes[1:1 + TETO_DE_ANTERIORES]:
        trilha = await _trilha(conn, conv["visitor_id"], conv["converted_at"])
        anteriores.append({
            "quando": _iso(conv["converted_at"]),
            "frase": await _frase(conn, conv, _referrer_externo(trilha, conv["page_url"])),
            "formulario": _formulario(conv)})

    conv = conversoes[0]
    trilha = await _trilha(conn, conv["visitor_id"], conv["converted_at"])
    referrer = _referrer_externo(trilha, conv["page_url"])
    primeira = trilha["primeira"]
    entrada = None
    segundos = None
    if primeira is not None:
        entrada = {"url": _sem_clique(primeira["url"] or primeira["url_toque"])
                   or _caminho_da_visita(primeira) or None,
                   "quando": _iso(primeira["criado_em"])}
        segundos = int((conv["converted_at"] - primeira["criado_em"]).total_seconds())

    pagina = _sem_clique(conv["page_url"]) or conv["page_path"] or (
        "/" + conv["page_slug"] if conv["page_slug"] else None)
    return {
        "conversao": {
            "quando": _iso(conv["converted_at"]),
            "frase": await _frase(conn, conv, referrer),
            "canal": conv["canal"],
            "formulario": _formulario(conv),
            "pagina_conversao": pagina,
            "entrada": entrada,
            "caminho": [{"quando": _iso(v["criado_em"]), "path": _caminho_da_visita(v),
                         "titulo": v["titulo"]} for v in trilha["ultimas"]],
            "paginas_omitidas": max(trilha["total"] - len(trilha["ultimas"]), 0),
            "segundos_ate_converter": segundos,
            "sem_trilha": not conv["visitor_id"] or trilha["total"] == 0,
            "tecnico": {
                "utm_conversao": {u: conv[u] for u in UTMS},
                "utm_lead": {u: (lead[u] if lead else None) for u in UTMS},
                "referrer": _sem_clique(referrer),
                "tinha_gclid": bool(trilha["tinha_clique"] or _tem_clique(conv["page_url"])),
                "form_id": conv["form_id"],
            },
        },
        "anteriores": anteriores,
    }
