# Frente `como-chegou` (15/12/2026)

n 37 · Vite 8117 · backend local 8137 (só para a conferência) · Postgres
local 5457 (`marketinghs-teste-37`). Spec
`docs/superpowers/specs/2026-12-15-como-chegou-design.md`, plano
`docs/superpowers/plans/2026-12-15-como-chegou.md` (Tasks 1–3). Só leitura,
sem migration, nada em produção.

## Estado

Pronta para merge (Tasks 1–3). Revisão final da branch feita ("pode
mergear", nada crítico); as correções dela estão no último commit.

Portão local (Postgres 5457, com `MKT_TESTE_ADMIN_URL` local): pytest
**1607 passed, 9 skipped** (7 `base_real` + 2 da 032); `tsc` 0; node 144
(143 pass, 1 skip); `guarda:visual` 0 em `ComoChegou.tsx` e
`comoChegouFormato.ts`; `vite build` ok.

Telas conferidas na pilha local (dados semeados e apagados depois — um lead
orgânico com trilha de 3 páginas, um pago da LP da agência sem trilha),
claro/escuro, 1440/390: `/tmp/claude-1000/s/666724599209/scratchpad/telas`.
A conta do Claude não existe no banco local: a conferência usou uma cópia do
`conferir-telas.mjs` no scratchpad com token de um admin descartável local
(só GET). ⚠️ Esse admin comitado no banco local derrubou 4 testes de
`test_agendamento_execucao.py` (contam usuários); apagado, a suíte volta a
1607 — semear depois da suíte, não antes.

| Item | Commit |
|---|---|
| Task 1 — montagem (`app/origem/como_chegou.py`) | `cef1ddd` |
| Task 2 — rota `GET /contatos/{id}/como-chegou` | `6369a12` |
| Task 3 — seção "Como chegou" na ficha | `1d016b5` |
| Correções da revisão final | último commit |

## Decisões

- O referrer da conversão não existe em `lead_conversions`: vem da trilha
  (referrer externo mais recente até a conversão; senão o do
  `primeiro_toque`). A frase sai do **canal gravado**; o referrer só nomeia
  buscador/rede/site. Referrer do próprio host é descartado.
- Sem canal e sem nada: "Origem não registrada" (não "Acesso direto" — lead
  importado). Sem canal só com `utm_campaign`/`utm_term`: campanha.
- Pago: sem `utm_source` (gclid sozinho) → "Anúncio no Google"; fonte
  conhecida (facebook, bing…) → "Anúncio no <rede>"; fonte desconhecida →
  "Anúncio — <utm_source>" (não inventa Google).
- Caminho: as 30 visitas **mais recentes** antes da conversão; `entrada` é a
  primeira de todas e o tempo conta dela. `sem_trilha` também quando há
  `visitor_id` mas nenhuma visita até a conversão.
- Conversões anteriores: até 20 (cada uma custa até 5 queries).
- Clique pago: `gclid`/`gbraid`/`wbraid`/`fbclid` saem das URLs (query,
  fragmento e valor embutido); `tinha_gclid` é só booleano.
- Leitor vê o caminho com `sessao(role="authenticated")`: a sessão do
  leitor é READ ONLY e a 034 faz `has_role(..., 'admin')` responder sim —
  mesmo papel de `/consentimentos`, sem exceção.
- Na ficha, "Como chegou" fica logo depois de "Contato". A troca da "Origem
  Atual" tirou o `source` do lead da tela; ele voltou como card em
  "Metadados" (corte silencioso pego na revisão). UTMs do lead estão em
  "Ver detalhes técnicos".

## Perguntas abertas

- UTMs aparecem cruas (frase e detalhes). Se alguém pôr `{gclid}` do
  ValueTrack numa UTM, o valor aparece. Assumido: não limpar UTM (é o dado
  que o Nicholson quer ver); limpar se acontecer.
- `formatarQuando` mostra "15/12 10:05" sem ano; conversões anteriores de
  outro ano ficam ambíguas. Assumido: deixar; acrescentar o ano se pedirem.

## Fora do território

Nada.
