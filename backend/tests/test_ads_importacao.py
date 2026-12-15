"""Google Ads, Task 3: importação idempotente e o agendamento do laço.

Grava no banco de verdade (a importação comita por desenho): as tabelas `ads_*`
são limpas antes e depois. Nunca chama o Google: cliente falso.
"""

from datetime import date, datetime, timedelta, timezone

import asyncio

import asyncpg
import pytest
import pytest_asyncio

import app.database as db
from app.ads import importacao
from app.ads.cliente import ErroAds
from app.config import settings

HOJE = date(2026, 12, 15)
TABELAS = ("ads_termos_diario", "ads_custo_diario", "ads_campanhas", "ads_importacoes")


async def _limpar():
    async with db.sessao(role="service_role") as c:
        for t in TABELAS:
            await c.execute(f"DELETE FROM {t}")


@pytest_asyncio.fixture
async def banco():
    await db.init_db()
    if db._pool is None:
        pytest.skip("sem DATABASE_URL")
    try:
        await _limpar()
    except asyncpg.exceptions.UndefinedTableError:
        await db.close_db()
        pytest.skip("migration 040 não aplicada neste banco")
    yield
    await _limpar()
    await db.close_db()


class Falso:
    def __init__(self, erro=None):
        self.gaqls, self.erro = [], erro

    async def consultar(self, gaql):
        self.gaqls.append(gaql)
        if self.erro:
            raise self.erro
        if "search_term_view" in gaql:
            return [
                {"campaign": {"id": "1"}, "searchTermView": {"searchTerm": "epi"},
                 "segments": {"date": "2026-12-14", "keyword": {"info": {"text": "epi"}}},
                 "metrics": {"costMicros": "500000", "clicks": "2", "conversions": 0.0}},
                {"campaign": {"id": "1"}, "searchTermView": {},
                 "segments": {"date": "2026-12-14"},
                 "metrics": {"costMicros": "100000", "clicks": "1"}},
            ]
        return [
            {"campaign": {"id": "1", "name": "A", "status": "ENABLED",
                          "advertisingChannelType": "SEARCH"},
             "segments": {"date": "2026-12-14"},
             "metrics": {"costMicros": "1500000", "clicks": "4", "impressions": "9",
                         "conversions": 1.0}},
            {"campaign": {"id": "1", "name": "A", "status": "ENABLED",
                          "advertisingChannelType": "SEARCH"},
             "segments": {"date": "2026-12-15"},
             "metrics": {"costMicros": "2500000", "clicks": "1", "impressions": "3"}},
        ]


async def _contagem():
    async with db.sessao(role="service_role") as c:
        return (await c.fetchval("SELECT count(*) FROM ads_custo_diario"),
                await c.fetchval("SELECT coalesce(sum(custo_micros),0) FROM ads_custo_diario"),
                await c.fetchval("SELECT count(*) FROM ads_termos_diario"))


async def test_primeira_importacao_janela_365_e_90(banco):
    f = Falso()
    r = await importacao.importar(cliente=f, hoje=HOJE)
    assert r["status"] == "ok" and r["linhas"] == 4 and r["erro"] is None
    camp = next(g for g in f.gaqls if "FROM campaign" in g)
    termos = next(g for g in f.gaqls if "search_term_view" in g)
    assert f"BETWEEN '{HOJE - timedelta(days=364)}' AND '{HOJE}'" in camp
    assert f"BETWEEN '{HOJE - timedelta(days=89)}' AND '{HOJE}'" in termos
    assert "metrics.cost_micros > 0" in termos
    assert r["de"] == HOJE - timedelta(days=364) and r["ate"] == HOJE
    u = await importacao.ultima_importacao()
    assert u["status"] == "ok" and u["linhas"] == 4 and u["ultima_ok_fim"] is not None
    assert u["origem"] == "agendada"


async def test_reimportacao_janela_30(banco):
    await importacao.importar(cliente=Falso(), hoje=HOJE)
    f = Falso()
    r = await importacao.importar(cliente=f, hoje=HOJE, origem="manual")
    assert all(f"BETWEEN '{HOJE - timedelta(days=29)}' AND '{HOJE}'" in g for g in f.gaqls)
    assert r["de"] == HOJE - timedelta(days=29)
    assert (await importacao.ultima_importacao())["origem"] == "manual"


async def test_upsert_duas_vezes_mesmos_numeros(banco):
    await importacao.importar(cliente=Falso(), hoje=HOJE)
    antes = await _contagem()
    await importacao.importar(cliente=Falso(), hoje=HOJE)
    assert await _contagem() == antes == (2, 4_000_000, 2)
    async with db.sessao(role="service_role") as c:
        termos = {r["termo"]: r for r in await c.fetch("SELECT * FROM ads_termos_diario")}
        assert set(termos) == {"epi", "(sem termo)"}
        assert termos["(sem termo)"]["palavra"] == ""
        assert await c.fetchval("SELECT count(*) FROM ads_campanhas") == 1


async def test_erro_registra_falhou_e_preserva_dados(banco):
    await importacao.importar(cliente=Falso(), hoje=HOJE)
    antes = await _contagem()
    r = await importacao.importar(
        cliente=Falso(ErroAds("permissão negada", 403)), hoje=HOJE)
    assert r["status"] == "falhou" and r["erro"] == "permissão negada"
    assert await _contagem() == antes
    u = await importacao.ultima_importacao()
    assert u["status"] == "falhou" and u["erro"] == "permissão negada"
    assert u["fim"] is not None and u["ultima_ok_fim"] is not None


async def test_excecao_qualquer_vira_falhou(banco):
    r = await importacao.importar(cliente=Falso(ValueError("x" * 900)), hoje=HOJE)
    assert r["status"] == "falhou" and len(r["erro"]) <= importacao.LIMITE_ERRO


async def test_sem_credencial_desligado(banco, monkeypatch):
    async def nada():
        return None
    monkeypatch.setattr(importacao, "ler_credenciais", nada)
    r = await importacao.importar(hoje=HOJE)
    assert r["status"] == "desligado"
    assert await importacao.ultima_importacao() is None


async def test_concorrente_ocupado(banco):
    outra = await asyncpg.connect(settings.DATABASE_URL)
    try:
        assert await outra.fetchval(
            "SELECT pg_try_advisory_lock(hashtext('ads_importacao'))")
        f = Falso()
        r = await importacao.importar(cliente=f, hoje=HOJE)
        assert r["status"] == "ocupado" and f.gaqls == []
        assert await importacao.ultima_importacao() is None
    finally:
        await outra.execute("SELECT pg_advisory_unlock(hashtext('ads_importacao'))")
        await outra.close()
    assert (await importacao.importar(cliente=Falso(), hoje=HOJE))["status"] == "ok"


# ── agendamento (puro) ───────────────────────────────────────────────────────

def _utc(*a):
    return datetime(*a, tzinfo=timezone.utc)


def test_deve_importar():
    # 06:00 de Brasília = 09:00 UTC (sem horário de verão desde 2019).
    ok = _utc(2026, 12, 14, 9, 5)
    assert importacao.deve_importar(_utc(2026, 12, 15), None)            # nunca rodou
    assert not importacao.deve_importar(_utc(2026, 12, 15, 8, 59), ok)    # antes do 06:00
    assert importacao.deve_importar(_utc(2026, 12, 15, 9, 0), ok)         # passou o 06:00
    assert not importacao.deve_importar(_utc(2026, 12, 15, 9, 30),
                                        _utc(2026, 12, 15, 9, 10))        # já rodou hoje
    assert importacao.deve_importar(_utc(2026, 12, 15, 8, 0),
                                    _utc(2026, 12, 14, 7, 0))             # >24 h na subida


def test_deve_importar_espera_depois_de_tentativa():
    agora = _utc(2026, 12, 15, 10)
    assert not importacao.deve_importar(agora, None, agora - timedelta(minutes=10))
    assert importacao.deve_importar(agora, None, agora - timedelta(hours=2))


async def test_laco_ads_sem_tabela_avisa_e_nao_morre(monkeypatch):
    """`UndefinedTableError` vira presença falsa da tabela, não exceção."""
    from app import worker
    monkeypatch.setattr(worker, "_ausentes", set())

    async def sem_tabela():
        worker._parar.set()  # uma passada só
        raise asyncpg.exceptions.UndefinedTableError("ads_importacoes")

    monkeypatch.setattr(importacao, "ultima_ok_fim", sem_tabela)
    worker._parar.clear()
    try:
        await worker._laco_ads()
    finally:
        worker._parar.clear()
    assert "tabela ads_* (040)" in worker._ausentes


async def test_laco_ads_excecao_em_importar_marca_tentativa(monkeypatch):
    """Exceção que escapa de `importar()` não vira consulta ao Google a cada passada."""
    from app import worker
    monkeypatch.setattr(worker, "_ausentes", set())
    chamadas = []

    async def sem_ok():
        return None

    async def explode(**kw):
        chamadas.append(1)
        if len(chamadas) >= 2:
            worker._parar.set()
        raise RuntimeError("boom")

    monkeypatch.setattr(importacao, "ultima_ok_fim", sem_ok)
    monkeypatch.setattr(importacao, "importar", explode)
    monkeypatch.setattr(worker, "ADS_INTERVALO", 0.01)
    worker._parar.clear()
    try:
        # sem a marca, a segunda passada chamaria importar de novo (chamadas == 2)
        await asyncio.wait_for(_duas_passadas(worker, chamadas), timeout=5)
    finally:
        worker._parar.clear()
    assert len(chamadas) == 1


async def _duas_passadas(worker, chamadas):
    tarefa = asyncio.create_task(worker._laco_ads())
    await asyncio.sleep(0.2)  # várias passadas de 10 ms
    worker._parar.set()
    await tarefa


async def test_reimportacao_apaga_o_que_o_google_nao_devolve(banco):
    await importacao.importar(cliente=Falso(), hoje=HOJE)
    async with db.sessao(role="service_role") as c:
        # fora da janela de 30 dias (e dentro da de 90): permanece
        await c.execute(
            "INSERT INTO ads_termos_diario (data, campaign_id, termo, custo_micros) "
            "VALUES ($1, '1', 'antigo', 7)", HOJE - timedelta(days=60))

    class SemTermos(Falso):
        async def consultar(self, gaql):
            return [] if "search_term_view" in gaql else await super().consultar(gaql)

    await importacao.importar(cliente=SemTermos(), hoje=HOJE)
    async with db.sessao(role="service_role") as c:
        termos = [r["termo"] for r in await c.fetch("SELECT termo FROM ads_termos_diario")]
    assert termos == ["antigo"]


async def test_sem_pool_devolve_falhou_sem_gravar(monkeypatch):
    monkeypatch.setattr(db, "_pool", None)
    r = await importacao.importar(cliente=Falso(), hoje=HOJE)
    assert r["status"] == "falhou" and r["erro"] == "banco indisponível"
