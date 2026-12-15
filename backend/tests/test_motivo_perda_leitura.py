"""`motivo_perda` chega na lista e na ficha de contatos (frente motivo-perda, Task 3).

O que passa pelo `cliente` é COMITADO: a fixture semeia com `service_role` e
apaga no fim.
"""

import uuid

import pytest
import pytest_asyncio

from app import database as db


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def base(cliente):
    s = {}
    async with db.sessao(role="service_role") as conn:
        s["perdido"] = str(await conn.fetchval(
            """INSERT INTO leads (email, tipo, status, motivo_perda)
               VALUES ($1, 'teste', 'Negócio perdido', 'Lead fora do ICP') RETURNING id""",
            f"sonda-motivo-{uuid.uuid4().hex[:10]}@exemplo.invalid"))
    try:
        yield s
    finally:
        from limpeza import apagar_leads
        async with db.sessao(role="service_role") as conn:
            await apagar_leads(conn, [s["perdido"]])


@pytest.mark.asyncio
async def test_ficha_traz_o_motivo(cliente, token_admin, base):
    resp = await cliente.get(f"/contatos/{base['perdido']}", headers=_h(token_admin))
    assert resp.status_code == 200, resp.text
    assert resp.json()["lead"]["motivo_perda"] == "Lead fora do ICP"


@pytest.mark.asyncio
async def test_lista_traz_o_motivo(cliente, token_admin, base):
    achado = None
    pagina = 0
    while achado is None:
        resp = await cliente.get(f"/contatos?pagina={pagina}&tamanho=1000",
                                 headers=_h(token_admin))
        assert resp.status_code == 200, resp.text
        corpo = resp.json()
        achado = next((i for i in corpo["itens"] if i["id"] == base["perdido"]), None)
        if not corpo["tem_mais"]:
            break
        pagina += 1
    assert achado is not None
    assert achado["motivo_perda"] == "Lead fora do ICP"
