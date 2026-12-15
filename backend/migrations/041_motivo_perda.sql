-- 041 — Motivo da perda (frente motivo-perda, 15/12/2026).
--
-- Plano: .superpowers/sdd/2026-12-15-motivo-da-perda (Task 1).
--
-- Reaplicável: ADD COLUMN / CREATE TABLE / INDEX IF NOT EXISTS, GRANT, e a
-- semeadura com ON CONFLICT DO NOTHING. Rode duas vezes para provar. Nenhuma
-- extensão. Rodar com o dono das tabelas. ADITIVA: o código de hoje não lê
-- nada daqui.
--
-- Os três índices únicos que impedem e-mail duplicado (CLAUDE.md, "Banco") NÃO
-- são tocados — nem citados por nome.
--
-- O que faz: o GrowthHS guarda o motivo da perda (`cards.loss_reason`), mas o
-- webhook `deal_lost` não o leva e dispara ANTES de o motivo ser gravado.
-- Então o `deal_lost` deixa uma pendência em `motivos_perda_pendentes`, e o
-- worker lê o card ~2 min depois e grava `leads.motivo_perda`.

ALTER TABLE public.leads ADD COLUMN IF NOT EXISTS motivo_perda text;

CREATE TABLE IF NOT EXISTS public.motivos_perda_pendentes (
    lead_id     uuid PRIMARY KEY,
    card_id     bigint NOT NULL,
    ambiente    text NOT NULL,
    buscar_em   timestamptz NOT NULL,
    tentativas  integer NOT NULL DEFAULT 0,
    ultimo_erro text
);

CREATE INDEX IF NOT EXISTS idx_motivos_perda_pendentes_buscar
    ON public.motivos_perda_pendentes (buscar_em);

-- Tabela só de máquina (molde 036/038): RLS ligado, nenhuma política, GRANT só
-- ao `service_role` (que tem BYPASSRLS).
ALTER TABLE public.motivos_perda_pendentes ENABLE ROW LEVEL SECURITY;

GRANT SELECT, INSERT, UPDATE, DELETE ON public.motivos_perda_pendentes TO service_role;

-- Semeadura: os leads que HOJE estão em "Negócio perdido" e têm card conhecido
-- (a mesma fonte de `crm/volta.lead_do_card`: `crm_handoffs` entregue e
-- `ecosystem_identities`, sempre com o ambiente carimbado). Fica o card do
-- ambiente ativo (se houver) e, entre esses, o mais recente de cada lead.
-- `buscar_em = now()`: o worker recupera o motivo já.
INSERT INTO public.motivos_perda_pendentes (lead_id, card_id, ambiente, buscar_em)
SELECT DISTINCT ON (c.lead_id) c.lead_id, c.card_id, c.ambiente, now()
  FROM (
        SELECT h.lead_id, h.card_id, h.ambiente, h.criado_em AS quando
          FROM public.crm_handoffs h
         WHERE h.status = 'entregue' AND h.card_id IS NOT NULL AND h.ambiente IS NOT NULL
        UNION ALL
        SELECT i.dndash_lead_id, i.growthhs_card_id, i.growthhs_ambiente,
               COALESCE(i.updated_at, '-infinity'::timestamptz)
          FROM public.ecosystem_identities i
         WHERE i.growthhs_card_id IS NOT NULL AND i.growthhs_ambiente IS NOT NULL
           AND i.dndash_lead_id IS NOT NULL
       ) c
  JOIN public.leads l ON l.id = c.lead_id
 WHERE l.status = 'Negócio perdido' AND l.deleted_at IS NULL
 ORDER BY c.lead_id,
          (c.ambiente = (SELECT g.ambiente FROM public.growthhs_config g
                          WHERE g.ativo LIMIT 1)) DESC NULLS LAST,
          c.quando DESC
ON CONFLICT (lead_id) DO NOTHING;
