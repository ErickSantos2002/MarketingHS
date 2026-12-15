"""Cliente SÓ LEITURA da Google Ads API (REST, `googleAds:search`).

Uma responsabilidade: consultar com GAQL. Não existe aqui nenhum caminho de
escrita, de propósito — o painel de custo apenas lê.

⚠️ Nenhuma mensagem de erro ou log pode conter access token, refresh token ou
client secret. As mensagens saem só do `error.message` devolvido pelo Google.
"""

import time
from dataclasses import dataclass

import httpx

from app.integracoes import ler_segredo

VERSAO_API = "v26"
URL_TOKEN = "https://oauth2.googleapis.com/token"
TIMEOUT = 30
_MARGEM = 60  # renova o token um minuto antes de vencer


@dataclass(frozen=True)
class Credenciais:
    client_id: str
    client_secret: str
    refresh_token: str
    customer_id: str


class ErroAds(Exception):
    """Falha ao falar com o Google. `status` é o HTTP, se houve resposta."""

    def __init__(self, mensagem: str, status: int | None = None):
        super().__init__(mensagem)
        self.status = status


async def ler_credenciais() -> Credenciais | None:
    """`None` se qualquer uma das quatro estiver vazia."""
    valores = [(await ler_segredo(n) or "").strip() for n in (
        "GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET",
        "GOOGLE_ADS_REFRESH_TOKEN", "GOOGLE_ADS_CUSTOMER_ID")]
    valores[3] = valores[3].replace("-", "")
    if not all(valores):
        return None
    return Credenciais(*valores)


def reais(micros: int | str | None) -> float:
    """O Google Ads fala em micros (1 real = 1.000.000)."""
    if micros in (None, ""):
        return 0.0
    return int(micros) / 1_000_000


def _mensagem(resp: httpx.Response) -> str:
    try:
        corpo = resp.json()
    except ValueError:
        return f"resposta {resp.status_code} sem corpo legível"
    erro = corpo.get("error") if isinstance(corpo, dict) else None
    if isinstance(erro, dict):
        return str(erro.get("message") or f"erro {resp.status_code}")
    if isinstance(erro, str):  # formato do endpoint OAuth
        return f"{erro}: {corpo.get('error_description', '')}".strip(": ")
    return f"erro {resp.status_code}"


class ClienteAds:
    def __init__(self, cred: Credenciais, http: httpx.AsyncClient | None = None):
        self._cred = cred
        self._http = http
        self._token: str | None = None
        self._vence = 0.0

    async def _enviar(self, metodo: str, url: str, **kw) -> httpx.Response:
        try:
            if self._http is not None:
                return await self._http.request(metodo, url, **kw)
            async with httpx.AsyncClient(timeout=TIMEOUT) as c:
                return await c.request(metodo, url, **kw)
        except httpx.HTTPError as e:
            raise ErroAds(f"falha de rede ({type(e).__name__})") from None

    async def _access_token(self) -> str:
        if self._token and time.monotonic() < self._vence:
            return self._token
        resp = await self._enviar("POST", URL_TOKEN, data={
            "client_id": self._cred.client_id,
            "client_secret": self._cred.client_secret,
            "refresh_token": self._cred.refresh_token,
            "grant_type": "refresh_token"})
        if resp.status_code != 200:
            raise ErroAds(f"Google recusou renovar o acesso: {_mensagem(resp)}",
                          resp.status_code)
        corpo = resp.json()
        self._token = corpo["access_token"]
        self._vence = time.monotonic() + int(corpo.get("expires_in", 3600)) - _MARGEM
        return self._token

    async def consultar(self, gaql: str) -> list[dict]:
        url = (f"https://googleads.googleapis.com/{VERSAO_API}"
               f"/customers/{self._cred.customer_id}/googleAds:search")
        resultados: list[dict] = []
        pagina: str | None = None
        while True:
            token = await self._access_token()
            corpo: dict = {"query": gaql}
            if pagina:
                corpo["pageToken"] = pagina
            resp = await self._enviar(
                "POST", url, json=corpo,
                headers={"Authorization": f"Bearer {token}"})
            if resp.status_code != 200:
                raise ErroAds(_mensagem(resp), resp.status_code)
            dados = resp.json()
            resultados.extend(dados.get("results", []))
            pagina = dados.get("nextPageToken")
            if not pagina:
                return resultados
