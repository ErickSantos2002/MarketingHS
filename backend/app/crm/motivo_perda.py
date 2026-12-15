"""Motivo da perda (frente motivo-perda, 15/12/2026).

O GrowthHS guarda o motivo em `cards.loss_reason`, mas o webhook `deal_lost`
não o leva e dispara ANTES de o motivo ser gravado. Então o `deal_lost` deixa
uma pendência (`motivos_perda_pendentes`, migration 041) e o worker lê o card
~2 min depois. Este módulo é a parte síncrona: enfileirar e limpar o texto.
"""

import logging
from datetime import datetime, timedelta, timezone

from app.crm import growthhs
from app.database import sessao

logger = logging.getLogger(__name__)

MAX_MOTIVO = 200
ATRASO_INICIAL_MIN = 2
# Depois da tentativa n (1..5) que não achou o motivo, espera RECUO_MIN[n-1]
# minutos; a 6ª que falha desiste (o primeiro atraso, de 2 min, é o do
# `enfileirar`). Motivo vazio no card conta como tentativa.
RECUO_MIN = (2, 5, 15, 60, 180)
MAX_TENTATIVAS = 6
LOTE = 20
# Prazo da reivindicação: se o processo morrer no meio, a pendência volta.
PRAZO_RESERVA = timedelta(minutes=10)
MAX_BIGINT = 2**63 - 1


def limpar_motivo(texto: str | None) -> str | None:
    """Uma linha, sem espaço nas pontas, no máximo 200 caracteres; vazio → None."""
    if not isinstance(texto, str):
        return None
    limpo = " ".join(texto.split())[:MAX_MOTIVO].strip()
    return limpo or None


async def enfileirar(conn, lead_id: str, card_id: int, ambiente: str) -> None:
    """Deixa o lead na fila para o motivo ser buscado daqui a ~2 min.

    Roda na transação de quem chama. Repetido (outro `deal_lost` do mesmo
    lead): fica UMA pendência, com o card e o horário novos e as tentativas
    zeradas. Uma nova perda também apaga o motivo antigo do lead, para não
    mostrar o da perda anterior enquanto o novo não chega.
    """
    await conn.execute(
        "UPDATE leads SET motivo_perda = NULL WHERE id = $1::uuid", str(lead_id))
    await conn.execute(
        """INSERT INTO motivos_perda_pendentes (lead_id, card_id, ambiente, buscar_em)
           VALUES ($1::uuid, $2, $3, now() + make_interval(mins => $4))
           ON CONFLICT (lead_id) DO UPDATE
              SET card_id = EXCLUDED.card_id, ambiente = EXCLUDED.ambiente,
                  buscar_em = EXCLUDED.buscar_em, tentativas = 0, ultimo_erro = NULL""",
        str(lead_id), int(card_id), ambiente, ATRASO_INICIAL_MIN)


def card_id_valido(valor) -> int | None:
    """O id do card se for um inteiro positivo (ou texto de dígitos ASCII);
    senão `None`. `bool` não vale (`True` é `int` em Python)."""
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor if 0 < valor <= MAX_BIGINT else None
    # ⚠️ `isascii()`: `"²".isdigit()` é True e `int("²")` levanta.
    if isinstance(valor, str) and valor.strip().isascii() and valor.strip().isdigit():
        n = int(valor.strip())
        return n if 0 < n <= MAX_BIGINT else None
    return None


async def _reivindicar(agora: datetime, limite: int) -> list[dict]:
    """Pendências vencidas, travadas com `SKIP LOCKED`. Já conta a tentativa e
    empurra `buscar_em` (a reserva): a chamada HTTP roda SEM transação aberta,
    e processo que morrer no meio deixa a pendência voltar sozinha."""
    async with sessao(role="service_role") as conn:
        linhas = await conn.fetch(
            """UPDATE motivos_perda_pendentes p
                  SET tentativas = p.tentativas + 1, buscar_em = $2
                 FROM (SELECT lead_id FROM motivos_perda_pendentes
                        WHERE buscar_em <= $1
                        ORDER BY buscar_em
                        LIMIT $3 FOR UPDATE SKIP LOCKED) v
                WHERE p.lead_id = v.lead_id
            RETURNING p.lead_id::text AS lead_id, p.card_id, p.ambiente, p.tentativas""",
            agora, agora + PRAZO_RESERVA, limite)
    return [dict(l) for l in linhas]


# ⚠️ Corrida: entre a reivindicação e a gravação um `deal_lost` novo do mesmo
# lead pode ter trocado o card e zerado as tentativas. Por isso tudo o que o
# worker faz com a pendência filtra também por `card_id` e `tentativas`
# reivindicados — só mexe na linha que ele mesmo reivindicou.
_MESMA_PENDENCIA = "lead_id = $1::uuid AND card_id = $2 AND tentativas = $3"


async def _apagar(pend: dict) -> bool:
    async with sessao(role="service_role") as conn:
        r = await conn.execute(
            f"DELETE FROM motivos_perda_pendentes WHERE {_MESMA_PENDENCIA}",
            pend["lead_id"], pend["card_id"], pend["tentativas"])
    return r.endswith(" 1")


async def _gravar(pend: dict, motivo: str) -> None:
    async with sessao(role="service_role") as conn:
        # DELETE primeiro: se a pendência já não é a que reivindicamos (perda
        # nova), o motivo do card velho não é gravado.
        r = await conn.execute(
            f"DELETE FROM motivos_perda_pendentes WHERE {_MESMA_PENDENCIA}",
            pend["lead_id"], pend["card_id"], pend["tentativas"])
        if not r.endswith(" 1"):
            return
        await conn.execute(
            "UPDATE leads SET motivo_perda = $2 WHERE id = $1::uuid",
            pend["lead_id"], motivo)
        await conn.execute(
            """INSERT INTO contact_events (dnia_id, lead_id, source_app, event_type,
                                           title, metadata)
               SELECT l.dnia_id, l.id, 'growthhs', 'crm_loss_reason', $2, $3::jsonb
                 FROM leads l WHERE l.id = $1::uuid""",
            pend["lead_id"], f"Motivo da perda: {motivo}",
            {"card_id": pend["card_id"], "ambiente": pend["ambiente"],
             "motivo": motivo})


async def _adiar(pend: dict, agora: datetime, erro: str) -> str:
    """Não achou (card sem motivo ainda, 404, rede, 5xx): reagenda pelo recuo
    ou, na 6ª, desiste — o `motivo_perda` fica NULL."""
    n = pend["tentativas"]
    if n >= MAX_TENTATIVAS:
        logger.warning("[motivo-perda] lead %s: desistiu após %s tentativas (%s)",
                       pend["lead_id"], n, erro)
        await _apagar(pend)
        return "esgotadas"
    async with sessao(role="service_role") as conn:
        await conn.execute(
            f"""UPDATE motivos_perda_pendentes SET buscar_em = $4, ultimo_erro = $5
                 WHERE {_MESMA_PENDENCIA}""",
            pend["lead_id"], pend["card_id"], n,
            agora + timedelta(minutes=RECUO_MIN[n - 1]), erro[:400])
    return "adiadas"


async def _tratar(pend: dict, cliente, agora: datetime) -> str:
    try:
        card = await cliente.ler_card(pend["card_id"])
    except (growthhs.ErroTransitorio, growthhs.ErroDefinitivo) as erro:
        return await _adiar(pend, agora, f"{type(erro).__name__}: {erro}")
    motivo = limpar_motivo(card.get("loss_reason"))
    if motivo is None:
        return await _adiar(pend, agora, "card sem motivo da perda ainda")
    await _gravar(pend, motivo)
    return "gravados"


async def rodar(*, cliente_factory=None, agora: datetime | None = None,
                limite: int = LOTE, cfg: growthhs.Config | None = None,
                transporte=None) -> dict:
    """Uma passada do worker. Sem config pronta do GrowthHS ativo, não
    reivindica nada. `cliente_factory(cfg)` (testes) devolve um objeto com
    `ler_card` e é context manager como o `growthhs.Cliente`; `cfg` e
    `transporte` seguem o estilo de `rodar_entregas`. Só leitura no GrowthHS."""
    cfg = cfg or await growthhs.ler_config()
    if not cfg.configurado:
        return {"desligado": True}
    agora = agora or datetime.now(timezone.utc)
    contagem = {"gravados": 0, "adiadas": 0, "esgotadas": 0, "descartadas": 0}
    pendentes = await _reivindicar(agora, limite)
    if not pendentes:
        return contagem
    cliente = cliente_factory(cfg) if cliente_factory else growthhs.Cliente(cfg, transporte=transporte)
    async with cliente:
        for pend in pendentes:
            try:
                if pend["ambiente"] != cfg.ambiente:
                    # Card de outro GrowthHS: o id não vale neste.
                    await _apagar(pend)
                    contagem["descartadas"] += 1
                    continue
                contagem[await _tratar(pend, cliente, agora)] += 1
            except Exception:  # noqa: BLE001 — um lead não derruba a passada
                logger.exception("[motivo-perda] lead %s quebrou", pend["lead_id"])
                # Também conta para o teto: senão a reserva vence e a pendência
                # volta a cada 10 min para sempre (`_adiar` apaga na 6ª).
                try:
                    contagem[await _adiar(pend, agora, "defeito interno")] += 1
                except Exception:  # noqa: BLE001
                    logger.exception("[motivo-perda] lead %s: não reagendou", pend["lead_id"])
    return contagem
