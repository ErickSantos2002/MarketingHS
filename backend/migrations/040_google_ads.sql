-- 040 — Google Ads, somente leitura (frente google-ads, 15/12/2026).
--
-- Spec: docs/superpowers/specs/2026-12-15-google-ads-design.md.
-- Plano: docs/superpowers/plans/2026-12-15-google-ads.md, Task 1.
--
-- Reaplicável: CREATE TABLE IF NOT EXISTS, DROP POLICY IF EXISTS antes do
-- CREATE POLICY, GRANT. Rode duas vezes para provar. Nenhuma extensão. Rodar
-- com o dono das tabelas. ADITIVA: o código de hoje não lê nada daqui.
--
-- O que faz: guarda o que a importação diária traz do Google Ads (campanhas,
-- custo por dia e campanha, termos de busca) e o registro de cada importação.
-- Quem escreve é a importação (`service_role`); o painel lê como
-- `authenticated`.

CREATE TABLE IF NOT EXISTS public.ads_campanhas (
    campaign_id   text PRIMARY KEY,
    nome          text,
    status        text,
    tipo_canal    text,
    atualizado_em timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS public.ads_custo_diario (
    data              date NOT NULL,
    campaign_id       text NOT NULL,
    custo_micros      bigint NOT NULL DEFAULT 0,
    cliques           integer NOT NULL DEFAULT 0,
    impressoes        integer NOT NULL DEFAULT 0,
    conversoes_google numeric NOT NULL DEFAULT 0,
    PRIMARY KEY (data, campaign_id)
);

CREATE TABLE IF NOT EXISTS public.ads_termos_diario (
    data              date NOT NULL,
    campaign_id       text NOT NULL,
    termo             text NOT NULL,
    palavra           text NOT NULL DEFAULT '',
    custo_micros      bigint NOT NULL DEFAULT 0,
    cliques           integer NOT NULL DEFAULT 0,
    conversoes_google numeric NOT NULL DEFAULT 0,
    PRIMARY KEY (data, campaign_id, termo, palavra)
);

CREATE TABLE IF NOT EXISTS public.ads_importacoes (
    id      bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    inicio  timestamptz NOT NULL DEFAULT now(),
    fim     timestamptz,
    status  text NOT NULL DEFAULT 'rodando'
            CHECK (status IN ('rodando', 'ok', 'falhou')),
    erro    text,
    linhas  integer,
    de      date,
    ate     date,
    origem  text NOT NULL DEFAULT 'agendada'
            CHECK (origem IN ('agendada', 'manual'))
);

CREATE INDEX IF NOT EXISTS idx_ads_importacoes_inicio
    ON public.ads_importacoes (inicio DESC);

DO $$
DECLARE
    t text;
BEGIN
    FOREACH t IN ARRAY ARRAY['ads_campanhas', 'ads_custo_diario',
                             'ads_termos_diario', 'ads_importacoes']
    LOOP
        EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t);
        EXECUTE format('DROP POLICY IF EXISTS ads_leitura ON public.%I', t);
        EXECUTE format(
            'CREATE POLICY ads_leitura ON public.%I FOR SELECT TO authenticated USING (true)', t);
        EXECUTE format('GRANT SELECT ON public.%I TO authenticated', t);
        EXECUTE format(
            'GRANT SELECT, INSERT, UPDATE, DELETE ON public.%I TO service_role', t);
    END LOOP;
END $$;

GRANT USAGE, SELECT ON SEQUENCE public.ads_importacoes_id_seq TO service_role;
