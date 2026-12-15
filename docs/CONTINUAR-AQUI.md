# Continuar aqui

> ## ▶️ 15/12 (noite) — motivo da perda ao lado de "Negócio perdido"
>
> - Pedido do Nicholson. Frente `motivo-perda` ✅ mergeada (`18d5bfb`) + `7725039` (perdido à mão zera o motivo). Portão local **1639 passed, 10 skipped**, `tsc` 0, node 149, build ok.
> - Como funciona: o webhook do GrowthHS não traz `loss_reason` (e grava depois de disparar), então o `deal_lost` põe o lead em `motivos_perda_pendentes` e o worker lê o card ~2 min depois (até 6 tentativas). Etiqueta "Negócio perdido · <motivo>" na lista e na ficha.
> - ✅ 041 aplicada em produção (2×) e deploy de api, worker e sistema (com permissão do Erick). 39 dos 42 perdidos já mostram o motivo; 3 sem (2 sem card conhecido, 1 sem motivo no card).
> - Em aberto (`docs/frentes/motivo-perda.md`): `publico.py:_evento_do_growthhs` não enfileira; segmentos não mostram o motivo; credencial do GrowthHS inválida esgota as tentativas em ~4,5 h.

> ## ⏸️ 15/12 (fim do dia) — aguardando o Nicholson liberar os e-mails
>
> - Feito hoje: Google Ads só leitura no ar (página Google Ads + importação diária 06:00) e "Como chegou" na ficha. Nenhuma frente aberta.
> - **Próximo (bloqueio externo):** trocar o provedor de e-mail **para a base** (Resend fica só interno) — espera o Nicholson liberar. Começar por brainstorming: provedor, remetente em `healthsafety.com.br`, separar os dois caminhos.
> - Em aberto para quando der: perguntas 82–84 (Google Ads) e as duas do `docs/frentes/como-chegou.md`.

> ## ▶️ 15/12 (tarde) — "Como chegou" na ficha do contato
>
> - Pedido do Nicholson: ver fácil como o lead chegou. Frente `como-chegou` ✅ mergeada (`dc5dd7b`; portão local **1606 passed, 10 skipped**, `tsc` 0, node 144, build ok). Seção "Como chegou" no lugar de "Origem Atual": frase da origem (anúncio com nome da campanha do Google Ads + palavra, busca, outro site, rede, e-mail, direto), entrada → formulário, caminho até 30 páginas, tempo até converter, aviso "sem trilha" (LP da agência), conversões anteriores e detalhes técnicos recolhidos; gclid só sim/não. `source` foi para "Metadados". Rota `GET /contatos/{id}/como-chegou` (leitura vê). Sem migration.
> - ✅ Deploy de api e sistema (15/12, com permissão do Erick); rota nova no ar (401 sem login). Perguntas abertas no `docs/frentes/como-chegou.md` (UTM crua pode mostrar `{gclid}` se alguém puser na UTM; data das conversões sem ano).

> ## ▶️ 15/12 — Google Ads (só leitura) pronto para produção
>
> - Nicholson deu acesso **Padrão** à conta do Ads (395-346-9770) à conta Google do TI. Decisão do Erick: **só leitura**, para ver custo e desperdício no MarketingHS — nada de criar/subir conversão. Spec `docs/superpowers/specs/2026-12-15-google-ads-design.md`, plano `docs/superpowers/plans/2026-12-15-google-ads.md`.
> - Acesso: o Google aposentou o developer token (09/09/2026) — o acesso é do projeto Cloud `speedy-actor-517813-n8` (conta do TI), OAuth "MarketingHS leitura", app publicado. Credenciais em `~/marketinghs-google-ads.env` (600). Leitura real conferida: 08–14/12 = **R$ 1.040,69** em 2 campanhas, ids batem com o `utm_campaign` dos leads (15 + 12 conversões pagas). A MCC 896-362-5886 ficou sem uso.
> - Frente `google-ads` ✅ mergeada (`5f7baf0`; portão local **1577 passed, 10 skipped**, `tsc` 0, node 137, build ok): migration **040** (4 tabelas `ads_*`), `app/ads/` (cliente só leitura v26, importação diária 06:00 idempotente, painel), rotas `/ads/*` (leitura vê; só admin importa), página **Google Ads** (custo por lead/reunião/venda por campanha, "onde o dinheiro vai sem retorno", aviso quando desligado/atrasado) e card em Configurações.
> - **Falta (Erick):** `bash ~/marketinghs-google-ads-producao.sh` (aplica a 040 2× e grava as 4 chaves sem imprimir) → Deploy de **api, worker e sistema**. Conferir: Configurações → Google Ads → "Testar conexão" e "Importar agora" (a 1ª traz 365 dias, pode demorar); na página, 08–14/12 tem que dar R$ 1.040,69. ⚠️ Suíte em produção só depois da 040 (`test_tabelas_ads_existem` falha sem ela).
> - ✅ **No ar (15/12, com permissão do Erick):** script rodado pela coordenadora (040 aplicada, 4 tabelas, 4 chaves), deploy de api, worker e sistema pelo EasyPanel. 1ª importação do worker na subida: `ok`, 971 linhas, 16/12/2025–15/12/2026; 08–14/12 = R$ 536,61 + R$ 504,08 = **R$ 1.040,69**, igual à tela do Ads. Falta só o Erick abrir a página Google Ads e olhar os números.
> - Perguntas 82–84. Conta do TI ficou com "Skip password when possible" **desligado** (pode religar).

> ## ▶️ 26/11 — captação da LP fechada; próximo: outro provedor de e-mail
>
> - ✅ **Funcionando (Erick, 26/11):** desde a virada (24/11 15:51) 4 conversões → 4 cards entregues no GrowthHS (sem dobro), avisos de lead `enviado`, UTM/gclid no card desde o deploy (13096). Só 13088 e 13089 sem UTM (anteriores ao deploy; correção opcional).
> - **▶️ Próximo (outro dia, com o Erick):** trocar o envio de e-mail **para a base** por outro provedor. O **Resend fica só para e-mail interno** (aviso de lead a vendas@ etc.). Começar por brainstorming: provedor, domínio/remetente (`healthsafety.com.br` na Cloudflare), o que hoje passa pelo Resend (campanhas, jornadas, aviso de lead) e como separar os dois caminhos.

> ## ▶️ 23/11 — jornada por site (para a virada do n8n da agência)
>
> - Frente `jornada-por-site` ✅ mergeada (`daa5cd8`; portão local **1512 passed, 9 skipped**, `tsc` 0, node 129, build ok, guarda 0): `entry_config.site_ids` = qualquer formulário do site, inclusive página nova; reconversão entra; regra 028 e a do agendamento (036) intactas. Migration **039** (só `CREATE OR REPLACE`). Seletor de site no criar/editar jornada — **não visto no navegador** (fica atrás de "Editar"); conferir quando o Erick montar a jornada.
> - **Falta (Erick):** `bash ~/marketinghs-migration-039.sh` **antes** do deploy de api e sistema (sem a 039, fluxo só com site vira "qualquer origem" e mandaria todo lead novo ao GrowthHS); montar a jornada "Páginas da agência → comercial" (Formulário enviado + site "Páginas da agência" + nó Enviar ao GrowthHS) e deixá-la **pausada**.
> - ✅ 23/11: 039 aplicada e deploy de api e sistema (Erick). Jornada **"Páginas da agência — lead para o comercial"** criada **pausada** (`9dd521f9-ed5c-475b-8219-de717b7a13a4`, `~/marketinghs-jornada-agencia.sh`): `site_ids` = Páginas da agência, nó único `handoff_growthhs`, reentrada 24 h; 0 execuções.
> - **▶️ 24/11 (manhã), combinado com o Sergio:** Erick manda print dos leads que entraram desde 23/11 (a 2ª da LP foi EPAMINONDAS ALMEIDA, 23/11 10:44); Sergio bate com o n8n e, se ok, desativa o n8n/Make. **Ativar a jornada no mesmo momento** (senão lead sem card). Claude: levantar os leads de site desde 23/11 para o print; depois conferir o 1º card e a janela.
> - ✅ **24/11 15:51 — virada feita.** Erick decidiu que o card fica na **lista 22** ("Lead Novo", Prospecção) — o n8n punha na 30 ("Diagnóstico e Proposta", Aquisição). Sergio desligando o n8n/Make; jornada ativada (`~/marketinghs-ativar-jornada-agencia.sh`). Último lead antes: Victor Hugo 13:47 (14 conversões de site desde 23/11, lista mandada ao Sergio); nenhum na janela. ✅ 1º card conferido: Camila Sabino Romero (LP, 17:42) → card **13088** na lista 22, origem `Captura pelo site [lp-contatos]`, um card só (n8n desligado). ⚠️ **Card sem UTMs e sem gclid** (o do n8n levava gclid): `montar_card` lê UTM de `leads` (NULL em lead de site) e o gclid só vem de `visitas` (a LP não tem `rastreio.js`; o gclid está na `page_url`). Frente `utm-no-card` ✅ mergeada (24/11; portão local **1533 passed, 9 skipped**): card leva o conjunto de UTMs da última conversão (cai nas do lead se ela não tem) e o gclid da visita ou, sem visita, o da `page_url`. **Falta (Erick):** deploy de api e worker; conferir UTM/gclid no próximo card da LP. Cards desde a virada (13088…) seguem sem UTM — corrigir no GrowthHS é à parte. Também saiu do admin o chat de IA flutuante (`e0a35ca`, deploy do sistema feito).
> - ✅ **26/11 — UTM/gclid no card conferido** (só leitura): deploy feito; card **13096** (LP, 25/11 14:24) com source/medium/campaign/term, `utm_params` e gclid iguais à conversão. 13095 (`/suporte`, direto) sem UTM — correto. Ficaram sem UTM só **13088 e 13089** (antes do deploy); dado deles está em `lead_conversions` — correção no GrowthHS é script à parte, se o Erick quiser.
> - **Virada (dia/hora a combinar com o Sergio):** Erick ativa a jornada, Sergio desliga o n8n/Make no mesmo minuto; conferir o 1º card (origem `Captura pelo site [<form_id>]` — avisar o Sergio). Leads da janela conferidos à mão.
> - Sobras (`docs/frentes/jornada-por-site.md`): texto do `EntryFormIdsCampo` em `ModoTesteCampo.tsx` ainda diz "só pelo identificador"; leitor vê id do site sem nome (`GET /sites` é admin).

> ## ▶️ 19/11 — LP da agência (`contatos.healthsafety.com.br`) fora do MarketingHS
>
> - Conferido (só leitura): a LP é um SPA React **sem `<form>`** (modal em 2 passos; campos com `id`, sem `name`; setor é Select do Radix). O envio é `fetch` para o n8n do Leão (`/webhook/health-safety-pipedrive`) e o Make; só o loader do RD está na página, nada do MarketingHS. O `rastreio.js` não enxergaria esse envio mesmo instalado (ouve `submit` e lê `FormData` por `name`).
> - Domínio **não** cadastrado: preflight de `contatos.healthsafety.com.br` em `/api/publico/site/conversao` volta sem `Access-Control-Allow-Origin`.
> - Saída (sem código nosso — o aviso a vendas já sai de toda conversão de site): (1) Erick inclui `contatos.healthsafety.com.br` no site "Páginas da agência" (Configurações → Sites); (2) Sergio põe um 3º `fetch` no envio da LP, ao lado do n8n/Make, para `POST https://marketinghs.healthsafetytech.com/api/publico/site/conversao` (`text/plain`, `{token, form_id, url, campos{nome,email,whatsapp,empresa,setor}, toque{utm, gclid, fbclid, referrer, url}}`, mesmo token do snippet). Conferir o 1º lead: card, campos, UTMs e `avisos_de_lead.status = enviado`.
> - ✅ 19/11 (tarde): domínio cadastrado pelo Erick; o Sergio pôs o 3º `fetch` na LP (bundle `index-CXaaboeY.js`, `form_id` `lp-contatos`). Conferido: POST sem e-mail da origem da LP volta 400 "E-mail ausente" (token e domínio aceitos). Banco externo em timeout — 1º lead real **não** conferido.
> - ✅ **23/11 — 1º lead da LP conferido** (só leitura): Letícia Silva, 20/11 01:34, `form_id` `lp-contatos`, canal `pago`; nome, e-mail, WhatsApp, empresa e setor ("Óleo e Gás / Energia") gravados; UTMs google/cpc/23883284143/"health and safety"; gclid só dentro da `page_url` (conversão não tem coluna `gclid`). Aviso `enviado` 01:35 a vendas@ + Nicholson. No GrowthHS: **um** card (13049, lista 30, `origin` "Landing Page Phoebus Lovable 01", com gclid), criado pelo n8n/Make da agência — sem dobro.
> - ⚠️ **Por que não há dobro:** não existe jornada para os sites (só as 2 da `phoebus`); nenhum `crm_handoffs` desde 16/11. Lead de site e da LP chega ao MarketingHS mas **não** vai ao GrowthHS por nós. A virada de 16/11 (jornada com `handoff_growthhs` + nutrição para "Páginas da agência" e o institucional) **não foi feita**. Antes de o Sergio tirar o envio direto, o Erick cria essa jornada; só então combinar a retirada.

> ## ▶️ 18/11 — aviso de lead por e-mail a vendas
>
> - Conferência das páginas da agência (16–18/11): os 9 leads que foram ao CRM direto chegaram também ao MarketingHS, com todos os campos (setor desde 16/11 14h35); só a Graziela (16/11, antes do snippet) ficou de fora. ⚠️ Na virada o `origin` do card vira `Captura pelo site [<form_id>]` em vez de `site-institucional-<página>` — **decidido (Erick, 18/11): fica no nosso estilo**; muda só se o Sergio pedir. Sergio vai testar nas LPs: URLs chegam 19/11 → incluir o domínio no site "Páginas da agência" e conferir campos, UTMs e gclid do 1º lead.
> - Frente `aviso-de-lead` ✅ mergeada (`1ba7272`; portão local **1483 passed, 9 skipped**, `tsc` 0, guarda 0): toda conversão de formulário (landing, site, agendamento) enfileira `avisos_de_lead` (038) na transação; o worker manda pelo Resend a `vendas@healthsafetytech.com` (editável no card "Aviso de lead" em Configurações → Integrações, com "Enviar teste"), `reply_to` = lead, sai ~60 s depois. Spec `docs/superpowers/specs/2026-11-18-aviso-de-lead-design.md`; pergunta 81; pendências em `docs/frentes/aviso-de-lead.md` (8 tentativas ≈ 2 h; ritmo não conta os avisos).
> - ✅ Em produção (18/11 15h30): 038 aplicada, deploy de api, worker e sistema, "Enviar teste" entregue em vendas@ (Resend: Delivered). **Falta:** conferir a 1ª conversão real (`avisos_de_lead.status = enviado`). Homo sem worker e com segredos vazios → não envia.

> ## ▶️ 16/11 — páginas da agência passam pelo MarketingHS
>
> - Decisão do Erick: as páginas da agência do Leão param de mandar lead direto ao CRM; mandam **só ao MarketingHS** (snippet `rastreio.js`, Configurações → Sites) e a jornada leva ao GrowthHS (nó `handoff_growthhs`) + fluxos de e-mail da RD. Mensagem enviada ao Sergio pedindo domínios/URLs e formulários.
> - Virada: cadastrar o site, jornada com handoff + nutrição, conferir os primeiros leads chegando; **só então** o Sergio tira o envio direto ao CRM e desliga os fluxos da RD (senão card e e-mail em dobro).
> - Risco aceito pelo Erick ("vamos ajustando"): o `sendBeacon` é sem retorno — lead que não chega (sem `Origin`, bloqueador) também não vira card. Saída futura: rota de captura com resposta para o formulário da página postar direto.

> ## ▶️ 29/10 (fim da tarde) — faxina técnica e lista para o grupo
>
> - Levantamento em `docs/arrumar-a-casa.md`. Barra do player corrigida (`d6d9adf`: `step="any"` + `progressoDaBarra`).
> - Frente `faxina-tecnica` ✅ mergeada (`8de88d1`; portão local **1437 passed, 9 skipped**, `tsc` 0, node 79, builds ok, guarda 0): régua do servidor para `arquivo_url` (400 ao salvar, descarte ao servir); `DELETE /videos/{id}` (409 se em uso) e `DELETE /videos/orfaos` (carência 1 h) com botão no editor; texto do tipo vídeo; rótulo no lugar da chave nas notas da captura normal (`rotulos_dos_campos` em `captura/campos.py`).
> - ✅ Deploy de api e sistema (29/10 14:31). ✅ Mensagem enviada ao grupo (30/10): Pixel ID + token CAPI, GA4 `G-` + conversão Ads, erro de certificado do `gtm.healthsafety.com.br`; decisões de indexar a página, Resend pago, dados que a conta de leitura vê, redes sociais.
> - **▶️ Aguardando o grupo.** Domínio: `healthsafetytech.com` é provisório — quando o `healthsafety.com.br` for para a Cloudflare, mover landings (e remetente) para o domínio oficial.
> - Depois: Erick tira `DATACORE_*` do env da api/worker → aí sai do `config.py`.

> ## ▶️ 29/10 (tarde) — vídeo próprio na landing
>
> - Frente `video-proprio` ✅ mergeada: upload de vídeo no editor (seção `video`, `arquivo_url` + capa), `GET/HEAD /publico/video/{id}` com Range (206/416, ETag, imutável), `<video playsinline>` com os controles do player fechado; bytea em `landing_videos` (037, `STORAGE EXTERNAL`); nginx 64M só no upload; balde próprio 600/min.
> - **Achado e corrigido na coordenadora:** `/publico/imagem/` estava no balde comum de 30/min — medido em produção, a 31ª imagem dava 429 (a `phoebus` carrega ~25). Balde próprio de 600/min. Portão local **1408 passed, 9 skipped**, `tsc` 0, node 77, builds ok, guarda 0.
> - Vídeo: `~/Downloads/video promo phoebus.mp4` (animação, 1080p, 34 MB) → `~/projetos/landing-phoebus/material/phoebus-promo-1080p.mp4` (8,3 MB, faststart), `-720p` (3,6 MB) e `phoebus-promo-capa.jpg`.
> - **Falta:** Erick roda `bash ~/marketinghs-migration-037.sh` + Deploy de api e sistema; sobe o vídeo e a capa no editor da `phoebus` (formato horizontal); conferir no iPhone.
> - Backlog (de `docs/frentes/video-proprio.md`): régua do servidor para `arquivo_url` em `captura/urls.py`; rota para apagar vídeo; descrição "Vídeo do YouTube…" no `SecoesEditor.tsx`; HEVC só com aviso.

> ## ▶️ 29/10 — Nicholson aprovou; GrowthHS de volta em produção
>
> - Nicholson aprovou a landing com agendamento. Pedido dele aplicado: faixa de números sem "770+ aparelhos conectados" e com "200 mil+" colaboradores (`~/marketinghs-phoebus-numeros.sh`, rodado).
> - ✅ **Virada feita** (29/10 09:42): GrowthHS ativo = **Produção**. Conferido antes: nenhum lead real da `phoebus` desde 28/10 14:12 UTC; produção completa (lista 22).
> - Frente `agendamento-robustez` ✅ mergeada (`5ca2843`; portão local **1366 passed, 9 skipped**, `tsc` 0, node 70, builds ok): M4 retry não cria 2ª tarefa nem 2ª sala (marca em `notes`, busca antes de criar); M5 "ALERTA NÃO ENVIADO" no log + varredura reenvia alerta sem `alerta_em`; M6 token no corpo (POST), rotas antigas `deprecated`.
> - ✅ Deploy de api, worker e sistema (29/10 10:11); rota nova no ar, worker sem erro. Frente `agendamento-painel` ✅ mergeada (portão local **1367 passed, 9 skipped**, `tsc` 0, node 70, builds ok, guarda 0): faixa "Reuniões agendadas que não ficaram prontas" no card do GrowthHS (admin; sem e-mail/token) e rotas antigas com token no caminho removidas. ✅ Deploy de api e sistema (29/10 10:37). Pedido ao HSGrowth (não bloqueia): `docs/pedido-hsgrowth-2026-10-29-idempotencia.md`.
> - Nome "Health & Safety" no convite: em andamento numa sessão do `hsgrowth-sistema`. Karolaine **não** entra na roleta (Erick, 29/10).

> ## ▶️ 29/10 (manhã) — perguntas só do agendamento
>
> - O Erick tirou funcionários/testes por dia/filiais do formulário da `phoebus` (11:09) e eles sumiram do modal também — sem `funcionarios`, ninguém agendava. Frente `agendamento-campos` ✅ mergeada (`0d65148`; portão local **1352 passed, 9 skipped**, `tsc` 0, node 69, builds ok): `config.agendamento.campos` = perguntas só do modal (etapa 2 = página + elas; validação, rótulos na nota e editor "Perguntas só do agendamento").
> - ✅ Em produção (29/10 08:40): script rodado (formulário com os 5, os 3 só no agendamento) e deploy de api, worker e sistema; bundles da landing e do editor conferidos com o código novo.
> - ✅ Decidido (Erick): a oferta "Agendar reunião" no obrigado do formulário normal some — fica só o botão da página, que sempre aparece (opção a).
> - GrowthHS segue em **homologação** até o Nicholson aprovar (decisão do Erick, 29/10).

> ## ▶️ 29/10 — agendamento no ar, esperando o OK do Nicholson
>
> - Em produção: 036 + campos `funcionarios`/`filiais` na `phoebus` (`~/marketinghs-agendamento-producao.sh`), GrowthHS v1.10.22, deploy de api/worker/sistema, roleta de produção (Adriana → Gislayne → Eduardo → Sandra → Miguel), agendamento LIGADO na `phoebus`. Teste do Erick funcionou (card 11248 na homologação).
> - ⚠️ **GrowthHS ativo no MarketingHS de produção = HOMOLOGAÇÃO** desde 28/10 11:12 (sem lead real desde então). Voltar para Produção em Configurações → Integrações antes de divulgar a landing.
> - ⚠️ O teste caiu na **agenda real da Adriana** (29/10 12h): a homologação do GrowthHS usa as mesmas caixas do Outlook. Ela cancela o evento. Roleta de **homologação** deve ficar só com o Erick (19).
> - Pendente: `docs/pedido-hsgrowth-2026-10-29-nome-da-empresa.md` ("Health & Safety", não "… Tech", no convite/lembrete/tela da sala) numa sessão do `hsgrowth-sistema` + deploy. Rodapé do admin já corrigido (`99f267f`). Sobra: nota do formulário normal ainda mostra a chave do campo extra (`growthhs.py`/`entrega.py`).
> - **Próximo:** Erick mostra ao Nicholson; ajustes que ele pedir.

> ## ✅ 28/10 — agendamento de reunião na landing (pedido do Nicholson)
>
> - Spec `docs/superpowers/specs/2026-10-28-agendamento-reuniao-design.md`, plano `docs/superpowers/plans/2026-10-28-agendamento-reuniao.md`. Lead com **mais de 400 funcionários** marca sozinho reunião na **sala de vídeo do GrowthHS**; roleta de reunião no MarketingHS (primeiro livre da fila; pulado guarda a vez); card nasce na **lista 28** com vendedor, nota, reunião e convite; e-mail ao vendedor. Sem código de confirmação por e-mail (decisão do Erick).
> - **GrowthHS** (sessão `hsgrowth-sistema`, v1.10.22 `54407ed`, homologação): `/integration/vendedores`, `/integration/agenda`, `daily-room` por integração. **Azure:** RBAC para aplicativos no Exchange — `Application Calendars.ReadWrite` do app "HSGrowth CRM" restrita ao grupo `agenda-vendedores@healthsafetytech.com` (`~/exchange-agenda-vendedores.ps1`). **Provado na homologação:** agenda lida (compromisso de teste ocupado), cards 11244–11246 na 28 com vendedor 19, evento no Outlook do vendedor como organizador, convite no Gmail (`DAILY_DEV_MODE=false` em homo).
> - Frente `agendamento` ✅ mergeada (`6e6c64f`; portão local **1341 passed, 9 skipped**, `tsc` 0, node 63, build ok, guarda 0). Migration **036** (NÃO aplicada em produção).
> - ✅ Task 11 (28/10, tarde): ponta a ponta pela landing (local + GrowthHS de homologação) — modal, grade batendo com o Outlook, card 11247 na 28 com nota e reunião, convite no Gmail, e-mail ao vendedor; nenhum crm_handoffs. Frente `agendamento-ajustes` ✅ mergeada (`4f25d85`; 1345 passed, node 65): rótulo no lugar da chave, ids do modal, "vai chegar em instantes". Testes da homologação apagados.
> - **Falta:** script do Erick `~/marketinghs-agendamento-producao.sh`: 036 + config da `phoebus` (campos `funcionarios`/`filiais`, bloco `agendamento`) + roleta de produção; deploy de api, worker e sistema; GrowthHS v1.10.22 em produção. Backlog em `docs/frentes/agendamento.md` (M4 idempotência de tarefa/sala, M5 alerta sem Resend, M6 token na URL). Grupo do Exchange tem `sdr50@` (Miguel) e não tem a Karolaine (`sdr30@`) — conferir quem entra na roleta.

> ## ✅ 27/10 (noite) — ajustes do Nicholson na landing
>
> - Frente `landing-nicholson` ✅ mergeada (`eabc571`; portão local **1233 passed**, node 99, `tsc` 0, builds ok): rodapé com 4007-1507* (nota do site oficial) e (81) 98177-1177; player do YouTube fechado (controles nossos, camada que pega todo clique, capa na pausa e no fim, para 1,5 s antes do fim); "Quem já usa" em 4 colunas. Vídeo trocado para `sByexR1w9vw` por `~/marketinghs-landing-video.sh`.
> - Limite: título/"Mais vídeos"/logo do YouTube aparecem ~3 s no início (não clicáveis). Saída definitiva: hospedar o MP4 (pergunta ao Erick). iPhone real não conferido.
> - ✅ Deploy da api feito (27/10, fim do dia).
> - **▶️ Amanhã (28/10), combinado com o Erick:** agendamento de reunião na landing (ele manda o site de referência) e possivelmente ajustes no formulário. Em aberto: hospedar o MP4 do vídeo; conferir o player num iPhone.

> ## ✅ 27/10 (tarde) — papel `leitura` (conta do Sergio, agência do Leão)
>
> - Pedido do Nicholson: o Sergio olha o sistema sem alterar. Frente `papel-leitura` ✅ mergeada (`711cb6d`; portão local **1229 passed, 9 skipped**, `tsc` 0, guarda 0, builds ok).
> - Três travas: rota (`usuario_atual` dá 403 a toda escrita do leitor, exceto `enriquecimento` e `tags-por-contato`, que são leitura em POST), transação READ ONLY na `sessao()`, e `has_role(uid,'admin')` verdadeiro para o leitor só em transação READ ONLY (034). A 035 esconde contato excluído do leitor (política restritiva em `leads` + 18 tabelas).
> - Fora do leitor: Configurações, usuários, chaves, IA, Importar e toda exportação de contatos.
> - **Falta:** Erick roda `bash ~/marketinghs-migrations-034-035.sh`, deploy de api e sistema, cria a conta em Configurações → Usuários com papel Leitura.
> - Pergunta aberta (LGPD): o leitor vê a base ativa inteira com e-mail/telefone pela API; mascarar ou limitar é decisão do Erick/Nicholson. Detalhes em `docs/frentes/papel-leitura.md`.

> ## ✅ 27/10 — Phoebus no ar, GrowthHS em produção, e-mails do RD
>
> - Landing `/p/phoebus` no ar (script `~/marketinghs-criar-landing-phoebus.sh`), WhatsApp (81) 98177-1177, política `privacidade.cfm`, `noindex`.
> - **Virada do GrowthHS para PRODUÇÃO** (27/10 11:30): automação 18 de vendedor (integracao2), 19–23 da volta, segredo de produção; jornada `Phoebus — lead para o comercial` ativa; jornadas da prova arquivadas.
> - RD lido (só leitura): 25 e-mails em `~/projetos/rd-emails/rd-emails.json`, fluxos em `~/projetos/rd-emails/fluxos.md`; viraram 25 templates `RD — …` (categoria `rd`) + 15 arquivos em produção (`~/marketinghs-templates-rd.sh`).
> - Na `main` (`2f384a5`, suíte local **1195 passed**): `{{primeiro_nome}}`, ícone da landing, reply-to (`EMAIL_REPLY_TO`), delay em dias úteis e saída da jornada por status. ✅ Deploy de api, worker e sistema (27/10).
> - ✅ Remetente "Health Safety - Bafômetros Automatizados" <contato@mkt.healthsafetytech.com> + reply-to `hs@healthsafety.com.br` (domínio `healthsafety.com.br` fica para depois); envio de teste conferido pelo Erick (nome e Responder ok; Outlook bloqueia imagem de remetente não confiável, como em qualquer remetente externo). ✅ Jornada `Phoebus — Boas-Vindas e Nutrição (RD)` ativa (`~/marketinghs-remetente-e-nutricao.sh`, gerada por `~/projetos/rd-emails/gerar_jornada.py`): boas-vindas → 4 dias → nutrição 001–016 em dias úteis, `once`, sai em Venda realizada. Faltam do RD: fluxos Brevo, fichas e e-book (dependem da captação do site e de listas).
> - Para depois (Erick): tráfego para a página (anúncio aponta para a do Leão), tags GA4/Ads, rótulo no lugar da chave na nota do card, aviso ao gestor. Achado: o GA4 da página do Leão falha (certificado inválido em `gtm.healthsafety.com.br`).

> ## ▶️ PRÓXIMA SESSÃO — combinado com o Erick (26/10/2026, fim do dia)
>
> 1. **Primeira landing REAL, focada no Phoebus** — em andamento (26/10, tarde).
>    Material e texto em `~/projetos/landing-phoebus/` (`texto-v1.md`,
>    `imagens/`, prévias PNG). Frente `landing-secoes` ✅ mergeada (`29bec5d`):
>    `config.secoes` com 8 tipos + editor; portão local **1064 passed, 9
>    skipped**, node 84, `tsc` 0, guarda 0. Sem migration. Falta: ajustes do
>    Erick na prévia, deploy de api e sistema, criar a página em produção.
>    Frente `landing-visual` ✅ mergeada (`7508b11`): visual novo (topo marinho com foto,
>    Plus Jakarta Sans, comparativo em painel, logos em cor); a casca carrega a fonte.
>    Frente `landing-confianca` ✅ mergeada (`2365fc3`, 27/10): cabeçalho com logo, rodapé,
>    seções `certificacoes`/`depoimentos`/`video`; portão local 1114 passed, node 94, `tsc` 0.
>    Config conferida: `scratchpad/config-phoebus-v3.json` da sessão (imagens locais — subir
>    pelo editor em produção). WhatsApp e consentimento da página: decisão do Erick.
>    Texto original do item: (um aparelho só). Com
>    calma: o Erick traz muito material e criamos juntos texto, imagem,
>    formulário e jornada. O editor de hoje é de uma seção (título,
>    subtítulo, texto, imagem, CTA, campos, WhatsApp, obrigado) — se o
>    material pedir mais, isso vira frente.
> 2. ✅ **Nota de abertura no ar e provada** (26/10): lead novo
>    `healthsafetyti+lead2@gmail.com` pela `phoebus-prova` → card **11243**
>    com vendedora (Adriana), origem `Landing Page phoebus-prova` e nota
>    multilinha. Sobras pequenas: (a) "Respostas do formulário" mostra a
>    CHAVE do campo extra (`ja_faz_testagem`), não o rótulo — resolver na
>    landing do Phoebus; (b) no GrowthHS a nota aparece "3h atrás" logo
>    depois de criada (fuso do `created_at` da nota lá — pedido ao HSGrowth).
> 3. **Pedido ao HSGrowth** (`docs/pedido-hsgrowth-2026-10-26.md`): XSS
>    nas anotações do card — corrigir antes da virada, numa sessão do
>    `hsgrowth-sistema`.
> 4. Os 7 `base_real` contra produção, desligar a landing/jornada de teste
>    (`bash ~/marketinghs-teste-landing.sh desligar`) e a **virada**.
>
> **DataCore fora (26/10, pergunta 80):** os 2.104 contatos `datacore`
> apagados por `~/marketinghs-apagar-datacore.sh` (backup em
> `~/backups/marketinghs-datacore-20261026-134405/`, 2.104 contatos,
> eventos e identidades). Sobraram 7 contatos (teste, landing, CSV, 1
> excluído). Frente `sem-datacore` ✅ na `main` (`67cf33b`): sincronização
> fora da tela e da API, CRM recusa origem `datacore` (código + gatilho da
> 033). ✅ 033 aplicada e deploy feito (26/10, 14:21); `/api/datacore/sincronizar`
> dá 404. Pendente: `DATACORE_*` saem do `.env` de api/worker, depois de `config.py`.
>
> ### Combinado de 23/10 (itens 1–3 feitos em 26/10)
>
> Uma coisa de cada vez, nesta ordem, tudo ainda na **homologação**:
> 1. **Automação de vendedor:** duplicar a automação 14 ("Atribuir
>    Vendedor") com `triggered_by_user_id: 28` (integracao2) no GrowthHS de
>    homologação — o Erick faz na tela; conferir que card novo do
>    MarketingHS ganha vendedor.
> 2. ✅ **Bateria completa** (26/10): 988 passed + 1 falha em 1h13 — o
>    `test_handoff_banco` ainda esperava a linha única de `growthhs_config`
>    de antes da 030; corrigido para "uma por ambiente", 21 passed nos dois
>    arquivos. Item 1 feito pelo Erick (automação duplicada com o usuário 28).
> 3. **Rodada de testes de leads:** vários leads diferentes; duplicados com
>    informação diferente (o card aberto é atualizado + nota?); mais
>    movimentos (reunião, ganho, perdido, No Show → reagendar); incluir uma
>    conversão por landing page para ver a origem `Landing Page <slug>`.
>    Conferir cada um pelo banco e pelo card.
>    **Em andamento (26/10):** card novo com vendedor ✅ (11242, Gislayne);
>    reconversão pela `phoebus-prova` atualizou o 11242 + nota ✅; reunião
>    agendada ✅. Abertas as frentes `reconversao-dados` (pergunta 73: o que
>    o lead digita na reconversão se perdia) e `growthhs-perdido` (pergunta
>    74: status "Negócio perdido" + evento de No Show) — ✅ as duas
>    mergeadas, 031/032 aplicadas, deploy feito, 3 automações novas no
>    GrowthHS de homologação. No 11242: reconversão com dados diferentes →
>    nota com "Informou nesta conversão" ✅; Reagendamento → "No Show no
>    GrowthHS", status mantido ✅; volta a Agendado → nova reunião ✅;
>    Perdido (lista 33) → status "Negócio perdido" ✅. Aberta a frente
>    `nota-do-vendedor` (pergunta 79: a descrição do card não aparece no
>    GrowthHS — o que é do vendedor vai em nota). Landing `phoebus-prova` e jornada "Aviso
>    ao comercial" estão LIGADAS — `bash ~/marketinghs-teste-landing.sh
>    desligar` no fim.
> 3b. **Próximo item, logo depois de juntar as frentes (pedido do Erick,
>    26/10): testes num Postgres local** (Docker, schema de produção sem
>    dado). A suíte leva 1h13 porque cada teste fala com o banco do
>    EasyPanel pela internet (~4 s/teste) e as frentes fazem fila para
>    rodar. Banco local por frente tira a fila e o teste de produção;
>    testes que dependem de dado real vão precisar de semente ou ajuste.
> 4. Tudo certo → **virada para produção** (segredo do webhook de produção,
>    automações da volta e de vendedor no GrowthHS de produção, "Usar este
>    ambiente" na aba Produção).
>
> Pendências menores: origem do card 11240; `ti@healthsafety.com.br` ficou
> "Venda realizada" (voltar para Lead por script, se o Erick quiser).

> ## ✅ GrowthHS real provado na homologação (23/10/2026)
>
> MarketingHS de produção → GrowthHS de homologação (ambiente ativo:
> homologação; produção cadastrada, inativa, sem segredo do webhook).
> - "Enviar ao comercial" de `healthsafetyti@gmail.com` → card **11239**
>   novo (pessoa 6425), em 13 s.
> - `ti@healthsafety.com.br` (mesma pessoa 6425 lá) → atualizou o card
>   aberto 11240 + nota; depois de o Erick desvincular a pessoa do card,
>   criou o **11241** — a busca é pela pessoa, confirmado.
> - Card 11241 → lista 28: lead "MQL - Reunião agendada"; ganho: "Venda
>   realizada" (automações da volta no board 7, webhook `/homologacao`).
> - Em aberto: de onde veio o 11240 (não fomos nós); origem
>   `Landing Page <slug>` ainda não vista (só envio manual, origem
>   `MarketingHS`); `ti@healthsafety.com.br` ficou "Venda realizada".
>
> **Virada para produção:** suíte inteira → segredo do webhook de produção +
> automações da volta no GrowthHS de produção → automação 14 duplicada com o
> usuário 28 → "Usar este ambiente" na aba Produção.

> ## 🔀 GrowthHS: homologação e produção salvos lado a lado (23/10/2026)
>
> Configurações → Integrações → GrowthHS tem duas abas (Homologação e
> Produção), cada uma com campos, "Testar" e URLs do webhook próprios
> (`/publico/growthhs/webhook/{ambiente}`, segredo por ambiente), e o botão
> "Usar este ambiente" com confirmação. Card id carimbado com o ambiente
> (030). Spec `docs/superpowers/specs/2026-10-23-growthhs-dois-ambientes-design.md`;
> registro em `docs/frentes/growthhs-ambientes.md`.
> 030 aplicada; testes do GrowthHS **294 passed**.
> ⚠️ **Suíte inteira pendente** — o Erick adiou (23/10); rodar antes da
> virada para produção.

> ## 🔌 GrowthHS real na `main` (22/10/2026, madrugada)
>
> A frente `growthhs-real` trocou o receptor de teste pela API normal do
> GrowthHS (client-credentials → pessoa por e-mail exato → card aberto nos
> boards conferidos é atualizado + nota; senão card novo na lista 22) e
> ganhou o webhook de volta assinado (`POST /publico/growthhs/webhook`,
> evento amarrado à lista assinada, janela de ±10 min). Spec
> `docs/superpowers/specs/2026-10-22-growthhs-real-design.md`; estado e
> checklist da virada em `docs/frentes/growthhs-real.md`.
> 029 aplicada; suíte **950 passed**; push `05eee18`.
>
> **Próximos passos (um por vez, Erick):** deploy de api/worker/sistema →
> `bash ~/marketinghs-growthhs-limpar-ids-da-prova.sh` (tira o card 26
> inventado pelo receptor de teste) → Configurações → GrowthHS apontando
> para `https://homo-growthhsapi.healthsafetytech.com` (client 5, lista 22,
> boards 6 e 7, reunião 28, ganho 32) + "Testar" → automações da volta no
> board 7 da homologação → prova curta. Virada para produção = trocar a
> config + duplicar a automação 14 com o usuário 28.

> ## ✅ Ajustes da prova no ar (22/10/2026, fim do dia)
>
> `ajustes-prova` (A1–A8) + volta ao destino no 401 (`?de=`) + conserto das
> saídas, tudo em `6550ab8`, com deploy de api, worker e sistema e a 028
> aplicada. Suíte **804 passed**; banco limpo (leads 2.109 = 2.107 + `+site`/`+ficha`
> da prova).
>
> ⚠️ **Achado:** os testes de `rodar_saidas` gravam linha de verdade em
> `journey_saidas`, e o worker de produção (sem filtro) as pegava antes do
> teste. Pode ter tentado webhooks de teste para `exemplo.invalid`/`gancho.exemplo.com` (sem log para confirmar).
> No Resend não saiu nada da suíte (conferido pelo Erick). Agora a linha de
> teste nasce com `journey_node_id = saidas.NO_DE_TESTE` e só sai com `somente=`.
> **Regra:** teste que grava fora da transação revertida precisa de uma marca
> que o worker de produção ignore.
>
> **Pendente antes de liberar para fora:** endpoint real do GrowthHS
> (`hsgrowth-sistema`), base legal D3, quem cola o script no site, `ti@` com
> status "Venda realizada" (voltar para Lead?), um card por e-mail quando o
> telefone é o mesmo (A3).

> ## ✅ Prova de substituição do RD — RODADA em produção (22/10/2026)
>
> Os 12 passos do `docs/prova-rd/roteiro.md` passaram, com os e-mails internos
> (`healthsafetyti@gmail.com`, `ti@healthsafetytech.com` e `+site`/`+ficha`):
>
> | Passo | Resultado |
> |---|---|
> | 1 visita nos números | ✅ |
> | 2 consentimento (recusa sem; grava texto/versão/IP/UA com) | ✅ |
> | 3 boas-vindas → nutrição 1 → nutrição 2 (10 min) | ✅ chegou na caixa de entrada (Outlook) |
> | 4 aviso interno com os dados e link da ficha | ✅ |
> | 5 card no "GrowthHS" | ✅ no **receptor de teste** — endpoint real pendente no `hsgrowth-sistema` |
> | 6 ficha técnica com o PDF | ✅ (depois do conserto do editor, abaixo) |
> | 7 formulário de outro domínio, com o script do RD junto | ✅ envio original intacto; `prova_cap_phoebus`, canal "pago" |
> | 8 mesmo e-mail de novo | ✅ não duplica, não sobrescreve, conta conversão |
> | 9 volta do CRM | ✅ Lead → Reunião agendada → Venda realizada; não volta |
> | 10 descadastro no meio da nutrição | ✅ nutrição seguinte `suppressed` |
> | 11 números por página/canal | ✅ batem |
> | 12 antimeta (0 e-mail fora da lista) + limpeza | ✅ |
>
> **Achados na prova:**
> - 🔴→✅ **Editor de template apagava o conteúdo** de template criado fora do
>   editor (abria o modelo padrão; salvar gravava por cima). Consertado no
>   mesmo dia (`9d7b542`, deploy do sistema): abre o HTML num bloco, com aviso.
>   A ficha foi restaurada por `~/marketinghs-prova-rd-ficha.sh`.
> - `healthsafetyti@gmail.com` está descadastrado desde 02/10 (teste do R0) —
>   o sistema respeitou (boas-vindas `suppressed`).
> - Canal: UTM de origem desconhecida (`utm_source=teste`) cai em "direto";
>   deveria ser uma categoria de campanha.
> - A prévia da landing dentro do editor conta visita.
> - Taxa de conversão passa de 100% quando a mesma pessoa testa com vários
>   e-mails (conta visitante único) — esperado em teste.
> - O receptor de teste devolve o mesmo `card_id` para leads diferentes.
> - O `ti@` ficou com estágio "Venda realizada" (passo 9).
>
> **Falta (Erick):** `PROVA_RECEPTOR_TESTE=false` + deploy da API; parar o
> serviço `prova-site` no EasyPanel; revogar a chave de API `prova-rd-crm`.
>
> **Antes de liberar externamente (RD em paralelo):** ver o bloco abaixo.

> ## 🧪 Prova de substituição do RD — código pronto na `main` (22/10/2026)
>
> **O quê:** landing `phoebus-prova` + captura de formulário de outro site
> (`rastreio.js`) + consentimento + jornadas em **modo teste** (boas-vindas →
> nutrição, ficha técnica em PDF, aviso por e-mail, envio ao GrowthHS pelo
> receptor de teste) + números por página + volta do CRM. Spec
> `docs/superpowers/specs/2026-10-21-prova-substituir-rd-design.md`, plano
> `docs/superpowers/plans/2026-10-21-prova-substituir-rd.md`, inventário do RD
> em `docs/inventario-rd.md`.
>
> **Estado:** as 4 frentes + roteiro mergeadas; migration **027 aplicada**;
> suíte única do código integrado **786 passed** (56 min, leads 2.107 antes e
> depois); portão do front ok (55 testes node, `tsc` 0, guarda 0, builds).
> Seis revisões de segurança automáticas tratadas (XSS no link, página de teste
> fora da origem do admin, SSRF + DNS rebinding no webhook, cache do token).
>
> **Falta (Erick, em ordem — detalhe em `docs/prova-rd/roteiro.md`):**
> 1. Deploy de `marketinghs-api`, `-worker` e `-sistema` (tudo junto: o front
>    novo sem o backend novo descartaria o modo teste em silêncio).
> 2. `PROVA_RECEPTOR_TESTE=true` só na API + deploy da API. Conferir o nome
>    interno da API no EasyPanel (o `receptor.sql` supõe
>    `http://erick_marketinghs-api:8000`).
> 3. Serviço estático no EasyPanel servindo `prova-site/`, domínio próprio.
> 4. Chave de API com escopo escrita (passo 9).
> 5. `bash ~/marketinghs-prova-rd.sh semear <dominio> E1,E2,E3 [whatsapp]`,
>    esperar 1 min; `bash ~/marketinghs-prova-rd.sh receptor`.
> 6. Subir o PDF da ficha (Templates → Arquivos) e trocar `{{LINK_DO_PDF}}`.
> 7. Claude confere as telas (só leitura) e o Erick roda os passos 1–12;
>    no fim `conferir` (antimeta = 0 linhas), `limpar`, `conferir`.
> 8. Depois: receptor desligado, serviço estático parado, chave revogada,
>    ✅/❌ por passo aqui.
>
> **Antes de liberar externamente** (com o RD rodando junto): pergunta 62
> (jornada sem filtro × site), D3 (base legal), endpoint `POST
> /integration/cards` no `hsgrowth-sistema` (contrato atualizado em
> `docs/contratos/`), entrega ao CRM reconferir o modo teste na saída
> (pergunta 66), login que perde `?contato=` (`ProtectedRoute.tsx`).


> ## 🌅 Comece por aqui — fechado em 07/10/2026
>
> **Em produção** (https://marketinghs.healthsafetytech.com, projeto `erick`):
> R0, R1, R5 parte 1 e R6 parte 1. Migration **026** aplicada e deploy de
> api/worker/sistema feitos pelo Erick em 07/10. Teto de envio 90/dia e 90/h
> (plano gratuito do Resend). Nenhuma frente aberta.
>
> **Plano:** `docs/raio-x-rd.md` (lotes R0–R10, decisões D1–D8). Tudo o que
> sobra no plano depende de alguém de fora:
>
> | Espera | Destrava |
> |---|---|
> | **Nicholson — D1** (funil) | resto do R5 (funil, régua com decaimento, modelo "pediu demonstração") |
> | **Nicholson — D2** (campos) | R4 |
> | **Nicholson — D3** (base legal + URL da política) | R2 → R3 (captura no site, troca o RD) e R10 |
> | **Nicholson — D4** (e-mail de nota fiscal) | ⚠️ campanha para a base — **não mandar** até decidir |
> | **Nicholson — D5** (mídia paga: canais) | R10 Google e Meta (estado técnico em `raio-x-rd.md`, seção "Google e Meta") |
> | **Nicholson — D6, D8** (quem opera; Resend Pro × SES) | papel de operador; R9 |
> | **Acesso ao RD (D7)** — prometido para 05/10, não veio | inventário → R7 (migração) |
> | **Conta admin temporária** para o Claude | conferir as telas de R1 e R5 (lista abaixo) |
>
> **Telas sem conferir** (nenhuma conta para o Claude desde 02/10): campanha
> em `sending`/`paused`/parada (R1); `/admin/contacts` com o seletor
> Novos/Recorrentes em 1024/1280/1440; ficha de não-hotlead (botão "Enviar ao
> comercial" no cabeçalho, sem P1–P4); `/p/<slug>` (isca invisível, envio
> grava); `/automations` → "Formulário enviado" com seletor de página;
> construtor "+" → "Remover tag"/"Mudar status".
>
> ✅ **`faxina-r5` na `main` (07/10, `c269872`), sem migration:** jornada
> robusta (`change_status` ignora excluído; erro que não se cura falha na
> hora — `ErroDefinitivo`), tag sem caixa (também a do slug), tela
> **Configurações → Resend → Ritmo de envio** (`/config/envio/ritmo`), texto
> da API sobre a origem, sobras do front. Suíte na branch 527 passed, leads
> 2.107 antes e depois; portão depois do merge ok. **Precisa deploy de
> `marketinghs-api`, `-worker` e `-sistema`.** Perguntas 58–60. Tela a
> conferir (só leitura — salvar grava em produção): o ritmo mostrando 90/dia e
> 90/h "gravado".
>
> ~~**O que dá para fazer sem ninguém — "faxina R5"**~~ (feito, acima):
> `ApiDocumentation.tsx` descrever a regra da origem e o `form_submitted` da
> conversão pela API (só texto, nunca URL/payload); `change_status` olhar
> `deleted_at`; status inexistente falhar na hora em vez de 3 tentativas;
> `_aplicar_tag` comparar sem caixa (como o `remove_tag`); comentário velho em
> `dashboard/pontuacao.ts` (linhas 8–9); `onlyReconversions` órfão em
> `useDashboardFilters`; `deleted_at` no tipo `Lead` (`useLeads.tsx`); tela
> para editar o ritmo de envio (Configurações → Resend).
>
> ✅ **Conta do Claude permanente (07/10)** — `~/criar-conta-claude-marketinghs.sh`
> (senha só em `claude-admin.env`, o Claude não lê; reexecutar troca a senha).
> ✅ **`conferencia-telas` na `main`:** URL do webhook do Resend certa na tela
> (`FRONTEND_URL` + `/api/publico/webhook/resend`), Contatos em 390 px sem
> estourar, `conferir-telas.mjs` com `--abrir "<painel>"` (lista permitida,
> recusa ação, bloqueia todo não-GET da API) e `--clicar-linha` (ficha).
> **Precisa deploy de `marketinghs-api` e `-sistema`** (junto com a faxina).
> ✅ **CT-1 na `main`:** ficha abre com foco no título (`onOpenAutoFocus`), não
> no "Enviar ao comercial".
> ✅ **Deploy de 07/10 conferido em produção** (conta do Claude, `conferir-telas`):
> Ritmo de envio mostra 90/dia e 90/h "gravado" (padrão nos outros), URL do
> webhook com `https` e `/api`, Contatos em 390 px sem estourar, seletor
> Todos/Novos/Recorrentes em Filtros, ficha sem P1–P4 e sem anel de foco no
> "Enviar ao comercial" (antes do deploy, aberta igual, tinha), diálogo "Novo
> fluxo" ok. ⚠️ Filtros de Contatos ainda têm Modal, Faturamento e
> Qualificação da dn.ia — entra no R4 (D2).
>
> **Perguntas abertas:** 41–61 em `docs/perguntas-abertas.md`, todas com
> opção assumida — boa pauta para a conversa com o Nicholson junto do D1–D8.
> ⚠️ Suíte pytest: ~36 min no banco de **produção**, sozinha, `timeout -s
> KILL 3600`, máquina acordada (a de 05/10 "travou" 47 h por suspensão);
> `count(*) FROM leads` igual antes e depois (2.107 em 07/10).

> ## ✅ 05–07/10/2026 — R5 sem decisão (coordenadora)
>
> Erick fez o deploy do `marketinghs-sistema` e rodou o teto de envio. Sem
> acesso ao RD nem conversa com o Nicholson ainda. Abertas `r5-jornadas`
> (backend + automações) e `r5-contatos` (contatos, ficha, landing).
>
> ✅ **`r5-contatos` na `main`:** P1–P4 do navegador fora (Hot/Warm/Raw só da
> `etiqueta` do banco; ficha mostra Pontuação e Etiqueta do banco), "Enviar
> ao comercial" para qualquer contato (só no cabeçalho — pergunta 51),
> seletor Todos/Novos/Recorrentes em Contatos, campo-isca `website` na
> landing. Portão depois do merge: guarda 0, `tsc` 0, `vite build` e
> `build:landing` ok. **Precisa deploy do `marketinghs-sistema`.**
> Sobras pequenas: comentário velho em `dashboard/pontuacao.ts` (linhas 8–9);
> `onlyReconversions` sem quem escreva em `useDashboardFilters`; tipo `Lead`
> sem `deleted_at` (`useLeads.tsx`, cast na ficha).
> Telas a conferir: `/admin/contacts` (seletor em 1024/1280/1440), ficha de
> não-hotlead (botão no cabeçalho, sem P1–P4), `/p/<slug>` (isca invisível,
> Tab pula, envio grava).
>
> ✅ **`r5-jornadas` na `main` (07/10, `61313ed`):** nós "mudar status" e
> "remover tag", gatilho "Formulário enviado" com filtro opcional por página
> (reconversão publica o evento; só entra em fluxo filtrado), `POST
> /publico/conversao` sem sobrescrever UTMs/`source`. Suíte na branch: 487
> passed, 7 skipped (os da 026), leads 2.107 antes e depois. Portão depois do
> merge: guarda 0, `tsc` 0, builds ok, `test_r5_jornadas`+`test_captura` 42
> passed. ⚠️ **Ordem do deploy:** 1) `bash ~/marketinghs-migration-026.sh`
> (três `true`); 2) deploy de `marketinghs-api` e `marketinghs-worker`;
> 3) deploy do `marketinghs-sistema`. Perguntas 53–57. Sobras: status
> inexistente re-tenta 3×; `change_status` não olha `deleted_at`;
> `ApiDocumentation.tsx` não descreve a regra nova da origem.
> ⚠️ A 1ª suíte de 05/10 "travou" 47 h — foi a máquina suspensa no meio, não
> a trava; rodar suíte longa com a máquina acordada.
> Telas a conferir: `/automations` → novo fluxo → "Formulário enviado"
> (seletor de página), construtor "+" → "Remover tag"/"Mudar status", card de
> entrada com "— página X".
>
> **R5 sem decisão: fechado.** Próximo: o que vier do RD/Nicholson (D1–D8);
> sem isso, o resto do R5 depende de D1.

> ## 📜 Fechamento de 02/10/2026 (fim da tarde) — substituído pelo bloco de 07/10
>
> **Onde estamos.** MarketingHS **em produção** desde 02/10 em
> https://marketinghs.healthsafetytech.com (projeto `erick` do EasyPanel:
> `marketinghs-api`, `-sistema`, `-worker`, `-banco`). Banco zerado e
> ressincronizado com o DataCore (2.104 + 3 de teste "Equipe TI"; 295 com
> e-mail, contando os de nota fiscal). Resend no domínio
> `mkt.healthsafetytech.com` (plano **gratuito**, só para teste). Primeiro
> envio interno validado de ponta a ponta. Conta `claude.dev` **apagada** — não
> há conta para conferir tela (pedir ao Erick uma temporária se precisar).
>
> **Norte novo (02/10):** substituir o **RD Station** com foco em **captar
> lead NOVO** — plano inteiro em `docs/raio-x-rd.md` (lotes R0–R9, decisões
> D1–D8). Feito e em produção: **R0** (a landing dava 405 e não captava nada;
> descadastro de um clique; importação sem automação; gatilho
> `form_submitted`; regra sem tag), **R1** (ritmo/aquecimento do worker,
> pausar/retomar/parar campanha, captura não destrutiva, primeiro toque,
> honeypot no servidor), **R6 parte 1** (painel sem o funil da dn.ia, "Leads
> novos" como número principal).
>
> **Pendências do Erick:**
> 1. Deploy do **`marketinghs-sistema`** (os botões de pausar/parar campanha
>    da R1 ainda não estão na tela). ⚠️ O classificador da sessão barra deploy
>    de produção pela coordenadora — o Erick clica Deploy no painel.
> 2. Rodar `bash ~/marketinghs-teto-envio.sh` (teto 90/dia e 90/h, por causa
>    do plano gratuito do Resend).
> 3. Conversa com o Nicholson: decisões **D1–D8** do raio-x (funil, campos do
>    formulário, base legal/política, ⚠️ **e-mail de nota fiscal — não mandar
>    campanha para a base até decidir**, mídia paga, quem opera, acesso ao RD,
>    provedor de envio Resend Pro × Amazon SES).
>
> **Acesso ao RD:** o Nicholson disse (02/10) que vê na **segunda, 05/10**.
> Quando chegar: inventário (leads, formulários, LPs, automações, volume) →
> reordenar o `docs/raio-x-rd.md` → R7 (migração).
>
> **Próxima frente (não depende do Nicholson nem do RD) — "R5 sem decisão":**
> nós de jornada "mudar status" e "remover tag"; evento de conversão por página
> (`page_slug`) para "pediu demonstração" disparar na hora; uma pontuação só
> (sai o P1–P4 do navegador da ficha e do `useLeadQualification`); "Enviar ao
> comercial" para qualquer etiqueta; Contatos com o seletor
> Novos/Recorrentes (pergunta 42); campo-isca `website` no formulário da
> landing e `POST /publico/conversao` sem sobrescrever UTMs (pergunta 50).
> Depois, com as decisões: R2 (LGPD) → R3 (captura no site, troca o RD) → R4
> (campos B2B).
>
> **Perguntas abertas:** 41–50 em `docs/perguntas-abertas.md` (todas com opção
> assumida). **Frentes:** nenhuma aberta (`docs/frentes/README.md`).
> ⚠️ A suíte pytest leva ~35 min e bate no banco de **produção com dado real**:
> só apagar o que o teste criou, por id; `count(*) FROM leads` igual antes e
> depois; nunca duas suítes ao mesmo tempo (uma travou em 02/10 na trava entre
> rodadas — rodar com `timeout 3600`).

> ## 🌅 Comece por aqui — 02/10/2026 (plano combinado com o Erick em 01/10)
>
> 1. **Responder as perguntas abertas** de `docs/perguntas-abertas.md` (28–33,
>    36, 38, 39) com o `AskUserQuestion`, opções + recomendação, como em 01/10.
> ✅ **Item 1 feito (02/10, manhã):** perguntas respondidas — tabela em
> `docs/perguntas-abertas.md`. Viram a rodada 6: `decisoes-0210` (28+29, 30,
> 39) e `backend` rodada 6 (38).
>
> ✅ **Rodada 6 na `main`** (`10c3bcf` front, `1381575` backend): funil dn.ia
> fora da ficha/modal/filtros, `LeadsExport` apagado, pesos A/B na proporção;
> fixtures limpam eventos (órfãos pararam de crescer), I5 sem `sleep` fixo.
> Suíte 414 passed. Pergunta 40 nova (fusão × `journey_events`).
>
> ✅ **Produção no ar (02/10):** https://marketinghs.healthsafetytech.com —
> projeto `erick`: `marketinghs-api`, `marketinghs-sistema` (domínio),
> `marketinghs-worker` (`python -m app.worker`, mesmo `Dockerfile.api`).
> `.env` por `~/gerar-env-marketinghs-producao.sh` (segredos em
> `~/.config/marketinghs/producao-segredos.env`, gerados uma vez). Banco
> **zerado** por `~/zerar-marketinghs-producao.sh` (backup em
> `~/backups/marketinghs-antes-do-reset-20261002-0909.dump`); ficaram 2
> usuários, `lead_statuses` e as configs. Worker no ar, sem Resend (avisa a
> cada 2 s — log barulhento, a corrigir). **Falta:** sync do DataCore
> (`POST /datacore/sincronizar`, manual), Resend (domínio + chave), primeiro
> envio interno, apagar `claude.dev@example.com`.
>
> ✅ **Resend e primeiro envio (02/10):** domínio próprio `mkt.healthsafetytech.com`
> (o `mail.` é do HelpHS — reputação separada), tracking em
> `links.mkt.healthsafetytech.com`; chave, remetente e segredo do webhook em
> `integration_secrets` por `~/marketinghs-ligar-resend.sh`. Sync com e-mail das
> notas: **295 contatos com e-mail** (346 no DataCore, 52 colisões). Campanha
> "Teste interno — 1º envio" para 3 endereços pela fila: entregue, clique e
> descadastro registrados pelo webhook; `ti@healthsafetytech.com` (M365) caiu
> em **quarentena** — o Erick decidiu deixar (não se envia para nós mesmos).
> `healthsafetyti@gmail.com` está suprimido (teste do descadastro).
> **Falta:** apagar `claude.dev@example.com` depois que a rodada 7 da backend
> fechar; migration 024 (Erick roda) antes do merge da rodada 7.
>
> ✅ **Dia fechado (02/10):** rodada 7 na `main` (`64e7cb4`) e em produção —
> fusão apaga a fila de jornada do descartado; worker avisa só quando a chave
> muda; testes de conversão com semente própria (não dependem mais de dado de
> produção). Migrations **024** (DELETE) e **025** (SELECT em `lead_id` — a 024
> sozinha não bastava, o filtro do DELETE lê a coluna) aplicadas pelo Erick;
> testes da fusão 9/9. **Conta `claude.dev@example.com` apagada** (só sobrou
> `ti@healthsafetytech.com`), credencial local e tokens removidos — para
> conferir tela de novo, criar conta nova. ⚠️ Os 3 contatos "Equipe TI"
> (`source = teste-interno`) e a campanha/segmento/template de teste ficam na
> base de produção de propósito.
>
> ✅ **Raio-x RD (02/10, tarde):** objetivo = substituir o RD, foco em lead
> NOVO. Plano em `docs/raio-x-rd.md` (R0–R8 + decisões D1–D7 para o Nicholson;
> acesso ao RD pedido). Na `main`: **R0** consertos urgentes (landing captava
> 405 → `/api`; descadastro de um clique; importação sem automação; gatilho
> `form_submitted`; regra sem tag), **R6 parte 1** painel sem funil da dn.ia,
> **R1** ritmo/aquecimento do worker, pausar/retomar/parar, captura não
> destrutiva, primeiro toque, honeypot (`be1cb13`). Suíte 474 passed.
> ⚠️ **Deploy da API e do worker com R0+R1 pendente** — o classificador barrou
> deploy de produção pela coordenadora; o Erick faz no painel ou autoriza.
> Próximo sem depender do Nicholson: R5 sem decisão (nós de jornada, evento de
> conversão por página, uma pontuação só, ficha sem P1–P4, Contatos com
> Novos/Recorrentes) + pendentes 50.
>
> 2. **Subir em produção** (projeto `erick` do EasyPanel), no molde do Homo
>    (memória `marketinghs-no-homo`): API + front + **worker de fila** (nunca
>    rodou fora daqui) + domínio; reset do banco (decidir o que fica — os 2.083
>    contatos do DataCore, provavelmente); Resend (domínio, chave, remetente);
>    sync do DataCore; primeiro envio pequeno para endereços internos antes da
>    base; apagar a conta `claude.dev@example.com`.
> 3. Fora do alcance desta sessão: o handoff ao GrowthHS (5A) depende do
>    endpoint de card comercial no `hsgrowth-sistema` (contrato em `docs/contratos/`).
>
> **Homo no ar desde 01/10:** https://homo-marketinghs.healthsafetytech.com —
> conta `ti@healthsafetytech.com` (admin; a `erick@healthsafety.com.br` saiu do
> Homo e da origem).

> ## 🌅 Comece por aqui — 01/10/2026 (Fase 2 do visual fechada; frentes paralelas)
>
> **Novo jeito de trabalhar:** modo autônomo e frentes paralelas com worktree
> (`CLAUDE.md`, seções "Modo autônomo" e "Frentes paralelas"). A sessão na raiz
> é a coordenadora; cada frente é subagente dela, em worktree própria. Mapa e
> donos: `docs/frentes/README.md`. Perguntas ao Erick: `docs/perguntas-abertas.md`
> (19 itens; 14–19 são do G6, já aplicados com a opção assumida).
>
> **A Fase 2 do visual acabou.** G6 (Configurações) em duas frentes —
> `g6-cartoes` (55 → 0) e `g6-integracoes` (69 → 0) —, revisão final do G6
> inteiro "pronto com ressalvas" (4 Minor: 3 consertados, 1 virou a pergunta
> 19), e a frente `residuos-visuais` (os estouros de 390 px de `/settings` e
> `/experiments`, `<pre>` da chave revelada, os 3 erros de tipo do `useJourneys`).
> **Guarda do app: 0. `tsc`: 0 erros** (eram 4). `vite build` e
> `build:landing` passando. Tudo na `main` com push (`77d0155`). Detalhe de
> cada frente no arquivo dela em `docs/frentes/`.
>
> **Ferramenta nova:** `scripts/conferir-telas.mjs` — Chrome próprio por
> frente, login com a conta admin do Claude sem imprimir credencial, PNG por
> tema e largura + `resumo.json`.
>
> **Frente `backend` também na `main` (`c019839`).** As 2 campanhas presas em
> "Enviando..." eram resíduo de pytest morto em 02/09, não do worker; mas o
> worker tinha um buraco real (campanha drenada nunca fechava se ele morresse
> antes do finalize) — consertado com `fila.fechar_campanhas_drenadas`.
> 7 routers em `authenticated` + `admin_atual` (templates, chaves, automações,
> segmentos, campanhas, jornadas, leitura de contatos), 25 testes que provam
> que nada zerou; prévia de automação com data deixou de dar 500; vazamento de
> pool que travava a suíte consertado em `app/database.py`. Suíte: 360 → 387.
> ⚠️ **Nunca duas rodadas de pytest ao mesmo tempo** (fixtures com e-mail
> fixo se derrubam). A suíte leva ~28 min.
>
> **Rodada 2 da `backend` na `main` (`c1e25ba`):** `escrita_contatos.py` e
> `contatos.py` (importação, recálculo, tag) em `authenticated` depois da 021
> (a fusão fica `service_role`, pergunta 23); a fixture `envio` se limpa
> sozinha; **a importação perdia linhas boas calada** — uma linha recusada
> abortava a transação e a rota dizia 200 — consertado com SAVEPOINT por
> linha. Routers: 68 `service_role` × 91 `authenticated`. Suíte da branch:
> 396 passed + 1 instável (`test_crm_entrega.py::test_cancelar_depois_do_2xx_ainda_grava_entregue`,
> `sleep` fixo contra o banco remoto; 5/5 sozinho) — a trocar por espera com prazo.
>
> **Rodada 3 (01/10):** `ui-primitivos` na `main` (aviso do Radix fora em 15
> diálogos, listas com o mesmo marcado/realçado, `input` com `file:*`, título
> padrão "MarketingHS"); cache do Vite por checkout (`0e32d59`) — o cache
> compartilhado derrubava o 8080 com dois Reacts. `backend` rodada 3: o I5
> espera com prazo em vez de `sleep`; `token_admin`/`token_usuario` com e-mail
> único — **suíte 397 passed**. Duas suítes inteiras juntas ainda não (pergunta 27).
>
> **Rodadas 4 e 5 (01/10):** as decisões do Erick (27 respostas) viraram
> código em seis frentes; migrations **021, 022 e 023 aplicadas** (aprovadas
> pelo Erick). A fusão de contatos roda em `authenticated` e leva o histórico
> de 15 tabelas; recálculo e sync não disparam automação; peso 0 = sem
> tráfego; duas suítes inteiras podem rodar juntas (trava no banco). Suíte:
> **414 passed** (~32 min sozinha). Unlayer no projeto da HS (`289750`).
> Perguntas abertas que sobram: 28–33, 36, 38, 39.
>
> **O Erick roda no Konsole** (comando no cabeçalho de cada arquivo):
> 1. ~~`backend/scripts/2026-10-01-limpar-campanhas-teste-webhook.sql`~~ —
>    **rodado pelo Erick em 01/10: UPDATE 2, DELETE 2, 0 em `sending`.** **Antes** de o worker com este código subir em
>    produção; senão a varredura as fecha como enviadas.
> 2. ~~Migration 021~~ — **aprovada e aplicada em 01/10** (duas vezes; 4
>    políticas admin em `leads`). Depois disso, uma frente converte `escrita_contatos.py` e `contatos.py`.

> ## 🌅 Comece por aqui — 30/09/2026 (fim do G5)
>
> **Onde tudo está:** a `main` local tem a Fase 1, a preparação da Fase 2, o
> G1, o G2, o G3 e o G4, tudo com push (30/09). O **G5 (Páginas e Teste A/B)**
> também está na `main` — a `visual-fase-2-g5` foi mergeada (avanço direto) e
> apagada em 30/09; tudo com push (30/09). Tem **revisão por tarefa feita (as quatro de tela,
> todas limpas; a Tarefa 4 depois de uma rodada de conserto)** e o portão da
> Tarefa 5 conferido; a **revisão final da branch (30/09) já foi feita:
> "sim com ressalvas", sem Critical nem Important, com onda de conserto de 2
> itens (commit `ad6321b`)**.
>
> **O que fazer a seguir:** decidir o que fazer com os resíduos e pendências
> listados no bloco do G5 e, depois, o plano do **G6 — Configurações
> (`settings/`, o último grupo)**, que leva também o `SettingsPage.tsx`
> (`pages/admin`, 2 no guarda) e o "Remover" azul do `SuppressionList.tsx:~261`.
> Plano no molde de
> `docs/superpowers/plans/2026-09-30-marketinghs-visual-fase-2-g5-paginas-ab.md`;
> execução com `superpowers:subagent-driven-development`.
>
> **Placar do guarda (30/09, fim do G5) — 124:** `settings` 122 ·
> `pages/admin` 2 (`SettingsPage.tsx`). Zerados: `admin/pages` (era 26),
> `automations`, `segments`, `campaigns`, `ui`, `dashboard`, `contacts`, raiz de
> `admin`, `hooks`, `lib`, e todas as telas de `pages/admin` menos a de
> Configurações. (170 no começo do G5.)
>
> **Levar para o G6:** as regras dos grupos anteriores (tradução por
> **significado**, nunca `` `${cor}NN` ``, `focus-visible`, chip clicável mantém
> hover, botão não ganha cor por `className`, **badge com significado usa a
> variante do `Badge`**, "Excluir" de confirmação com a string inteira da
> variante `destructive`, aviso âmbar de forma única, texto pequeno não fica
> mais claro que o muted, nenhum `<h1>` duplicado da topbar). Mais:
> - `SuppressionList.tsx:~261` ("Remover") usa `AlertDialogAction` sem classe —
>   azul de ação numa ação destrutiva; aplicar
>   `bg-danger text-destructive-foreground border border-danger hover:bg-danger/90`;
> - pontos cegos antigos da regex do guarda (não ocorrem hoje):
>   `shadow-[0px_0px_…]`, `shadow-[0_0_calc(…)]`, `shadow-[inset_0_0_…]`,
>   `shadow-[--x]` e `boxShadow` inline.
>
> **Decisões que esperam o Erick** (detalhe nos blocos abaixo):
> 1. ~~Push e merge da `visual-fase-1` na `main`.~~ **Feito em 30/09.**
> 2. ~~Trocar a senha da conta admin do Claude.~~ **Resolvida** em 30/09. A conta
>    (`claude.dev@example.com`) continua a ser apagada no fim do trabalho.
> 3. **Paleta de gráfico própria** no Design System oficial — hoje 6 cores,
>    3 delas semânticas; dela dependem P2×P3 com a mesma cor e os períodos do
>    dia repetindo cor (G1).
> 4. **Status com duas cores** — a lista, a barra de filtros e a barra em
>    massa usam `STATUS_COLORS` fixo; a ficha usa a cor do banco; 3 status
>    divergem (G2). Unificar é mudar a fonte do dado.
> 5. **Cores nomeadas de etiqueta** — das 6 do seletor, só 4 se distinguem
>    (roxo = azul, verde ≈ verde-azulado) (G2).
> 6. As da Fase 1 (altura botão × campo) e as seis de 23/09 (fluxo em
>    rascunho, recálculo disparando automação, peso 0 no A/B, conta Unlayer,
>    colunas de funil, cor do botão das landings). **A cor do botão das landings
>    ganhou uma divergência nova no G5:** o seletor do editor de página abre em
>    `#E41A11` (agora `COR_CTA_PADRAO`, em `src/landing/padroes.ts`), mas a
>    landing usa `#1e3a5f` quando a página não tem cor — o editor mostra uma cor
>    que a landing não usa. Decidir junto com a pendência antiga: qual é a cor
>    padrão do botão e se o editor e a landing passam a ler a mesma constante.
> 7. **Dado, não visual: campanhas presas em "Enviando...".** As 2 únicas
>    campanhas em produção, ambas "teste de webhook" de 02/09, estão em status
>    `sending` sem `sent_at`, com 1 envio cada e 0 pendentes — há 4 semanas em
>    "Enviando...". Resolver é mexer em dado/motor de fila, fora do visual.
>    Reconferido em 30/09, fim do G4: continuam 2 em `sending`.
> 8. **Contrastes do DS oficial abaixo de 4,5:1** (o G5 acrescentou os badges `secondary` 4,34, `success` 4,33 e `warning` 4,13 no claro, e o botão de ação padrão no escuro, 2,69, medido no real). Os dois já anotados antes do G5 são: (a)
>    `--on-tint-warning` sobre `--tint-warning` no tema claro: 4,32:1 sobre o
>    fundo da página (4,50 sobre branco), para texto de 12px — atinge o estado
>    "Pausado", "Aguardando" e o aviso âmbar; (b) texto branco sobre `danger-500`
>    (a variante destrutiva do botão do DS): ~3,76:1 nos dois temas. É o Erick
>    quem decide pedir o ajuste ao Design System oficial; o código daqui não
>    edita token. Os dois estão em `frontend/src/design-system/ORIGEM.md`,
>    seção "Defeitos conhecidos do oficial".
>
> **Regra de processo (24/09):** subagente **não abre** o arquivo de
> credencial — reaproveita a sessão já logada do navegador do Playwright; se
> não houver sessão, para e pede. E ação negada pelo controle de permissão
> não se repete com outra descrição: relata.
>
> **Servidores:** backend (8100) e Vite (8080) estavam no ar em 30/09. Para
> subir: `cd backend && ./.venv/bin/python -m uvicorn app.main:app --port 8100`
> (o worker de fila não sobe junto — seguro para conferência) e
> `cd frontend && npx vite --port 8080`.

> ## ✅ Visual — Fase 2, G5 (Páginas e Teste A/B), 30/09/2026
>
> **⚠️ Quase tudo aqui foi conferido só por código e elemento sintético.**
> Produção **não tem página nem teste A/B** (`pages`, `ab_tests` e `ab_config`
> com 0 linhas, no começo e no fim do portão): a lista de páginas, os cartões
> de número, o editor e o detalhe do teste nunca renderizaram dado real. Ao
> vivo só se viu o vazio, o "não encontrada" do editor e os diálogos abertos e
> fechados sem salvar. Um token errado nessas telas só apareceria no dia da
> primeira página.
>
> **O G5 fechou as tarefas e a revisão final da branch (30/09, "sim com
> ressalvas", sem Critical nem Important) já foi feita, com onda de conserto.** Branch
> `visual-fase-2-g5` (a partir da `main`, base `e707b5a`), mergeada na `main`
> (avanço direto) em 30/09 e apagada; com push. As quatro tarefas de tela tiveram revisão por tarefa (todas limpas; a
> 4 depois de uma rodada). Plano:
> `docs/superpowers/plans/2026-09-30-marketinghs-visual-fase-2-g5-paginas-ab.md`.
> O HTML público das landings (`src/landing/`) ficou de fora, Decisão 6 do
> spec: `git diff e707b5a --stat -- frontend/src/landing` mostra só
> `padroes.ts` (+8, arquivo novo da Tarefa 3).
>
> | Commit | O que entrou |
> |---|---|
> | `a0babb5` | Plano do G5 |
> | `5a73fab` | Avisos de truncamento do G1 (`Overview`, `Analytics`) saem do guarda — ícone `AlertTriangle` no lugar do emoji |
> | `9443959` | `/pages` sai do guarda — status é variante do `Badge`, cartões pelo matiz, quatro órfãos saem, "Confirmar" destrutivo só ao excluir |
> | `1d3d78b` | Editor de página sai do guarda — "Salvo" e "PREVIEW" viram variante, cor inicial do CTA mora em `src/landing/` |
> | `3a07cc9` | Teste A/B (`Experiments`, `ExperimentsSetup`) sai do guarda — sem `<h1>` duplicado, avisos legíveis |
> | `ecbc209` | `ExperimentDetail` sai do guarda — **ficou fora do `3a07cc9`** por um glob de `git add` que não o pegou; commit separado, mesmo trabalho da Tarefa 4 |
> | `ad6321b` | Onda final (revisão final): `ml-1` no span do aviso "Muito longo" de `Experiments` (dentro de `inline-flex` o espaço inicial não renderiza) e `text-warning` no ícone `ShieldAlert` do aviso do redirecionador de `ExperimentsSetup` |
>
> **Placar do guarda: 170 → 124** (app inteiro; −46 = 26 + 20). Por pasta:
> `src/components/admin/pages` **26 → 0** (Tarefa 2: 18; Tarefa 3, o editor: 8);
> `src/pages/admin` **22 → 2** (−20: `Overview` 4, `Analytics` 4,
> `Experiments` 2, `ExperimentsSetup` 2, `ExperimentDetail` 8; sobram os 2 do
> `SettingsPage.tsx`, do G6). `automations`, `segments`, `campaigns`,
> `dashboard`, `contacts`, `ui`, `hooks` e `lib` continuam em **0** — sem
> regressão. Sobra: `settings` 122 + `pages/admin` 2 = **124**.
>
> **Portão (Tarefa 5), conferido em 30/09:** `tsc --noEmit -p
> tsconfig.app.json` com os mesmos **4** erros pré-existentes
> (`LeadScoringSettings` ×1, `useJourneys` ×3); `vite build` e `build:landing`
> passando; grep de alfa concatenada (`\$\{[^}]+\}[0-9]{2}\b`) — **zero linhas**;
> `AlertDialogAction` com `bg-destructive` — **zero linhas**; os **7 hashes**
> do Design System batendo com o `ORIGEM.md` (a seção de defeitos ganhou
> medições; os hashes não mudam). Capacidade por capacidade
> (`git diff e707b5a --shortstat -- frontend`, medido depois da onda final: 15
> arquivos, 77 inserções / 604 deleções, **incluindo o `ORIGEM.md`**; os quatro órfãos apagados — `PagesTable`, `PageStatusBadge`,
> `PageTypeIcon`, `PageFormDialog`, 552 linhas — são o grosso das deleções):
> fora de `className`/`variant`/import, o diff só sobra nas exceções nomeadas —
> `COR_CTA_PADRAO` (import + 2 linhas de `cta_color`), o `<span>` e a remoção do
> `⚠️` nos dois avisos de truncamento, a reformatação do `AlertDialogAction`
> de `PagesManagement`, `AlertTriangle` no import de `Experiments`, e os dois
> `</h1>` removidos. Nas linhas de `onClick`/`disabled`/`status ===` só o
> `className` ou o `variant` mudou (`handleConfirm` e `applyQuickPreset`
> intactos, condição `page.status === 'active'` igual).
> **Telas** (produção, sem clicar ação; screenshots no scratchpad): `/pages`
> ("Nova página" aberto e fechado), `/pages/nao-existe/edit`, `/experiments`
> (diálogo "Novo teste" aberto e fechado), `/experiments/setup`, `/` e
> `/analytics`, claro e escuro a 1440 px; **390 px, só no claro:** `/pages`
> não rola na horizontal (`scrollWidth` 384 < 390) e **`/experiments` rola**
> (`scrollWidth` 424 > 390) — **pré-existente**: quem estoura é a linha de botões
> do cabeçalho ("Configuração & Instruções" + "Novo teste", `flex gap-2` sem
> quebra), que o G5 não tocou; **pendência de responsivo**, não consertada. Console: 0 erros; os
> 2 avisos de sempre (flags do React Router) e, ao abrir "Nova página", o aviso
> do Radix de `Description` ausente no `DialogContent` (não é deste grupo).
> "Presets de UTM" **não foi aberto**: só abre pelo menu "Gerar link" de uma
> linha de página, e produção não tem página. **Produção intocada** (consulta
> só leitura): `pages` 0, `ab_tests` 0, `ab_config` 0, igual ao começo.
>
> **O que cada Review Focus achou:** (1) tela sem dado — badge, número, aviso e
> cartão só por elemento sintético com as classes finais, nos dois temas,
> contraste medido (a tabela de defeitos do DS está no fim do bloco);
> (2) órfão que não era órfão — `grep` de importador antes de apagar: `PagesTable`
> e `PageFormDialog` sem importador; `PageStatusBadge` e `PageTypeIcon` só
> importados por `PagesTable`; depois, `tsc` igual, `vite build` ok e `/pages`
> abre sem erro; (3) cor do CTA — `#E41A11` saiu do editor e aparece igual em
> `src/landing/padroes.ts`; o valor não mudou, a divergência com o `#1e3a5f`
> da landing virou pergunta ao Erick (item 6 do "Comece por aqui");
> (4) "Confirmar" de desativar/excluir — `className` condicional só para
> `action === 'delete'`, as duas strings conferidas por sintético; o
> `AlertDialog` real exige clicar; (5) aviso de truncamento — a frase e o teto
> ficam, só sai o `⚠️`; sintético nos dois temas (claro 4,30:1 pelo defeito do
> DS, escuro 8,15:1).
>
> **Defeitos novos do Design System oficial** (acrescentados ao `ORIGEM.md`,
> seção "Defeitos conhecidos do oficial"; pergunta 8 do "Comece por aqui"), tema
> claro, tinta composta sobre `--bg-base`: badge `secondary` **4,34:1**, `success`
> **4,33:1**, `warning` **4,13:1** (o pior par medido). Botão de ação padrão no
> escuro (branco sobre `--action`): **2,69:1**, medido no botão "Criar página"
> real — já estava registrado (~2,7), agora com o número do real.
>
> **Resíduos conhecidos** (minors adiados; triados na revisão final):
> - `PagesManagement.tsx:~124` — "Melhor Página" com `text-2xl` + `text-base`
>   (preexistente);
> - indentação do texto dentro do `<span>` nos dois avisos de truncamento
>   (`Overview.tsx`, `Analytics.tsx`), sem efeito na tela;
> - `PageConfigEditor.tsx:~354` — `text-muted-foreground/40` em ícone decorativo
>   (permitido) e o "Confirmar" de publicar sem cor por `className`;
> - o aviso "Muito longo" de `/experiments` já aparece com os valores padrão do
>   diálogo "Novo teste" (comportamento herdado, não visual);
> - `Presets de UTM` e o detalhe de teste nunca vistos com dado.
>
> **Pendências novas da revisão final** (não consertadas):
> - texto destrutivo em `text-destructive` nos menus ("Excluir" de
>   `PagesManagement.tsx:~225`, `Campaigns.tsx:~199`, `Templates.tsx:~81`) dá
>   ~3,76:1 — decidir a regra do texto destrutivo no app inteiro;
> - a docstring de `backend/app/routers/landing.py:~52-57` cita
>   `PageFormDialog.tsx` (apagado no G5) como "o caminho mais usado" — atualizar
>   no próximo toque no backend (fora do visual).
>
> **Revisão final do G5 e onda de conserto (30/09).** Veredito: "sim com
> ressalvas", sem Critical nem Important. Conserto (commit `ad6321b`, só
> classes): `ml-1` no span do "Muito longo" (`Experiments.tsx:~469`) e
> `text-warning` no `ShieldAlert` do aviso do redirecionador
> (`ExperimentsSetup.tsx:~222`). Guarda 0 nos dois arquivos, 124 no total, `tsc`
> 4 erros pré-existentes, `vite build` ok.
>
> ### Decisões tomadas nesta fase, reversíveis
>
> 1. **Quatro componentes órfãos de `components/admin/pages` saíram**
>    (`PagesTable`, `PageStatusBadge`, `PageTypeIcon`, `PageFormDialog`) — estão
>    no histórico do git.
> 2. **A cor inicial do seletor de CTA (`#E41A11`) mora em
>    `src/landing/padroes.ts`**; o valor não mudou e a divergência com o
>    `#1e3a5f` da landing continua pergunta ao Erick.
> 3. **Status de página usa `variant="success"`** (não pinta por classe); "Salvo"
>    e "PREVIEW" também viraram variante.
> 4. **Cartões de número de `/pages` pelo matiz** (ativas = sucesso, leads =
>    info, melhor página = primária); `Flame` de hot = sucesso.
> 5. **"Confirmar" de `PagesManagement` é destrutivo só quando a ação é
>    excluir.**
> 6. **Fim do `<h1>` duplicado** em `/experiments` e `/experiments/setup`; o do
>    detalhe fica (é o nome do teste).
> 7. **Os avisos de truncamento do G1 ganharam ícone no lugar do emoji.**

> ## ✅ Visual — Fase 2, G4 (Automações, Jornadas e Segmentos), 30/09/2026
>
> **O G4 fechou as tarefas e a revisão final da branch (30/09) já foi feita, com onda de conserto.** Branch
> `visual-fase-2-g4` (a partir da `main`, base `20574d6`), mergeada na `main`
> (avanço direto) em 30/09 e apagada; com push. As seis tarefas do plano
> `docs/superpowers/plans/2026-09-30-marketinghs-visual-fase-2-g4-automacoes.md`
> saíram; as cinco tiveram revisão por tarefa (todas limpas). O spec que
> governa continua sendo
> `docs/superpowers/specs/2026-09-22-marketinghs-visual-design-system-design.md`.
>
> | Commit | O que entrou |
> |---|---|
> | `e04a57c` | Plano do G4 |
> | `7f7d6bd` | O guarda enxerga brilho fracionário e por variável (`shadow-[0_0_0.5rem…]`, `var(`, `theme(`); os 3 "Excluir" do G1/G2 (`ContactsBulkBar`, `ContactsTable`, `ChallengesAIInsights`) ganham a variante destrutiva inteira |
> | `9a00ad9` | `/automations` e a aba Regras saem do guarda — sem `<h1>` duplicado, aviso âmbar de forma única, divisores por token |
> | `48a3eb3` | Aba Fluxos (lista, gaveta de contatos, "Novo fluxo") sai do guarda — estado por significado, "Ativar" da confirmação é ação |
> | `3e24e5a` | Construtor de fluxo e diálogo de nó saem do guarda — "Ativar" é ação, avisos legíveis |
> | `d48f653` | Segmentos saem do guarda — sai a estética Aurora do modal, sem `<h1>` duplicado |
> | `aee27ce` | Onda final do G4 — contagem de falha legível (`--on-tint-danger`), tintas de primária, ícone do aviso âmbar |
>
> **Placar do guarda: 247 → 170** (app inteiro; −77 = 17+12+10+10+9+9+6+4).
> Por pasta: `src/components/admin/automations` **45 → 0**; `src/components/admin/segments`
> **10 → 0**; `src/pages/admin` **44 → 22** (`Automations.tsx` 12→0 e `JourneyBuilder.tsx`
> 10→0; `Segments.tsx` já estava em 0 — os 22 que sobram são de outras telas); `campaigns`,
> `dashboard`, `contacts`, `ui`, `hooks` e `lib` continuam em **0** — sem
> regressão do G1-G3. Sobra: `settings` 122, `admin/pages` 26, `pages/admin` 22
> = **170**.
>
> **Portão (Tarefa 6), conferido em 30/09:** `tsc --noEmit -p
> tsconfig.app.json` com os mesmos **4** erros pré-existentes
> (`LeadScoringSettings` ×1, `useJourneys` ×3 — os três de `useJourneys` são
> deste grupo e são lógica, ficam); `vite build` e `build:landing` passando; grep
> de alfa concatenada (`\$\{[^}]+\}[0-9]{2}\b`) em `src/**/*.tsx` — **zero linhas**;
> `AlertDialogAction` com `bg-destructive` — **zero linhas**; os **7 hashes** do
> Design System conferindo com o `ORIGEM.md` — nenhum arquivo de tokens ou do
> `styles.css` tocado (o `ORIGEM.md` só ganhou dois defeitos, ele não está entre
> os hashes). Capacidade por capacidade (`git diff 20574d6 -- frontend`, 17
> arquivos, 133 inserções / 128 deleções, medido antes do commit de registro
> da onda de conserto; 16 / 120 / 128 sem o `ORIGEM.md`; inclui
> `guarda-visual.mjs`): o filtro
> de diff sobra em linhas que não mexem em lógica — mapas de classe de estado
> (`STATE_META`, `STATUS_VARIANT`), fechamento do `<div>` novo do aviso âmbar,
> remoção dos `<h1>` duplicados e dos `<div>` decorativos do modal de segmento
> (as exceções nomeadas), comentários renomeados, e as linhas de `onClick`/
> `disabled` em que só o `className` mudou (`handleActivateClick`, `setStatus`,
> `setLogic`, `handleDelete`, `confirmDeleteApply`, `handleSubmit` intactos).
> **Telas** (produção, sem clicar ação; screenshots no scratchpad): `/automations`
> (Regras, Fluxos, gaveta de contatos, "Novo fluxo" e "Nova regra" abertos e
> fechados por Cancelar), o construtor do fluxo em rascunho com o diálogo de dois
> nós aberto e fechado por Cancelar, `/segments` (lista, gaveta, "Novo segmento"
> com regra "Criado nos últimos 90 dias" e prévia de 2083 contatos), nos dois
> temas a 1440 px; o construtor e `/automations` a 390 px **não rolam na
> horizontal** (`scrollWidth` 390 = 390). Console: zero erro novo de console (a
> única entrada foi um 404 de URL digitada errada, refeita com a rota certa). **Produção intocada** (consulta
> só leitura): 1 fluxo `draft` (`d6bb2185…`, `updated_at` 22/09 16:30:38,
> igual ao do começo), 1 segmento, 2 campanhas em `sending`, 0 regras.
>
> **O que cada Review Focus achou:** (1) "Ativar" — o do construtor e o da
> confirmação saem do verde para `--action`, cheios e com texto branco nos dois
> temas; olhado sem clicar no fluxo em rascunho, o diff não toca `onClick`,
> `handleActivateClick` nem a condição de `status`; a confirmação real só por
> elemento sintético (exige clicar "Ativar"); (2) estado de fluxo e de contato —
> na lista o real é só "Rascunho"; a gaveta tem só "Concluído" real; Ativo,
> Pausado, Aguardando e Falhou conferidos **só por elemento sintético**, nos dois
> temas, distinguíveis por matiz; (3) aviso âmbar — ao vivo apareceu o do card de
> `/automations` e o "Pode entrar de novo" do "Novo fluxo"; os demais (regra só
> dispara na primeira mudança, "não ligado", os do diálogo de nó) **só por
> sintético**, porque o fluxo real não tem nó de e-mail/condição e "Mover etapa"
> está desabilitado; o contraste do claro é o defeito novo do DS (decisão 8 do
> "Comece por aqui"); (4) modal de segmento — o número da prévia é texto na cor
> primária, visível (`color(srgb 0.10 0.44 0.66)` no claro, `0.28 0.65 0.88` no
> escuro, 36px), e as iniciais dos contatos leem nos dois temas — conferido **ao
> vivo**; (5) "Excluir" — os seis com a string inteira da variante; conferido
> por sintético com a string final e pela regra `:hover` no stylesheet (o
> `AlertDialog` real exige clicar ação), e por grep (nenhum `AlertDialogAction`
> com `bg-destructive`).
>
> **Defeitos novos do Design System oficial** (registrados no `ORIGEM.md`, seção
> "Defeitos conhecidos do oficial"; pergunta 8 do "Comece por aqui"):
> `--on-tint-warning` sobre `--tint-warning` no claro (4,32:1 sobre a página, 4,47
> sobre branco) e branco sobre `danger-500` (~3,76:1 nos dois temas).
>
> **Resíduos conhecidos** (minors adiados; triados na revisão final):
> - `ContactsBulkBar.tsx:240` — `<Button variant="ghost">` "Apagar" com
>   `bg-destructive`/`hover:bg-destructive/90` (não é `AlertDialogAction`; do G1/G2);
> - `SegmentFormModal.tsx:731` — `text-muted-foreground/50` no ícone `Users` do
>   estado vazio (ícone, não texto; o grep do escopo casa); sobras neutras
>   `bg-background/40`, `/30` e `border-border/70` aceitas.
>
> **Revisão final do G4 e onda de conserto (30/09).** Veredito: **"sim com
> ressalvas"**, sem Critical nem Important. Consertado no commit `aee27ce`
> (só classes; nenhum `onClick`, condição, handler, `disabled` ou texto de dado
> no diff):
> 1. `JourneysTab.tsx:113` ("N com erro") e `JourneyNodeCard.tsx:66` ("N falhas"):
>    `text-destructive` → `text-[--on-tint-danger]` (no escuro dava 3,31:1);
> 2. `JourneyNodeCard.tsx:35`: caixa do ícone `bg-primary/10` → `bg-[--tint-primary]`;
> 3. `SegmentFormModal.tsx:704`: chip do contato selecionado
>    `bg-primary/10 border-primary/20 text-foreground` →
>    `bg-[--tint-primary] border-primary/30 text-[--on-tint-primary]`;
> 4. `AutomationRuleForm.tsx:393`: ícone do aviso âmbar `h-4 w-4 shrink-0` →
>    `h-3.5 w-3.5 shrink-0 mt-0.5`, igual aos demais avisos do grupo (a
>    divergência era só o `mt-0.5`). Isso também resolve o resíduo do alinhamento
>    do aviso.
>
> Contraste medido no navegador (elemento sintético, dois temas): "N falhas" em
> `--on-tint-danger` sobre o card, 6,47:1 (claro) e 5,78:1 (escuro); chip de
> contato, 6,29:1 (claro) e 6,66:1 (escuro).
>
> **Pendências de acabamento (não consertadas):**
> - (a) o badge de estado no construtor (`JourneyBuilder.tsx:~486`) usa a
>   variante padrão para todo estado, enquanto a lista pinta por estado —
>   unificar extraindo o mapa;
> - (b) badges de estado em `JourneysTab`/`JourneyContactsDrawer` (e
>   `CampaignDetail` do G3) pintam só fundo/texto e ficam com a borda azul da
>   variante padrão — usar `variant="success"|"warning"|"info"|"destructive"` de
>   `badge.tsx`;
> - (c) `bg-primary/[0.03]` do card "Entrada" do construtor (~515) ficou.
>
> ### Decisões tomadas nesta fase, reversíveis
>
> 1. **"Ativar" fluxo é o botão de ação padrão** (`--action`), como "Enviar
>    campanha" no G3; "Ativar"/"Pausar" da linha da lista mantêm sucesso/atenção
>    no texto.
> 2. **Estado do fluxo:** Ativo = sucesso, Pausado = atenção, Rascunho/Arquivado
>    neutros (Arquivado riscado). **Estado do contato no fluxo:** Ativo = info,
>    Aguardando = atenção, Concluído = sucesso (e Falhou = perigo).
> 3. **O aviso âmbar tem uma forma única** (tinta de atenção, texto `--on-tint`,
>    ícone cheio), sem `dark:`.
> 4. **O modal de segmento perdeu a estética "Aurora"** (brilhos, gradiente,
>    `backdrop-blur`); o número da prévia virou texto na cor primária.
> 5. **Texto pequeno deixou de ser mais claro que o muted** (`/60`, `/70` saem).
> 6. **Fim do `<h1>` duplicado** em `/automations` e `/segments`; o do construtor
>    fica (é o nome do fluxo).
> 7. **Os três "Excluir" azuis do G1/G2 e os três do G4** ganharam a variante
>    destrutiva inteira; não sobra `AlertDialogAction` com `bg-destructive`.

> ## ✅ Visual — Fase 2, G3 (Campanhas e Templates), 30/09/2026
>
> **O G3 fechou.** Branch `visual-fase-2-g3` (a partir de `visual-fase-1`,
> base `ced78af`), mergeada na `visual-fase-1` (avanço direto) em 30/09 e apagada. As cinco tarefas do plano
> `docs/superpowers/plans/2026-09-30-marketinghs-visual-fase-2-g3-campanhas.md`
> saíram; o spec que governa continua sendo
> `docs/superpowers/specs/2026-09-22-marketinghs-visual-design-system-design.md`.
> O HTML do e-mail (`emailEditorConfig.ts`) ficou de fora, Decisão 6 do spec —
> `git diff ced78af --stat` sobre ele: vazio.
>
> | Commit | O que entrou |
> |---|---|
> | `32d381c` | Plano do G3 |
> | `7b48850` | O guarda deixa de contar o anel de 1px (`shadow-[0_0_0_1px_…]`) como brilho: `shadow-\[0_0_` → `shadow-\[0_0_[1-9]`; somem os 2 falsos positivos de `ui` |
> | `bcb6161` | Listas de campanhas e templates saem do guarda — mapa de status num módulo só (`statusDeCampanha.ts`), sem `<h1>` duplicado |
> | `3a651a7` | Detalhe da campanha sai do guarda — status de envio por significado |
> | `1e2b08a` | Assistente de campanha sai do guarda — envio é ação, moldura do e-mail fica branca |
> | `dfb79f1` | Onda final da revisão do G3 — tinta do passo e do resumo do assistente, "Excluir" sem azul |
>
> **Placar do guarda: 338 → 247** (app inteiro; −91). Por pasta:
> `src/components/admin/campaigns` **65 → 0** (Tarefa 2 cria o módulo
> `statusDeCampanha.ts` já em 0; Tarefa 3 zera `CampaignDetail.tsx`, 48;
> Tarefa 4 zera `CampaignWizard.tsx` 16 e `EmailTemplateFrame.tsx` 1);
> `src/pages/admin` **68 → 44** (`Campaigns.tsx` 23 e `Templates.tsx` 1,
> ambos a 0); `src/components/ui` **2 → 0** (Tarefa 1: os 2 eram falsos
> positivos — o anel de 1px do `sidebar.tsx`, arquivo sem importador, não
> era brilho). `dashboard`, `contacts`, `hooks` e `lib` continuam em **0**
> — sem regressão do G1/G2. Sobra: `settings` 122, `automations` 45,
> `pages/admin` 44, `admin/pages` 26, `segments` 10 = **247**.
>
> **Portão (Tarefa 5), conferido em 30/09:** `tsc --noEmit -p
> tsconfig.app.json` com os mesmos **4** erros pré-existentes
> (`LeadScoringSettings` ×1, `useJourneys` ×3), nenhum novo; `vite build` e
> `build:landing` passando; grep de alfa concatenada
> (`\$\{[^}]+\}[0-9]{2}\b`) em `src/**/*.tsx` — **zero linhas**; os **7
> hashes** do Design System conferindo com o `ORIGEM.md` — nenhum arquivo de
> `design-system/` tocado. Capacidade por capacidade (`git diff ced78af --
> frontend`, 7 arquivos, 68 inserções / 73 deleções): do filtro de diff
> sobram 19 linhas e nenhuma mexe em lógica — imports e usos de
> `STATUS_DE_CAMPANHA` nos três arquivos (a mudança dos mapas de status para
> um módulo, exceção nomeada), os `};` dos mapas removidos, as 4 linhas de
> ternário de classe dos seletores do assistente (só a string de classes
> muda) e as 2 tags `<Button onClick=…>` que perderam o `className` (o
> primitivo já é `--action`). A remoção do `<h1>` duplicado **não** está entre
> as que sobram: a linha do `<h1>` tem `className` e é filtrada. O
> `e.preventDefault()` do `AlertDialogAction` de "Confirmar envio" e o
> `disabled={sending}` **não aparecem no diff** — só a linha `className`
> saiu. **Telas** abertas nos dois temas a 1440 px, em produção, sem clicar
> em ação: `/campaigns` (lista, menu ⋯ aberto, detalhe da campanha,
> assistente em consulta nos três passos, assistente novo com WhatsApp),
> `/templates` e `/templates/new` — zero erro de console. A 390 px
> `/campaigns` **não rola na horizontal** (`scrollWidth` 390 = 390).
>
> **O que o banco de produção deixou de mostrar** (conferido por elemento
> sintético com as classes reais, `getComputedStyle`, nos dois temas): não há
> **nenhum template** (`/templates` é o estado vazio "Nenhum template
> criado"; a visualização de template não tem o que abrir e a miniatura só
> se conferiu por sintético); só existem **2 campanhas**, ambas de e-mail em
> `sending` — não há campanha de WhatsApp, agendada, enviada, pausada ou
> falha; a campanha em `sending` **tem** "Ver campanha" (consulta, passos
> 1-3), mas o passo 3 dela não traz pré-visualização de e-mail (sem HTML).
> Screenshot: a ferramenta de captura foi negada pelo controle de
> permissão nesta sessão, então a Tarefa 5 conferiu só por computado
> (as Tarefas 2-4 têm screenshots próprios).
>
> **O que cada Review Focus achou:** (1) moldura de e-mail — a de
> `EmailTemplateFrame`, a do passo 3 e a miniatura de `/templates` usam
> `bg-[--color-white]`; `getComputedStyle` dá `rgb(255, 255, 255)` nos dois
> temas (por sintético, já que não há instância ao vivo); (2) status — os 6
> de campanha (Rascunho neutro, Agendada primária, Enviando info, Enviada
> sucesso, Pausada atenção, Falhou perigo) resolvem fundo e texto distintos
> e reais nos dois temas; "Suprimido" (neutro, `rgb(26, 47, 74)` no escuro)
> segue diferente de "Falhou"/"Bounce" (perigo); o "Enviando..." real é
> `rgba(59, 130, 246, 0.15)` / `rgb(96, 165, 250)` no escuro e
> `rgb(29, 78, 216)` no claro; (3) botão de envio — "Enviar campanha" e
> "Agendar campanha" ficam em `--action` cheio, texto branco, e "Agendar"
> sem data desabilitado a 50%, na cor de ação; o `preventDefault` segue no
> código; (4) card "Enviando pela fila" — apareceu **ao vivo** na campanha
> `sending` (1 envio), fundo `rgba(59, 130, 246, 0.15)`, nunca transparente,
> nos dois temas; (5) "Excluir" — `text-destructive` resolve vermelho nos
> dois temas por sintético (o menu real não o oferece em `sending`; o código
> que o esconde não mudou); `AlertDialogAction className="bg-destructive"`
> de `Templates.tsx` lido no código.
>
> **Revisão final do G3 (30/09) e onda de conserto (`dfb79f1`).** Achou 3
> pontos de apresentação, todos consertados só em classes (nenhum `onClick`,
> condição ou `disabled` no diff): (1) o passo concluído do assistente
> (`bg-primary/20 text-primary`, ~4,0:1 no claro) virou
> `bg-[--tint-primary] text-[--on-tint-primary]`; (2) o resumo do assistente
> (`bg-primary/5 border-primary/20`) virou `bg-[--tint-primary]
> border-primary/30`, com os `text-primary` de texto em
> `text-[--on-tint-primary]` (contraste medido 6,0 a 6,3:1 no claro e 6,7 a
> 7,8:1 no escuro, tinta composta sobre o fundo); (3) os dois "Excluir"
> (`Campaigns.tsx`, `Templates.tsx`) usavam `AlertDialogAction
> className="bg-destructive"`, e o primitivo aplica `buttonVariants()` padrão,
> deixando borda `border-action` e hover `hover:bg-action-hover` — botão
> destrutivo com borda azul e azul no hover. Agora levam as classes da
> variante `destructive` do `button.tsx` (`bg-danger text-destructive-foreground
> border border-danger hover:bg-danger/90`); o primitivo não foi tocado. Isso
> era **defeito anterior ao G3, vindo do primitivo**. Ficam, por decisão:
> `hover:bg-primary/10` do chip de variável (~:624, regra 5, chip clicável
> mantém hover) e os `bg-muted/N` (precedente do G1/G2).
>
> **Pendência para os próximos grupos:** o padrão `AlertDialogAction
> className="bg-destructive …"` existe fora do G3 e tem o mesmo defeito
> (borda/hover azuis): `components/admin/contacts/ContactsBulkBar.tsx`,
> `components/admin/contacts/ContactsTable.tsx`,
> `components/admin/dashboard/challenges/ChallengesAIInsights.tsx`,
> `components/admin/automations/JourneysTab.tsx`, `pages/admin/Automations.tsx:278`
> e `pages/admin/JourneyBuilder.tsx:665`. As três primeiras são de grupos já
> fechados (G1/G2) e ficam como retoque; as demais caem no G4.
>
> ### Decisões tomadas nesta fase, reversíveis
>
> 1. **Moldura de e-mail (preview, miniatura, maquete do WhatsApp) usa
>    `--color-white`:** papel branco fixo nos dois temas — o e-mail cujo HTML
>    não pinta o próprio fundo não vira preto sobre preto no tema escuro.
> 2. **Status da campanha num módulo só** (`statusDeCampanha.ts`), por
>    significado: agendada = primária, enviando = info.
> 3. **"Enviar/Agendar campanha" e "Confirmar envio" viraram o botão de ação
>    padrão** (`--action`), não verde. Também "Envio imediato"/"Agendar" do
>    passo 1 seguem a tinta primária do seletor de canal.
> 4. **WhatsApp = sucesso** (canal é categoria, leitura pelo matiz), no badge
>    e no seletor.
> 5. **Categorias que passaram a dividir cor:** "Entregue" e "Aberto"
>    (sucesso); "Bounce" e "Falhou" (perigo, já dividiam); "Marcou spam" e
>    "Descadastrado" (atenção, já dividiam); o canal WhatsApp e o status
>    "Enviada" (sucesso); o cartão de contatos e o status "Enviando" (info);
>    ícones dos cartões de número pelo matiz.
> 6. **Fim do `<h1>` duplicado** em `/campaigns` e `/templates` — a topbar já
>    escreve o título; o botão de ação passa a `justify-end`.

> ## ✅ Visual — Fase 2, G2 (Contatos, ficha, Importação), 24/09/2026
>
> **O G2 fechou.** Mesma branch `visual-fase-2-g2` (a partir de
> `visual-fase-1`, base `d4007e6`), **não mergeada** — como as fases e
> grupos anteriores, o merge é decisão do Erick. As seis tarefas do plano
> `docs/superpowers/plans/2026-09-24-marketinghs-visual-fase-2-g2-contatos.md`
> saíram; o spec que governa continua sendo
> `docs/superpowers/specs/2026-09-22-marketinghs-visual-design-system-design.md`.
>
> **O que entrou, tarefa a tarefa:**
>
> | Commit | O que entrou |
> |---|---|
> | `24ca424` | O guarda passa a contar gradiente/brilho com token (`bg-gradient-`, `drop-shadow(0 0`, `blur-*` fora de `backdrop-blur`); conserto do selo do medidor do G1, que tinha perdido o fundo por alfa concatenada em `var()` |
> | `d77f098` | Cor de status e etiqueta vira dado do banco, servida por `src/lib/corDeDado.ts` (`resolverCorDeDado`, `estiloDeCorDeDado`, `COR_DE_DADO_PADRAO`) — `StatusBadge`, `StatusDropdown`, `TagsCell`, `EcosystemPills`, `useLeadStatuses` |
> | `6acf735` | Lista de contatos (`ContactsTable` e as barras/painéis ao redor) sai do guarda — paginação em frase, `<h1>` duplicado sai de `/contacts` |
> | `08b0cb2` | `Badge` ganha `forwardRef` — some o aviso `Function components cannot be given refs` |
> | `2af9e52` | A ficha do contato (`LeadDetailSheet`, `DetailSections`, `EventsTimeline`) sai do guarda |
> | `8e2db5c` | Importação (`DatacoreImport`, `ImportPage`) e `LimiteDeErro` saem do guarda; `<h1>` duplicado sai de `/import` |
>
> **Placar do guarda: 463 → 332** (app inteiro). A Tarefa 1 mudou o que o
> guarda enxerga antes de tocar qualquer tela: a regex passou a contar
> gradiente e brilho decorativo (`bg-gradient-`, `drop-shadow(0 0`,
> `blur-*` fora de `backdrop-blur`), que somaram **+8** (463 → 471) — o
> mesmo tipo de ponto cego que a Fase 1 já tinha fechado para
> `white`/`black`. Por pasta, tarefa a tarefa: `src/components/admin/contacts`
> **105 → 86** (Tarefa 2, cor de status/etiqueta) **→ 14** (Tarefa 3,
> lista) **→ 0** (Tarefa 4, ficha — `DetailSections.tsx`/
> `EventsTimeline.tsx` eram os 14 que sobravam); `admin` (raiz —
> `LeadDetailSheet.tsx`, `DatacoreImport.tsx`, `LimiteDeErro.tsx`)
> **31 → 11** (Tarefa 4, sai a ficha) **→ 0** (Tarefa 5, sai a
> importação); `hooks` **1 → 0** (Tarefa 2, `FALLBACK_COLOR`);
> `dashboard` continua em **0** — sem regressão do G1; `lib` nasce em
> **0** (`corDeDado.ts`, novo). O que resta no app inteiro (332):
> `settings` 122, `pages/admin` 68, `campaigns` 65, `automations` 45,
> `components/admin/pages` 26, `segments` 6 — nenhuma pasta do G2.
>
> **Portão (Tarefa 6), conferido em 24/09:** `tsc --noEmit -p
> tsconfig.app.json` com os mesmos **4** erros pré-existentes
> (`LeadScoringSettings` ×1, `useJourneys` ×3), nenhum novo; `vite build`
> e `build:landing` passando; grep de alfa concatenada
> (`\$\{[^}]+\}[0-9]{2}\b`) em `src/**/*.tsx` — **zero linhas**; os
> **7 hashes** do Design System conferindo com o `ORIGEM.md` — nenhum
> arquivo de `design-system/` tocado. Capacidade por capacidade (`git
> diff d4007e6 -- frontend`, 23 arquivos incluindo `guarda-visual.mjs`,
> 206 inserções / 186 deleções): todo arquivo tocado é do escopo
> esperado (os arquivos das Tarefas 2-5, `corDeDado.ts` novo, `badge.tsx`
> e `QualificationGauge.tsx`/`guarda-visual.mjs` da Tarefa 1). Do que
> sobra do filtro de diff (165 linhas), nenhuma mexe em
> `useState`/`onClick`/chamada de API/condição — é tradução de cor
> (hex/literal → token), o módulo `corDeDado.ts` novo, o `forwardRef` do
> `Badge` e as duas exceções nomeadas no brief (paginação em frase,
> remoção do `<h1>` duplicado). **As seis telas** (`/contacts` com
> filtro, com o menu da linha aberto e na página 2; a ficha do contato;
> `/import` nas duas abas; `/`) abertas nos dois temas a 1440 px — zero
> erro de console novo; o aviso `Function components cannot be given
> refs` do `Badge` **sumiu** (confirmado nos dois contatos de teste da
> Tarefa 4 e de novo nesta conferência, abrindo a ficha de Carla
> Menezes). A 390 px, `/contacts` rola horizontalmente (162 px) — a
> tabela tem 20 colunas, pré-existente e não desta fase: o diff contra
> `d4007e6` em `ContactsTable.tsx` não toca largura nem grid, só cor.
>
> **O que cada Review Focus achou:** (1) cor do banco preservada nos
> dois temas — os 7 status reais e as etiquetas reais (`purple`/`blue`)
> não viraram cinza nem ficaram ilegíveis; mas nem todo ponto usa a cor
> do banco: só o `StatusBadge` (ficha) resolve `getColor()` e pinta
> borda/ponto/fundo de 12% com ela, texto sempre em `--text-heading`. O
> ponto da coluna Status da lista (`ContactsTable.tsx`), o da
> `ContactsBulkBar` e o da `ContactsFiltersBar` usam `STATUS_COLORS`
> fixo — ver a divergência registrada abaixo, em "Decisões que esperam
> o Erick"; (2) alfa
> concatenada — a única ocorrência do app inteiro era o selo do medidor
> do G1 (`` `${getColor()}20` ``), consertado na Tarefa 1; grep rodado
> em toda tarefa desde então, sempre zero; (3) ação destrutiva —
> "Apagar contato" (menu da linha) e "Apagar"/diálogo em massa da
> `ContactsBulkBar` continuam vermelhos nos dois temas; (4) paginação —
> "Mostrando X a Y de Z contatos" bate no primeiro bloco (1 a 15), no
> segundo (16 a 30) e no último (2071 a 2083 de 2083, página 139), e
> some com uma página só; (5) os avisos âmbar do `DatacoreImport` (503 e
> "sem e-mail") e o ícone do `LimiteDeErro` resolvem cor real (nunca
> `rgba(0, 0, 0, 0)`) nos dois temas, ao vivo e por elemento sintético.
>
> **O conserto do selo do medidor — regressão do G1 que as sete
> revisões por tarefa não viram:** `QualificationGauge.tsx` (medidor de
> meta em `/`, "Mostrar mais detalhes") usava
> `` backgroundColor: `${getColor()}20` `` — alfa concatenada numa cor
> que já vinha de `var(--color-*)` desde a Fase 1, não de hexadecimal.
> O sufixo `20` só funciona colado num hexadecimal; colado num
> `var(--...)` o CSS descarta a declaração inteira em silêncio, e o
> fundo do selo saía `rgba(0, 0, 0, 0)` nos dois temas — sem erro, sem
> aviso, só o selo sem fundo. Virou
> `` color-mix(in srgb, ${getColor()} 15%, transparent) ``, a mesma
> forma que este grupo passou a usar em toda cor de dado
> (`corDeDado.ts`). A lição, para qualquer fase futura: **nunca
> `` `${cor}NN` ``** — o guarda não pega isso (é `style={{}}`, não
> `className`), só o grep dedicado e o `getComputedStyle` do fundo
> pegam.
>
> ### Decisões tomadas nesta fase, reversíveis
>
> 1. **Cor de status e etiqueta é dado do banco**: fica a cor escolhida,
>    na borda, no ponto e num fundo de 12%; o texto passa para a cor de
>    título (`--text-heading`), não para a cor do dado.
> 2. **`STATUS_COLORS`** (reserva para quando o banco não responde) **e
>    as cores nomeadas de etiqueta viraram token**, pelo lugar no funil
>    ou pelo matiz (`purple`→primária, já que o DS não tem roxo).
> 3. **Pílulas de ecossistema**: MarketingHS = primária, GrowthHS =
>    sucesso escuro; a letra de 9 px dentro da pílula fica — é marca,
>    não texto corrido.
> 4. **`Badge` ganhou `forwardRef`** (mesma API, aditivo) — resolve o
>    aviso de ref que vinha desde a Fase 0, em todo `Badge` dentro de
>    `TooltipTrigger`/`asChild`.
> 5. **Paginação em frase e fim do `<h1>` duplicado** em `/contacts` e
>    `/import` — a topbar já escrevia o título, o corpo repetia.
> 6. **Borda de destaque cheia (ex.: `borderLeft` do toast "Lead
>    qualificado!") usa a cor cheia do token** (`var(--color-success-600)`),
>    não a tinta — é linha fina, não superfície.
> 7. **A célula de etiqueta do `ContactsTable` continua `<span>` com
>    classes de token, não virou `<Badge>`** — decisão do controlador
>    depois que o `Badge` ganhou `forwardRef` (Tarefa 4): o
>    comportamento visual já era equivalente, trocar de componente seria
>    mudança fora do escopo de cor.
> 8. **A letra do avatar de plataforma em `EventsTimeline` (`fontSize:
>    10` inline) fica** — mesma natureza da exceção das
>    `EcosystemPills` (marca dentro de um círculo de 24 px), não texto
>    corrido; subir para 12 px estouraria o círculo, mudança de leiaute
>    fora do escopo desta fase.
> 9. **Hot = success, Warm = warning** aplicado de novo em
>    `ContactsTable` e `LeadDetailSheet` (bolinha de score, ícone
>    `Flame`) — mesma convenção que o G1 já fixou em
>    `PriorityLeadsTable`, não a leitura literal da Tabela de tradução
>    (que leria vermelho→perigo para o hotlead, já que a cor de origem
>    era vermelha).
> 10. **Categorias sem hierarquia passam a dividir cor quando o Design
>     System não tem tom para todas**: em `EventsTimeline`,
>     `dnmarketing`/`marketinghs`/`website` (antes roxo e rosa, matizes
>     quase indistinguíveis) viraram todos `--color-primary-600` — a
>     letra do avatar (M/W) continua diferenciando qual é qual.
> 11. **Nunca `` `${cor}NN` `` para alfa** — só funciona com hexadecimal
>     e quebra em silêncio com `var(--...)` (foi assim que o selo do
>     medidor do G1 perdeu o fundo, ver acima). Usar sempre
>     `` color-mix(in srgb, ${cor} N%, transparent) ``.
>
> **Dívida anotada** (nada corrigido, registrada para quando alguém
> tocar o arquivo de novo):
> - ~~`ContactsBulkBar.tsx:240` — botão "Apagar" em `border-danger/40`,
>   enquanto os irmãos (menu da linha, etc.) usam `/30`.~~ Consertado na
>   Onda de conserto (24/09/2026, ver abaixo) — e era pior que a
>   divergência de opacidade: `text-danger` sobre o fundo
>   `var(--color-primary-600)` da barra dava ~1,4:1, ilegível.
> - `ContactsTable.tsx:694-698` — `EcosystemBadges` local com
>   `fontSize: 10` inline, implementação própria e gêmea do
>   `EcosystemPills` compartilhado (pré-existente, não desta fase).
> - `frontend/src/components/ui/alert.tsx` não tem variante `warning` —
>   os avisos âmbar do `DatacoreImport` e do `LimiteDeErro` seguem como
>   `<div>` com tinta manual, o mesmo padrão pré-existente do
>   `OverviewTab.tsx:449`. Criar a variante tocaria um arquivo fora do
>   escopo desta fase; decidir numa fase futura.
>
> ### Decisões que esperam o Erick (as duas novas são as primeiras)
>
> 1. **O ponto de status diverge em três lugares, não em dois.** Além da
>    `ContactsBulkBar` e da `ContactsFiltersBar`, a coluna Status da
>    própria lista (`ContactsTable.tsx:567`) também usa `STATUS_COLORS`
>    fixo (mapa por nome), não a cor real do banco. Só o `StatusBadge`
>    da ficha busca `getColor()`. Já era assim antes desta fase — o mapa
>    hex antigo também divergia da cor do banco, isto só trocou hex por
>    token no mesmo comportamento. Três status medidos divergem hoje
>    entre lista e ficha:
>
>    | Status | Lista (`STATUS_COLORS`) | Ficha (`getColor()`, cor do banco) |
>    |---|---|---|
>    | MQL | azul | verde (`#22c55e`) |
>    | Em contrato | verde | laranja (`#f97316`) |
>    | Iniciado | azul-escuro | violeta (`#a78bfa`) |
>
>    Unificar (`getColor(s) || STATUS_COLORS[s]`) é mudança de fonte de
>    dado — qual valor cada componente lê —, fora do escopo desta fase,
>    que só trocou apresentação. Decidir se vale a pena antes do G3.
> 2. **Nomes de cor de etiqueta colidem depois da tradução para token.**
>    `purple` virou primária (azul) e `blue` também é info (azul); o
>    seletor de cor da ficha oferece 6 amostras e só 4 se distinguem
>    (purple≈blue, green≈teal). Na base real, 3 etiquetas `purple` e 1
>    `#3b82f6` ficaram azul×azul — indistinguíveis no seletor e na
>    lista. Opções: (a) tratar nome de etiqueta como dado com paleta
>    própria fixa, fora dos 5 tokens semânticos do DS; (b) tirar do
>    seletor as amostras que colidem, ficando com menos de 6 cores; (c)
>    aceitar a colisão como está.
> 3. Continuam abertas as decisões dos blocos anteriores (Fase 1 e G1,
>    abaixo): o desencontro de altura botão×campo, as colisões de cor
>    de gráfico, e as seis de 23/09 (fluxo em rascunho, recálculo/sync
>    disparando automação, peso 0 no A/B, conta Unlayer `dnmkt`, colunas
>    de funil da dn.ia, cor do botão das landing pages).
>
> ### Onda de conserto — revisão final da branch, 24/09/2026
>
> A revisão final de toda a branch (`d4007e6..655b712`) achou três
> defeitos que as sete revisões por tarefa não pegaram, todos
> consertados nesta onda:
>
> 1. `ContactsBulkBar.tsx:240` — botão "Apagar" ilegível
>    (`text-danger` sobre `var(--color-primary-600)`, ~1,4:1) virou
>    botão de perigo cheio (`bg-destructive text-destructive-foreground`).
> 2. `ContactsTable.tsx` — a etiqueta pintava de âmbar qualquer valor
>    diferente de `hotlead`, inclusive desconhecido; devolvido o
>    terceiro ramo neutro (`hotlead`→success, `warm`→warning, resto→
>    neutro), comportamento de antes da fase.
> 3. `guarda-visual.mjs` — o `EFEITO` não pegava `shadow-[0_0_...]`,
>    `blur-[...]` fora de `backdrop-`, `drop-shadow-[...]` nem
>    `linear-/radial-gradient(...)`; alargado. `contacts`, `dashboard`,
>    `hooks` e `lib` continuam **0**; o novo total do app é **338**
>    (era 332), e `segments` passa de **6 para 10** — os dois aumentos
>    são brilho/gradiente que já estava lá (`SegmentFormModal.tsx`,
>    `sidebar.tsx`), fora do escopo desta onda e não desta fase.
>
> **Próximo passo: G3** — Campanhas e Templates.

> ## ✅ Visual — Fase 2, preparação e G1, 24/09/2026
>
> **O G1 fechou.** Branch `visual-fase-2` (a partir de `visual-fase-1`, base
> `b63640f`), **não mergeada** — como a Fase 1, o merge é decisão do Erick.
> As oito tarefas do plano
> `docs/superpowers/plans/2026-09-24-marketinghs-visual-fase-2-preparacao-e-g1.md`
> saíram; o spec que governa continua sendo
> `docs/superpowers/specs/2026-09-22-marketinghs-visual-design-system-design.md`.
>
> **O que entrou, tarefa a tarefa:**
>
> | Commit | O que entrou |
> |---|---|
> | `111de54` | O guarda passa a contar `white`/`black` sem número — o ponto cego que a Fase 1 tinha registrado fecha |
> | `f614aa2` | `chart.tsx`/`LeadsChart.tsx` órfãos apagados; `Badge` ganha `success`/`warning`/`info`; `drawer.tsx` sem `bg-black/80` |
> | `2311c2b` | `GlobalFilters`, `LeadDetailModal` e a aba Visão Geral (`/`) saem do guarda |
> | `2c4945d` | Abas Perfil e Tático do Analytics saem do guarda; `getPriorityColor`/`getQualificationColor` (hook compartilhado com o G2) traduzidos |
> | `87b624b` | Aba Operacional do Analytics sai do guarda |
> | `a8667e9` | Aba Desafios do Analytics sai do guarda |
> | `dac6013` + `9406fcf` | Aba Insights sai do guarda — `dashboard` inteiro em zero; correção de revisão: Grade D do ranking de campanhas passa a `danger`, não `warning` |
>
> **Placar do guarda: 888 → 463** (app inteiro; o "888" já é o ponto de
> partida com o ponto cego fechado pela Tarefa 1 — 825 da Fase 1 + 63 que o
> guarda não via). `src/components/admin/dashboard` (as 6 subpastas — 5
> abas do Analytics + a Visão Geral — mais a raiz): **398 → 0**, tarefa a
> tarefa: raiz + `overview` 398 → 292 (T3),
> `profile` + `tactical` 292 → 257 (T4), `operational` 257 → 211 (T5),
> `challenges` 211 → 95 (T6), `insights` 95 → 0 (T7). O que resta no app é
> inteiramente G2 em diante: `settings` 122, `contacts` 105, `pages/admin`
> 68, `campaigns` 65, `automations` 45, `admin` (raiz) 31, `pages` 26,
> `hooks` 1.
>
> **Portão (Tarefa 8), conferido em 24/09:** `tsc --noEmit -p
> tsconfig.app.json` com os mesmos **4** erros pré-existentes
> (`LeadScoringSettings` ×1, `useJourneys` ×3), nenhum novo; `vite build` e
> `build:landing` passando; os **7 hashes** do Design System conferindo com
> o `ORIGEM.md` — nenhum arquivo de `design-system/` tocado, nenhum defeito
> novo do Design System apareceu nas Tarefas 3-7. Capacidade por capacidade
> (`git diff --stat e9398f3 -- frontend/`, medido depois da onda de conserto
> de 24/09 abaixo: **50 arquivos, 423 inserções / 854 deleções** — inclui
> `frontend/scripts/guarda-visual.mjs`, que é o guarda em si, tocado pela
> Tarefa 1, não uma tela): todo arquivo tocado é do escopo esperado (as 6
> subpastas de `dashboard` + raiz, `useLeadQualification.tsx`, `badge.tsx`,
> `drawer.tsx`, `guarda-visual.mjs`, os dois arquivos mortos apagados); do
> que sobra do filtro de diff, nenhuma linha mexe em
> `useState`/`onClick`/chamada de API/condição/limiar — são strings de
> classe fora de `className=` (corpo de função `getXColor`), a remoção dos
> dois arquivos mortos, a troca `getScoreColor`→`getScoreVariant` (mesmo
> mapeamento, tipo de retorno diferente, de string CSS para nome de
> `variant`), o campo `textClass` novo em `SalesReadinessFunnel.tsx`
> (mesmo padrão do `color` que já existia, para resolver o item 8 da onda),
> `<Card>` simplificado, emoji removido e espaço em branco de editor. **As sete telas** (`/`, as cinco abas do Analytics, a ficha do
> lead) abertas nos dois temas a 1440 px — zero erro de console novo (os 2
> avisos de React Router e, na ficha do lead, 2 avisos Radix de
> acessibilidade — "Missing `Description` for `{DialogContent}`" —, todos
> pré-existentes). A 390 px, `/` e `/analytics?tab=insights` rolam
> horizontalmente, mas a rolagem já existia antes desta fase tocar os
> arquivos: `LeadsLineChart.tsx` (o toggle "Por Dia"/"Por Horário" do card
> "Agendamentos por Dia") não foi tocado por nenhuma tarefa; em
> `CampaignRankingTable.tsx`/`InsightsTab.tsx` (a tabela mais larga do G1),
> o diff contra `visual-fase-1` só tem classe/token de cor, nenhuma classe
> de layout, grid ou largura.
>
> ### Decisões tomadas nesta fase, reversíveis
>
> 1. **Roxo/violeta/índigo da dn.ia → tinta primária** (o Design System não
>    tem roxo).
> 2. **Verde do WhatsApp (`#25D366`) → tinta de sucesso**; não é exceção de
>    marca de terceiro.
> 3. **Emoji de fim de frase removido; emoji com sentido virou ícone
>    `lucide-react`** (`AlertTriangle`, `Gem`, `Check`, `BarChart3`...) — a
>    frase ao redor não mudou.
> 4. **`Badge` ganhou `success`, `warning`, `info`** — aditivo, nenhuma
>    variante existente mudou.
> 5. **Texto colorido solto usa `--on-tint-*`, não o `-500`** — garante
>    contraste AA nos dois temas.
> 6. **Ícone de ~16 px (ação, feedback ou indicador de categoria) pode usar
>    a cor cheia do token** (`text-success` etc.), mesmo fora de
>    `--on-tint-*` — o contraste exigido de elemento gráfico é 3:1, não o
>    4,5:1 de texto. Exemplos: os dois ícones "copiado" do
>    `LeadDetailModal`; `Flame`/`RefreshCw`/`Sparkles` em
>    `PriorityLeadsTable`. Texto solto continua em `--on-tint-*`. Custo se
>    errado: ícones um tom mais claros do que deveriam.
> 7. **P2 e P3 (prioridade de lead) ficam com a mesma cor — `warning`.** A
>    Tabela de tradução funde `amber/yellow/orange` num único significado
>    ("atenção"), e o badge já escreve "P2"/"P3" por extenso, então a ordem
>    não se perde, só a pista de cor redundante. Custo se errado: o
>    comercial perde a distinção P2×P3 de relance (vai para as perguntas ao
>    Erick, abaixo).
> 8. **`<linearGradient>` SVG dentro de gráfico recharts, com um token só
>    variando opacidade, fica** — é o tema de gráfico da Fase 1
>    (`chartTheme.ts`), não gradiente decorativo de superfície (a regra
>    global mira utilitário Tailwind `bg-gradient-*`/`from-*`). Custo se
>    errado: a revisão final pede chapar as fatias/áreas.
> 9. **`getPeriodColor` (Madrugada/Noite → `primary`, Manhã/Tarde →
>    `warning`) fica como está** — período do dia é categoria sem
>    significado de bom/ruim, e o chip escreve o nome do período por
>    extenso. Custo se errado: dois pares de período dividem cor; a
>    correção volta junto com a pergunta da paleta de gráfico própria
>    (decisão 2 da Fase 1, abaixo).
> 10. **`getPriorityColor`/`getQualificationColor`
>     (`src/hooks/useLeadQualification.tsx`) traduzidos nesta fase (Tarefa
>     4)** — é hook compartilhado; também alimenta `LeadDetailSheet.tsx`,
>     que é tela do **G2**. Custo se errado: o G2 herda badges já
>     traduzidos antes da hora (só visual, reversível).
> 11. **Escala ordinal Alta/Média/Baixa (`ThemeQualityHeatmap`) foi para
>     `success`/`warning`/`danger`**, não a leitura literal da Tabela (que
>     funde Média/`yellow` e Baixa/`orange` os dois em `warning`) — para
>     não perder a ordem visual de 3 degraus, exatamente o defeito que o
>     Review Focus 3 vigia. Custo se errado: reverter perde a distinção
>     Média×Baixa.
> 12. **Grade D do ranking de campanhas corrigida de `warning` para
>     `danger`** (fix da revisão da Tarefa 7) — a legenda do próprio
>     arquivo já agrupava "Grade D/F" num bullet e "Grade C" em outro; D e F
>     ficaram idênticos (`danger`), C sozinho em `warning`. Custo se errado:
>     o badge da grade discordaria da legenda escrita ao lado dela.
> 13. **Os dois ícones "copiado" do `LeadDetailModal` usam `text-success`
>     direto** (não `--on-tint-success`) — mesma exceção do item 6 (ícone
>     pequeno de ação/feedback), contraste gráfico 3:1 é suficiente ali.
>
> **Dívida anotada** (nada corrigido, registrada para quando alguém tocar o
> arquivo de novo):
> - `KPICards.tsx:56` — prop `glowColor` morta (pré-existente); tirar
>   mudaria a API do componente.
> - `OverviewTab.tsx` — imports/variáveis não usados, pré-existentes.
> - `ChannelInsights.tsx:246-247` — ramos `info`/`alert` em `bg-*/10
>   border-*/20` (pré-existente, já token, só fora do desenho canônico
>   `--tint-*`).
> - `CampaignTimeAnalysis.tsx:142` — ícone `Target` em `h-5 w-5`, não `h-4`.
> - ~~`ChallengesAIInsights.tsx:388-391`~~ — **corrigido na onda final de
>   24/09** (item 4): hover do botão "Respostas Destaque" virou
>   `hover:bg-warning/20` (era `hover:bg-[--tint-warning]`, igual à base,
>   sem mudar de tom).
> - `ThemeQualityHeatmap.tsx` — legenda numa rampa de `primary`, dissociada
>   das colunas `success/warning/danger` (pré-existente).
> - `ChallengeThemesChart.tsx:94` — destructure de `color` morto
>   (pré-existente).
> - `RecommendationsSection.tsx:88-90` — badge de impacto ficou maior (`span
>   text-[10px]` → `Badge text-xs`); sancionado pelo próprio brief.
> - **A 390 px, `/` e `/analytics?tab=insights` rolam horizontalmente** (169
>   px e 78 px) — pré-existente, não desta fase: `LeadsLineChart.tsx`
>   (toggle "Por Dia"/"Por Horário") não foi tocado por nenhuma tarefa;
>   `CampaignRankingTable.tsx` só mudou cor. Fica para quem mexer em layout
>   responsivo.
> - `src/hooks/useLeadStatuses.ts:6` — `FALLBACK_COLOR = '#888780'` (hex
>   fora de token), único ponto do guarda em `src/hooks`; fora do escopo de
>   telas do G1.
> - **O guarda não enxerga gradiente/brilho escrito com token** (`bg-gradient-*`,
>   `from-card`, `drop-shadow(0 0`) — foi assim que o `LeadsListSheet`
>   escapou até a revisão final. Proposta para o G2: contar isso no guarda
>   ou no portão do grupo.
> - **Chip clicável não tem padrão único** (`Badge` sem estado de hover) —
>   decidir antes do G2.
> - **`TopResponsesCard`: tema "Estratégia" em `destructive` (vermelho) por
>   matiz** — lê como alerta.
>
> ### Onda de conserto — revisão final da branch, 24/09/2026
>
> A revisão da branch inteira (`e9398f3..0d186d0`, 10 commits, 47 arquivos
> de `frontend/`) achou nove defeitos pequenos — só classe/token, nenhuma
> lógica — que as sete revisões por tarefa não viram. Todos corrigidos na
> própria branch:
>
> - `insights/TemporalHeatmap.tsx`: a faixa 30–39 saía mais clara que a
>   40–49 (`warning/70` < `warning/80`), invertendo a rampa — virou
>   crescente com a piora: 50–59 `bg-warning/60`, 40–49 `bg-warning/80`,
>   30–39 `bg-warning` cheio.
> - `LeadsListSheet.tsx`: gradiente (`from-card via-card to-primary/5
>   border-border/50`) e badge com cor solta (`bg-primary/10 text-primary`)
>   saíram — `SheetContent` ficou só com classe de layout e o badge virou
>   `variant="default"`, mesmo tratamento do `DialogContent` do
>   `LeadDetailModal`.
> - `GlobalFilters.tsx`: os chips de filtro ativo perderam o hover ao virar
>   `Badge` por variante — cada um ganhou o hover do seu par
>   (`hover:bg-info/20`, `hover:bg-success/20`, `hover:bg-warning/20`,
>   `hover:bg-primary/20`); o chip de Qualificação (mistura Hot/Warm/Raw,
>   sem significado único) virou `secondary` + `hover:bg-surface-elevated`.
> - `ChallengesAIInsights.tsx`: hover do botão "Respostas Destaque" virou
>   `hover:bg-warning/20` (era igual à base, não mudava de tom); o item de
>   histórico selecionado voltou a ter `border-primary` cheio, não `/30`.
> - `ChannelInsights.tsx`, `ChannelKPICards.tsx`, `HourlyConversionChart.tsx`:
>   ramos que ficaram fora do desenho canônico (`bg-x/10 border-x/20`)
>   normalizados para `bg-[--tint-x] border-x/30` (regra 9 do controlador).
> - Caixas de ícone de título em `bg-primary/20`/`bg-info/20` (8 arquivos
>   de `profile/`, `tactical/`, `operational/`) viraram
>   `bg-[--tint-primary]`/`bg-[--tint-info]`; os tooltips de gráfico (8
>   `CustomTooltip` de recharts em `challenges/`, `operational/` e
>   `profile/`) unificados num desenho só — `bg-popover border
>   border-border shadow-lg`, sem `/95` nem `bg-background` — mantendo
>   padding, raio e tipografia de cada um.
> - `PriorityLeadsTable.tsx`: o ícone `Flame` de hotlead estava em
>   `text-warning` — virou `text-success` (Hot = success em todo o app).
> - Texto branco sobre preenchimento claro (contraste abaixo de 3:1):
>   `SalesReadinessFunnel.tsx` (barras `warning-500`/`slate-400`, novo
>   campo `textClass` por estágio), `TopResponsesCard.tsx` (número do
>   ranking sobre `bg-warning`) e o ícone do KPI "Leads na Semana"
>   (`overview/KPICards.tsx`) trocaram `text-primary-foreground` por
>   `text-[--color-slate-900]` — contraste medido subiu de 2,15:1
>   (branco/warning) e 2,56:1 (branco/slate-400) para 8,31:1 e 6,96:1,
>   igual nos dois temas porque os dois tons são fixos por design.
> - `overview/QualificationGauge.tsx`, `SourceBarChart.tsx`,
>   `DistributionPieChart.tsx`: `drop-shadow(0 0 …)` de brilho decorativo
>   saiu dos arcos/barras/fatias.
>
> ### Decisões que esperam o Erick
>
> Continuam abertas as da Fase 1 (ver bloco "✅ Visual — Fase 1" abaixo): o
> desencontro de altura botão×campo, as duas colisões de cor de gráfico
> (paleta própria de 6 cores para 9+ categorias, com 3 delas coincidindo com
> tokens semânticos), e as seis de 23/09 (fluxo em rascunho, recálculo/sync
> disparando automação, peso 0 no A/B, conta Unlayer `dnmkt`, colunas de
> funil da dn.ia, cor do botão das landing pages). **Duas novas dependem da
> mesma pergunta da paleta de gráfico (decisão 2 da Fase 1):** P2×P3
> dividindo cor (item 7 acima) e os chips de período do dia dividindo cor
> (item 9 acima) — as duas só resolvem "de verdade" se o Design System
> ganhar mais tons semânticos ou uma paleta de categoria maior.
>
> **Próximo passo: G2** — Contatos, a ficha de contato e Importação, onde
> estão **26 dos 63** `white`/`black` que o guarda só passou a contar na
> Tarefa 1 desta fase.

> ## ✅ Visual — Fase 1 (casca, primitivos, gráficos), 23/09/2026
>
> **A Fase 1 fechou.** Branch `visual-fase-1` (a partir de `main` `2e39aae`),
> **não mergeada** — o merge é decisão do Erick. As sete tarefas do plano
> `docs/superpowers/plans/2026-09-22-marketinghs-visual-fase-1-casca-primitivos.md`
> saíram; o spec que governa continua sendo
> `docs/superpowers/specs/2026-09-22-marketinghs-visual-design-system-design.md`.
> O bloco "🌅 Comece por aqui — 23/09" logo abaixo descreve a manhã em que a
> fase ia **começar**; ela terminou no fim do mesmo dia.
>
> **O que entrou, tarefa a tarefa:**
>
> | Commit | O que entrou |
> |---|---|
> | `4267b03` | Primitivos de base — botão, card, badge, rótulo, aviso, progresso, esqueleto, separador |
> | `780a641` | Campos de formulário (10 arquivos) + conserto da geometria do interruptor (trilho 48×28, polegar 20 px, curso 20 px, recuo 4 px nos quatro lados) |
> | `aadae50` | Sobreposições, tabela e abas (13 arquivos) + conserto do contorno duplo do `Command` (a raiz não desenha mais borda/sombra; o hospedeiro é quem desenha) |
> | `6eaeef7` | A casca — sidebar 256/72 px, topbar de 64 px, `ChaveDeTema` — e 6 consertos: topbar `sticky top-0 z-30`, overlay em `--overlay`, gradiente fora da bolha do assistente, rodapé recolhido, divisor em `border-border`, hover com guarda de desabilitado |
> | `b9bf289` | `/login` e as duas telas de fora (`/descadastrar`, `/templates/:id/preview`) |
> | `a95e5dc` | Tema único de gráfico (`src/lib/chartTheme.ts` + `--grafico-1..6` no `index.css`, 14 gráficos) + conserto de Hot/Warm/Raw |
>
> **Uma mudança visível fora do escopo declarado:** a bolha do usuário no
> Assistente de dados trocou o gradiente (`from-primary to-info`) por
> `bg-action` chapado. Foi decisão do controlador na Tarefa 4 — o gradiente
> feria a regra global de cor e o guarda provadamente não o enxerga. É a única
> coisa que muda de aparência sem ter sido pedida; reversível numa linha.
>
> **Placar do guarda: 929 → 825.** Por área, o que mudou: `ui` 8 → **5**,
> `dashboard` (com as subpastas) 484 → **389** — os 14 gráficos foram de 99 a
> **0** —, `admin` (raiz) 35 → 31, `dashboard/profile` 33 → 7,
> `dashboard/overview` 94 → 61, `dashboard/operational` 68 → 46,
> `dashboard/challenges` 129 → 115, `src/pages` (raiz) 2 → **0**
> (`Descadastrar.tsx`). `src/pages/admin` segue **66**, intocado — é a Fase 2.
>
> **Portão (Tarefa 7), conferido em 23/09:** `tsc --noEmit -p tsconfig.app.json`
> com os mesmos **4** erros pré-existentes (`LeadScoringSettings` ×1,
> `useJourneys` ×3), nenhum novo; `vite build` e `build:landing` passando; os
> **7 hashes** do Design System conferindo com o `ORIGEM.md`; `card.tsx` sem
> nenhum `shadow-`; nenhum `active:scale`/`backdrop-blur` novo (os três
> `backdrop-blur-[4px]` que o diff acrescenta são o do overlay de modal, que a
> tabela oficial pede). **15 das 16 telas** abertas nos dois temas, a 1440 px
> — `/pages/<slug>/edit` ficou **sem dado** de novo (a tabela `pages` está
> vazia), como na Fase 0. Capacidade por capacidade (`git diff main`, 50
> arquivos): toda linha é classe, cor, medida ou comentário — **nenhuma
> mudança de API, de estrutura Radix ou de lógica**; nenhum `export`, nome de
> prop, nome de variante ou `displayName` foi tocado em `components/ui/`.
> Zero erro de console novo; o único visto é o `Function components cannot be
> given refs` do `DniaIdChip`, já registrado na Fase 0.
>
> ### Telas com título duplicado — insumo da Fase 2, não defeito
>
> A topbar nova escreve o título da rota; onze telas continuam escrevendo o
> seu no corpo. Não se mexeu em nenhuma: a remoção é trabalho da Fase 2.
>
> | Rota | Topbar | Corpo |
> |---|---|---|
> | `/contacts` | Contatos | "Contatos" |
> | `/segments` | Segmentos | "Segmentos" |
> | `/campaigns` | Campanhas | "Campanhas" |
> | `/automations` | Automações | "Automações" |
> | `/automations/fluxos/:id` | Fluxo | `{journey.name}` (textos diferentes, duas áreas de título) |
> | `/import` | Importar | "Importar" |
> | `/settings` | Configurações | "Configurações" |
> | `/templates` | Templates | "Templates de email" |
> | `/experiments` | Testes A/B | "Testes A/B" |
> | `/experiments/setup` | Configurar teste A/B | "Configuração & Instruções — Teste A/B" |
> | `/experiments/:id` | Teste A/B | `{test.name}` |
>
> Onde a tela não tem título próprio (`/`, `/analytics`, `/pages`,
> `/pages/:slug/edit`, `/templates/new`, `/templates/:id/edit`) não há
> duplicação.
>
> ### Dívida anotada
>
> **⚠️ O guarda visual tem ponto cego — o "0" dele não prova ausência de cor
> literal.** A regex `LITERAL` de `scripts/guarda-visual.mjs:36` exige família
> de cor **com número** (`bg-blue-600`), então `bg-white`, `bg-black`,
> `text-white`, `text-black` e as bordas equivalentes passam invisíveis.
> Descoberto duas vezes durante a fase (Tarefas 2 e 4) e confirmado no portão:
> um `grep` manual em `ui/`, `components/admin/` e `pages/` acha **43**
> ocorrências que o guarda nunca contou — nenhuma em arquivo que esta fase
> tocou. **Proposta para a Fase 2:** acrescentar `|white|black` à alternância
> de famílias da regex e tratar o número como opcional para esses dois, o que
> traz as 43 para o placar de uma vez (e sobe o número de partida da Fase 2).
> Enquanto isso, o `grep` manual continua obrigatório em toda tarefa:
> `grep -rn "bg-black\|bg-white\|text-white\|text-black\|border-white\|border-black" src/... --include=*.tsx`
>
> **✅ Resolvido em 24/09/2026, na Tarefa 1 da Fase 2** (branch
> `visual-fase-2`): a regex `LITERAL` passou a aceitar `white`/`black` sem
> número. Placar de partida da Fase 2, com o ponto cego agora visível: **888**
> no total do app (825 + 63 que o guarda não via) e **398** em
> `src/components/admin/dashboard`.
>
> - **Os 5 pontos que restam em `src/components/ui` são falso-positivo.** Os
>   cinco estão na mesma linha, `chart.tsx:48`, e são **seletores CSS** do
>   recharts (`[&_.recharts-cartesian-grid_line[stroke='#ccc']]`,
>   `[&_.recharts-dot[stroke='#fff']]`, `[&_.recharts-polar-grid_[stroke='#ccc']]`,
>   `[&_.recharts-reference-line_[stroke='#ccc']]`,
>   `[&_.recharts-sector[stroke='#fff']]`): casam a cor que o recharts desenha
>   sozinho para então sobrescrevê-la por token. Não é cor aplicada.
>   `chart.tsx` não entrou em nenhuma tarefa da fase. **Pergunta da Fase 2:**
>   o `ChartContainer` do shadcn ainda se justifica depois do `chartTheme.ts`?
>   Se não, o arquivo sai e os 5 somem juntos.
> - **`src/components/admin/LeadsChart.tsx` é código morto** — nenhum
>   importador, conferido com busca que não prende tipo de aspa. É o único
>   consumidor do `chart.tsx`. Candidato a remoção na Fase 2; as duas coisas
>   caem juntas.
> - **O gradiente banido sobrou no botão de enviar do assistente**
>   (`AIDataChat.tsx:128`, `bg-gradient-to-r from-primary to-info`). É irmão
>   do que foi tirado da bolha na Tarefa 4 e ficou fora do ruling, que falava
>   só da bolha. Mesmo arquivo, mesma família de defeito.
> - **As larguras de modal da tabela oficial não existem como variante.** A
>   tabela pede sm 384 · md 448 · lg 512 · xl 672 · 2xl 768; o `DialogContent`
>   tem `max-w-lg` fixo e cada tela sobrescreve por classe. Criar a variante
>   seria API nova, proibida nesta fase. Decisão da Fase 2.
> - **Card clicável sem afordância.** A tabela oficial diz que o card clicável
>   troca a borda por `--action` no hover; `card.tsx` não tem prop para isso e
>   criar uma feriria "a API não muda". Fica para a Fase 2, onde as telas
>   podem passar a classe elas mesmas.
> - `input.tsx` perdeu as classes `file:*` ao ser reescrito. Não quebra nada
>   hoje — o único `type="file"` do app (`LeadsImport.tsx:419`) é um `<input>`
>   cru e escondido, não o primitivo.
> - **⚠️ `popover.tsx` passou de `p-4` para `p-1`** (vocabulário de lista
>   flutuante, Tarefa 3) — e **um uso paga por isso**. Dos 25
>   `<PopoverContent>` do app, 24 passam o próprio `p-*` e o tailwind-merge
>   vence; o 25º, `SendTestEmailPopover.tsx:73`, passa só `w-80 space-y-3`.
>   Aquele popover tem formulário dentro (rótulo, campo de e-mail, texto de
>   ajuda e botão "Enviar") e hoje renderiza com 4 px de respiro em vez de 16:
>   o conteúdo encosta na borda. Não é capacidade perdida — é aperto visual —,
>   e não foi visto ao vivo porque os dois gatilhos dele
>   (`EmailTemplatePreviewDialog` e `/templates/:id/preview`) exigem um
>   template no banco, e a tabela está vazia. **Conserto de uma classe**
>   (`className="w-80 space-y-3 p-4"` no uso, ou devolver o padding ao
>   primitivo); deixado para o Erick decidir, porque mexer no primitivo agora
>   sairia do escopo do portão.
> - `select.tsx` — o item marcado perdeu o fundo `bg-primary/10`; hoje marca
>   só pela cor do texto e pelo tique. `command.tsx` — `CommandItem` perdeu
>   `data-[selected=true]:text-accent-foreground` sem substituto, enquanto o
>   `dropdown-menu` manteve o equivalente: vocabulário inconsistente entre as
>   três listas.
> - `alert.tsx` — a variante `default`, que era neutra
>   (`bg-background text-foreground`), virou tinta de informação
>   (`--tint-info`). É o que a tabela oficial pede para "Aviso", mas muda a
>   aparência de todo `<Alert>` sem variante explícita.
> - `table.tsx` — a borda do cabeçalho saiu de `[&_tr]:border-b` para o
>   próprio `thead`. Idêntico com uma linha de cabeçalho, diferente com duas
>   (não há nenhuma hoje).
> - Miudezas registradas e deixadas: `label.tsx` perdeu `leading-none`;
>   `button.tsx` deu borda ao `destructive`, que a tabela só especifica para o
>   primário (mesma cor do fundo, sem efeito); `switch.tsx` mantém `shadow-sm`
>   no polegar, que a tabela de medidas pede e a regra global de sombras não
>   prevê — contradição do próprio documento; `sheet.tsx` mantém duração
>   assimétrica (300 fecha / 500 abre) contra os "300 ms" da tabela;
>   `AIDataChat.tsx:64` usa `shadow-2xl` num painel flutuante (a lista
>   permitida diz `shadow-lg`); `AdminLayout.tsx:119` devolve `''` para rota
>   não mapeada, então rota nova nasce com `<h1>` vazio e sem aviso;
>   `MAIN_ITEMS`/`SYSTEM_ITEMS` e `TITULOS_ROTA` repetem 11 rótulos e podem
>   divergir; `GlobalFilters.tsx:132` ficou com um `div` raiz sem classe, onde
>   cabia fragmento; `Login.tsx:64` repete no `Card` classes que o primitivo
>   já aplica; `ChallengeThemesChart.tsx:181` tem `serie(9)` de fallback, que
>   resolve para `serie(3)` e nunca dispara — forma confusa de escrever "cor
>   de reserva"; a legenda "Volume/Hora" do `LeadsLineChart` trocou um
>   gradiente de duas cores por `serie(0)` sólido; e o aviso de console
>   `Function components cannot be given refs` (`Badge` sem `forwardRef`
>   dentro de `TooltipTrigger asChild`, `badge.tsx` + `DetailSections.tsx`)
>   continua lá, pré-existente.
>
> ### Lacunas de verificação — o que ninguém viu funcionando, e por quê
>
> Nenhuma destas é falha: em todas, ver custaria escrever no banco de
> produção, e a troca não compensa. Ficam para conferência oportunista.
>
> - **As fases com token do descadastro** (`conferindo`, `saindo`, `pronto` —
>   é a `pronto` que ganhou `--tint-success`/`--on-tint-success`). Sem token
>   assinado, `/descadastrar` só renderiza "Link inválido", que foi o que se
>   viu nos dois temas. Gerar token seria escrita.
> - **O cabeçalho preenchido do `TemplatePreview`** — a tabela
>   `email_templates` está vazia (confirmado por GET autenticado), então o
>   `<header>` nunca apareceu com nome e categoria de verdade.
> - **A variante `showHotMetrics` do `LeadsLineChart`** (o `ComposedChart` com
>   barra Hot e linha de Taxa Hot) — provada por leitura de código e pelo
>   diff; não houve combinação de filtro na base atual que a fizesse aparecer.
> - **O `AlertDialog` e o avisador (`sonner`)** — todo gatilho deles no app é
>   ação destrutiva (excluir, arquivar) ou de escrita, e a regra do navegador
>   proíbe clicar. Provados por leitura de código nas Tarefas 3 e 7.
> - **`/pages/<slug>/edit`** — sem dado (`pages` vazia), pulada, como na
>   Fase 0.
> - Em toda tela, "nenhuma capacidade sumiu" quer dizer **o botão existe, está
>   habilitado e no lugar** — não que ele funciona. Onde só o clique provaria,
>   o portão registra "presente, não exercitado".
>
> ### Onda de conserto — revisão final da branch, 23/09/2026
>
> A revisão da branch inteira (13 commits, 54 arquivos), antes do merge, achou
> **zero Crítico** — nenhuma API mudou, nenhum comportamento mudou — mas
> catorze regressões visuais que as sete revisões por tarefa não viram, quase
> todas a mesma família: um primitivo mudou de medida e o consumidor não
> acompanhou. Todas corrigidas na própria branch:
>
> - `ColumnSelector.tsx`: botão "Colunas" da barra de `/contacts` 6 px mais
>   baixo que os vizinhos — ganhou `h-9`, como os outros três.
> - `AdminSidebar.tsx`: item ativo perdia a tinta ao passar o mouse — o hover
>   agora só entra quando `!active`, igual ao submenu.
> - `checkbox.tsx`: tique de 16 px cortado numa caixa que encolheu para 14 —
>   virou `h-3 w-3`.
> - `DistributionPieChart.tsx`: halo da rosca em "/" virou cor cheia na troca
>   de tema de gráfico — voltou a ter 30% de alfa, via `color-mix`.
> - `AIDataChat.tsx`: o botão de enviar manteve o gradiente que a Tarefa 4
>   tirou da bolha — foi para `bg-action`.
> - `design-system/ORIGEM.md`: registrada a pergunta nova sobre a paleta de
>   série usar cores semânticas (ver decisão 2 abaixo).
> - `RevenueDistribution.tsx`: a faixa de faturamento (ordinal) tinha virado
>   paleta categórica — voltou a ser rampa de opacidade sobre `serie(0)`,
>   como o `TopKeywordsChart`; saiu também o gradiente e o `shadow-lg` do
>   `Card`.
> - `SendTestEmailPopover.tsx`: popover com formulário ficou com 4 px de
>   respiro quando `popover.tsx` virou lista flutuante — devolvido o `p-4`
>   no uso, como os outros 24 `<PopoverContent>` do app.
> - `table.tsx`: a régua do cabeçalho saía na cor errada porque a borda da
>   própria linha vencia a do `thead` — `TableHeader` ganhou
>   `[&_tr]:border-b-border`.
> - `select.tsx`: padding do viewport (`p-1.5`) fora de passo com
>   popover/dropdown/command (`p-1`) — igualado.
> - `dropdown-menu.tsx`, `select.tsx`, `command.tsx`: três vocabulários
>   diferentes para a cor do item realçado — todos foram para
>   `text-conteudo-heading`, sem trocar o modificador de cada um.
> - `badge.tsx`: anel de foco sem offset, terceira forma de anel do conjunto —
>   ganhou `ring-offset-2`/`ring-offset-background`.
> - `ChallengeThemesChart.tsx`: fallback de cor caía no vermelho de perigo
>   (`serie(9)`) — trocado por `serie(0)`.
> - `glowing-effect.tsx`: órfão que o spec já mandava tirar na Fase 1 e o
>   plano não abriu tarefa para isso — confirmado sem importador (grep sem
>   prender tipo de aspa) e apagado.
>
> **Fica para a Fase 2** (dívida registrada, nada mexido): o desencontro
> `leading-tight`/`text-sm` de botão e campo (decisão nova abaixo); o
> `shadow-2xl` do painel do assistente; as larguras de modal sem variante; a
> duração assimétrica da gaveta; o `p-6` do Content de modal/gaveta em vez de
> cabeçalho/corpo; os dois `<h1>` por página; o header de `sheet`/`dialog`; as
> duas fontes de verdade do mapa de rotas; os `YAxis` sem cor de série; o
> e-mail do usuário escondido abaixo de 640 px; a cor semântica em
> `style={{}}` inline em vez de classe; e o `Badge` sem `forwardRef`.
>
> **Contradição spec × plano, para a próxima pessoa não tropeçar:** o spec
> pede fundo `--surface-elevated` no cabeçalho da tabela; o plano pede "sem
> fundo". Implementou-se o plano — o `thead` de `table.tsx` não tem
> `bg-*` nenhum.
>
> ### Decisões que esperam o Erick (a nova é a primeira)
>
> 1. **Desencontro de altura entre botão e campo — 35,5 px contra 38 px.** O
>    `leading-tight` do botão e o `text-sm` do campo vêm os dois da tabela de
>    medidas oficial, e ela não concilia os dois. Hoje passa despercebido
>    porque toda tela que põe botão ao lado de campo passa `h-9` na mão nos
>    dois — é essa muleta que a Fase 2 remove; quando remover, o desencontro
>    aparece. Pergunta ao oficial, não conserto de código.
> 2. **Duas colisões de cor de gráfico — 9 categorias contra 6 cores.** Não é
>    descuido: o Design System oficial **não tem paleta de gráfico**, o
>    `chartTheme.ts` inventou seis (`--grafico-1..6`) e `serie(i)` usa
>    `i % 6`, então a 7ª, 8ª e 9ª categorias repetem a 1ª, 2ª e 3ª. Medido com
>    `getComputedStyle` nos dois temas: em **Desafios → Temas**
>    (`ChallengeThemesChart`) IA/Automação = Estratégia, Conhecimento =
>    Equipe, Ferramentas = Outros; em **Perfil → Setores Identificados**
>    (`SectorDistribution`) Outros = Consultoria, Tecnologia = Educação,
>    Indústria = 2º "Outros" (os nomes dependem da ordem do dado; a colisão,
>    não). Duas fatias de significados diferentes saem com o mesmo pixel.
>    Opções: pedir uma paleta de gráfico ao projeto oficial (o caminho certo,
>    e já registrado em `ORIGEM.md`); esticar as seis com variações de
>    luminosidade; ou aceitar a repetição e agrupar a cauda em "Outros" de
>    verdade. Nada foi mexido.
>    **Segundo defeito, achado na revisão final e diferente deste:** as
>    seis cores de série não são neutras — `--grafico-2/3/4` são
>    `warning-500`, `success-500` e `danger-500`. Em "Top 10 Cargos"
>    (`/analytics?tab=profile`), "Gerência" sai verde de sucesso e
>    "Especialista" sai vermelho de perigo, sem que o dado diga isso.
>    Registrado em `ORIGEM.md`; a pergunta ao oficial é a mesma dos dois
>    problemas: uma paleta de gráfico própria, sem as cores semânticas.
> 3. Continuam abertas as seis decisões listadas no bloco de 23/09 abaixo
>    (fluxo `d6bb2185…` em rascunho, recálculo/sync disparando automações,
>    peso 0 no A/B, conta Unlayer `dnmkt`, colunas de funil da dn.ia, cor do
>    botão das landing pages).
>
> **Próximo passo: Fase 2** — as telas. É onde entram os 825 pontos restantes
> do guarda (com `src/pages/admin` em 66 e `dashboard/challenges` em 115 na
> frente), a remoção dos onze títulos duplicados, a correção da regex do
> guarda e a limpeza do `chart.tsx`/`LeadsChart.tsx`.

> ## 🌅 Comece por aqui — 23/09/2026
>
> **O que fazer hoje:** executar a **Fase 1 do visual** (casca, login,
> primitivos, gráficos). O plano está escrito e commitado:
> `docs/superpowers/plans/2026-09-22-marketinghs-visual-fase-1-casca-primitivos.md`,
> na branch **`visual-fase-1`** (a partir de `main` `2e39aae`, só o commit do
> plano). Abra a sessão dentro do repo, use
> `superpowers:subagent-driven-development` e comece pela Tarefa 1.
> O spec que governa é
> `docs/superpowers/specs/2026-09-22-marketinghs-visual-design-system-design.md`.
>
> **Onde tudo está:** `main` = `2e39aae`, igual ao `origin/main` (nada
> pendente de push). A travessia do remix **acabou** no lote 8E; o que corre
> agora é o visual.
>
> **Regra nova, nascida de um acidente em 22/09:** no navegador, o Claude só
> navega por URL, lê, usa o console e abre diálogo/menu de visualização —
> **nunca clica em botão de ação** (salvar, arquivar, excluir, ativar, enviar,
> ícone sem rótulo em linha de lista). Id de registro se descobre por leitura
> (GET na API ou `SELECT` no psql), nunca clicando na tela.
>
> ### Decisões que esperam o Erick
>
> 1. **Fluxo "Conferência lote 4"** (`d6bb2185-c1b1-4a3c-a585-7d8ae173b180`):
>    estava **Pausado**, um clique acidental o arquivou, e "Desarquivar" o
>    deixou em **Rascunho** (`draft`), que é o estado de hoje. Rascunho não
>    dispara nada. Opções: deixar assim; o Erick ativar e pausar pela tela; ou
>    um script SQL `draft` → `paused` (sem passar por ativo, para não arriscar
>    disparo) que ele roda no Konsole.
> 2. **Recálculo de pontuação e sync do DataCore** disparam as regras de
>    automação e podem mandar muitos leads ao comercial de uma vez, inclusive
>    clientes do ERP (8D). Deve ser assim, ou os dois ficam fora?
> 3. **Peso 0 numa variante de teste A/B** vale 1, como na origem — deve
>    significar "sem tráfego"? (8C)
> 4. **Projeto Unlayer `dnmkt`** (id 288591), usado pelo editor de e-mail: a
>    conta é da Health & Safety ou da dn.ia? (8E)
> 5. **Colunas de funil da dn.ia** na tela de Contatos: viram assunto de outro
>    lote? (8E)
> 6. **Cor padrão do botão das landing pages** ainda é o vermelho da dn.ia
>    (`#E41A11`, `PageConfigEditor.tsx`): troca pelo azul da marca? Mexe na
>    landing, por isso é decisão do Erick (Fase 2 do visual, grupo G5).
>
> ### Pendências combinadas, para quando o sistema estiver no ar
>
> - **Apagar a conta admin do Claude** (`claude.dev@example.com`) — combinado
>   para o fim; o Erick pediu em 22/09 para manter até tudo estar pronto.
>   Redefinir também a senha de `erick@healthsafety.com.br`, que se perdeu.
> - **Ligar o GrowthHS** (chave, `board_id`, URL base em Configurações →
>   GrowthHS) quando o endpoint do lado dele existir — ver
>   `docs/contratos/2026-09-02-endpoint-card-comercial-growthhs.md`.
>
> ### O dia 22/09 em uma linha cada
>
> - **Lote 8D** (handoff ao GrowthHS): portão fechado e mergeado. Suíte
>   **360 testes**.
> - **Lote 8E** (limpeza final): portão fechado e mergeado — **a travessia
>   acabou**. Saíram o toco do Supabase, `backend/supabase/`, os rastreadores
>   de terceiro do `index.html`, as dependências e a marca dn.ia visível.
>   Placar final: **47 functions portadas, 7 descartadas, restam 0**.
> - **Visual, Fase 0** (fundação): tokens oficiais copiados do Claude Design,
>   ponte shadcn → tokens, tema claro/escuro, guarda visual. Mergeada.
> - **Visual, Fase 1**: spec e plano escritos; execução começa agora.

> ## ✅ Visual — Fase 0 (fundação), 22/09/2026
>
> **A fundação visual entrou.** O Design System oficial da Health & Safety
> (`frontend/src/design-system/`, cópia byte a byte do projeto
> `ef9f35f6-3af0-4651-9dee-45d08884432a`, `ORIGEM.md` com os hashes) está no
> repositório; `index.css` virou a ponte shadcn → tokens (de 885 para 53
> linhas); o Tailwind aponta pros tokens (`cor()`/`color-mix`); as classes de
> efeito da dn.ia saíram (`theme-dnmarketing`, `theme-fev2425`, `glass-card`,
> `ds-card`, `font-[Rajdhani]`); o tema tem claro por padrão e escuro pela
> classe `dark` no `<html>` (`src/lib/tema.ts`, chave `marketinghs-tema`,
> script anti-piscada no `index.html`); e o guarda visual
> (`npm run guarda:visual`) mede cor fora de token por pasta. Branch
> `visual-fase-0` (a partir de `main` `2ae02cf`) — **mergeada em 22/09**
> (fast-forward até `2e39aae`) e empurrada para o `origin/main`. Spec:
> `docs/superpowers/specs/2026-09-22-marketinghs-visual-design-system-design.md`;
> plano: `docs/superpowers/plans/2026-09-22-marketinghs-visual-fase-0-fundacao.md`.
>
> **Placar do guarda (22/09/2026, onda de correção I1): 929** pontos de cor
> fora de token no admin (subiu de 876 porque o guarda passou a contar cor
> numérica — `hsl(`/`hsla(`/`rgb(`/`rgba(` com dígito logo depois do
> parêntese —, além do hex e da paleta literal do Tailwind que já contava;
> exceções: `src/landing/`, `src/design-system/`, `emailEditorConfig.ts` —
> HTML de e-mail enviado). Por pasta:
> `dashboard/challenges` 129 · `settings` 108 · `dashboard/insights` 95 ·
> `dashboard/overview` 94 · `contacts` 79 · `dashboard/operational` 68 ·
> `pages/admin` (é `src/pages/admin`) 66 · `campaigns` 61 · `automations` 40 ·
> `dashboard` 38 · `admin` (raiz) 35 · `dashboard/profile` 33 ·
> `dashboard/tactical` 27 · `components/admin/pages` 24 (rótulo antigo "pages
> (admin)" trocado por este — ficava ambíguo ao lado de `pages/admin`) ·
> `hooks` 22 · `ui` 8 · `pages` (raiz) 2. É o número que as Fases 1 e 2 vão
> reduzir; `npm run guarda:visual -- <pasta>` audita uma área isolada (o
> argumento aceita `./` ou `frontend/` na frente, tira sozinho; código de
> saída 1 se houver dívida, **2** se a área não casar com nenhum arquivo
> `.ts`/`.tsx` — antes disso dava `0`/saída `0`, verde falso pego na revisão
> final, item I1).
>
> **A fonte.** Medido na Tarefa 2: a Plus Jakarta Sans chega ao navegador pelo
> `@import url(...)` de `tokens/typography.css`, sem precisar de `<link>`
> manual no `index.html` (`document.fonts.check('14px "Plus Jakarta Sans"')` =
> `true`, requisição a `fonts.googleapis.com` visível na rede). Não era
> defeito — o item provisório saiu da lista "Defeitos conhecidos" do
> `ORIGEM.md` e virou nota separada.
>
> **O portão da fase (Tarefa 5):** `tsc` com os mesmos 4 erros
> pré-existentes (nenhum novo); `vite build` e `build:landing` passando; os 7
> hashes do Design System conferem; `git diff main --stat` só lista arquivo
> novo em `design-system/`; nenhuma classe/cor da dn.ia restando
> (`theme-dnmarketing`, `glass-card`, `Rajdhani`… todos vazios); **15 das 16
> telas** abertas nos dois temas (Playwright, login com a conta admin do
> Claude) sem erro de console novo — `/pages/<slug>/edit` ficou sem dado no
> banco e foi pulada, o próprio relatório da Tarefa 5 já dizia isso; a frase
> "16 telas" aqui estava errada (item M2 da revisão final); `git diff main`
> fora de `design-system/`/`index.css` só tem classe, o mecanismo de tema
> (`src/lib/tema.ts`, `main.tsx`) ou comentário — nenhuma mudança de lógica,
> rota, API ou texto.
>
> **Onda de correção da revisão final (22/09/2026), 8 itens, todos
> feitos** (`.superpowers/sdd/2026-09-22-marketinghs-visual-fase-0-fundacao/final-review.md`
> → `final-fix-report.md`):
> - **C1** — `--accent` continua = `--surface-elevated` (é o que os
>   primitivos de `ui/` leem para hover de item); nas telas, todo uso de
>   `accent` como COR de marca/série virou `info`: 23 × `var(--accent)` →
>   `var(--color-info-500)` e ~29 classes `text-/bg-/from-/to-/border-accent`
>   → `…-info`, em `LeadsLineChart`, `AIDataChat`, `SegmentFormModal` e mais
>   uns 10 arquivos. Nenhum uso de `bg-accent` como fundo de hover de item foi
>   achado fora de `ui/` — não houve caso a manter. Conferido no navegador:
>   `/analytics` (legenda "Analista" e ícone "Tamanho das Empresas" visíveis)
>   e o cabeçalho do Assistente de dados (gradiente azul, texto branco
>   legível).
> - **C2** — `LeadGoalGauge.tsx` (medidor de meta em `/`, "Mostrar mais
>   detalhes") trocou `var(--chart-2..5)` (indefinidas desde que `--chart-*`
>   saiu do `index.css`) por tokens semânticos: `--color-success-500` (≥100%),
>   `--color-primary-500` (≥70%), `--color-warning-500` (≥40%),
>   `--color-danger-500` (resto). Conferido: o número da meta sai vermelho a
>   0%.
> - **I1** — o guarda (`guarda-visual.mjs`) normaliza o argumento (tira `./` e
>   `frontend/`, tira barra final), sai com código **2** e "Área não
>   encontrada: <área>" se nada casar, e passa a contar cor numérica
>   (`hsl(`/`hsla(`/`rgb(`/`rgba(` com dígito). Placar novo: **929** (era
>   876). Ver placar por pasta acima.
> - **I2** — refotografadas `/`, `/contacts` e `/settings` no viewport exato
>   do "antes" (1440 px em `/`, 1425 px em `/contacts` e `/settings` — os
>   PNGs originais não eram todos 1440), tema claro. Nenhum bloco mudou de
>   posição ou ordem nas três telas; a diferença de altura (`/settings`: 2901
>   → 2868 px, ~1%) é da tipografia do `base.css` oficial, não de layout.
>   Efeitos do `base.css` registrados como insumo da Fase 1 — corpo cai de 16
>   px (padrão do navegador) para 14 px (`body { font-size: var(--text-sm) }`
>   do DS); `h1–h4` ganham `color: var(--text-heading)` e
>   `letter-spacing: -0.01em`; `a:hover` ganha `text-decoration: underline`
>   (especificidade 0,1,1 vence classe de cor sem `hover:`) — todo link do
>   admin sublinha no hover. Nenhum ajustado aqui; decisão é da casca (Fase
>   1).
> - **M1** — `SegmentFormModal.tsx:501`: a sombra arbitrária com espaço
>   (`color-mix(in srgb, ...)`) virou `color-mix(in_srgb,var(--primary)_15%,transparent)`
>   com `_` — conferida presente em `dist/assets/*.css` depois do build.
> - **M2** — números do CONTINUAR corrigidos: `index.css` 885 → **53** linhas
>   (não 46); "16 telas" → "15 das 16 (uma sem dado)"; pasta `components/admin/pages`
>   com rótulo próprio (não mais "pages (admin)", ambíguo ao lado de
>   `src/pages/admin`).
> - **M3** — `--chart-1..5` saíram do `index.css` sem constar na tabela do
>   spec; depois do C2 não sobra consumidor real. `text-chart-2` em
>   `KPICards.tsx:188` e `LeadGoalGauge.tsx:170` nunca teve cor no Tailwind
>   (no-op já no `main`) — anotado para quando a Fase 2 mexer nesses
>   arquivos.
> - **M4** — contraste `--primary-foreground` (branco) sobre `--action` do
>   escuro (~2,7:1, abaixo do AA) registrado em "Defeitos conhecidos do
>   oficial" do `ORIGEM.md`, para o Erick levar ao projeto oficial. Tokens não
>   mudam.
>
> **Não entraram nesta onda** (decisão do controlador): **M5** —
> `/descadastrar` e `/templates/:id/preview` ficaram fora das 16 telas do
> portão; `Descadastrar.tsx` usa só classes de token (baixo risco). Fica como
> insumo para a Fase 1 dar uma olhada rápida no navegador. **M6** —
> `ui/sidebar.tsx:421` (`hsl(var(--sidebar-*))`, variáveis inexistentes, sem
> importador) segue adiado, como já estava.
>
> **Dívida visual anotada no Step 2** (não é falha desta fase — é insumo para
> a Fase 1/2, nada foi corrigido aqui):
> - `src/components/ui/sidebar.tsx:421` usa `hsl(var(--sidebar-border))` e
>   `hsl(var(--sidebar-accent))`, variáveis que não existem em `src/index.css`
>   nem em `design-system/` — mas o componente não tem importador em `src/`
>   hoje. Se algum dia for importado, resolver a sintaxe e as duas variáveis
>   juntas.
> - `src/components/admin/campaigns/CampaignWizard.tsx:647` —
>   `backgroundColor: '#075E54'` no preview de WhatsApp do wizard (mockup de
>   marca de terceiro, não e-mail nem landing). Fica contado no guarda;
>   decisão de tratar como exceção ou não fica para o grupo G3 da Fase 2.
> - `src/components/admin/pages/PageConfigEditor.tsx:209/214` —
>   `config.cta_color || '#E41A11'`, valor padrão (vermelho da dn.ia) do
>   color picker do CTA da landing pública. Fica contado no guarda; decisão de
>   mover para token ou manter como fallback de dado fica para o grupo G5 da
>   Fase 2.
> - Aviso de console pré-existente, sem relação com cor/tema: `Warning:
>   Function components cannot be given refs` ao abrir a ficha de um contato
>   (`Badge` dentro de `DniaIdChip`, `DetailSections.tsx`) — não foi tocado
>   por esta fase, registrado para o Erick decidir se abre item à parte.
>
> **Próximo passo: Fase 1** — casca (topbar, sidebar), `/login`, primitivos
> (os 5 portais — dialog/select/popover/dropdown-menu/sheet — já saíram do
> fundo cravado na Tarefa 2, mas seguem sem restilo próprio) e `chartTheme.ts`
> (paleta de gráfico que falta no Design System oficial, ver "Defeitos
> conhecidos" no `ORIGEM.md`).

> ## ✅ Sub-lote 8E (limpeza final) — portão fechado, 22/09/2026
>
> **A travessia acabou.** O MarketingHS não tem mais arquivo, dependência,
> chamada de rede nem marca da origem na tela — frase que só ficou verdadeira
> depois da onda de correção final (rodada 2, abaixo): faltava o `bun.lock`
> (texto, além do binário já apagado) e `docs/ROADMAP_dnmarketing.md`. Branch
> `lote-8e` (a partir de `main` `193bbcc`) — **mergeada em 22/09**
> (fast-forward até `193bbcc`) e empurrada para o `origin/main`. Plano:
> `docs/superpowers/plans/2026-09-22-marketinghs-lote-8e-limpeza-final.md`.
>
> **O que saiu — as cinco frentes:**
> 1. **A casca** — `index.html` reescrito do zero no molde do HS.OS (título
>    "MarketingHS — Marketing da Health &amp; Safety", ícone `hs.ico`); saíram
>    o Meta Pixel, o Google Analytics / Tag Manager, o rastreador do Supabase
>    (que disparava o `get-tests`) e o do Lovable, o CSS da landing da dn.ia,
>    `og:*`/`twitter:*`. `robots.txt` passou a `Disallow: /`. Saíram de
>    `public/` o `favicon.png`, o `placeholder.svg` e duas imagens da dn.ia.
> 2. **O toco** — `src/integrations/supabase/` apagada; o `LimiteDeErro` ficou
>    só como error boundary. `@supabase/supabase-js` e `lovable-tagger` saíram
>    do `package.json`; `bun.lockb` **e** `bun.lock` saíram (o lockfile é o
>    `package-lock.json` — o Lovable tinha deixado os dois, o binário e o de
>    texto; só o binário saiu na rodada 1); 34 arquivos sem importador saíram
>    de `src/assets` (fotos da dn.ia e `.asset.json` do Lovable).
> 3. **A marca** — logo da casa (`logo-hs-padrao.png` do HS.OS →
>    `frontend/src/assets/logo-hs.png`) na barra lateral, no login e na
>    Documentação da API; "Assistente de dados"; chip "ID do contato"; modelo
>    padrão de e-mail em nome da Health & Safety; card do webhook explicando
>    que o token é o `WEBHOOK_SECRET` do servidor; OpenAPI renomeado e movido
>    para `public/openapi/marketinghs-api.yaml` (nasceu em `public/api/`, que
>    colidia com o proxy `/api` do backend — os dois links da tela ("Swagger
>    UI", "OpenAPI YAML") davam 404; movido e conferido no navegador na rodada
>    2). No mesmo arquivo, o enum `action_type` de automações ainda
>    documentava as ações do Nexus — corrigido para as do GrowthHS
>    (`create_in_growthhs`, `move_stage_growthhs`, `block_growthhs`), que é o
>    que o backend aceita desde o 8D; o enum de `source_app` passou a listar
>    `marketinghs` (o backend já aceitava, a documentação não citava), e os
>    exemplos que respondiam `source_app: "nexus"` / `ecosystem.dnmarketing`
>    viraram `"website"` / `ecosystem.marketinghs`. Os guias "Nexus — passo a
>    passo" e "mentor.ia — passo a passo" saíram da tela de Documentação da
>    API.
> 4. **Nexus e mentor.ia fora da tela** — pílulas reduzidas a "M ·
>    MarketingHS" e "G · GrowthHS"; o filtro de histórico ficou `Todos` ·
>    `MarketingHS` · `Website`, e "MarketingHS" casa `source_app`
>    `marketinghs` **e** `dnmarketing` (os eventos herdados continuam no
>    filtro); o card "mentor.ia" de Configurações saiu. **Filtros que saíram:**
>    o controle "PLATAFORMA" inteiro do painel de filtros (Todas / No Nexus /
>    No mentor.ia / Nos dois) e os chips "Plataforma: Nexus/mentor.ia"; os
>    checkboxes "No Nexus" / "No mentor.ia" da barra de filtros. **Exportação:**
>    as flags N e M saíram da coluna combinada "Ecossistema" — que já era
>    sempre vazia antes (nenhum código preenche `has_nexus`/`has_mentoria`/
>    `has_dnia`). Também saíram: a seção "dn.nexus" da configuração do A/B
>    (`ExperimentsSetup.tsx`), "dnMarketing" e "DN.IA" da tela de chaves de
>    API, "(Nexus)" do evento "Atividade criada" nos segmentos, o domínio
>    `dnia.ai/` do preview de slug de página nova, e uma segunda
>    `EventsTimeline` morta em `DetailSections.tsx` (nunca importada).
> 5. **A especificação e a documentação da origem** — `backend/supabase/`
>    (o que restava: `config.toml` e `functions/_shared/`), `docs/ab-testing/`
>    (documentação do A/B da dn.ia, `go.dnia.ai`, Supabase) e
>    `docs/ROADMAP_dnmarketing.md` (roadmap do "AI Fastlane") apagados. O
>    `CLAUDE.md` registra o fim da travessia — inclusive onde o worker
>    realmente mora (`app/worker.py`, não a pasta `worker/` que nunca existiu)
>    e sem falar do motor de fila como futuro do lote 3, que já é passado.
>
> **Decisões do Erick (22/09):**
> - **E1** — nenhum rastreador do `index.html` é da Health & Safety; saem
>   todos. Rastreamento de landing continua por página (`pages.config`,
>   `useClarity`).
> - **E2** — Nexus e mentor.ia saem da interface; **colunas e dados do banco
>   ficam** (0 de 2.084 identidades com `nexus_contact_id` ou
>   `mentoria_client_id`; 2 de 3.303 `contact_events` com `source_app='nexus'`).
> - **E3** — modelo padrão de e-mail com "Health & Safety" e
>   `https://healthsafety.com.br` no lugar de "DN.IA" / `https://dnia.ai`.
> - **E4** — o assistente de IA do painel se chama "Assistente de dados".
>
> **Templates no banco com "DN.IA"/"dnia.ai": 0** — a tabela
> `email_templates` está vazia, então o número não prova nada sobre o
> passado. Nenhum dado foi tocado; banco e backend não mudaram neste lote.
>
> **Sobra deixada de propósito (decisão 12):** o backend ainda aceita e
> devolve os filtros/campos de Nexus e mentor.ia (`leitura_contatos.py`), e
> `/publico/*` ainda aceita `source_app` `nexus`/`mentoria` — tirar seria
> mudança de contrato. A tela só deixou de pedir e mostrar.
>
> **Onda de correção final (rodada 2, revisão em
> `.superpowers/sdd/2026-09-22-marketinghs-lote-8e-limpeza-final/final-review.md`),
> 14 itens, todos feitos:** `frontend/bun.lock` saiu; `ZAPI_INSTANCE_URL` e
> `ZAPI_TOKEN` saíram do card de variáveis de ambiente da Documentação da API
> (ninguém lê, e o `Settings` recusa chave desconhecida — seguir a instrução
> derrubava o boot); OpenAPI movido para `public/openapi/`, os dois links
> conferidos abrindo no navegador; `Segments.tsx:97` — "Enviar campanha" agora
> navega para `/campaigns` (**sem** `segment_id`: a tela de Campanhas nunca
> leu esse parâmetro, então prometê-lo seria mentira nova, não conserto);
> exportação de contatos — coluna "Ecossistema" agora preenche "M" sempre e
> "G" quando há `growthhs_card_id`, igual à pílula da tabela (antes ficava
> sempre vazia, com a letra "D" da dn.ia morta no código); exemplos da
> Documentação da API e enum do `marketinghs-api.yaml` sem `source_app:
> "nexus"`/`ecosystem.dnmarketing`, com `marketinghs` no enum;
> `docs/ROADMAP_dnmarketing.md` apagado; `CLAUDE.md` sem o futuro que já
> passou (worker, testes, lote 3); comentário de `index.html:11` em
> português; comentário do cabeçalho de e-mail em `emailEditorConfig.ts`
> reescrito para descrever o presente; comentários "DN.IA ID" em
> `DetailSections.tsx` e `LeadDetailSheet.tsx` viraram "ID do contato";
> imports sem uso saíram de `ApiDocumentation.tsx` e `DetailSections.tsx`
> (`AlertTriangle`, `Eye`, `EyeOff`, `TagIcon`, `StatusDropdown`); e, como
> item opcional (14), `programadeiaficacao`/`programa-iaficacao` (produto da
> dn.ia) viraram `landing-exemplo`/`campanha-exemplo` nos exemplos da
> Documentação da API e do yaml.
>
> **Achado ao clicar de fato no link (não estava na lista dos 14):**
> `/publico/contato` existia como **duas** chaves de mapa no
> `marketinghs-api.yaml` (uma para GET, outra para PATCH) — YAML não garante
> qual sobrevive, e o js-yaml do Swagger UI recusava o arquivo inteiro
> ("Parser error … duplicated mapping key", nenhum endpoint renderizava).
> Pré-existente a este lote (confirmado com `git show` em commit anterior ao
> 8E), só apareceu porque a rodada 2 abriu o link de verdade em vez de só
> `grep`ar. Corrigido juntando GET e PATCH sob a mesma chave.
>
> **Pequenos, registrados e deixados:** warning de React pré-existente no
> `DniaIdChip` (`TooltipTrigger asChild` + `Badge`).
>
> **Portão (Tarefa 6), fechado em 22/09:** as quatro buscas do brief rodaram
> limpas — a segunda achou só um comentário de linhagem novo (histórico do
> logo quebrado em `emailEditorConfig.ts:32`, mantido: conta o passado, não
> mente sobre o presente); a terceira (marca `dn.ia`) só achou comentário de
> paleta/tema (`index.css`, gráficos — visual não muda) e comentário de
> linhagem; a quarta (`supabase` em `src`) só achou dois comentários de
> linhagem em `api.ts`/`jornadas.ts`; a busca acrescentada
> (`programadeiaficacao|/adnia/campaigns`) veio vazia. `tsc --noEmit`: **4
> erros antes e depois** (`LeadScoringSettings` ×1, `useJourneys` ×3, os
> mesmos, pré-existentes ao lote). `vite build`: ok; `dist/` caiu de **3,0 MB
> para 2,7 MB** (2.633.949 → 2.368.283 bytes, medido contra o build da `main`
> em `193bbcc`). Backend: `git diff 193bbcc -- backend/app` só muda duas
> linhas de comentário/docstring (nome do arquivo OpenAPI) — a suíte
> `pytest` não rodou, por não se aplicar (nada de código mudou). Navegador
> (conta admin do Claude, backend :8100 + Vite 127.0.0.1:8080): título e
> ícone da aba corretos; rede em `/`, `/contacts` e navegação livre por 6 s+
> só bateu em `127.0.0.1` e `fonts.googleapis.com`/`fonts.gstatic.com` — zero
> rastreador; login, sidebar, "Assistente de dados", ficha de contato (pílulas
> `M`/`G`, "ID do contato"), filtros de Contatos (sem PLATAFORMA/Nexus/
> mentor.ia), exportação CSV (coluna "Ecossistema" só "M"/"M G" conforme
> `growthhs_card_id`), `/templates/new` (Unlayer carrega, nada salvo),
> Configurações (Webhook sem botão de revelar, GrowthHS, Meta, IA — sem
> card mentor.ia) e Documentação da API (os dois links, `/openapi/docs/
> index.html` e `/openapi/marketinghs-api.yaml`, abrindo 200, Swagger UI sem
> o erro de chave duplicada) — tudo conferido. Zero erro de console novo; o
> único visto (`Function components cannot be given refs` no `DniaIdChip`) é
> o mesmo pré-existente já registrado acima. Nenhuma escrita no banco.
> Capacidade por capacidade (`git diff 193bbcc --stat -- frontend/src`, 67
> arquivos): toda diferença é **(a)** marca/texto ou **(b)** corte
> autorizado (E2, decisão 5 do `LimiteDeErro` — que ainda tem
> `getDerivedStateFromError` e captura erro de verdade —, decisão 10 do
> webhook); **nenhuma "(c)" (corte sem decisão) encontrada.** Relatório
> completo: `.superpowers/sdd/2026-09-22-marketinghs-lote-8e-limpeza-final/task-6-report.md`.
>
> **Lembretes que passam a valer:**
> - **Apagar a conta admin do Claude** (`claude.dev@example.com`) — combinado
>   para o fim da travessia (item 25). Credencial em
>   `~/.config/marketinghs/claude-admin.env`.
> - **Perguntas abertas do 8D e do 8C:** o recálculo de pontuação e a
>   sincronização do DataCore disparando as regras de automação (devem?);
>   peso 0 numa variante de A/B valendo 1 (deve ser "sem tráfego"?); push da
>   `main` (217 commits à frente do `origin/main` em 22/09).
> - **Perguntas abertas da revisão final do 8E** (registro apenas — não é
>   correção, e não foram respondidas nesta rodada):
>   - o editor de e-mail autentica no projeto Unlayer `dnmkt` (id 288591,
>     `emailEditorConfig.ts:101`) — se essa conta Unlayer é da dn.ia, é
>     dependência viva da origem que nenhuma busca de código pega. De quem é
>     a conta?
>   - colunas de funil da dn.ia em Contatos ("Quem te indicou?", "Presença",
>     "Interesse Ecossistema/MTIA/Formação", "Data Interesse" —
>     `ColumnSelector.tsx:26,35,46-49`, campos do banco, fora do escopo do
>     8E) — viram backlog?

> ## ✅ Sub-lote 8D (handoff ao GrowthHS) — portão fechado, 22/09/2026
>
> **Branch `lote-8d` — mergeada em 22/09** (fast-forward até `193bbcc`) (a partir de `main`
> `883727b`). Plano:
> `docs/superpowers/plans/2026-09-21-marketinghs-lote-8d-handoff-growthhs.md`.
>
> **O que entrou:** migrations 018 (fila `crm_handoffs`, `growthhs_config`,
> colunas `growthhs_*`, vocabulário `create_in_growthhs` /
> `move_stage_growthhs` / `block_growthhs` / nó `handoff_growthhs`,
> `nexus_config` apagada), 019 (o avaliador de regras volta como gatilho,
> enfileirando) e 020 (lead já entregue não reentra na fila) — **as três já
> aplicadas no banco**; cliente `app/crm/growthhs.py`; fila com laço próprio
> no worker (`app/crm/entrega.py`); `POST /crm/enviar/{id}` e
> `GET /crm/estado`; `GrowthHSCard` no lugar do `NexusCard`; telas de
> automação, jornada e contato falando GrowthHS.
>
> **Decisões do Erick (21/09):** o avaliador de regras volta no 8D; o modo
> público `direct_stage` é descartado.
>
> **A revisão final pediu uma onda de correção, feita:** condição "tag" e
> regra "mover" recusadas ao salvar (nunca disparavam / não há rota);
> guarda contra card duplicado olha a pessoa (`dnia_id`), não só o lead;
> chave ou funil errado (401/403/404) **pausa** a fila em vez de falhar tudo;
> re-tentativa até ~24 h; botão "Reenfileirar falhas"; parada do worker não
> corta entre pedidos; telas avisam "GrowthHS ainda não configurado — o
> contato fica na fila".
>
> **Portão:** buscas limpas (o toco só é importado por `LimiteDeErro` — **é o
> critério do 8E**); 25 capacidades conferidas contra a origem, nenhuma
> perdida sem decisão; telas conferidas no navegador (6/6, zero erro de
> console); suíte inteira: **360 passaram**, 0 falhas (25 min). Banco
> conferido limpo depois de cada rodada.
>
> **Placar: 47 functions portadas, 7 descartadas, restam 0.** (O modo público
> `direct_stage` foi descartado *dentro* de uma function portada — não muda
> a contagem.) O **8E** é o próximo: apagar o toco do Supabase.
>
> **Para ligar o GrowthHS de verdade** (além do endpoint do lado dele — ver o
> contrato, que ganhou os pedidos do 8D): chave, `board_id` e URL base em
> Configurações → GrowthHS. Antes disso:
> - a corrida entre os testes e o worker de produção (um teste pode ter o
>   pedido reivindicado pelo worker real quando houver configuração);
> - o fallback de ambiente do `ler_segredo` torna "limpar chave" inócuo se
>   `GROWTHHS_API_KEY` existir no ambiente;
> - a função do gatilho é SECURITY DEFINER com dono superusuário.
>
> **Pequenos, registrados e deixados:** `fila.pausada.desde` avança a cada
> ciclo de 10 min (o aviso diz "desde agora" numa pausa longa); a proteção
> da gravação pós-2xx não sobrevive ao desligamento real do worker (janela
> pequena, fecha com a restrição do contrato); o contador de falhas inclui
> casos que "Reenfileirar" não pega (o número pode não cair); o card não tem
> botão de limpar a chave (a origem também não tinha; a rota aceita).
>
> **Perguntas abertas ao Erick:**
> - O **recálculo de pontuação** e a **sincronização do DataCore** agora
>   disparam as regras (o gatilho avalia em qualquer mudança de etiqueta,
>   status ou pontuação — conserto de um defeito herdado). Com uma regra
>   ativa, isso pode mandar muitos leads ao comercial de uma vez, inclusive
>   clientes do ERP. Deve ser assim, ou recálculo/sync ficam fora?
> - **Peso 0** numa variante de teste A/B vale 1 (como na origem) — deve
>   significar "sem tráfego"? (do 8C)
> - **Push**: a `main` está ~198 commits à frente do `origin/main`.
>
> Sobra antiga no banco (não é do 8D): identidade
> `sonda-captura@exemplo.invalid` (criada 21/09 07:28, sem lead) — o teste de
> captura não apaga a identidade que cria.

> ## ✅ Sub-lote 8C (Teste A/B) — portão fechado, 21/09/2026
>
> **Mergeado na `main` em 21/09** (fast-forward até `883727b`; o 8B entrou
> antes, até `dc64ef0`). Plano:
> `docs/superpowers/plans/2026-09-21-marketinghs-lote-8c-teste-ab.md`.
>
> **O que entrou:** `/ab/*` no admin (config, testes, ativação pela RPC
> `ab_activate_test`, eventos até 20.000 com aviso `truncado`);
> `/publico/ab/go/{slug}` (redirecionador) e `/publico/ab/eventos` (coletor),
> com gravação depois da resposta; migration 017 (`ab_config` sem o
> `DEFAULT 'dnia.ai'`, com `redirector_base`, linha única); as três telas de
> Experiments falando com `/ab`; `ab.js` sem nenhum padrão da dn.ia;
> `lib/ab.ts` apagado (sem importador desde o lote 7).
>
> **⚠️ O achado que importa: o funil do A/B não registrava conversão
> nenhuma.** O lote 1D portou `/publico/identidade` e
> `/publico/evento-de-contato` sem a costura do `_shared/ab.ts` (conversão
> `agendamento`), e o lote 7 apagou o `leadConversion.ts`, que gravava
> `lead_criado`, sem que `/publico/conversao` assumisse. Nenhuma TELA mudou,
> então o portão não tinha como pegar. `app/ab/costura.py` devolve as duas
> conversões, dentro de SAVEPOINT (falha no A/B nunca derruba o contato).
>
> **Portão:** buscas limpas (o toco agora só é importado por `LimiteDeErro` e
> `NexusCard`); ~35 capacidades conferidas contra a origem, nenhuma sem lugar;
> as três telas conferidas no navegador (5/5, zero erro de console); suíte
> inteira: **273 passaram**, 0 falhas, 4 avisos de biblioteca (18 min). A revisão final da branch pediu correções nas rotas
> públicas, feitas: o coletor e o redirecionador têm balde próprio de limite
> (120/min e 300/min, `LIMITE_COLETOR_POR_MINUTO` e
> `LIMITE_REDIRECIONADOR_POR_MINUTO` em `Settings`) — **a decisão 6 do plano
> mudou**: o redirecionador não é mais isento —, e o redirecionador guarda o
> domínio em memória para não dar 404 a clique pago com o banco fora.
>
> **Placar: 44 functions portadas, 7 descartadas, restam 3**
> (`get-nexus-stages`, `handoff-to-nexus`, `nexus-config` — o 8D). Telas
> migradas: as três de Experiments.
>
> **Antes de o A/B entrar no ar (não bloqueia o merge):**
> - verificar como o `X-Forwarded-For` que o Worker manda chega através do
>   Traefik do EasyPanel — se ele trocar o cabeçalho, todo visitante divide o
>   balde dos IPs do Cloudflare e os eventos somem em silêncio;
> - a fixture `config_ab` reescreve a `ab_config` de PRODUÇÃO durante a
>   suíte (e a devolve no fim) — com o A/B no ar, rodar a suíte contra o banco
>   de produção manda cliques de anúncio para `exemplo.invalid`. Mesma classe
>   do aviso do Resend.
>
> **Perguntas ao Erick:** peso 0 numa variante hoje vale 1, como na origem —
> deve significar "sem tráfego"?
>
> **Para o 8E:** `docs/ab-testing/` é a documentação da origem (dn.ia,
> `go.dnia.ai`, Supabase) e contradiz o código; a casca do app chama um
> endpoint supabase (`get-tests`) e `lovableproject.com` durante a navegação.
> → resolvido no 8E (22/09): `docs/ab-testing/` apagada; os rastreadores
> saíram do `index.html`.
>
> A conta admin do Claude foi **recriada** em 21/09 com ok do Erick — apagar
> no fim da travessia.

> ## ⚠️ Onde paramos — 10/09/2026, fim do dia
>
> **A VPS do EasyPanel (`62.72.11.28`) caiu no começo da tarde e voltou às
> 15:00 restaurada de backup.** Os 10 bancos da casa reiniciaram juntos; o do
> MarketingHS voltou ao estado de **04/09/2026, ~10:05** (último
> `contact_events` às 13:05 UTC). O Erick restaurou e confirmou que está tudo
> ok. **Nada do repositório se perdeu** — os commits são locais; o que voltou
> no tempo foi DADO de produção, não estrutura (a migration mais nova, 016, é
> de 03/09, anterior ao backup).
>
> Consequências para quem continuar:
>
> - a conta admin do Claude (`claude.dev@example.com`) **não existe mais** no
>   banco — o arquivo de credencial continua no disco; recriar pede ok do
>   Erick;
> - `journey_events` tem **740** linhas órfãs, não as 1.522 medidas no portão
>   do 8B (a restauração levou tudo o que era posterior a 04/09);
> - `RESEND_WEBHOOK_SECRET` e `UNSUBSCRIBE_SECRET` estão com a versão de
>   04/09; continua não havendo `RESEND_API_KEY` nem `EMAIL_FROM`.
>
> **O que falta para fechar o 8B** (branch `lote-8`, ponta `a409c4e`, NÃO
> mergeada):
>
> 1. Rodar os testes de banco da onda de correção da revisão final — o host
>    fora do ar não deixou; estão escritos e coletados, não executados:
>    `cd backend && ./.venv/bin/pytest -q tests/ -k "status or escrita or contato or painel"`
>    (46 de 219 coletados). Primeiro plano, nunca interromper.
> 2. A re-revisão escopada da correção (`bb80b37..a409c4e`).
> 3. Decidir o destino da branch `lote-8` (8A + 8B) — merge só com o Erick.
>
> Depois disso: escrever e executar os planos do 8C (telas de A/B), 8D
> (handoff para o GrowthHS) e 8E (limpeza final). O estado fino do trabalho —
> ledgers com cada decisão, relatórios das tarefas — está em
> `.superpowers/sdd/`, ignorado pelo git, só nesta máquina.

> ## 🟡 Sub-lote 8B (API de contato) — portão fechado, correção final à espera dos testes de banco (10/09/2026)
>
> **Branch `lote-8`, NÃO mergeada.** Reconstrói as três functions da API de
> contato para integrador externo: `PATCH /publico/contato` (era
> `contact-update`), `PATCH`/`POST /publico/contato/status` (era
> `contact-status-update`) e `PUT`/`POST /publico/contato/tags` (era
> `contact-tags-sync`) — as três em `backend/app/routers/api_contato.py`,
> reaproveitando `_registrar_mudanca` e `_resolver_status` de
> `escrita_contatos.py`. **218 medidos no portão + 1 teste da correção,
> rodados isoladamente** — ⚠️ não os 217 que o plano e a emenda previam; ver
> a nota abaixo, é achado de contagem antiga, não defeito do 8B. A onda de
> correção da revisão final (F1-F8) não pôde rodar contra o banco — o host
> do Postgres estava fora do ar em 10/09/2026; os testes novos e alterados
> ficaram escritos e coletados (`--collect-only`), não executados.
>
> **Placar da pasta de especificação: 42 functions portadas, 7 descartadas,
> restam 5** (`ab-events`, `get-nexus-stages`, `go`, `handoff-to-nexus`,
> `nexus-config`). O portão (Tarefa 5) conferiu capacidade por capacidade
> contra os três `index.ts` antes de apagar; nenhuma ficou sem lugar — ver o
> relatório da tarefa.
>
> **As sete decisões deste plano**
> (`docs/superpowers/plans/2026-09-10-marketinghs-lote-8b-api-de-contato.md`):
>
> 1. Status desconhecido responde **400** com a lista do que vale, não
>    criação automática como a origem fazia — decisão já tomada no lote 1D.
> 2. **O estágio da identidade NÃO avança para `opportunity` em "Lead
>    Qualificado".** A origem avançava, e a documentação prometia; ⚠️
>    pergunta ao Erick, na lista abaixo — vale para as duas portas de
>    escrita (admin e API) ao mesmo tempo.
> 3. `source_app = 'marketinghs'` nos três (a origem gravava `dnmarketing`
>    e, em `contact-tags-sync`, `nexus`).
>
>    ⚠️ Consequência: a rota de tags grava `source_app='marketinghs'` onde a
>    origem gravava `'nexus'`; o filtro "Plataforma: Nexus" da tela de
>    Contatos usa `tem_eventos_nexus = bool_or(source_app='nexus')`
>    (`leitura_contatos.py`) OU `nexus_contact_id` (`useContactsEnriched.tsx`).
>    Contato novo que só recebe sync de tags pelo CRM, sem `nexus_contact_id`,
>    deixa de aparecer no filtro. Linhas antigas não mudam.
> 4. Tag normalizada nas duas rotas que mexem em tag — sem `/` na frente,
>    sem espaço nas pontas, minúscula; busca por `lower(name)`.
> 5. Mudança de status pela rota geral (`PATCH /publico/contato` com
>    `status`) grava os mesmos eventos da rota de status — a origem gravava
>    o status cru, sem evento, o que hoje cairia na FK com 500.
> 6. `dnia_id` malformado dá **422** (validação do FastAPI), não 500.
> 7. `contact-status-update` com identidade cujo lead não existe mais dá
>    **404** — a origem respondia sucesso sem ter gravado nada.
>
> **O indicador de MQL estava cortado, e o 8B consertou:** o card
> `/painel/agendamentos/mql-hoje` lê `contact_updated` com
> `metadata->>'status_atual'`, e a mudança de status pela API não gravava
> esse campo. Hoje grava, em `_registrar_mudanca` e `status_em_lote`.
>
> ⚠️ **A suíte fechou em 218, não nos 217 previstos — e o motivo é anterior
> ao 8B.** O total de 197 registrado no fechamento do 8A (`91fdc39`,
> 11:17:13) já estava desatualizado 23 minutos depois: a `93504c3`
> ("revisão final" do 8A, 11:40:01) acrescentou um teste a
> `test_config_resend.py`
> (`test_ligar_rastreamento_com_chave_rejeitada_nao_desloga_o_admin`) sem
> ninguém recontar — o 8B, medido na ponta da branch em que começou, na
> verdade partiu de **198**. Os 20 testes próprios do 8B
> (`test_api_contato.py`) somam **218**: nenhum teste falhou, nenhum teste
> do 8B está fora do lugar — era a baseline que carregava um número velho.
>
> **`journey_events` tem 1.522 linhas órfãs**, medido depois da suíte
> completa deste portão rodar: o trigger `trg_contact_event_journey` copia
> cada `contact_events` para lá, a tabela não tem FK para `leads`, e
> limpezas antigas não apagavam a cópia. Só esta rodada acrescentou **27**
> (`form_submitted` 13, `email_sent` 7, `email_opened` 3, `email_bounced` 2,
> `contact_reactivated` 1, `email_complained` 1) — nenhuma com a assinatura
> do 8B: é o vazamento antigo das fixtures de captura/conversão/envio/
> webhook, ~27 por rodada completa da suíte. Inofensivas para o motor (lead
> inexistente), mas apagar é decisão do Erick — ver a lista abaixo. Duas
> formas de parar de crescer a cada rodada: limpeza numa fixture comum, ou
> banco de teste separado.
>
> ⚠️ Depois da restauração da VPS (10/09, 15:00) o banco voltou a 04/09 e as
> órfãs são **740** — a taxa de ~27 por rodada continua valendo.
>
> **Limitações conhecidas da API de contato, herdadas da origem ou de
> propósito:**
>
> - Tags que diferem só na caixa (`"VIP"`/`"vip"`) colapsam na sincronização.
> - `removed`/`kept` saem sem ordem definida — como na origem.
> - CORS só aceita `FRONTEND_URL` (a origem mandava `*`), de propósito: a
>   chave de escrita mora em servidor, não no navegador. Pauta do 8E.

> ## ✅ Sub-lote 8A (Resend) fechado (10/09/2026)
>
> **Branch `lote-8`, NÃO mergeada.** Restaura por inteiro a configuração do
> Resend que o lote 3C tinha cortado sem ninguém decidir: teste de chave,
> domínios, rastreamento (open/click) e diagnóstico. Suíte de backend em
> **197 testes**, `tsc -p tsconfig.app.json` com os mesmos 8 erros
> pré-existentes de sempre (nenhum novo, nenhum em `ResendConfigCard.tsx` nem
> em `lib/config.ts`), `tsc -p tsconfig.node.json` limpo, `vite build` limpo.
>
> **O defeito real, e que está consertado:** o 3C (`ecca32d`) tirou teste de
> chave, listagem de domínios e rastreamento — e junto, sem ninguém perceber,
> foi embora o único caminho para gravar o `UNSUBSCRIBE_SECRET` pela tela. Sem
> esse segredo o worker **não consome a fila** (`backend/app/worker.py:180-185`)
> — nenhum e-mail de campanha sai, nem sem `List-Unsubscribe`. Essa frase era o
> comportamento da ORIGEM (que enviava mesmo assim); hoje é diferente e mais
> seguro. O Erick decidiu em 10/09/2026 restaurar a tela inteira, não só o
> segredo.
>
> **Placar da pasta de especificação: 39 functions portadas, 7 descartadas,
> restam 8** (`ab-events`, `contact-status-update`, `contact-tags-sync`,
> `contact-update`, `get-nexus-stages`, `go`, `handoff-to-nexus`,
> `nexus-config`). `resend-config`, `resend-config-check` e `resend-webhook`
> saíram da pasta neste portão — a Tarefa 8 conferiu capacidade por
> capacidade contra os três arquivos antes de apagar; nenhuma ficou sem lugar.
>
> **As cinco decisões deste plano**
> (`docs/superpowers/plans/2026-09-10-marketinghs-lote-8a-resend.md`):
>
> 1. O remetente continua num segredo só, `EMAIL_FROM` — não em
>    `dashboard_settings.resend_from` como na origem. É o que o worker lê; as
>    três partes (nome, prefixo, domínio) são extraídas do próprio valor na
>    leitura, em vez de viverem em dois lugares.
> 2. As `action`s do corpo da origem viram rotas próprias (`/testar`,
>    `/diagnostico`, `/dominios/{id}`, `/dominios/{id}/rastreamento`) —
>    FastAPI autoriza por rota, e um `action` escondido no corpo escondia
>    justamente a autorização que difere entre elas.
> 3. Autorização como a origem: leitura aceita JWT de admin, `WEBHOOK_SECRET`
>    ou chave de API de leitura; escrita aceita **só** JWT de admin ou
>    `WEBHOOK_SECRET` — nunca uma chave de `api_keys`, mesmo com permissão de
>    escrita (vazada, ela poderia trocar a `RESEND_API_KEY` por uma de outra
>    conta e exfiltrar a base inteira de contatos).
> 4. O diagnóstico com chave *sending-only* responde `ok: true` com lista de
>    domínios vazia — a origem tratava isso como `api_error`, uma chave válida
>    acusada como falha.
> 5. Falha secundária de banco no webhook devolve **500**, não os 200 da
>    origem — o Svix reentrega e o `svix_id` deduplica; perder o evento em
>    silêncio é pior que reprocessar. Registrado, não corrigido para bater com
>    a origem.
>
> **O caminho com chave de verdade continua sem conferência ao vivo** até o
> Erick fornecer uma chave do Resend. O portão (passo 3, feito pelo
> controlador) confirmou os caminhos de erro e o diagnóstico contra o banco
> real — `RESEND_WEBHOOK_SECRET` e `UNSUBSCRIBE_SECRET` estão gravados hoje;
> nem `RESEND_API_KEY` nem `EMAIL_FROM` existem —; o caminho feliz (chave
> válida, domínio verificado, tracking ligado) segue provado só pelos testes
> das Tarefas 4 e 5, nunca clicado contra o Resend de verdade.
>
> ⚠️ **Antes de cadastrar o webhook no Resend em produção, resolver o
> `webhook_url`.** O card monta essa URL com `request.url_for` — atrás do proxy
> do EasyPanel ela provavelmente sai `http://` (não `https://`) e sem o
> prefixo `/api`, a não ser que o uvicorn suba com `--proxy-headers
> --forwarded-allow-ips` e um `root_path` correto, ou que exista um
> `PUBLIC_API_URL` declarado em `Settings`. Cadastrar a URL errada no Resend
> significa nenhum evento chegando, sem aviso nenhum.
>
> ⚠️ **Quando existir uma `RESEND_API_KEY` de verdade em produção, a suíte do
> backend NÃO PODE rodar contra o banco de produção.** As fixtures deste
> sub-lote (`segredos_resend` e as que gravam credenciais do Resend) escrevem
> segredos falsos-porém-completos direto em `integration_secrets` durante o
> teste — com uma chave real presente, um worker de produção rodando ao mesmo
> tempo poderia tentar enviar com a chave falsa da fixture. E um `pytest` morto
> no meio (a mesma regra de sempre: nunca interromper) apagaria de vez o
> `RESEND_API_KEY`/`UNSUBSCRIBE_SECRET` reais — todo link de descadastro já
> enviado passaria a falhar. Antes disso acontecer, apontar os testes para um
> banco de teste.
>
> ⚠️ **A verificação de tipos do frontend estava vazia desde sempre, em todo
> lote anterior.** `frontend/tsconfig.json` tem `"files": []` e só
> `references` para `tsconfig.app.json`/`tsconfig.node.json` — `npx tsc
> --noEmit` sem `-p` checa ZERO arquivos e sai 0, sempre. Todo "tsc limpo"
> anunciado antes deste sub-lote (inclusive neste documento e no `CLAUDE.md`
> do repo) não provava nada. **O comando que checa `src` de verdade:**
> `npx tsc --noEmit -p tsconfig.app.json` — daqui em diante é esse que todo
> portão e todo plano usa. Atrás do vazio estava um defeito real:
> `LeadScoringSettings.tsx:55` lê `result.updated` de uma resposta que vem
> `{ atualizados }` (é o que o `POST` de recálculo de score devolve,
> `backend/app/routers/contatos.py:184`) — o aviso na tela sai "Score
> recalculado para undefined leads!". Corte silencioso de porte anterior, sem
> relação com o 8A; ver o item na lista do Erick, abaixo.

> ## ✅ Subprojeto A da captação pública fechado (10/09/2026)
>
> **Branch `captacao-a`, NÃO mergeada.** O merge em `main` é decisão do Erick.
> Suíte em **160 testes**, `tsc` limpo, os dois builds limpos, bundle público
> em 144 KB.
>
> **Placar: 36 functions portadas, 7 descartadas, restam 11.** O toco do
> Supabase continua vivo: os 9 pontos do alias `const db = supabase as any`
> nas telas de Experiments não mudaram, e este subprojeto não os toca.
>
> **O portão foi conferido no navegador pelo próprio Claude.** O Playwright
> alcança `127.0.0.1` nesta máquina (a nota antiga de que não alcançava estava
> errada), e o admin foi aberto com uma conta temporária — item 25.
> Conferido contra o banco real: landing com título, CTA e `og:*` no HTML cru;
> envio redirecionando; `@mailinator.com` recusado com mensagem legível; o
> mesmo e-mail com maiúsculas trocadas não duplicando o contato; o contato na
> tela de Contatos com score 35, etiqueta, `dnia_id` e tag; contato e página
> apagados pela própria tela. Banco limpo no fim.
>
> **O que o portão pegou depois do encerramento de 08/09, todos corrigidos:**
>
> - `contact_reactivated` voltou a gravar `dnia_id` (`750f1dc`) — **provado
>   ao vivo**: contato apagado pela tela, reconvertido pela landing, e o evento
>   nasceu com o `dnia_id` do contato;
> - e-mail >320 caracteres dá 400, e `session_id` >100 é descartado sem
>   derrubar a captura — os dois contratos da origem (`750f1dc`);
> - saíram `leadCapture.ts`, `resolveIdentity.ts` e `emailValidation.ts`;
> - ⚠️ **cinco pontos do admin montavam o endereço da landing na raiz**
>   (`/${slug}`), herança de quando as landings da dn.ia moravam no SPA —
>   inclusive o **"Gerar link", o link colado em anúncio**, que mandaria o
>   tráfego para o 404 do admin. Tudo passa agora por `lib/landing.ts`, e o
>   Vite repassa `/p/` e `/landing/` ao backend (`c512118`). **É a segunda vez
>   que esse link sai errado** (a primeira, `dnia.ai` cravado, no lote 7) — e
>   de novo nenhum `grep` do portão o pegaria: só o clique.
>
> **A landing nasce sem oferta decidida** (item 22). É motor dirigido por
> `pages.config`, e **um template de página única não estica para diagnóstico
> multi-etapa** — se a oferta for essa, é outra construção.
>
> **Duas capacidades saíram de propósito:** `mode: "update_only"` e a projeção
> do lead na resposta da captura (a rota é anônima; até `isNew` seria oráculo
> de enumeração).
>
> **Faltam B e C da captação:** a imagem OG (e `pages.config` ainda não tem
> campo para ela) e o teste A/B, que segue esperando conta Cloudflare.
>
> ⚠️ **O design system da HS não foi consultado** para o `landing.css`. O CSS é
> sóbrio e **provisório**, não uma decisão visual tomada.


**Atualizado:** 10 de setembro de 2026
**Branch:** `captacao-a`, a partir de `main` — **não mergeada, nada pushado.**
A `lote-7` foi mergeada em `main` e apagada em 08/09.

⚠️ **A `lote-7` não existe mais.** Fechou com merge local em `main`
(fast-forward, sem commit de merge), suíte conferida no resultado mergeado
(**138 passed**) e `tsc` limpo, e a branch removida. Se precisar dela de volta:
`git branch lote-7 7ae95d2`. A `reconstrucao`, do lote 6, saiu do mesmo jeito:
`git branch reconstrucao 6926d4d`.

`main` está **140 commits à frente de `origin/main`** — o remoto continua parado
em 31/08, no último commit do Lovable, conferido com `fetch` antes do merge
(`origin/main` é ancestral de `main`; não há nada a puxar). O push segue sendo
decisão do Erick, com o mesmo alerta de sempre (item 6 abaixo).

## Onde paramos

### ✅ Lote 7 concluído (08/09/2026)

As dez tarefas fecharam. Suíte de backend em **137 testes** (127 do lote 6 +
10 novos, `test_conversao.py`), `tsc --noEmit` limpo, e o portão (tarefa 9)
abriu a tela de Páginas no navegador contra o banco real.

O que entrou:

| | |
|---|---|
| **1** | Rotas de admin do cadastro de páginas (`backend/app/routers/paginas.py`), com `admin_atual` + `sessao(role="authenticated")` — `pages` é admin-only por RLS e `page_stats` é view `security_invoker=true` |
| **2** | Resolução de lead, tag aplicada na mesma transação, recálculo de `last_conversion_date` |
| **3** | `POST /publico/conversao` no lugar de `register-conversion` |
| **4** | `PATCH` + `DELETE /publico/conversao`, com os aliases `POST /publico/conversao/atualizar` e `POST /publico/conversao/remover` |
| **5** | `/publico/paginas` no lugar de `pages-api` |
| **6** | `usePages.tsx` fora do toco do Supabase; a tela de Páginas portada |
| **7** | `leadConversion.ts` apagado — sem chamador |
| **8** | Documentação corrigida — na tela (`ApiDocumentation.tsx`, inclusive a navegação lateral) e no `dnmarketing-api.yaml` |
| **9** | O portão — cinco functions a menos |

⚠️ **O brief original deste lote listava três rotas de conversão. São
cinco.** `update-conversion` virou **duas** (`PATCH /publico/conversao` e o
alias `POST /publico/conversao/atualizar`); `unregister-conversion` virou
**duas** (`DELETE /publico/conversao` e o alias
`POST /publico/conversao/remover`). Os aliases existem porque a documentação
publicada já prometia "Aceita PATCH ou POST" / "Aceita DELETE ou POST" e a
portagem tinha derrubado isso em silêncio — restaurado numa rodada de
correção (`4d45d86`). Não couberam no mesmo caminho do método principal
porque `POST /publico/conversao` já é a criação. `DELETE /publico/conversao`
aceita `session_id` no corpo **ou** em query string, com o corpo vencendo
quando os dois vierem.

⚠️ **"Zero pontos de acesso" é a frase mais fácil de ler errado deste
projeto — em letra grande.** O script do placar agora marca **0**. Os 8
pontos que ele via no lote 6 eram exatamente `usePages` (6) e
`leadConversion` (2), e os dois saíram do código. Mas o toco
(`integrations/supabase/client.ts`) **continua sem poder ser apagado**:
sobram os **9 pontos reais** do alias `const db = supabase as any`, em
`useAbConfig.tsx:9` e `useAbTests.tsx:8` (as três telas de Experiments) — o
script não os enxerga. Medido em 08/09/2026:

```bash
python3 -c "
import pathlib, re
n = sum(len(re.findall(r'supabase\s*\.?\s*\n?\s*\.(from|rpc)\(', f.read_text()))
        for f in pathlib.Path('frontend/src').rglob('*.ts*')
        if 'integrations/supabase' not in str(f))
print(n, 'pontos pelo script')"
# → 0 pontos pelo script

grep -rn "supabase as any\|= supabase;" frontend/src --include=*.ts --include=*.tsx
# → useAbTests.tsx:8 e useAbConfig.tsx:9
```

⚠️ **A lista de telas liberadas para trabalho de visual estava errada.**
Dizia quatorze de dezesseis, contando Experiments como portada — não estava.
As três telas de Experiments ainda falam com o Supabase pelo alias. Eram
**onze**; com Páginas, que este lote libera, são **doze**. Continuam fora:
**Experiments** (três telas) e **Configurações** (espera o `NexusCard` do
5A, bloqueado). Lista atualizada mais abaixo.

⚠️ **A perna de A/B da conversão ficou pendente, e o commit `46f2a07`
generaliza demais.** `leadConversion.ts` fazia quatro coisas. Três têm
substituto em `POST /publico/conversao`, e duas ficaram melhores: a tag
agora é aplicada na mesma transação em vez do fire-and-forget que falhava
calada, e `last_conversion_date` agora vem de um gatilho `AFTER INSERT` com
`greatest()` — o que conserta a function original, que BAIXAVA a data
quando a conversão chegava com `converted_at` no passado. Mas a quarta —
`recordAbConversion("lead_criado", ...)`, o disparo de conversão A/B **no
navegador** — **não tem, e não pode ter, substituto numa rota de
servidor**. O commit diz "o que ele fazia vive agora em
`POST /publico/conversao`", e isso é verdade só para as colunas do banco
(`ab_*`, que a rota grava). Registrado aqui para ninguém ler o commit
sozinho no futuro e concluir paridade.

⚠️ **O lote 7 NÃO é a "Captação pública" que a spec descreve.** A spec
(linha 238) chama o lote 7 de "Captação pública — landing modelo da HS,
conversões, OG estático, teste A/B". Por decisão do Erick em 08/09/2026,
este lote foi **só o porte**. `pages` e `lead_conversions` seguem
**vazias**. "Lote 7 concluído" não quer dizer que a captação está de pé.

**O que a conferência no navegador provou (passo 3 do portão, 08/09/2026):**
listar, estatísticas, duplicar, busca, alternar status, editor de config
(com persistência após reload), presets de UTM, e excluir pela própria
tela — tudo contra o banco real, sem sobrar teste no banco.

⚠️ **E o clique achou o que nenhum `grep` acharia.**
`UTMPresetsModal.tsx:37` montava `https://dnia.ai/${page.slug}` cravado — o
link que o botão "Copiar link" entrega para colar em anúncio, mandando
**tráfego real para o domínio da dn.ia**. Corrigido para
`window.location.origin` no commit `dcc0742`. Vale registrar como lição
junto do portão: os passos 1 e 2 são `grep`, e esse defeito não era uma
chamada — era um literal montando uma URL. Só apareceu porque alguém abriu
a tela e clicou.

O portão fechou as cinco functions que a tela de Páginas e a conversão
seguravam (`pages-api`, `register-conversion`, `unregister-conversion`,
`update-conversion`, `apply-lead-tag`): pela **oitava vez** no projeto, a
documentação (tela + `dnmarketing-api.yaml`) ainda ensinava URL morta —
desta vez até na navegação lateral, que montava o rótulo visível a partir
do `id` do bloco em vez do `path`, sobrevivendo dentro da própria tarefa
que existia para eliminá-la (`b43ccc0`). Placar da pasta de especificação:
**34 functions portadas** e **7 descartadas** (números que não se somam),
restando **13**: `ab-events`, `contact-status-update`,
`contact-tags-sync`, `contact-update`, `get-nexus-stages`, `go`,
`handoff-to-nexus`, `lead-capture`, `nexus-config`, `resend-config`,
`resend-config-check`, `resend-webhook`, `validate-email-domain`.

### ✅ Lote 6 concluído (04/09/2026)

As nove tarefas fecharam, mais uma revisão final do lote inteiro (os 18 commits
lidos juntos) e uma onda de correção de 12 itens. Suíte de backend em **127
testes**, `tsc --noEmit` limpo, e o portão (tarefa 9) abriu a tela de
Documentação da API no navegador sem erro.

**As decisões tomadas durante a execução estão em
`docs/superpowers/plans/2026-09-04-lote-6-estado-da-execucao.md`** — inclusive
as seis vezes em que o plano errou e a execução pegou, e as três capacidades
que a portagem derrubou em silêncio. Vale ler antes do lote 7.

O que entrou:

| | |
|---|---|
| **1** | A migration 016 apagou a `execute_readonly_query` — a IA não escreve mais SQL |
| **2** | Cliente da API da Claude, com a chave configurável em Configurações → IA |
| **3** | As seis ferramentas nomeadas, com allowlist e teto |
| **4** | O laço de ferramentas e as cinco rotas do chat |
| **5** | As duas análises, com o formato de saída garantido pela API |
| **6** | Painel: metas, cartões e agendamentos, saindo do toco do Supabase |
| **7** | Telas de IA (chat e as duas análises) portadas |
| **8** | A tarja dos dez mil |
| **9** | O portão — quatro functions a menos, documentação sem URL morta |

**O buraco que o lote fechou:** `execute_readonly_query` era `SECURITY
DEFINER` de dono superusuário e executava qualquer SELECT que a IA gerasse; a
defesa era lista negra de palavras, que não bloqueia
`SELECT value FROM integration_secrets`. Não estava explorável (a tela morria
no toco antes), mas estava viva no banco. Apagada pela migration 016.

**O que substituiu:** seis ferramentas nomeadas com allowlist de campos,
executadas pela `sessao()` de quem perguntou. O modelo não escreve SQL.

⚠️ **A lição, para os próximos lotes:** o defeito não era o modelo escrever
SQL ruim — era a **lista negra**. Toda vez que a defesa for "proibir o que é
ruim" em vez de "permitir só o que é bom", é o mesmo desenho.

**Que a spec errava:** os painéis já estavam fora do Supabase desde o lote 1B;
o lote 6 foi IA e configuração, não Analytics.

**A tarja dos dez mil**, e que ela é um remendo honesto: a agregação no
servidor continua não existindo, e o dia que a base passar de 10 mil o painel
fica lento antes de ficar errado.

⚠️ **A IA não está provada de ponta a ponta, e não deve ser lida como se
estivesse.** Não há chave da Anthropic gravada — conferido na tela em
Configurações → IA, que mostra "não configurado" — então o chat e as duas
análises foram verificados só até a fronteira do `400 "não está
configurada"`. É o honesto-parcial mais importante do lote: o código está
pronto (rotas, ferramentas, formato de saída garantido), mas ninguém viu o
modelo responder de verdade.

**A tarefa 7 restaurou uma capacidade que a portagem tinha derrubado:** o
botão de apagar insight (ícone de lixeira + confirmação) na aba Desafios. A
tarefa 5 nunca escreveu a rota DELETE e o mapa de rotas do plano só listava
GET e POST — a portagem perdeu um botão que o usuário tinha, em silêncio.
Agora existe `DELETE /ia/insights-de-desafios/{id}`, devolvendo 404 (não um
200 sem efeito) quando o id não bate com nenhuma linha.

**A tarefa 6 introduziu um corte silencioso que a tarefa 8 desfez.** A nova
`GET /painel/agendamentos` nasceu com um `LIMIT 500` fixo; o hook do Supabase
que ela substituiu paginava até 20.000. A tarefa 8 restaurou o teto de 20.000
e fez a rota avisar quando corta. Vale registrar como padrão: é a própria
portagem que introduz teto silencioso.

**Duas linhas de dado de teste são hoje a configuração viva do painel.**
`dashboard_settings` guarda `lead_goal = {"monthly":100}` e `dashboard_cards
= {"overview":["leads","conversao"]}`, ambas criadas em 03/09 pelos próprios
curls do Passo 2 do plano, não por uma pessoa. O payload não tem a chave
`goal`, que é o que `useGoalSettings` lê, então o medidor de meta cai no
padrão de 1.000. É decisão do Erick: apagar as duas linhas de teste, ou
configurar a meta de verdade pela tela — ver a lista abaixo. (A terceira
linha, `...:colunas-contatos`, é preferência de usuário de verdade — não
mexer.)

**O item 9 da lista de pendências antiga está confirmado ao vivo — com a
contagem corrigida.** Reproduzido ao vivo em 04/09/2026: são **duas**
chamadas a `supabase.co` na tela do admin, não uma. `frontend/index.html:268`
carrega `luinwzmegsdjckjxoimx.supabase.co/functions/v1/tracker`, e é esse
script que dispara a segunda, `.../functions/v1/get-tests` — a versão
anterior deste parágrafo só via a segunda e não sabia de onde ela vinha. A
afirmação de fundo continua verdadeira e é o que sustenta o item 9 da lista
abaixo: nenhuma tela em `frontend/src` fala com o Supabase — é a casca da
página, em `index.html`, quem fala, antes de qualquer tela carregar.

**Um corte pequeno e silencioso, registrado para não ser redescoberto:** o
título das conversas. O código antigo gravava os 50 primeiros caracteres da
primeira pergunta em `ai_chat_conversations.title`; a rota do servidor só
toca `updated_at`. Zero efeito hoje porque não existe tela de lista de
conversas, mas vai importar para quem construir uma.

O portão apagou as quatro functions que sobravam
(`analytics-api`, `ai-data-analyst`, `analyze-leads`, `analyze-challenges`):
pela **sétima vez** no projeto, a documentação (tela de Documentação da API +
`dnmarketing-api.yaml`) ainda ensinava uma URL morta a integradores —
`/analytics-api`, checado e removido dos dois lugares antes de apagar a
function. Placar da pasta de especificação: **29 functions portadas** e **7
descartadas** (números que não se somam), restando **18**. Pontos de acesso
direto ao Supabase medidos pelo mesmo script do lote anterior: **8** (script
que não enxerga o alias `const db = supabase as any` das telas de
Experiments — ver a nota abaixo).

⚠️ **O script do placar tem um ponto cego.** `usePages.tsx` e
`leadConversion.ts` (lote 7) chamam `supabase.from(`/`.rpc(` direto, e o
script os conta. `useAbConfig.tsx` e `useAbTests.tsx` (as telas de
Experiments) chamam a mesma coisa por trás de `const db = supabase as any`,
e o script não reconhece o alias — são **9 pontos de acesso reais** que o
número 8 não inclui. Não são novos nem deste lote; estavam fora da vista do
script antes também. Registrado para quem for portar Experiments não se
surpreender com o número.

---

## 👉 O próximo passo — terminar a transformação

**Abrir a sessão dentro do repo:** `cl MarketingHS` (ou Meta+C), nunca de fora.

⚠️ **A prioridade, dita pelo Erick em 10/09/2026: primeiro transformar o remix
em sistema nosso; feature e decisão de produto vêm depois, com o sistema
inteiro portado.** Na hora de escolher o próximo passo, vence o que diminui o
que resta do remix.

O que resta, medido em 10/09/2026:

- **11 functions na pasta de especificação:** `contact-status-update`,
  `contact-tags-sync`, `contact-update` · `resend-config`,
  `resend-config-check`, `resend-webhook` · `get-nexus-stages`,
  `nexus-config`, `handoff-to-nexus` (as três do **5A**, bloqueado — ver
  abaixo) · `go`, `ab-events` (o **C** da captação, que espera conta
  Cloudflare).
- **O toco do Supabase**, vivo pelos 9 pontos do alias nas três telas de
  Experiments — também o C.
- **A marca da dn.ia no admin** (item 26) — independe de terceiro e pode ir
  já.

⚠️ Antes de apagar qualquer function, conferir `ApiDocumentation.tsx` e
`dnmarketing-api.yaml`: já ensinaram URL morta **oito vezes**.

---

## Onde paramos

**Lotes 0 a 4 fechados, mais o 5B, o 5C, o 5D, o 6 e o 7.** O lote 5 foi partido em quatro:

| | | |
|---|---|---|
| **5A** | Handoff → GrowthHS | ⏸ **bloqueado** — ver abaixo |
| **5B** | Contatos do DataCore | ✅ concluído (02/09/2026) |
| **5C** | Identidade unificada, Meta CAPI | ✅ concluído (03/09/2026) |
| **5D** | Limpeza das sobras | ✅ concluído (02/09/2026) |
| **6** | IA (chat, análises) e painel | ✅ concluído (04/09/2026) |
| **7** | Páginas e conversões | ✅ concluído (08/09/2026) — mergeado em `main` |
| **A** | Captação pública: landing e captura | ✅ concluído (10/09/2026) — branch `captacao-a`, não mergeada |

## 🎨 O trabalho de visual já pode começar

Era para isto que o 5D existiu, o lote 6 liberou mais duas, e o lote 7 libera
mais uma (Páginas). **Doze das dezesseis telas do admin estão 100% livres do
toco do Supabase** e podem ser redesenhadas agora:

> Automações · Campanhas · Contatos · Importar · Construtor de fluxo · Login ·
> Segmentos · Preview de template · Templates · Visão Geral · Analytics ·
> Páginas

⚠️ **A lista publicada até 04/09 estava errada — contava Experiments (as
três telas) como portada.** Não estava: `useAbConfig.tsx` e `useAbTests.tsx`
alcançam o Supabase pelo alias `const db = supabase as any`, que o script do
placar não enxerga. Eram onze telas livres, não quatorze.

⚠️ **Não redesenhe estas ainda:**

| Tela | Por quê |
|---|---|
| **Experiments** (as três) | ainda falam com o Supabase pelo alias `const db = supabase as any` — os 9 pontos que sobram no toco. Aguarda o próximo lote (captação pública / teste A/B) |
| **Configurações** | falta só o `NexusCard` (5A, bloqueado) — o `MetaCard` (5C) já chegou |

⚠️ O design system da HS **vive no Claude Design** — ler de lá (DesignSync)
antes de desenhar, em vez de inventar.

## ⏸ Por que o 5A está bloqueado

A spec deixava em aberto se a API do GrowthHS já criava card. **Não cria.**
Existe `POST /integration/service-cards` no `hsgrowth-sistema`, com o desenho
certo (chave de API, escopo, create-or-return idempotente), mas ele só cria card
de **serviço**, em board de serviço, com o `source` travado num `Literal` de três
valores do GestorHS. O handoff do marketing quer card **comercial**.

O contrato completo do endpoint que falta está em
**`docs/contratos/2026-09-02-endpoint-card-comercial-growthhs.md`** — é um pedido
ao `hsgrowth-sistema`, não trabalho para fazer aqui.

⚠️ **O contrato achou um buraco que a spec não previa:** `service_cards` tem
`external_source`/`external_id` com unicidade e o card comercial **não tem
nenhum dos dois**. Sem chave de idempotência, um retry nosso cria um segundo
card para o mesmo lead — e quem descobre é o vendedor.

**Para destravar, precisamos de volta:** a chave de API com escopo
`cards:create`, o `board_id` do funil, a URL base da API, e se `origin` é lista
fechada ou texto livre.

## O que o 5B entregou

Os 2.080 clientes do ERP entraram como contato. `stage='client'` na identidade,
`tipo='datacore'` no lead, e o construtor de segmentos recorta cliente contra
lead — conferido na tela, contando 2.080.

⚠️ **A spec errava o número central por onze vezes:** "2.077 clientes, todos com
e-mail" são, na real, **2.081 clientes e 183 com e-mail utilizável**. Unindo
nota fiscal e conta a receber o teto é 327, e isso está atrás de
`DATACORE_EMAIL_DE_NOTAS`, **desligada** — e-mail coletado para faturar não é
consentimento para marketing, e ligar é decisão do Erick e do Nicholson.

## O que o 5B ensinou, e vale para o 5C

1. **Três queries por linha não escalam para dois mil.** 400ms cada contra o
   Postgres remoto viram 14 minutos. Bloco de 500 com `unnest` levou a 3,1s. Se
   o 5C for casar identidades em massa, nasça em lote.
2. **`ON CONFLICT (email)` não é idempotência** quando o e-mail pode ser nulo:
   NULL não conflita com NULL. A chave tem de ser a que sempre existe.
3. **Lista de valores escrita à mão no frontend envelhece calada.** A de `tipo`
   era da dn.ia e já não tinha `csv_import`, do lote 1A — dava para importar
   contato que ninguém segmentava. Agora vem do banco (`/tipos-de-contato`).
4. **A spec erra vocabulário, não só número.** `stage` é em inglês; não existe
   status "Cliente". Conferir contra o banco antes de escrever.
5. **Matar o pytest no meio vaza dado.** A fixture do webhook commita e só
   desfaz no teardown; um `timeout` deixou a linha e o índice único derrubou a
   rodada seguinte inteira. A fixture agora limpa antes de inserir.

## O que o 5C entregou

O defeito dos 2.080 fechou por gatilho, não por backfill: a correção age em
toda escrita futura, não repontua o passado de uma vez só. `dndash_lead_id` é o
**contato canônico** de uma identidade, não uma cópia — e que N contatos
apontem para a mesma identidade é decisão já tomada no lote 1C, não algo que o
5C reabriu.

O Meta Conversions API nasce **parametrizado e desligado**: pixel, token e
`test_event_code` têm lugar na tela e no banco, mas sem credencial gravada
nada dispara. A pergunta "a HS faz anúncio no Meta?" continua em aberto — ver
"Antes de continuar, o que depende do Erick".

A tela de **Configurações** agora só espera o `NexusCard` (5A, bloqueado) para
liberar o trabalho de visual — o `MetaCard` do 5C já chegou.

O portão fechou as três functions de identidade e Meta
(`merge-identities`, `meta-config`, `send-to-meta-capi`): pela quarta vez no
projeto, a documentação (tela de Documentação da API + `dnmarketing-api.yaml`)
ainda ensinava uma URL morta a integradores depois de a tela real já ter
migrado. Placar da pasta de especificação: **26 functions portadas** e **6
descartadas** (números que não se somam), restando **22**.

## O que a revisão final do 5C achou

Seis achados. Nenhum vira código agora — todos descrevem comportamento herdado
que o 5C não piorou.

1. **I1** — A FK nova mudou o contrato de `POST /publico/identidade`. O
   `IdentidadeIn` (`backend/app/routers/publico.py:34-42`) não valida
   `source_app`, ao contrário do `EventoIn`, que tem `pattern`. Um integrador
   que omite `source_app` e manda o `local_id` do sistema dele cai no ramo
   `marketinghs` da `resolve_or_create_identity`, que grava esse id em
   `dndash_lead_id` — e agora leva `ForeignKeyViolationError` sem
   `try/except`, virando 500 com mensagem de Postgres. Antes da 015 isso
   gravava lixo em silêncio e a visão 360° vinha vazia, então falhar é melhor
   que o que havia; o que falta é falhar com 400 e mensagem. ⚠️ Esta nota
   previa "conserto natural no lote 7" — não aconteceu. Conferido em
   08/09/2026: `IdentidadeIn.source_app` (`publico.py:39`) continua
   `str | None = None`, sem o `pattern` que `EventoIn` já tem. Ainda em
   aberto para um próximo lote: o mesmo `pattern` do `EventoIn`, mais 400
   quando o `local_id` não resolve.
2. **I3** — A migration 015 promete uma guarda que outro caminho contorna. O
   comentário do gatilho diz que a guarda `dndash_lead_id IS NULL` impede
   roubar o canônico; mas a `resolve_or_create_identity` (migration 007), no
   passo 5, faz `dndash_lead_id = COALESCE(p_local_id, dndash_lead_id)` sem
   guarda nenhuma. Importar um CSV cuja linha case por telefone ou e-mail com
   identidade que já tem canônico troca o canônico em silêncio. Não é
   regressão do 5C — é herdado —, mas as duas implementações discordam sobre
   quem é dono do canônico.
3. **M1** — O gatilho não vê a exclusão pela ficha, que é soft delete
   (`escrita_contatos.py:379` faz `UPDATE leads SET deleted_at`). O gatilho é
   `UPDATE OF dnia_id` e não dispara, então a identidade segue apontando para
   contato excluído — e o `COMMENT ON FUNCTION` diz "apontando para um
   contato **vivo**". Zero casos hoje, conferido. Ampliar para
   `UPDATE OF dnia_id, deleted_at` resolveria, mas muda o significado de
   "canônico" e merece decisão própria.
4. **M2** — `apagar_segredo` documenta uma obrigação que seu único chamador
   ignora. O docstring avisa que apagar do banco não garante que o segredo
   sumiu (o `ler_segredo` cai para `os.environ`) e que quem chama precisa
   saber, "para não dizer ao usuário que removeu". O `gravar_config_meta`
   descarta o booleano e devolve `limpados` incondicionalmente; o card mostra
   "Valor removido". Com `META_ACCESS_TOKEN` no ambiente, a pessoa vê o card
   continuar "configurado" sem explicação.
5. **M4** — Sobrou um buraco na carga do DataCore que o gatilho não fecha. O
   passo 2 termina em `ON CONFLICT (email) DO NOTHING`: quando o e-mail
   colide, nenhuma linha é inserida, o gatilho não dispara, e aquela
   identidade fica sem canônico para sempre — e o backfill da 015 também não
   a alcança, porque o lead que existe está sob outra identidade. Zero casos
   hoje.
6. **M5** — A 015 inverteu a ordem de aquisição de lock dentro de
   `merge_identities` (antes K depois D; agora D depois K, adquirido dentro
   do gatilho). Não é classe nova de deadlock —
   `merge_identities(A,B)` concorrente com `(B,A)` já era simétrico —, mas
   agora o lock é invisível para quem lê o corpo da função.

⚠️ **Uma dependência de ordem que hoje só existe por sorte.** Na sincronização
do DataCore, o passo 1 insere as identidades e o passo 2 insere os leads. É
essa ordem que faz o gatilho funcionar — quando ele roda, a identidade já
existe. Se alguém inverter os dois passos, o gatilho não acha linha nenhuma e
o defeito dos 2.080 volta, calado.

## Migrations aplicadas

| | |
|---|---|
| **010–012** | lote 4 (jornadas) |
| **013** | `ecosystem_identities.datacore_cliente_id` + índice único parcial |
| **014** | lote 5D (imagens de e-mail) |
| **015** | lote 5C — gatilho do contato canônico (defeito dos 2.080) |

## Antes de continuar, o que depende do Erick

1. ~~Cadastrar `[marketinghs]` no cadastro de bancos~~ — **feito**
2. ~~Trocar a senha do superusuário do Postgres~~ — a ferramenta está pronta:
   `bash ~/trocar-senha-admin.sh marketinghs`. ⚠️ Depois, atualizar
   `POSTGRES_PASSWORD` no EasyPanel.
3. Preencher `POSTGRES_HOST_INTERNO` em `~/marketinghs.env`
4. **Passar o contrato do 5A** para o agente do `hsgrowth-sistema`
5. Decidir sobre `DATACORE_EMAIL_DE_NOTAS` (190 → 327 contatos alcançáveis)
6. Decidir sobre o **push do `main`** (era "push da branch", até o merge de
   04/09): ele é o que rompe o sync com o Lovable. São **123 commits** locais
   que o remoto não tem — e a branch `lote-7` soma mais **14** em cima disso,
   ainda não mergeada em `main` (08/09/2026).
   ⚠️ Antes de pushar, ver o `SETUP-CLAUDE.md` (não versionado): o `.env` da
   dn.ia com credenciais do Supabase está no histórico do git desde o commit
   inicial do remix. Pushar publica esse histórico — reescrevê-lo é mais
   barato antes do primeiro push que depois.
7. **Decidir se a HS faz anúncio no Meta** — sem isso o CAPI fica configurado e
   desligado, que é um estado válido.
8. ⚠️ **`scripts/aplicar-migrations.sh` não roda de novo.** Ele reaplica desde
   a `001_schema_origem.sql`, que é dump bruto do Supabase sem `IF NOT EXISTS`,
   e morre em `type "app_role" already exists`. O cabeçalho do próprio script
   diz "Idempotente: pode rodar de novo sem estragar o que já existe" — mentira,
   é o `CLAUDE.md` do repo que está certo ao dizer o contrário. A `015` deste
   lote foi aplicada direto por `psql` e conferida rodando duas vezes. Decidir:
   conserta o script, ou conserta o cabeçalho.
9. ⚠️ **`frontend/index.html` ainda manda telemetria do admin interno para
   terceiros da dn.ia**, nas linhas ~228-280, em toda página do admin: o
   tracker do Supabase **da dn.ia**
   (`luinwzmegsdjckjxoimx.supabase.co/functions/v1/tracker`, com o `pid` da
   dn.ia) e o tracker do **Lovable** (`lovableproject.com/api/v1/tracker.js`).
   Não são analytics — o `CLAUDE.md` do repo abre dizendo "o Lovable e o
   Supabase saíram" — saíram do código, não daqui, e isso também desmente ao
   pé da letra a frase do portão de que nenhuma tela fala com o Supabase: o
   `index.html` fala, antes de qualquer tela carregar. Estes dois saem sem
   discussão — não é decisão de marketing, é parar de mandar telemetria da
   casa para um terceiro. Nenhuma tarefa do lote 5C tem escopo sobre esse
   arquivo.
10. **Decidir sobre o Google Analytics (`G-P6GLV8VVNR`) e o GTM
    (`GTM-59T4XHKS`)**, no mesmo `frontend/index.html`. Ao contrário do item
    9, isto É decisão de negócio — alguém na casa pode ler aqueles
    relatórios. Empacotar os quatro rastreadores como um item só (como a
    versão anterior deste documento fazia) prende essa decisão de marketing a
    dois trackers que não têm nada a ver com ela.
11. **Preencher o host de produção do `frontend/public/api/dnmarketing-api.yaml`**
    — o bloco `servers:` hoje é um placeholder explícito
    (`PREENCHER-O-HOST-DE-PRODUCAO`) porque ninguém aqui sabia o host real.
    Até ele ser preenchido, o arquivo público que ensina a API a
    integradores externos aponta para um valor que não resolve — o que é
    melhor que ensinar o host morto do Supabase da dn.ia, mas ainda não é a
    resposta certa.
12. **Gravar a chave da Anthropic** em Configurações → IA — sem ela o chat de
    dados e as duas análises (leads e desafios) respondem 400. Custo
    estimado: **~$15/mês**, para saber o que esperar na fatura.
13. **Decidir sobre as duas linhas de teste em `dashboard_settings`**
    (`lead_goal` e `dashboard_cards`, gravadas em 03/09/2026 pelos curls do
    plano do lote 6, não por uma pessoa) — apagar as duas, ou configurar a
    meta de verdade pela tela. Enquanto ninguém decide, o medidor de meta do
    painel mostra o padrão de 1.000 porque o payload de teste não tem a
    chave `goal`.
14. ⚠️ **O modelo de permissão de `backend/app/routers/escrita_contatos.py`
    pede uma resposta de negócio, não de código.** `mudar_status`,
    `status_em_lote`, `tags_em_lote` e `editar_contato` autorizam por
    `usuario_atual` — QUALQUER usuário logado, não só admin — mas rodam sob
    `sessao(role="service_role")`, que tem `BYPASSRLS`; só `fundir_contatos`
    e `excluir_contato` exigem `admin_atual`. Uma revisão da tarefa 5
    apontou isso como Crítico; a decisão foi NÃO mexer, porque o corte é um
    modelo de permissão coerente — mudar status, tag e campo de um contato é
    trabalho do dia a dia de marketing, fundir e excluir são operação
    destrutiva de admin — e chamar isso de furo pressupõe uma resposta a uma
    pergunta de negócio que não é do código responder. Essa decisão
    permanece. O que fica em aberto para o Erick: **um usuário não-admin
    deveria poder mudar status, tag ou campo de um contato?** Fato, para a
    decisão: `service_role` tira a segunda linha de defesa (RLS) desses
    quatro caminhos, e `leads` não tem política de UPDATE nenhuma —
    conferido em `001_schema_origem.sql`, só há `Admins can delete leads` e
    `Admins can read all leads`. Hoje existe exatamente **um** usuário, e é
    admin — nada está exposto ainda, mas o dia que existir um segundo
    usuário não-admin (lote 0 já tem a tela de Usuários), a resposta importa.
15. **`dashboard_cards` virou preferência global; era por usuário.** Antes
    deste lote a chave era `card_prefs_${user.id}_${tabName}`, uma por
    pessoa; a portagem colapsou para uma chave só,
    `dashboard_cards`, compartilhada por todo mundo. O docstring do código
    (`useDashboardCards` / rota de `/painel`) chama isso de intencional —
    "escolha de cartões são do painel da empresa, não da pessoa" — mas essa é
    uma leitura de negócio de quem escreveu o plano, não uma decisão que o
    Erick tomou. Vale notar que o mecanismo por usuário já existe e não foi
    usado: `/preferencias/{chave}` (`configuracao.py`) compõe a chave com o
    id do usuário autenticado — é o que a linha sobrevivente
    `...:colunas-contatos` prova que funciona. Latente hoje, com um usuário
    só; no dia em que a tela de Usuários do lote 0 criar um segundo admin,
    um admin escondendo um cartão some com ele do painel do outro, sem
    explicação nenhuma na tela.
16. **O chat de IA segura uma conexão do pool e uma transação aberta durante
    a conversa inteira com o modelo.** O pool abre com `max_size=10`
    (`database.py:32`); `enviar_mensagem` (`/ia`) abre `sessao()` — uma
    transação — e só fecha depois de `analista.responder`, que encadeia até
    `MAX_VOLTAS = 8` idas e vindas ao modelo, cada uma com `TIMEOUT = 120`s,
    mais as re-tentativas do SDK, sem prazo total para a chamada inteira. Dez
    conversas de chat simultâneas esgotam o pool inteiro e travam qualquer
    outro request — inclusive login. Não alcançável hoje com um usuário só;
    merece decisão (prazo total, ou tirar a query do modelo de dentro da
    transação) antes de o sistema ter vários.
17. **`page_stats` e `/publico/paginas` discordam sobre o que é "lead da
    página".** A view conta por `lead_conversions.page_slug`; a rota pública
    conta por `leads.source = slug`. As duas foram portadas como estavam —
    mudar qualquer uma alteraria número que alguém pode estar lendo. Qual das
    duas é a definição certa é pergunta de negócio.
18. **A tela de Páginas não consegue criar a primeira página.**
    `NewPageDialog.tsx:52` exige `cloneFrom`, e com a tabela vazia não há de
    onde clonar. Herdado — fazia sentido com as 26 landings da dn.ia. Some
    sozinho quando a landing da HS existir; até lá, página nova só por
    `POST /publico/paginas`.
19. **`frontend/index.html` continua mandando telemetria do admin para
    terceiros da dn.ia** (item 9, que segue aberto) — repetido aqui porque
    este lote passou perto e não resolveu; não era escopo de nenhuma tarefa
    do plano do lote 7.
20. **Os presets de UTM são gravados em duas formas diferentes** no mesmo
    array `config.utm_presets`: a rota pública grava
    `utm_source`/`utm_medium`; a tela grava `source`/`medium`/`name`.
    Herdado da `pages-api`. Medido ao vivo em 08/09/2026.
    ⚠️ A consequência que não é óbvia: preset gravado pela rota pública
    aparece na tela com os **campos em branco**, e o botão "Copiar link"
    entrega uma URL sem parâmetro nenhum — o `UTMPresetsModal` lê
    `p.source`/`p.medium`, não `p.utm_source`/`p.utm_medium`.
21. **A fusão de contatos move as conversões e não recalcula a data.**
    `backend/app/routers/escrita_contatos.py:305` reatribui as
    `lead_conversions` do contato descartado para o mantido, mas
    `last_conversion_date` não está em `_CAMPOS_HERDAVEIS` e nada recalcula
    depois — o mantido fica com a data antiga mesmo herdando conversões mais
    recentes. **É anterior ao lote 7 e não é regressão dele**; entrou aqui
    porque a revisão final do lote o encontrou e porque agora existe
    `_recalcular_datas` (em `publico.py`), o que reduz a correção a uma
    chamada. Mesma família do defeito que o lote 7 consertou em
    `POST /publico/conversao`: neste banco, data de última conversão errada
    não dá erro, dá número de painel plausível.
22. **A oferta da landing** — o que o lead ganha ao preencher. Decisão do
    Nicholson; até ela existir, a landing mostra os textos padrão.
23. **Os sete campos da dn.ia na lista branca da captura**
    (`tipo_participante`, `presenca`, `indicacao`, `interesse_formacao`,
    `interesse_ecossistema`, `interesse_mtia`, `data_interesse`) — funil de
    evento e mentoria que a HS não tem. Ficam porque as colunas existem e
    integrador externo pode estar mandando. Tirá-los é decisão de negócio.
24. **A URL pública da landing** — hoje `/p/{slug}` no backend. A URL limpa do
    anúncio depende do host de produção, que é o item 11. ⚠️ **E o nginx de
    produção precisa rotear `/p/` e `/landing/` para o backend** — em
    desenvolvimento quem faz isso é o proxy do Vite (`vite.config.ts`); sem a
    regra no nginx, todo link de anúncio cai no 404 do admin.
25. **Apagar a conta admin do Claude** (`claude.dev@example.com`) quando o
    sistema estiver funcionando. Criada em 10/09/2026, com autorização do
    Erick, para o Claude conferir telas no navegador; a credencial fica fora
    do repositório, em `~/.config/marketinghs/claude-admin.env`. Aproveitar e
    redefinir a senha de `erick@healthsafety.com.br`, que se perdeu.
    ⚠️ A restauração da VPS em 10/09 (banco de volta a 04/09) já levou a
    conta; o arquivo de credencial ficou no disco. Recriar só com ok do Erick.
26. **A marca da dn.ia ainda aparece no admin** — trabalho de transformação,
    não de visual: a aba do navegador se chama **"dn.mkt"** (`index.html`,
    `<title>` e `og:title`); há um botão flutuante **"Abrir DNIA AI"**; a ficha
    do contato mostra **"DN.IA ID"** e filtros de histórico **dnMarketing /
    Nexus / mentor.ia**; e `public/ab.js` aponta para `dnmkt.dnia.ai`.
    → resolvido: o `ab.js` no 8C, o resto no 8E (22/09/2026).
27. **A timeline da ficha esconde reconversão feita em até 60 segundos** do
    cadastro — trata como duplicata do "Primeiro cadastro"
    (`LeadDetailSheet.tsx:130`). Herdado, intocado no porte; os dados estão
    certos no banco. Só aparece em teste ou em duplo envio.
28. **O preview do editor de Páginas é a landing de verdade** — enviar o
    formulário dentro dele cria contato e conversão reais. A origem passava
    `?preview=true`, que a casca não trata. Baixo risco, mas vale saber antes
    de alguém "testar" a página pelo preview.
29. ⚠️ **A verificação de tipos do frontend era vazia em todo lote até
    aqui** — `npx tsc --noEmit` sem `-p` checa zero arquivos e sai 0 sempre
    (`frontend/tsconfig.json` só tem `references`). Achado da Tarefa 8 do
    8A, em 10/09/2026. O comando certo é `npx tsc --noEmit -p
    tsconfig.app.json`; ele expôs um defeito real que o vazio escondia:
    `LeadScoringSettings.tsx:55` lê `result.updated` de uma resposta que vem
    `{ atualizados }` (`backend/app/routers/contatos.py:184`), e o aviso na
    tela sai "Score recalculado para undefined leads!". Uma palavra para
    consertar — não fiz porque é fora do escopo do 8A, mas é achado, não
    dúvida.
30. **Para o 8E (limpeza da marca dn.ia/Lovable):** três achados ao vivo do
    portão da Tarefa 8, em 10/09/2026. O rastreador do Lovable
    (`lovableproject.com/.../tracker.js`, em `frontend/index.html`) dispara
    de fato em toda carga do admin — hoje o navegador bloqueia a resposta
    por ORB, mas a chamada de saída da casa para um terceiro acontece
    mesmo assim. O card "Webhook de eventos", em Configurações, ainda diz
    "Configure WEBHOOK_SECRET no Supabase Secrets" — texto morto, o
    Supabase saiu e o segredo agora vive em `integration_secrets`. E há um
    card "mentor.ia" da dn.ia na mesma tela. Nenhuma tarefa do 8A tinha
    escopo sobre esses três. → resolvido no 8E (22/09/2026).
    ⚠️ Correção (22/09): o `WEBHOOK_SECRET` do webhook de eventos é variável
    de ambiente do backend (`app/config.py`), não `integration_secrets` —
    quem vive lá é o `RESEND_WEBHOOK_SECRET`. O card agora diz isso.
31. **Lead Qualificado avança o contato para `opportunity` no ecossistema?**
    A origem avançava (`resolve_or_create_identity` com `p_stage:
    'opportunity'`) e a documentação publicada prometia; a rota do admin já
    não avança (o comentário em `mudar_status`, `escrita_contatos.py`) e o
    8B manteve as duas portas de escrita concordando: nenhuma avança hoje. Se
    a resposta for sim, é uma linha nas duas rotas ao mesmo tempo — nunca
    numa só, para não reabrir a discordância entre portas que já mordeu este
    projeto.
32. **Apagar as linhas órfãs de `journey_events`** — 1.522 no portão do 8B,
    **740** depois da restauração da VPS de 10/09 (banco de volta a 04/09) —
    ou deixar como estão. Cada rodada da
    suíte inteira acrescenta ~27 (`form_submitted`, `email_sent`,
    `email_opened`, `email_bounced`, `contact_reactivated`,
    `email_complained`) — vazamento antigo das fixtures de captura/
    conversão/envio/webhook, não do 8B. Duas formas de parar de crescer:
    limpeza numa fixture comum, ou banco de teste separado.
33. **Sync de tags vindo do CRM deve continuar pondo o contato no filtro
    "Plataforma: Nexus"?** Se sim, a rota de tags (`sincronizar_tags`,
    `api_contato.py`) volta a gravar `source_app='nexus'` (uma palavra, como
    a origem); se não, o filtro passa a depender só de `nexus_contact_id`.
    Ver a consequência da decisão 3 do 8B, no topo deste documento.

## Como subir o que existe

```bash
cd backend && ./.venv/bin/python -m uvicorn app.main:app --port 8100 --reload
cd frontend && npx vite --port 8080
cd backend && ./.venv/bin/python -m app.worker    # jornadas + fila de e-mail
```

⚠️ A porta 8000 é do **TaskHS** nesta máquina; o MarketingHS usa 8100 no host.

⚠️ Sem `RESEND_API_KEY` o worker **não consome a fila de e-mail**, de propósito
(decisão do Erick, lote 3B). As jornadas rodam; só o envio espera.

⚠️ `DATACORE_URL` usa o papel **`leitura`**, e a pool abre em
`default_transaction_read_only=on`. A sincronização é de mão única e o servidor
é quem garante.

---

## Histórico dos lotes anteriores

### O que o lote 3 deixou pronto

| | |
|---|---|
| **3A** | CRUD de campanha e template, audiência ao vivo, acompanhamento |
| **3B** | Fila (visibility timeout, recuo, fila-morta), worker, montagem por destinatário, descadastro assinado |
| **3C** | Webhook do Resend, agendador, API pública, config do Resend e supressão pela tela |

**28 testes** cobrem o motor e o webhook — as duas partes que a spec manda
nascer com teste automatizado. `pytest` inteiro: 55.

### O que o portão pegou nestes lotes, e o plano não

Vale ler antes do próximo lote, porque o padrão se repete:

1. **A rota `/descadastrar` não existia.** O worker assinava um link para ela em
   todo e-mail e daria 404.
2. **`campaigns-api` e `templates-api` também serviam integrador externo** —
   portar as telas não as tornou órfãs.
3. **O webhook estava sob o limite de taxa de `/publico`** (30/min por IP). Uma
   campanha de mil e-mails geraria milhares de eventos, e o Resend levaria 429 e
   re-tentaria por 10 horas.
4. **As rotas de supressão aceitavam usuário sem papel**, que poderia desfazer
   descadastro e hard bounce.
5. **A documentação ensinava URLs mortas** — três vezes: a tela de Documentação
   da API, o `dnmarketing-api.yaml`, e o exemplo da merge tag no editor.

Nenhum desses estava no plano. Todos apareceram porque o portão tem três partes
e a terceira é abrir no navegador.

### O que era "o próximo passo" quando o lote 3 fechou

⚠️ **Histórico — não é o próximo passo de hoje.** O de hoje está lá em cima,
e é a captação pública. Os lotes 4, 5 e 7 já fecharam.

**Lote 4 (Jornadas)** ou **lote 5 (Integrações HS)**. O 4 depende do motor, que
agora existe; o 5 traz os 2.077 clientes do DataCore e ⚠️ **exige trocar a senha
do superusuário do Postgres antes**.

Para o lote 4, o que já está levantado: as quatro funções de fila de jornada
(`journey_queue_read`, `journey_queue_delete`, `journey_enqueue_email`,
`fn_contact_event_to_journey_queue`) e a `evaluate_automation_on_etiqueta` foram
removidas do schema no lote 0 e precisam voltar em Python. A tabela de fila
`journey_events` **não existe** — o 3B criou só a de e-mail, de propósito. As
funções de jornada que SOBREVIVERAM (`journey_claim_due_runs`,
`journey_enroll_event`, `journey_wake_on_event`, `validate_journey_graph`) não
se reimplementam.

### Lote 2 (Segmentos), antes disso

Segmento funciona de ponta a ponta pela tela: criar estático escolhendo contatos
na busca, criar dinâmico montando regras com a prévia contando ao vivo, editar,
duplicar, ver a lista de contatos, e excluir — com a guarda do banco recusando
quando o segmento está em uso e mostrando **qual campanha** o usa.

A API pública `/publico/segmentos` substituiu a `segments-api`. O portão pegou
duas chamadas mortas que nenhuma tela fazia: a tela de Documentação da API e a
especificação OpenAPI pública ainda ensinavam `/segments-api` aos integradores.

### Lote 1D (A porta pública), antes disso

A autenticação por chave de API existe: criar chave devolve a chave crua uma vez
e nunca mais, o escopo é aplicado nos dois sentidos, chave inválida e ausente
dão 401. Isso **destrava as 23 functions restantes** que dependiam dela.

⚠️ **Pendência honesta que continua aberta:** a tela de chaves nunca foi clicada
no navegador. O código está portado, tipado e compilando, e os endpoints foram
verificados por HTTP — mas um overlay de outra aba bloqueou o clique, e o portão
exige o clique. O lote 2 usou chaves de API de verdade contra os endpoints
públicos, o que aumenta a confiança no backend, mas **não** substitui abrir a
tela de Configurações → API Keys e criar uma chave clicando.

### Lote 1C (Escrita), antes disso

A barra de ações em massa funciona: alterar status, aplicar tag, exportar,
apagar e mesclar. A fusão acontece numa transação no servidor — provado forçando
uma falha no meio e conferindo que nada mudou.

O acesso direto ao banco caiu de 153 para **90 pontos**.

### Lote 1B (Leitura do admin), antes disso

A tela de Contatos lista os contatos, com tags, scores e pílulas de ecossistema.
A ficha abre com timeline de conversões, histórico de interações, notas e tags —
e criar nota pela ficha funciona (conferido clicando, não só pela API).

A barra de ações em massa aparece como "não portada" dentro do próprio limite de
erro, sem levar a tabela junto. É do lote 1C.

### Lote 1A (Entrada), antes disso

Funciona, conferido no navegador com um CSV real de 5 linhas: a tela de
Importar sobe o arquivo, deduplica por e-mail (inclusive maiúsculas), funde
linhas duplicadas do mesmo arquivo sem perder a mais completa, ignora linha sem
e-mail, normaliza status, aplica tag em lote e grava com score e etiqueta
calculados pelo trigger. Carla (Gerente de SESMT, site, WhatsApp, desafio
escrito) sai `hotlead` com 60; Elaine (Auxiliar, csv_import) sai com 0.

A régua de scoring é editável em Configurações → Lead Scoring, e a tela avisa
que salvar não repontua a base — para isso há o botão de recalcular.

### Lote 0 (Fundação), antes disso As nove tarefas fecharam. O que funciona de
verdade, conferido no navegador com Playwright e não só por teste:

- Login em `http://127.0.0.1:8080/login` com usuário do banco `marketinghs`
- A sidebar do admin abre
- A aba **Configurações → Usuários** lista, cria, promove, rebaixa, troca e-mail,
  reseta senha e exclui — tudo contra a API própria
- Tela não portada mostra "Tela ainda não portada: `<alvo>`" sem derrubar a casca

### O que o 1C fez, para referência

**Escrever o plano do lote 1C (Escrita).** As duas barras de ação em massa
somam 34 pontos de acesso direto — é o maior bloco isolado que resta — mais o
`StatusDropdown`. As functions são `contact-update`, `contact-status-update`,
`contact-tags-sync`, `apply-lead-tag` (que ficou desde o 1A) e `delete-contact`.

**Pronto quando:** você muda o status de um lote de contatos pela tela.

### O que o 1B fez, para referência

**Escrever o plano do lote 1B (Leitura).** Um plano por lote é o combinado.

O 1B mostra o que o 1A importou: `contacts-list` e `contact-details` como API
pública (autenticada por chave, não por JWT — é um segundo modelo de auth que o
backend ainda não tem), mais os endpoints de admin que substituem `useLeads`,
`useContactsEnriched` e a tabela de Contatos.

**Pronto quando:** a tela de Contatos lista os contatos importados e a ficha
360° abre com a timeline.

Uma decisão que nasce no 1B: a lista hoje ordena por `updated_at`, e recalcular
scores carimba esse campo em toda a base de uma vez, embaralhando a ordem.
Provavelmente deve passar a ordenar por `created_at`.

## Antes de começar, o que depende do Erick

1. ~~Cadastrar `[marketinghs]` no cadastro de bancos~~ — **feito**, o apelido
   já responde a `bancos.consultar`
2. Preencher `POSTGRES_HOST_INTERNO` em `~/marketinghs.env`
3. **Trocar a senha do superusuário do Postgres** — obrigatório antes do lote 5,
   não bloqueia o 3
4. Decidir sobre o **push da branch**: ele é o que rompe o sync com o Lovable.
   Está na spec e é intencional, mas nunca foi feito. ⚠️ Antes de pushar, ver o
   `SETUP-CLAUDE.md` (não versionado): o `.env` da dn.ia com credenciais do
   Supabase está no histórico do git desde o commit inicial do remix.

## Como subir o que existe

```bash
cd backend && ./.venv/bin/python -m uvicorn app.main:app --port 8100 --reload
cd frontend && npx vite --port 8080
```

⚠️ A porta 8000 é do **TaskHS** nesta máquina; o MarketingHS usa 8100 no host.
Dentro do contêiner o backend continua na 8000.

## O que o lote 0 ensinou, e que vale para os próximos

**A revisão pegou quatro defeitos no plano, não no trabalho.** A regex que
apagaria cinco funções a mais; o 503 prometido sem handler; a porta errada no
`.env.example`; e o `DELETE` que faltava no grant de `auth.users`. Planos deste
projeto merecem desconfiança na execução.

**O portão foi contado pela metade uma vez.** Na tarefa 6 as 6 functions saíram
da pasta enquanto a tela ainda as chamava. A tarefa 8 consertou, mas a lição é
que o portão só vale se as duas condições forem verificadas de fato.

**O motor do lote 3 é maior do que a spec estimou:** 14 funções e 2 triggers,
não 9 funções.
