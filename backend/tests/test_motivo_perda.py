"""Pendência do motivo da perda (frente motivo-perda, 15/12/2026) — Task 1.

Mesmo molde da `test_migracao_036.py`: o de TEXTO lê a migration sem banco; os
de BANCO rodam na transação revertida da fixture `conexao` e PULAM enquanto a
041 não estiver aplicada.

⚠️ A reaplicação DE VERDADE (o arquivo duas vezes) não cabe aqui: o
`marketinghs_app` não tem DDL. Foi provada com `psql -v ON_ERROR_STOP=1 -f`
duas vezes no Postgres local (relatório da Task 1). Aqui a semeadura — o único
trecho com efeito sobre dado — roda duas vezes e tem de dar o mesmo resultado.
"""

import pathlib
import re

import pytest

from app.crm import motivo_perda, retorno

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
