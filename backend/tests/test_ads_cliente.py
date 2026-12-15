"""Cliente só-leitura do Google Ads — sem rede e sem banco."""

import inspect
import json
from urllib.parse import parse_qs

import httpx
import pytest

from app.ads import cliente as mod
from app.ads.cliente import ClienteAds, Credenciais, ErroAds, ler_credenciais, reais

CRED = Credenciais("cid", "csecret", "rtoken-xyz", "1234567890")


def montar(rotas, contagem):
    def tratar(req: httpx.Request) -> httpx.Response:
        contagem.append(str(req.url))
        return rotas(req)
    return httpx.AsyncClient(transport=httpx.MockTransport(tratar))


async def test_consultar_pagina():
    chamadas = []

    def rotas(req):
        if "oauth2" in req.url.host:
            corpo = parse_qs(req.content.decode())
            assert corpo["grant_type"] == ["refresh_token"]
            return httpx.Response(200, json={"access_token": "AT1", "expires_in": 3600})
        assert req.headers["authorization"] == "Bearer AT1"
        corpo = json.loads(req.content)
        if "pageToken" not in corpo:
            return httpx.Response(200, json={"results": [{"a": 1}], "nextPageToken": "p2"})
        assert corpo["pageToken"] == "p2"
        return httpx.Response(200, json={"results": [{"a": 2}]})

    http = montar(rotas, chamadas)
    r = await ClienteAds(CRED, http).consultar("SELECT 1")
    assert r == [{"a": 1}, {"a": 2}]
    assert sum("oauth2" in c for c in chamadas) == 1
    assert all("/v26/customers/1234567890/googleAds:search" in c
               for c in chamadas if "oauth2" not in c)


async def test_renova_token_expirado():
    chamadas = []
    n = {"t": 0}

    def rotas(req):
        if "oauth2" in req.url.host:
            n["t"] += 1
            return httpx.Response(200, json={"access_token": f"AT{n['t']}", "expires_in": 30})
        return httpx.Response(200, json={"results": []})

    c = ClienteAds(CRED, montar(rotas, chamadas))
    await c.consultar("q")
    await c.consultar("q")  # expires_in 30 < 60: já nasce vencido
    assert n["t"] == 2


async def test_erro_google_vira_ErroAds():
    def rotas(req):
        if "oauth2" in req.url.host:
            return httpx.Response(200, json={"access_token": "SEGREDO-AT", "expires_in": 3600})
        return httpx.Response(403, json={"error": {"message": "sem permissao na conta"}})

    with pytest.raises(ErroAds) as e:
        await ClienteAds(CRED, montar(rotas, [])).consultar("q")
    assert e.value.status == 403
    assert "sem permissao na conta" in str(e.value)
    for segredo in ("SEGREDO-AT", "rtoken-xyz", "csecret"):
        assert segredo not in str(e.value)


async def test_erro_no_token_nao_vaza_segredo():
    def rotas(req):
        return httpx.Response(400, json={"error": "invalid_grant",
                                         "error_description": "Token revogado"})

    with pytest.raises(ErroAds) as e:
        await ClienteAds(CRED, montar(rotas, [])).consultar("q")
    assert e.value.status == 400
    for segredo in ("rtoken-xyz", "csecret"):
        assert segredo not in str(e.value)


async def test_credenciais_incompletas_dao_none(monkeypatch):
    valores = {"GOOGLE_ADS_CLIENT_ID": "a", "GOOGLE_ADS_CLIENT_SECRET": "b",
               "GOOGLE_ADS_REFRESH_TOKEN": "c", "GOOGLE_ADS_CUSTOMER_ID": "123-456-7890"}

    async def falso(nome):
        return valores.get(nome)

    monkeypatch.setattr(mod, "ler_segredo", falso)
    cred = await ler_credenciais()
    assert cred == Credenciais("a", "b", "c", "1234567890")
    valores["GOOGLE_ADS_REFRESH_TOKEN"] = ""
    assert await ler_credenciais() is None
    del valores["GOOGLE_ADS_CLIENT_ID"]
    assert await ler_credenciais() is None


def test_reais():
    assert reais(1040690000) == 1040.69
    assert reais("2500000") == 2.5
    assert reais(None) == 0.0


def test_so_leitura():
    fonte = inspect.getsource(mod).lower()
    assert "mutate" not in fonte and "upload" not in fonte
    publicos = [n for n, _ in inspect.getmembers(ClienteAds, inspect.isfunction)
                if not n.startswith("_")]
    assert publicos == ["consultar"]
