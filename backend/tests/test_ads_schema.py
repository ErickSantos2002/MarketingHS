"""Google Ads (somente leitura), Task 1: a migration 040 e as chaves de Settings.

`test_migration_040_reaplica` precisa de superusuário: lê a URL de
`MKT_TESTE_ADMIN_URL` e pula sem ela.
"""

import os
import pathlib
import shutil
import subprocess

import pytest

ARQUIVO = (pathlib.Path(__file__).resolve().parent.parent
           / "migrations" / "040_google_ads.sql")

PKS = {
    "ads_campanhas": ["campaign_id"],
    "ads_custo_diario": ["data", "campaign_id"],
    "ads_termos_diario": ["data", "campaign_id", "termo", "palavra"],
    "ads_importacoes": ["id"],
}


async def test_tabelas_ads_existem(conexao):
    achadas = {r["table_name"] for r in await conexao.fetch(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'public' AND table_name = ANY($1::text[])",
        list(PKS))}
    if achadas != set(PKS):
        pytest.fail("migration 040 não aplicada neste banco (faltam: "
                    f"{sorted(set(PKS) - achadas)}); aplique-a antes de rodar a suíte")
    for tabela, pk in PKS.items():
        cols = [r["attname"] for r in await conexao.fetch(
            """SELECT a.attname FROM pg_index i
               JOIN pg_attribute a ON a.attrelid = i.indrelid
                                  AND a.attnum = ANY(i.indkey)
               WHERE i.indrelid = $1::regclass AND i.indisprimary""",
            f"public.{tabela}")]
        assert sorted(cols) == sorted(pk), tabela
        rls = await conexao.fetchval(
            "SELECT relrowsecurity FROM pg_class WHERE oid = $1::regclass",
            f"public.{tabela}")
        assert rls, f"{tabela} sem RLS"
    assert await conexao.fetchval(
        "SELECT has_table_privilege('authenticated', 'public.ads_custo_diario', 'SELECT')")
    politicas = await conexao.fetch(
        "SELECT tablename, cmd FROM pg_policies WHERE schemaname = 'public' "
        "AND policyname = 'ads_leitura'")
    assert {p["tablename"] for p in politicas} == set(PKS)
    assert all(p["cmd"] == "SELECT" for p in politicas)


def test_settings_declara_as_chaves_google_ads():
    from app.config import Settings
    for chave in ("CLIENT_ID", "CLIENT_SECRET", "REFRESH_TOKEN", "CUSTOMER_ID"):
        assert Settings.model_fields[f"GOOGLE_ADS_{chave}"].default == ""


def test_migration_040_reaplica():
    url = os.environ.get("MKT_TESTE_ADMIN_URL")
    if not url:
        pytest.skip("defina MKT_TESTE_ADMIN_URL (superusuário) para aplicar a 040")
    psql = shutil.which("psql")
    if not psql:
        pytest.skip("psql não encontrado")
    for _ in range(2):
        r = subprocess.run(
            [psql, url, "-v", "ON_ERROR_STOP=1", "-q", "-f", str(ARQUIVO)],
            capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
