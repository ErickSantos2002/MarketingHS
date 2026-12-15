"""Google Ads, Task 5: as rotas /ads (estado, resumo, desperdício, importar, testar).

Nunca chama o Google: credencial e cliente são falsos. Grava `ads_importacoes`
de verdade (service_role) e limpa antes e depois.
"""

from datetime import datetime, timedelta, timezone

import asyncpg
import pytest
import pytest_asyncio

import app.database as db
from app.ads import cliente as cliente_ads
from app.ads import importacao

SEGREDOS = ("id-secreto-xyz", "segredo-secreto-xyz", "refresh-secreto-xyz")
CRED = cliente_ads.Credenciais(SEGREDOS[0], SEGREDOS[1], SEGREDOS[2], "3953469770")


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def _limpar():
    async with db.sessao(role="service_role") as c:
        await c.execute("DELETE FROM ads_importacoes")


@pytest_asyncio.fixture
async def banco(cliente):
    try:
        await _limpar()
    except asyncpg.exceptions.UndefinedTableError:
        pytest.skip("migration 040 não aplicada neste banco")
    yield
    await _limpar()


@pytest_asyncio.fixture
async def token_leitura():
    from conftest import _apagar_usuario_de_teste, _criar_usuario_de_teste
    await db.init_db()
    if db._pool is None:
        pytest.skip("sem DATABASE_URL")
    uid, token = await _criar_usuario_de_teste("usuario-teste-8c", "leitura")
    try:
        yield token
    finally:
        await _apagar_usuario_de_teste(uid)


@pytest.fixture
def configurado(monkeypatch):
    async def _cred():
        return CRED
    monkeypatch.setattr(cliente_ads, "ler_credenciais", _cred)


@pytest.fixture
def desligado(monkeypatch):
    async def _cred():
        return None
    monkeypatch.setattr(cliente_ads, "ler_credenciais", _cred)


async def _semear_importacao(status="ok", horas_atras=1):
    fim = datetime.now(timezone.utc) - timedelta(hours=horas_atras)
    async with db.sessao(role="service_role") as c:
        await c.execute(
            "INSERT INTO ads_importacoes (inicio, fim, status, linhas, de, ate, origem) "
            "VALUES ($1, $1, $2, 7, current_date - 3, current_date - 1, 'agendada')",
            fim, status)


@pytest.mark.asyncio
async def test_leitura_ve_resumo(cliente, banco, configurado, token_leitura):
    r = await cliente.get("/ads/resumo", headers=_h(token_leitura))
    assert r.status_code == 200, r.text
    corpo = r.json()
    assert {"total", "campanhas", "sem_campanha", "estado", "de", "ate"} <= set(corpo)
    assert corpo["estado"]["configurado"] is True
    for rota in ("/ads/estado", "/ads/desperdicio"):
        assert (await cliente.get(rota, headers=_h(token_leitura))).status_code == 200


@pytest.mark.asyncio
async def test_leitura_nao_importa(cliente, banco, token_leitura):
    for rota in ("/ads/importar", "/ads/testar"):
        r = await cliente.post(rota, headers=_h(token_leitura))
        assert r.status_code == 403, rota


@pytest.mark.asyncio
async def test_anonimo_401(cliente):
    for metodo, rota in (("GET", "/ads/estado"), ("GET", "/ads/resumo"),
                         ("GET", "/ads/desperdicio"), ("POST", "/ads/importar"),
                         ("POST", "/ads/testar")):
        r = await cliente.request(metodo, rota)
        assert r.status_code == 401, rota


@pytest.mark.asyncio
async def test_estado_desligado(cliente, banco, desligado, token_admin):
    r = await cliente.get("/ads/resumo", headers=_h(token_admin))
    assert r.status_code == 200, r.text
    estado = r.json()["estado"]
    assert estado == {"configurado": False, "customer_id": None, "ultima": None,
                      "atrasado": False, "ultima_ok_fim": None}
    # com histórico, o último registro aparece mesmo sem credencial
    await _semear_importacao()
    estado = (await cliente.get("/ads/estado", headers=_h(token_admin))).json()
    assert estado["configurado"] is False and estado["ultima"]["status"] == "ok"
    assert estado["atrasado"] is False  # sem credencial não se cobra atraso


@pytest.mark.asyncio
async def test_estado_atrasado(cliente, banco, configurado, token_admin):
    h = _h(token_admin)
    # nunca importou: atrasado
    e = (await cliente.get("/ads/estado", headers=h)).json()
    assert e["configurado"] is True and e["customer_id"] == "3953469770"
    assert e["ultima"] is None and e["atrasado"] is True
    # ok há 1 h: em dia
    await _semear_importacao("ok", horas_atras=1)
    assert (await cliente.get("/ads/estado", headers=h)).json()["atrasado"] is False
    # ok há 50 h, depois uma falha recente: segue atrasado, última é a falha
    await _limpar()
    await _semear_importacao("ok", horas_atras=50)
    await _semear_importacao("falhou", horas_atras=1)
    e = (await cliente.get("/ads/estado", headers=h)).json()
    assert e["atrasado"] is True and e["ultima"]["status"] == "falhou"
    assert e["ultima_ok_fim"] is not None  # o fim da ok antiga, não o da falha


@pytest.mark.asyncio
async def test_intervalo_invalido_422(cliente, banco, configurado, token_admin):
    h = _h(token_admin)
    for rota in ("/ads/resumo", "/ads/desperdicio"):
        r = await cliente.get(f"{rota}?de=2026-12-10&ate=2026-12-01", headers=h)
        assert r.status_code == 422, rota
        r = await cliente.get(f"{rota}?de=2025-01-01&ate=2026-12-01", headers=h)
        assert r.status_code == 422, rota
    r = await cliente.get("/ads/resumo?de=2026-01-01&ate=2026-12-01", headers=h)
    assert r.status_code == 200


@pytest.mark.asyncio
async def test_importar_ocupado_409(cliente, banco, token_admin, monkeypatch):
    chamadas = []

    async def _ocupado(**kw):
        chamadas.append(kw)
        return {"status": "ocupado", "linhas": 0, "de": None, "ate": None, "erro": None}

    monkeypatch.setattr(importacao, "importar", _ocupado)
    r = await cliente.post("/ads/importar", headers=_h(token_admin))
    assert r.status_code == 409
    assert chamadas == [{"origem": "manual"}]


@pytest.mark.asyncio
async def test_importar_ok_e_testar(cliente, banco, token_admin, monkeypatch, desligado):
    h = _h(token_admin)

    async def _ok(**kw):
        from datetime import date
        return {"status": "ok", "linhas": 3, "de": date(2026, 12, 1),
                "ate": date(2026, 12, 14), "erro": None}

    monkeypatch.setattr(importacao, "importar", _ok)
    r = await cliente.post("/ads/importar", headers=h)
    assert r.status_code == 200 and r.json()["de"] == "2026-12-01"

    # testar sem credencial
    r = await cliente.post("/ads/testar", headers=h)
    assert r.json() == {"ok": False, "erro": "Google Ads não configurado", "campanhas": 0}

    async def _cred():
        return CRED

    class Falso:
        def __init__(self, cred):
            pass

        async def consultar(self, gaql):
            assert gaql == "SELECT campaign.id FROM campaign"
            return [{"campaign": {"id": "1"}}, {"campaign": {"id": "2"}}]

    class Quebrado(Falso):
        async def consultar(self, gaql):
            raise cliente_ads.ErroAds("credencial recusada")

    monkeypatch.setattr(cliente_ads, "ler_credenciais", _cred)
    monkeypatch.setattr(cliente_ads, "ClienteAds", Falso)
    assert (await cliente.post("/ads/testar", headers=h)).json() == {
        "ok": True, "erro": None, "campanhas": 2}
    monkeypatch.setattr(cliente_ads, "ClienteAds", Quebrado)
    assert (await cliente.post("/ads/testar", headers=h)).json() == {
        "ok": False, "erro": "credencial recusada", "campanhas": 0}

    class Malformado(Falso):
        async def consultar(self, gaql):
            raise KeyError("access_token")

    monkeypatch.setattr(cliente_ads, "ClienteAds", Malformado)
    r = await cliente.post("/ads/testar", headers=h)
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["ok"] is False and corpo["campanhas"] == 0
    assert "KeyError" in corpo["erro"]


@pytest.mark.asyncio
async def test_nenhuma_rota_devolve_segredo(cliente, banco, configurado, token_admin,
                                            monkeypatch):
    h = _h(token_admin)
    await _semear_importacao()
    corpos = [(await cliente.get(r, headers=h)).text
              for r in ("/ads/estado", "/ads/resumo", "/ads/desperdicio")]
    corpos.append((await cliente.post("/ads/testar", headers=h)).text)
    for corpo in corpos:
        for s in SEGREDOS:
            assert s not in corpo
