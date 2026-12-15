"""Pendência do motivo da perda (frente motivo-perda, 15/12/2026) — Task 1.

Mesmo molde da `test_migracao_036.py`: o de TEXTO lê a migration sem banco; os
de BANCO rodam na transação revertida da fixture `conexao` e PULAM enquanto a
041 não estiver aplicada.

⚠️ A reaplicação DE VERDADE (o arquivo duas vezes) não cabe aqui: o
`marketinghs_app` não tem DDL. Foi provada com `psql -v ON_ERROR_STOP=1 -f`
duas vezes no Postgres local (relatório da Task 1). Aqui a semeadura — o único
trecho com efeito sobre dado — roda duas vezes e tem de dar o mesmo resultado.
"""

import contextlib
import pathlib
import re
from datetime import datetime, timezone

import httpx
import pytest

from app.crm import growthhs, motivo_perda, retorno
from app.crm.growthhs import Config
from growthhs_falso import GrowthHSFalso, LISTA_DE_ENTRADA

ARQUIVO = (pathlib.Path(__file__).resolve().parent.parent
           / "migrations" / "041_motivo_perda.sql")


def _sql_sem_comentarios() -> str:
    return re.sub(r"--[^\n]*", "", ARQUIVO.read_text(encoding="utf-8"))


# ── Texto da migration (sem banco) ───────────────────────────────────────────

def test_041_reaplica():
    sql = _sql_sem_comentarios()
    assert "CREATE EXTENSION" not in sql
    assert not re.search(r"CREATE TABLE (?!IF NOT EXISTS)", sql)
    assert not re.search(r"CREATE (UNIQUE )?INDEX (?!IF NOT EXISTS)", sql)
    assert not re.search(r"ADD COLUMN (?!IF NOT EXISTS)", sql)
    assert not re.search(r"CREATE POLICY", sql)
    assert "ENABLE ROW LEVEL SECURITY" in sql
    assert "TO service_role" in sql
    assert "ON CONFLICT (lead_id) DO NOTHING" in sql
    for nome in ("uniq_campaign_sends_email_campaign_lead",
                 "uniq_campaign_sends_journey_node", "uniq_journey_runs_open"):
        assert nome not in sql


def test_limpar_motivo():
    assert motivo_perda.limpar_motivo(None) is None
    assert motivo_perda.limpar_motivo("") is None
    assert motivo_perda.limpar_motivo("  \n\t ") is None
    assert motivo_perda.limpar_motivo("  Lead fora do ICP  ") == "Lead fora do ICP"
    assert motivo_perda.limpar_motivo("a\nb") == "a b"
    assert motivo_perda.limpar_motivo("a\r\n\r\n  b\tc") == "a b c"
    longo = motivo_perda.limpar_motivo("x" * 250)
    assert longo == "x" * 200


# ── Banco (transação revertida) ──────────────────────────────────────────────

async def _exigir_041(conexao):
    if await conexao.fetchval("SELECT to_regclass('public.motivos_perda_pendentes')") is None:
        pytest.skip("migration 041 ainda não aplicada neste banco")


async def _lead(conexao, email, status="Negócio perdido"):
    return str(await conexao.fetchval(
        "INSERT INTO leads (email, tipo, status) VALUES ($1, 'teste', $2) RETURNING id",
        email, status))


async def _handoff(conexao, lead_id, card_id, ambiente="producao", status="entregue",
                   ha_min=0):
    await conexao.execute(
        """INSERT INTO crm_handoffs (lead_id, origem, status, card_id, ambiente, criado_em)
           VALUES ($1::uuid, 'manual', $2, $3, $4, now() - make_interval(mins => $5))""",
        lead_id, status, card_id, ambiente, ha_min)


async def _pendencias(conexao, lead_id):
    return await conexao.fetch(
        "SELECT * FROM motivos_perda_pendentes WHERE lead_id = $1::uuid", lead_id)


async def _semear(conexao):
    sql = ARQUIVO.read_text(encoding="utf-8")
    await conexao.execute(sql[sql.index("INSERT INTO public.motivos_perda_pendentes"):])


async def test_semeia_perdidos_com_card(conexao):
    await _exigir_041(conexao)
    com_card = await _lead(conexao, "perdido-041@exemplo.invalid")
    await _handoff(conexao, com_card, 111, ha_min=10)
    await _handoff(conexao, com_card, 222)  # o mais recente vale
    sem_card = await _lead(conexao, "perdido-sem-card-041@exemplo.invalid")
    nao_entregue = await _lead(conexao, "perdido-pendente-041@exemplo.invalid")
    await _handoff(conexao, nao_entregue, 333, status="pendente")
    reaberto = await _lead(conexao, "reaberto-041@exemplo.invalid", status="MQL - Reunião agendada")
    await _handoff(conexao, reaberto, 444)
    via_identidade = await _lead(conexao, "identidade-041@exemplo.invalid")
    await conexao.execute(
        """INSERT INTO ecosystem_identities (dndash_lead_id, growthhs_card_id, growthhs_ambiente)
           VALUES ($1::uuid, 555, 'homologacao')""", via_identidade)

    await _semear(conexao)
    await _semear(conexao)  # reaplicada: o mesmo resultado

    linhas = await _pendencias(conexao, com_card)
    assert len(linhas) == 1
    assert linhas[0]["card_id"] == 222 and linhas[0]["ambiente"] == "producao"
    assert linhas[0]["tentativas"] == 0
    assert await _pendencias(conexao, sem_card) == []
    assert await _pendencias(conexao, nao_entregue) == []
    assert await _pendencias(conexao, reaberto) == []
    ident = await _pendencias(conexao, via_identidade)
    assert len(ident) == 1 and ident[0]["card_id"] == 555


async def _lead_dict(conexao, lead_id):
    r = await conexao.fetchrow(
        "SELECT id::text AS id, dnia_id::text AS dnia_id, status FROM leads WHERE id = $1::uuid",
        lead_id)
    return dict(r)


async def _deal_lost(conexao, lead_id, **meta):
    return await retorno.aplicar_evento(
        conexao, await _lead_dict(conexao, lead_id), event_type="deal_lost",
        title="Negócio perdido", metadata=meta)


async def test_deal_lost_enfileira_na_transacao(conexao):
    await _exigir_041(conexao)
    lead = await _lead(conexao, "lost-041@exemplo.invalid", status="Lead")
    await _deal_lost(conexao, lead, card_id=77, ambiente="producao")
    linhas = await _pendencias(conexao, lead)
    assert len(linhas) == 1
    assert linhas[0]["card_id"] == 77 and linhas[0]["ambiente"] == "producao"
    espera = await conexao.fetchval(
        "SELECT extract(epoch FROM buscar_em - now()) FROM motivos_perda_pendentes "
        "WHERE lead_id = $1::uuid", lead)
    assert 100 < espera <= 120  # ~2 min


async def test_deal_lost_repetido_uma_pendencia(conexao):
    await _exigir_041(conexao)
    lead = await _lead(conexao, "lost2-041@exemplo.invalid", status="Lead")
    await _deal_lost(conexao, lead, card_id=10, ambiente="producao")
    await conexao.execute(
        "UPDATE motivos_perda_pendentes SET tentativas = 3, ultimo_erro = 'x' "
        "WHERE lead_id = $1::uuid", lead)
    await _deal_lost(conexao, lead, card_id=20, ambiente="homologacao")
    linhas = await _pendencias(conexao, lead)
    assert len(linhas) == 1
    assert linhas[0]["card_id"] == 20 and linhas[0]["ambiente"] == "homologacao"


async def test_nova_perda_apaga_o_motivo_antigo(conexao):
    await _exigir_041(conexao)
    lead = await _lead(conexao, "antigo-041@exemplo.invalid", status="Lead")
    await conexao.execute(
        "UPDATE leads SET motivo_perda = 'Motivo da perda anterior' WHERE id = $1::uuid", lead)
    await _deal_lost(conexao, lead, card_id=31, ambiente="producao")
    assert await conexao.fetchval(
        "SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead) is None


async def test_outros_eventos_nao_enfileiram(conexao):
    await _exigir_041(conexao)
    lead = await _lead(conexao, "outros-041@exemplo.invalid", status="Lead")
    await retorno.aplicar_evento(
        conexao, await _lead_dict(conexao, lead), event_type="deal_won",
        title="Venda", metadata={"card_id": 5, "ambiente": "producao"})
    assert await _pendencias(conexao, lead) == []


@pytest.mark.parametrize("meta", [
    {"ambiente": "producao"},                       # sem card
    {"card_id": "abc", "ambiente": "producao"},     # card inválido
    {"card_id": True, "ambiente": "producao"},      # bool não é id
    {"card_id": 0, "ambiente": "producao"},
    {"card_id": 9},                                 # sem ambiente
    {"card_id": 9, "ambiente": ""},
])
async def test_deal_lost_sem_card_ou_ambiente_nao_enfileira(conexao, meta):
    await _exigir_041(conexao)
    lead = await _lead(conexao, "semcard-041@exemplo.invalid", status="Lead")
    await _deal_lost(conexao, lead, **meta)
    assert await _pendencias(conexao, lead) == []


# ── Task 2: o laço que busca o motivo ────────────────────────────────────────

CFG = Config(base_url="https://growthhs.exemplo.invalid", client_id="hsg_mp",
             client_secret="segredo-mp", list_id=LISTA_DE_ENTRADA,
             boards_conferidos=(6,), app_url="https://app.exemplo.invalid",
             ambiente="producao")


@pytest.fixture
def mesma_conexao(conexao, monkeypatch):
    """`sessao()` do módulo vira a conexão da fixture (transação revertida).
    ⚠️ Sem trava: `rodar` nunca abre uma `sessao` dentro de outra."""
    @contextlib.asynccontextmanager
    async def falsa(role="anon", user_id=None, **_):
        yield conexao

    monkeypatch.setattr(motivo_perda, "sessao", falsa)
    growthhs.limpar_tokens()
    yield conexao
    growthhs.limpar_tokens()


async def _pendente(conexao, falso, *, loss_reason, email, ambiente="producao",
                    ha_min=1, tentativas=0):
    """Lead perdido + card no falso + pendência vencida há `ha_min` min."""
    lead = await _lead(conexao, email)
    pessoa = falso.pessoa(email=email)
    card = falso.card(pessoa)
    falso.cards[card]["loss_reason"] = loss_reason
    await conexao.execute(
        """INSERT INTO motivos_perda_pendentes (lead_id, card_id, ambiente, buscar_em, tentativas)
           VALUES ($1::uuid, $2, $3, now() - make_interval(mins => $4), $5)""",
        lead, card, ambiente, ha_min, tentativas)
    return lead, card


async def _rodar(falso, **kw):
    return await motivo_perda.rodar(cfg=CFG, transporte=falso.transporte(), **kw)


async def test_grava_motivo_e_evento(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, card = await _pendente(c, falso, loss_reason="Lead fora do ICP",
                                 email="grava-041@exemplo.invalid")
    r = await _rodar(falso)
    assert r["gravados"] == 1
    assert await c.fetchval("SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead) \
        == "Lead fora do ICP"
    ev = await c.fetch(
        "SELECT * FROM contact_events WHERE lead_id = $1::uuid AND event_type = 'crm_loss_reason'",
        lead)
    assert len(ev) == 1
    assert ev[0]["source_app"] == "growthhs"
    assert ev[0]["title"] == "Motivo da perda: Lead fora do ICP"
    assert await _pendencias(c, lead) == []
    assert any(p.method == "GET" and p.url.path.endswith(f"/cards/{card}")
               for p in falso.pedidos)


class _ClienteQueEnfileira:
    """Envolve o falso: ao ler o card, um `deal_lost` novo do mesmo lead chega
    (a corrida entre a reivindicação e a gravação)."""

    def __init__(self, cliente, conexao, lead):
        self.cliente, self.conexao, self.lead = cliente, conexao, lead

    async def __aenter__(self):
        await self.cliente.__aenter__()
        return self

    async def __aexit__(self, *a):
        return await self.cliente.__aexit__(*a)

    async def ler_card(self, card_id):
        card = await self.cliente.ler_card(card_id)
        await motivo_perda.enfileirar(self.conexao, self.lead, 999999, "producao")
        return card


@pytest.mark.parametrize("loss_reason", ["Motivo do card velho", "  "])
async def test_corrida_com_deal_lost_novo_preserva_a_pendencia_nova(mesma_conexao, loss_reason):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, _ = await _pendente(c, falso, loss_reason=loss_reason,
                              email=f"corrida-{len(loss_reason)}-041@exemplo.invalid")
    fabrica = lambda cfg: _ClienteQueEnfileira(growthhs.Cliente(cfg, transporte=falso.transporte()), c, lead)
    await motivo_perda.rodar(cfg=CFG, cliente_factory=fabrica)
    assert await c.fetchval("SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead) is None
    assert await c.fetchval(
        "SELECT count(*) FROM contact_events WHERE lead_id = $1::uuid "
        "AND event_type = 'crm_loss_reason'", lead) == 0
    linhas = await _pendencias(c, lead)
    assert len(linhas) == 1 and linhas[0]["card_id"] == 999999
    assert linhas[0]["tentativas"] == 0


async def test_motivo_vazio_reagenda(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, _ = await _pendente(c, falso, loss_reason="  ", email="vazio-041@exemplo.invalid")
    agora = datetime.now(timezone.utc)
    r = await _rodar(falso, agora=agora)
    assert r["adiadas"] == 1
    assert await c.fetchval("SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead) is None
    linha = (await _pendencias(c, lead))[0]
    assert linha["tentativas"] == 1
    assert linha["ultimo_erro"]
    assert abs((linha["buscar_em"] - agora).total_seconds() - 2 * 60) < 1  # 1º recuo
    assert await c.fetchval(
        "SELECT count(*) FROM contact_events WHERE lead_id = $1::uuid "
        "AND event_type = 'crm_loss_reason'", lead) == 0


@pytest.mark.parametrize("tentativas_antes,minutos", [(0, 2), (1, 5), (2, 15), (3, 60), (4, 180)])
async def test_recuo(mesma_conexao, tentativas_antes, minutos):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, _ = await _pendente(c, falso, loss_reason=None, tentativas=tentativas_antes,
                              email=f"recuo{tentativas_antes}-041@exemplo.invalid")
    agora = datetime.now(timezone.utc)
    await _rodar(falso, agora=agora)
    linha = (await _pendencias(c, lead))[0]
    assert linha["tentativas"] == tentativas_antes + 1
    assert abs((linha["buscar_em"] - agora).total_seconds() - minutos * 60) < 1


async def test_esgota_apos_6(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, _ = await _pendente(c, falso, loss_reason="", tentativas=5,
                              email="esgota-041@exemplo.invalid")
    r = await _rodar(falso)
    assert r["esgotadas"] == 1
    assert await _pendencias(c, lead) == []
    assert await c.fetchval("SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead) is None


async def test_404_ou_erro_reagenda_com_erro(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead404, _ = await _pendente(c, falso, loss_reason="x", email="e404-041@exemplo.invalid")
    await c.execute("UPDATE motivos_perda_pendentes SET card_id = 999999 WHERE lead_id = $1::uuid",
                    lead404)
    lead500, card500 = await _pendente(c, falso, loss_reason="x", email="e500-041@exemplo.invalid")
    lead_ok, _ = await _pendente(c, falso, loss_reason="Sem interesse ou sem timing",
                                 email="eok-041@exemplo.invalid")
    falso.forcar[("GET", f"/api/v1/cards/{card500}")] = [httpx.Response(503, json={})]
    r = await _rodar(falso)
    # Um erro não derruba a passada: o terceiro lead é gravado.
    assert r["adiadas"] == 2 and r["gravados"] == 1
    for lead in (lead404, lead500):
        linha = (await _pendencias(c, lead))[0]
        assert linha["tentativas"] == 1 and linha["ultimo_erro"]
    assert await c.fetchval("SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead_ok) \
        == "Sem interesse ou sem timing"


async def test_defeito_inesperado_nao_derruba_a_passada(mesma_conexao, monkeypatch):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead_a, card_a = await _pendente(c, falso, loss_reason="A", email="def-a-041@exemplo.invalid")
    lead_b, _ = await _pendente(c, falso, loss_reason="B", email="def-b-041@exemplo.invalid")
    falso.forcar[("GET", f"/api/v1/cards/{card_a}")] = [ValueError("quebrou")]
    r = await _rodar(falso)
    assert r["gravados"] == 1
    assert await c.fetchval("SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead_b) == "B"
    linha = (await _pendencias(c, lead_a))[0]
    assert linha["tentativas"] == 1 and linha["ultimo_erro"] == "defeito interno"


async def test_defeito_inesperado_tambem_desiste_na_6a(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, card = await _pendente(c, falso, loss_reason="A", tentativas=5,
                                 email="def6-041@exemplo.invalid")
    falso.forcar[("GET", f"/api/v1/cards/{card}")] = [ValueError("quebrou")]
    r = await _rodar(falso)
    assert r["esgotadas"] == 1
    assert await _pendencias(c, lead) == []


async def test_ambiente_inativo_descarta(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, _ = await _pendente(c, falso, loss_reason="Não deve ler",
                              ambiente="homologacao", email="amb-041@exemplo.invalid")
    r = await _rodar(falso)
    assert r["descartadas"] == 1
    assert await _pendencias(c, lead) == []
    assert await c.fetchval("SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead) is None
    assert not [p for p in falso.pedidos if "/cards/" in p.url.path]


async def test_ainda_nao_venceu_nao_le(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, _ = await _pendente(c, falso, loss_reason="Cedo", ha_min=-5,
                              email="cedo-041@exemplo.invalid")
    r = await _rodar(falso)
    assert r["gravados"] == 0
    assert not falso.pedidos
    assert len(await _pendencias(c, lead)) == 1


async def test_sem_config_nao_reivindica(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, _ = await _pendente(c, falso, loss_reason="x", email="semcfg-041@exemplo.invalid")
    vazio = Config(base_url=None, client_id=None, client_secret=None, list_id=None,
                   boards_conferidos=(), app_url=None)
    assert await motivo_perda.rodar(cfg=vazio, transporte=falso.transporte()) == {"desligado": True}
    assert (await _pendencias(c, lead))[0]["tentativas"] == 0


async def test_motivo_longo_cortado(mesma_conexao):
    c = mesma_conexao
    await _exigir_041(c)
    falso = GrowthHSFalso()
    lead, _ = await _pendente(c, falso, loss_reason="a" * 150 + "\n" + "b" * 150,
                              email="longo-041@exemplo.invalid")
    await _rodar(falso)
    texto = await c.fetchval("SELECT motivo_perda FROM leads WHERE id = $1::uuid", lead)
    assert len(texto) == 200 and "\n" not in texto
    assert texto.startswith("a" * 150 + " b")


def test_card_id_acima_de_bigint_invalido():
    assert motivo_perda.card_id_valido(2**63 - 1) == 2**63 - 1
    assert motivo_perda.card_id_valido(2**63) is None
    assert motivo_perda.card_id_valido(str(2**63)) is None
    assert motivo_perda.card_id_valido("9" * 40) is None
