"""Google Ads (só leitura): estado da importação, painel e desperdício.

As credenciais NÃO entram por aqui: vão para `integration_secrets` por script
do Erick (decisão da spec). A tela só mostra o estado — e nenhuma resposta
carrega client_id, secret ou token. O `customer_id` não é segredo e sai como
dígitos, sem hífen (`3953469770`); a tela formata se quiser.

Leitura (`admin_ou_leitura`) abre `sessao(role="authenticated", ...)` — a
READ ONLY do leitor mora aí. `importar` e `testar` são do admin.
"""

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.ads import cliente as cliente_ads
from app.ads import importacao
from app.ads.painel import desperdicio, resumo
from app.database import sessao
from app.dependencies import Usuario, admin_atual, admin_ou_leitura

router = APIRouter(prefix="/ads", tags=["ads"])

FUSO = ZoneInfo("America/Sao_Paulo")
LIMITE_ATRASO = timedelta(hours=48)
MAX_DIAS = 366


def _iso(v):
    return v.isoformat() if isinstance(v, (date, datetime)) else v


def _periodo(de: date | None, ate: date | None) -> tuple[date, date]:
    ate = ate or datetime.now(FUSO).date()
    de = de or ate - timedelta(days=29)
    if de > ate:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT,
                            "A data inicial não pode ser depois da final.")
    if (ate - de).days > MAX_DIAS:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT,
                            f"O intervalo não pode passar de {MAX_DIAS} dias.")
    return de, ate


async def _ultima(conn) -> dict | None:
    """Mesma leitura de `importacao.ultima_importacao`, mas na sessão do
    usuário (a rota de leitura só abre `authenticated`; a política `ads_leitura`
    deixa o SELECT)."""
    r = await conn.fetchrow(
        "SELECT status, inicio, fim, erro, linhas, de, ate, origem "
        "FROM ads_importacoes ORDER BY inicio DESC, id DESC LIMIT 1")
    if r is None:
        return None
    ok = await conn.fetchval(
        "SELECT fim FROM ads_importacoes WHERE status = 'ok' "
        "ORDER BY fim DESC LIMIT 1")
    return {**dict(r), "ultima_ok_fim": ok}


async def _estado(conn) -> dict:
    cred = await cliente_ads.ler_credenciais()
    ultima = await _ultima(conn)
    ok_fim = ultima["ultima_ok_fim"] if ultima else None
    agora = datetime.now(timezone.utc)
    atrasado = cred is not None and (ok_fim is None or agora - ok_fim > LIMITE_ATRASO)
    return {
        "configurado": cred is not None,
        "customer_id": cred.customer_id if cred else None,
        "ultima": ({"status": ultima["status"], "fim": _iso(ultima["fim"]),
                    "erro": ultima["erro"], "linhas": ultima["linhas"],
                    "de": _iso(ultima["de"]), "ate": _iso(ultima["ate"])}
                   if ultima else None),
        "atrasado": atrasado,
        "ultima_ok_fim": _iso(ok_fim),
    }


@router.get("/estado")
async def estado(usuario: Usuario = Depends(admin_ou_leitura)):
    async with sessao(role="authenticated", user_id=usuario.id) as conn:
        return await _estado(conn)


@router.get("/resumo")
async def ler_resumo(de: date | None = Query(None), ate: date | None = Query(None),
                     usuario: Usuario = Depends(admin_ou_leitura)):
    de, ate = _periodo(de, ate)
    async with sessao(role="authenticated", user_id=usuario.id) as conn:
        dados = await resumo(conn, de, ate)
        estado = await _estado(conn)
    return {**dados, "de": de.isoformat(), "ate": ate.isoformat(), "estado": estado}


@router.get("/desperdicio")
async def ler_desperdicio(de: date | None = Query(None), ate: date | None = Query(None),
                          usuario: Usuario = Depends(admin_ou_leitura)):
    de, ate = _periodo(de, ate)
    async with sessao(role="authenticated", user_id=usuario.id) as conn:
        dados = await desperdicio(conn, de, ate)
    return {**dados, "de": de.isoformat(), "ate": ate.isoformat()}


@router.post("/importar")
async def importar_agora(usuario: Usuario = Depends(admin_atual)):
    r = await importacao.importar(origem="manual")
    if r["status"] == "ocupado":
        raise HTTPException(status.HTTP_409_CONFLICT,
                            "Já há uma importação em andamento.")
    return {**r, "de": _iso(r.get("de")), "ate": _iso(r.get("ate"))}


@router.post("/testar")
async def testar(usuario: Usuario = Depends(admin_atual)):
    """Confere as credenciais com uma consulta barata. Não grava nada."""
    cred = await cliente_ads.ler_credenciais()
    if cred is None:
        return {"ok": False, "erro": "Google Ads não configurado", "campanhas": 0}
    try:
        linhas = await cliente_ads.ClienteAds(cred).consultar(
            "SELECT campaign.id FROM campaign")
    except cliente_ads.ErroAds as e:
        return {"ok": False, "erro": str(e), "campanhas": 0}
    except Exception as e:  # noqa: BLE001 — 200 malformado etc. vira resposta, não 500
        return {"ok": False, "erro": importacao._mensagem_erro(e), "campanhas": 0}
    return {"ok": True, "erro": None, "campanhas": len(linhas)}
