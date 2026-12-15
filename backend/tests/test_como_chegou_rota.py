"""A rota `GET /contatos/{lead_id}/como-chegou` (frente como-chegou, Task 2).

O que passa pelo `cliente` é COMITADO: a fixture `base` semeia com
`service_role` e apaga tudo no fim (visitas, conversões, leads).

O teste que importa é `test_leitura_ve_o_caminho`: `visitas` tem política só
de admin (`has_role(auth.uid(), 'admin')`), e o leitor só passa nela porque a
`sessao()` dele é READ ONLY (migration 034). Se isso quebrar, a trilha vem
vazia SEM erro — o "zero linhas" que parece "visitante sem rastro".
"""

import uuid
from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio

from app import database as db

T0 = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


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


@pytest_asyncio.fixture
async def base(cliente):
    """Dois leads comitados: um com conversão rastreada (3 visitas antes),
    outro sem conversão nenhuma."""
    vid = f"vid-como-chegou-rota-{uuid.uuid4().hex[:12]}"
    s = {"vid": vid}
    async with db.sessao(role="service_role") as conn:
        for chave in ("com", "sem"):
            s[chave] = str(await conn.fetchval(
                "INSERT INTO leads (email, tipo) VALUES ($1, 'teste') RETURNING id",
                f"sonda-como-chegou-rota-{uuid.uuid4().hex[:10]}@exemplo.invalid"))
        for i, path in enumerate(["/", "/produtos", "/contato"]):
            await conn.execute(
                """INSERT INTO visitas (visitor_id, criado_em, page_slug, path, url,
                                        referrer, canal)
                   VALUES ($1, $2, 'sonda-como-chegou', $3, $4, $5, 'organico')""",
                vid, T0 + timedelta(minutes=5 * i), path,
                f"https://healthsafety.com.br{path}",
                "https://www.google.com.br/" if i == 0 else None)
        await conn.execute(
            """INSERT INTO lead_conversions (lead_id, converted_at, tipo, visitor_id,
                                             canal, page_url, page_path, form_id)
               VALUES ($1::uuid, $2, 'teste', $3, 'organico',
                       'https://healthsafety.com.br/contato', '/contato', 'form-contato')""",
            s["com"], T0 + timedelta(minutes=12), vid)
    try:
        yield s
    finally:
        from limpeza import apagar_leads, apagar_visitas
        async with db.sessao(role="service_role") as conn:
            await apagar_visitas(conn, [vid])
            await conn.execute(
                "DELETE FROM lead_conversions WHERE lead_id = ANY($1::uuid[])",
                [s["com"], s["sem"]])
            await apagar_leads(conn, [s["com"], s["sem"]])


@pytest.mark.asyncio
async def test_leitura_ve_o_caminho(cliente, token_leitura, base):
    resp = await cliente.get(f"/contatos/{base['com']}/como-chegou",
                             headers=_h(token_leitura))
    assert resp.status_code == 200, resp.text
    c = resp.json()["conversao"]
    assert c["frase"] == "Busca no Google"
    assert c["sem_trilha"] is False
    assert [p["path"] for p in c["caminho"]] == ["/", "/produtos", "/contato"]


@pytest.mark.asyncio
async def test_admin_ve_o_mesmo(cliente, token_admin, token_leitura, base):
    caminho = f"/contatos/{base['com']}/como-chegou"
    a = await cliente.get(caminho, headers=_h(token_admin))
    lt = await cliente.get(caminho, headers=_h(token_leitura))
    assert a.status_code == 200, a.text
    assert a.json() == lt.json()


@pytest.mark.asyncio
async def test_lead_sem_conversao(cliente, token_leitura, base):
    resp = await cliente.get(f"/contatos/{base['sem']}/como-chegou",
                             headers=_h(token_leitura))
    assert resp.status_code == 200, resp.text
    assert resp.json() == {"conversao": None, "anteriores": []}


@pytest.mark.asyncio
async def test_lead_inexistente_404(cliente, token_leitura):
    resp = await cliente.get(f"/contatos/{uuid.uuid4()}/como-chegou",
                             headers=_h(token_leitura))
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_anonimo_401(cliente):
    resp = await cliente.get(f"/contatos/{uuid.uuid4()}/como-chegou")
    assert resp.status_code == 401
