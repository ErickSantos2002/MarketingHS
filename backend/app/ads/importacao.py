"""Importação diária do Google Ads (só leitura) para as tabelas `ads_*` (040).

Idempotente: tudo é `INSERT ... ON CONFLICT DO UPDATE` pela chave natural, então
rodar duas vezes (ou reescrever o dia parcial de hoje) não duplica nada.

Ordem: busca TUDO no Google primeiro, depois grava. Se a busca falhar, nenhuma
linha de dado é tocada; a importação vira `falhou` com mensagem legível.

⚠️ A trava `pg_try_advisory_lock` é de SESSÃO: mora numa conexão dedicada,
segurada a importação inteira e solta no `finally` pela MESMA conexão. Duas
importações ao mesmo tempo (worker + disparo manual) não se pisam.

Janela (decisão): `ate` = hoje e `de` = hoje-29, isto é, 30 dias contando hoje
(o dado de hoje é parcial; reescrevê-lo no dia seguinte corrige). Na primeira
importação (nenhuma `ok` antes) campanhas pegam 365 dias e termos 90.
"""

import logging
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from app import database
from app.ads.cliente import ClienteAds, ErroAds, ler_credenciais
from app.database import sessao

logger = logging.getLogger("ads")

FUSO = ZoneInfo("America/Sao_Paulo")
HORA_DIARIA = 6            # 06:00 de Brasília
JANELA_NORMAL = 30         # dias, contando hoje
JANELA_CAMPANHAS_INICIAL = 365
JANELA_TERMOS_INICIAL = 90
SEM_TERMO = "(sem termo)"
CHAVE_TRAVA = "ads_importacao"
LIMITE_ERRO = 500

GAQL_CAMPANHAS = (
    "SELECT campaign.id, campaign.name, campaign.status, "
    "campaign.advertising_channel_type, segments.date, metrics.cost_micros, "
    "metrics.clicks, metrics.impressions, metrics.conversions "
    "FROM campaign WHERE segments.date BETWEEN '{de}' AND '{ate}'")
GAQL_TERMOS = (
    "SELECT campaign.id, search_term_view.search_term, "
    "segments.keyword.info.text, segments.date, metrics.cost_micros, "
    "metrics.clicks, metrics.conversions "
    "FROM search_term_view WHERE segments.date BETWEEN '{de}' AND '{ate}' "
    "AND metrics.cost_micros > 0")


# ── agendamento (puro, testável) ─────────────────────────────────────────────

def ultimo_horario_diario(agora: datetime) -> datetime:
    """O 06:00 de Brasília mais recente que `agora` (aware), em UTC."""
    local = agora.astimezone(FUSO)
    marca = local.replace(hour=HORA_DIARIA, minute=0, second=0, microsecond=0)
    if marca > local:
        marca -= timedelta(days=1)
    return marca.astimezone(timezone.utc)


def deve_importar(agora: datetime, ultima_ok: datetime | None,
                  ultima_tentativa: datetime | None = None,
                  espera_falha: timedelta = timedelta(hours=1)) -> bool:
    """Vence quando nunca houve `ok`, a última tem mais de 24 h (subida do
    worker) ou passou o 06:00 de Brasília depois dela. Depois de uma tentativa
    que não deu `ok`, espera `espera_falha` antes de tentar de novo."""
    if ultima_tentativa is not None and agora - ultima_tentativa < espera_falha:
        return False
    if ultima_ok is None:
        return True
    if agora - ultima_ok > timedelta(hours=24):
        return True
    return ultimo_horario_diario(agora) > ultima_ok


# ── leitura do estado ────────────────────────────────────────────────────────

async def ultima_importacao() -> dict | None:
    """A importação mais recente (qualquer status), ou `None`. Traz também
    `ultima_ok_fim`: o `fim` da última `ok` (ou `None`)."""
    async with sessao(role="service_role") as conn:
        r = await conn.fetchrow(
            "SELECT status, inicio, fim, erro, linhas, de, ate, origem "
            "FROM ads_importacoes ORDER BY inicio DESC, id DESC LIMIT 1")
        if r is None:
            return None
        ok = await conn.fetchval(
            "SELECT fim FROM ads_importacoes WHERE status = 'ok' "
            "ORDER BY fim DESC LIMIT 1")
    return {**dict(r), "ultima_ok_fim": ok}


async def ultima_ok_fim() -> datetime | None:
    async with sessao(role="service_role") as conn:
        return await conn.fetchval(
            "SELECT fim FROM ads_importacoes WHERE status = 'ok' "
            "ORDER BY fim DESC LIMIT 1")


# ── conversão das linhas do Google ───────────────────────────────────────────

def _inteiro(v) -> int:
    return int(v) if v not in (None, "") else 0


def _numero(v) -> float:
    return float(v) if v not in (None, "") else 0.0


def _custo_diario(linhas: list[dict]) -> tuple[dict, list[tuple]]:
    campanhas: dict[str, tuple] = {}
    soma: dict[tuple, list] = {}
    for r in linhas:
        c, s, m = r.get("campaign", {}), r.get("segments", {}), r.get("metrics", {})
        cid = str(c["id"])
        campanhas[cid] = (cid, c.get("name"), c.get("status"),
                          c.get("advertisingChannelType"))
        a = soma.setdefault((date.fromisoformat(s["date"]), cid), [0, 0, 0, 0.0])
        a[0] += _inteiro(m.get("costMicros"))
        a[1] += _inteiro(m.get("clicks"))
        a[2] += _inteiro(m.get("impressions"))
        a[3] += _numero(m.get("conversions"))
    return campanhas, [(d, cid, *v) for (d, cid), v in soma.items()]


def _termos(linhas: list[dict]) -> list[tuple]:
    soma: dict[tuple, list] = {}
    for r in linhas:
        s, m = r.get("segments", {}), r.get("metrics", {})
        termo = (r.get("searchTermView", {}).get("searchTerm") or "").strip() or SEM_TERMO
        palavra = (s.get("keyword", {}).get("info", {}).get("text") or "").strip()
        chave = (date.fromisoformat(s["date"]), str(r["campaign"]["id"]), termo, palavra)
        a = soma.setdefault(chave, [0, 0, 0.0])
        a[0] += _inteiro(m.get("costMicros"))
        a[1] += _inteiro(m.get("clicks"))
        a[2] += _numero(m.get("conversions"))
    return [(*k, *v) for k, v in soma.items()]


# ── gravação ─────────────────────────────────────────────────────────────────

async def _gravar(campanhas: dict, custos: list[tuple], termos: list[tuple],
                  janela_custos: tuple[date, date],
                  janela_termos: tuple[date, date]) -> None:
    # Uma transação por tabela: um erro numa não desfaz as outras já gravadas,
    # mas cada tabela é tudo-ou-nada.
    async with sessao(role="service_role") as conn:
        await conn.executemany(
            """INSERT INTO ads_campanhas (campaign_id, nome, status, tipo_canal)
               VALUES ($1, $2, $3, $4)
               ON CONFLICT (campaign_id) DO UPDATE SET nome = EXCLUDED.nome,
                 status = EXCLUDED.status, tipo_canal = EXCLUDED.tipo_canal,
                 atualizado_em = now()""", list(campanhas.values()))
    async with sessao(role="service_role") as conn:
        # Reescreve a janela de verdade: o que o Google deixou de devolver
        # some (a busca já terminou, então apagar aqui é seguro).
        await conn.execute(
            "DELETE FROM ads_custo_diario WHERE data BETWEEN $1 AND $2",
            *janela_custos)
        await conn.executemany(
            """INSERT INTO ads_custo_diario (data, campaign_id, custo_micros,
                 cliques, impressoes, conversoes_google)
               VALUES ($1, $2, $3, $4, $5, $6)
               ON CONFLICT (data, campaign_id) DO UPDATE SET
                 custo_micros = EXCLUDED.custo_micros, cliques = EXCLUDED.cliques,
                 impressoes = EXCLUDED.impressoes,
                 conversoes_google = EXCLUDED.conversoes_google""", custos)
    async with sessao(role="service_role") as conn:
        await conn.execute(
            "DELETE FROM ads_termos_diario WHERE data BETWEEN $1 AND $2",
            *janela_termos)
        await conn.executemany(
            """INSERT INTO ads_termos_diario (data, campaign_id, termo, palavra,
                 custo_micros, cliques, conversoes_google)
               VALUES ($1, $2, $3, $4, $5, $6, $7)
               ON CONFLICT (data, campaign_id, termo, palavra) DO UPDATE SET
                 custo_micros = EXCLUDED.custo_micros, cliques = EXCLUDED.cliques,
                 conversoes_google = EXCLUDED.conversoes_google""", termos)


def _mensagem_erro(e: Exception) -> str:
    texto = str(e) if isinstance(e, ErroAds) else f"{type(e).__name__}: {e}"
    return texto[:LIMITE_ERRO]


async def importar(*, cliente: ClienteAds | None = None, hoje: date | None = None,
                   origem: str = "agendada") -> dict:
    """Importa campanhas e termos. Nunca levanta: devolve o desfecho.

    `status`: "ok" | "falhou" | "desligado" (sem credencial; nada registrado) |
    "ocupado" (outra importação segura a trava; nada registrado)."""
    if cliente is None:
        cred = await ler_credenciais()
        if cred is None:
            return {"status": "desligado", "linhas": 0, "de": None, "ate": None,
                    "erro": None}
        cliente = ClienteAds(cred)

    if database._pool is None:
        return {"status": "falhou", "linhas": 0, "de": None, "ate": None,
                "erro": "banco indisponível"}
    async with database._pool.acquire() as trava:
        if not await trava.fetchval(
                "SELECT pg_try_advisory_lock(hashtext($1))", CHAVE_TRAVA):
            return {"status": "ocupado", "linhas": 0, "de": None, "ate": None,
                    "erro": None}
        try:
            return await _importar_travado(cliente, hoje, origem)
        finally:
            await trava.execute("SELECT pg_advisory_unlock(hashtext($1))", CHAVE_TRAVA)


async def _importar_travado(cliente, hoje: date | None, origem: str) -> dict:
    hoje = hoje or datetime.now(FUSO).date()
    primeira = await ultima_ok_fim() is None
    de_camp = hoje - timedelta(days=(JANELA_CAMPANHAS_INICIAL if primeira
                                     else JANELA_NORMAL) - 1)
    de_termos = hoje - timedelta(days=(JANELA_TERMOS_INICIAL if primeira
                                       else JANELA_NORMAL) - 1)

    async with sessao(role="service_role") as conn:
        id_ = await conn.fetchval(
            "INSERT INTO ads_importacoes (status, de, ate, origem) "
            "VALUES ('rodando', $1, $2, $3) RETURNING id", de_camp, hoje, origem)

    linhas, erro = 0, None
    try:
        brutas_c = await cliente.consultar(
            GAQL_CAMPANHAS.format(de=de_camp.isoformat(), ate=hoje.isoformat()))
        brutas_t = await cliente.consultar(
            GAQL_TERMOS.format(de=de_termos.isoformat(), ate=hoje.isoformat()))
        campanhas, custos = _custo_diario(brutas_c)
        termos = _termos(brutas_t)
        await _gravar(campanhas, custos, termos,
                      (de_camp, hoje), (de_termos, hoje))
        linhas = len(custos) + len(termos)
    except Exception as e:  # noqa: BLE001 — qualquer falha vira registro legível
        erro = _mensagem_erro(e)
        logger.warning("[ads] importação falhou: %s", erro)

    status = "falhou" if erro else "ok"
    async with sessao(role="service_role") as conn:
        await conn.execute(
            "UPDATE ads_importacoes SET status = $2, fim = now(), erro = $3, "
            "linhas = $4 WHERE id = $1", id_, status, erro, linhas)
    return {"status": status, "linhas": linhas, "de": de_camp, "ate": hoje,
            "erro": erro}
