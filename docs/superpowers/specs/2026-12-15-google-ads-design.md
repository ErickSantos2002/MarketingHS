# Google Ads no MarketingHS — design (só leitura)

**Data:** 15/12/2026 · **Origem:** Nicholson deu ao Erick acesso à conta do
Google Ads da H&S (`395-346-9770`, 27 campanhas; semana 08–14/12: 80 cliques,
R$ 1,04 mil). Fecha o "custo por lead" do R6 e a parte de leitura do R10 do
`docs/raio-x-rd.md`.

**Decisão do Erick (15/12):** o foco é **usar o que a conta já tem para
melhorar a visualização de dados do MarketingHS e evitar desperdício do
dinheiro do Nicholson**. **Só leitura**, pela API. Nada de criar conversão,
subir conversão offline nem mexer na conta. (A primeira versão desta spec, com
envio de conversões, está no commit `9a6a842` — descartada.)

## Por quê

O MarketingHS sabe o que aconteceu com cada lead (chegou, reunião, venda,
perdido — o GrowthHS avisa pelo webhook de volta, `crm/volta.py`) e de qual
campanha ele veio (UTM/gclid). O Google Ads sabe quanto cada campanha, palavra
e termo de busca custou. Nenhum dos dois cruza as duas coisas.

E o Ads hoje está praticamente cego (conferido na tela em 15/12): das 39 ações
de conversão, as de formulário da agência ("Envio Formulário [LP]", "[Site]",
"[TYP] - Phoebus", "Contato View Pág Obrigado"…) estão **Mal configuradas**;
só "Cadastrou LP Bafômetro 001" conta lead (33 em 30 dias) e nem entra nas
metas da conta; o volume é "View LPs" (334 page views, secundária). Ou seja,
o lance automático não sabe quem vira lead — e muito menos quem compra. O
único lugar onde dá para ver "esta campanha gastou e não trouxe ninguém" é o
MarketingHS.

## Objetivos

1. **Importar todo dia, só leitura:** custo, cliques, impressões e conversões
   (as do Google, para comparação) por **campanha**, **grupo de anúncio**,
   **palavra-chave** e **termo de busca**, por dia.
2. **Painel "Google Ads"** no MarketingHS:
   - gasto, cliques, leads, reuniões, vendas e **custo por lead / reunião /
     venda**, total e por campanha;
   - **desperdício:** campanhas e termos de busca com gasto e **zero lead** no
     período, ordenados pelo gasto — candidatos a pausar ou a palavra
     negativa (a tela sugere; decidir e executar é com o Nicholson, na conta);
   - **medição quebrada:** leads pagos que o MarketingHS recebeu vs. as
     conversões que o Google registrou, por campanha.
3. **Saúde da integração** visível: última importação, erro, credencial
   configurada ou não.

## Não-objetivos

- Qualquer escrita na conta: criar/editar conversão, upload de conversão
  offline, conversão aprimorada, pausar campanha, negativar palavra, mudar
  lance ou orçamento.
- Tag do site / Consent Mode / consertar o GTM da agência.
- Meta.

## Antiobjetivos

- **Escrever na conta do Nicholson.** O cliente só usa `googleAds:search` /
  `searchStream`. Nenhum `mutate`, nenhum upload — e um teste que garante que
  o módulo não tem outra chamada.
- **Painel zerado parecendo mês fraco.** Sem credencial ou com a importação
  falhando/atrasada, a tela diz isso em vez de mostrar zero.
- **Número que não fecha com o Ads.** Gasto por campanha no período tem que
  bater com a tela do Google (mesmo fuso da conta, micros → reais).

## Restrições

- **Acesso:** OAuth (projeto do Google Cloud) + refresh token do usuário do
  TI, que tem acesso **Padrão** direto na conta (válido até 30/11/2029). Ver
  "Acesso conseguido" abaixo.
- **Credencial** só no env da api/worker, declarada em `Settings`; vazia ⇒
  integração desligada, sem erro. O Claude não lê o valor; o Erick grava por
  script.
- **Navegador só leitura em produção**; escrita no banco por script do Erick.
- **Fuso:** os dados de data do Ads vêm no fuso da conta; guardar a data
  como veio e o fuso da conta na configuração.

## Acesso conseguido (15/12) — fatos medidos

- **Não há mais developer token:** desde 09/09/2026 o nível de acesso é do
  projeto do Google Cloud. Projeto `speedy-actor-517813-n8` ("MarketingHS
  Google Ads", conta do TI), Google Ads API ligada, Explorer pedido; cliente
  OAuth Desktop "MarketingHS leitura"; app OAuth publicado (refresh token não
  expira em 7 dias). Credenciais em `~/marketinghs-google-ads.env` (600):
  `GOOGLE_ADS_CLIENT_ID`, `_CLIENT_SECRET`, `_REFRESH_TOKEN`, `_CUSTOMER_ID`.
  A MCC 896-362-5886 foi criada antes de saber disso e não é usada.
- **Primeira leitura real funcionou** (`googleAds:search`, **v26**, sem header
  `developer-token`, sem `login-customer-id`): 2 campanhas com gasto em
  08–14/12 somam **R$ 1.040,69** — bate com a tela do Ads.
- **Casamento confirmado:** o id `23883284143` ("[Search] Branding / Produto")
  é o `utm_campaign` dos leads da LP. A outra campanha ativa é
  `20577789788` ("[RP] [Leão] - Phoebus").

## Abordagens consideradas

- **A. API, só leitura (escolhida, 15/12).** Tudo no nosso código, a conta não
  é tocada.
- B. Script dentro do Google Ads mandando os números ao MarketingHS — sai sem
  token, mas deixa código instalado na conta do Nicholson.
- C. Relatório agendado (e-mail/planilha) — frágil.

## Decisões

1. **Cliente HTTP próprio pela REST** (`httpx`), GAQL em `searchStream`,
   versão da API numa constante só.
2. **Tabelas (migration 040):** `ads_campanhas` (id, nome, status, tipo de
   canal), `ads_custo_diario` (data, campaign_id, ad_group_id, custo em
   micros, cliques, impressões, conversões do Google), `ads_termos_diario`
   (data, campaign_id, termo, palavra que casou, custo, cliques, conversões
   do Google), `ads_importacoes` (início, fim, status, erro, linhas).
   Chaves naturais com `ON CONFLICT DO UPDATE`.
3. **Laço diário no worker:** reescreve os **últimos 30 dias** (o Google
   ajusta custo retroativo); a primeira execução traz **365 dias** de
   campanha e **90** de termo de busca. Um laço só, sem concorrência.
4. **Casar custo com lead pela campanha:** `utm_campaign` = `campaign_id`
   (as UTMs da agência trazem o id, ex. `23883284143`, conferido em 23/11);
   se não for número, pelo nome. Antes de construir, conferir (só leitura) os
   `utm_campaign` dos leads pagos; se muitos fugirem do padrão, volta como
   pergunta. Lead pago sem campanha casável fica numa linha "sem campanha".
   Lead pago Google = conversão com `gclid`/`gbraid`/`wbraid` ou
   `utm_source=google` + meio pago, novo ou da base reconvertido.
5. **Período = coorte:** leads que entraram no período e o que viraram até
   hoje, ao lado do gasto do mesmo período. Texto na tela diz isso.
6. **Termos de busca não casam com lead** (o lead não traz o termo exato com
   segurança; `utm_term` é a palavra-chave): a lista de desperdício de termos
   usa só os números do Google (gasto alto, zero conversão do Google) —
   e a tela diz que a conversão do Google hoje está subcontada.
7. **Configuração:** card "Google Ads" em Configurações → Integrações:
   credencial configurada sim/não (nunca o valor), customer id, fuso da
   conta, última importação, "Testar conexão" (uma leitura simples) e
   "Importar agora" (admin).
8. **Acesso à tela:** admin e leitura veem o painel; só admin importa.
9. **Só produção importa**; homologação sem credencial = desligado.

## O que o Erick precisa fazer

Nada — acesso pronto em 15/12. Em produção, gravar as 4 chaves no env da
api e do worker por script (padrão da casa).

## Testes

- Cliente: corpo do `searchStream` e parsing contra respostas gravadas;
  micros → reais; nenhum método de escrita existe no módulo.
- Importação: upsert idempotente, janela de 30 dias, falha registrada.
- Painel: casamento campanha↔lead, "sem campanha", coorte, estado desligado
  e atrasado.

## Deixado para quem constrói

Nomes de módulo e rota, desenho da tela dentro do Design System, paginação,
horário do laço.
