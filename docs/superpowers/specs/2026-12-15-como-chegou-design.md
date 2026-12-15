# "Como chegou" na ficha do contato — design curto

**Data:** 15/12/2026 · **Pedido:** Nicholson quer, ao abrir um lead, ver de
forma fácil **como a pessoa chegou** — não só a página do formulário, mas o
caminho até ela. O Erick não sabe o uso exato ("ele quer"); seguimos direto.

## Hoje

A ficha (`frontend/src/components/admin/LeadDetailSheet.tsx`) tem "Origem
Atual" com `tipo`, `source` e as 5 UTMs **do lead** (primeiro toque congelado)
— para lead de site sai só "Tipo: lead". O banco já guarda, por conversão,
`canal`, UTMs, `page_url`, `form_id`, `visitor_id` (027), e por visita
`path`, `titulo`, `referrer`, UTMs, `gclid`, `canal`, `primeiro_toque`.
Medido (30 dias): orgânico 42 conversões (1,6 página antes, em média), pago
28 (quase todos da LP da agência, **sem visitante** — sem trilha), direto 14,
campanha 7, referência 7, social 3. Desde 15/12 há `ads_campanhas` (nome da
campanha do Google pelo id que vem no `utm_campaign`).

## O que fazer

Trocar "Origem Atual" por **"Como chegou"**, logo abaixo do cabeçalho de
dados do contato (antes do histórico), com, para a **conversão mais recente**
(as anteriores num "ver conversões anteriores"):

1. **Uma frase**, montada no servidor a partir do canal:
   - pago Google: "Anúncio no Google — campanha **<nome do ads_campanhas ou o
     id>**, palavra **<utm_term>**"
   - orgânico: "Busca no **<buscador do referrer>**" ("Busca no Google")
   - referência: "Link em outro site — **<domínio do referrer>**"
   - social: "Rede social — **<rede>**"
   - campanha: "E-mail/campanha — **<utm_campaign; nome da campanha de
     e-mail do MarketingHS se casar>**"
   - direto: "Acesso direto (digitou o endereço, favorito, ou link sem
     rastreio — WhatsApp, e-mail de fora)"
2. **Onde entrou e onde converteu:** primeira página da visita (do
   `primeiro_toque` ou a primeira `visita` do visitante) → página do
   formulário, com o nome do formulário.
3. **O caminho:** páginas vistas pelo mesmo `visitor_id` até a conversão,
   em ordem, com hora e título (teto 30; "+N páginas" se passar).
4. **Tempo até converter:** da primeira visita ao envio ("42 min",
   "3 dias").
5. **Sem trilha:** quando a conversão não tem `visitor_id` (LP da agência,
   importação, API), a tela diz isso em uma linha ("Página sem o rastreio do
   MarketingHS — só a origem do clique é conhecida"), não fica vazia.
6. **"Ver detalhes técnicos"** (recolhido): UTMs da conversão, UTMs do
   primeiro toque do lead, referrer, se tinha gclid (sim/não — **nunca o
   valor**), `form_id`.

## Decisões

- Rota nova `GET /contatos/{lead_id}/como-chegou` (só leitura;
  `admin_ou_leitura`, como `/consentimentos`), entra no inventário de
  `test_papel_leitura.py`. Agregação e frases no servidor; o front só mostra.
- Request de usuário com `sessao(role="authenticated", user_id=...)`. Se a
  política de `visitas`/`ads_campanhas` não deixar `authenticated` ler,
  registrar e usar o mesmo papel que `/consentimentos` usa hoje — e anotar.
- Reaproveitar `captura/canal.py` (buscadores, redes) para nomear buscador e
  rede; não duplicar as listas.
- Sem migration.
- Visual com tokens do Design System; cabe no tema claro e escuro e a 390 px.

## Não-objetivos

Mudar como o canal é calculado; rastrear a LP da agência; mostrar termo de
busca exato do Google (não vem por lead).
