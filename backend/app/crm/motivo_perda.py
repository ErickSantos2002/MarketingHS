"""Motivo da perda (frente motivo-perda, 15/12/2026).

O GrowthHS guarda o motivo em `cards.loss_reason`, mas o webhook `deal_lost`
não o leva e dispara ANTES de o motivo ser gravado. Então o `deal_lost` deixa
uma pendência (`motivos_perda_pendentes`, migration 041) e o worker lê o card
~2 min depois. Este módulo é a parte síncrona: enfileirar e limpar o texto.
"""

MAX_MOTIVO = 200
ATRASO_INICIAL_MIN = 2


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
    zeradas.
    """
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
        return valor if valor > 0 else None
    # ⚠️ `isascii()`: `"²".isdigit()` é True e `int("²")` levanta.
    if isinstance(valor, str) and valor.strip().isascii() and valor.strip().isdigit():
        n = int(valor.strip())
        return n if n > 0 else None
    return None
