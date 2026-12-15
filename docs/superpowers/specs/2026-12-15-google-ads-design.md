# Google Ads no MarketingHS — design

**Data:** 15/12/2026 · **Origem:** Nicholson deu ao Erick acesso à conta do
Google Ads (27 campanhas; semana 08–14/12: 80 cliques, 6 conversões,
R$ 1,04 mil, R$ 173/conversão). Fecha o R10 (parte Google) e o custo por lead
do R6 do `docs/raio-x-rd.md`.

## Por quê

O Google Ads hoje só vê o formulário: as 6 "conversões" da semana são
preenchimentos, contados pela tag da agência. Ele não sabe qual lead virou
reunião ou venda, então o lance automático otimiza para quem preenche — não
para quem compra. E o MarketingHS sabe o resultado de cada lead (o GrowthHS
avisa reunião, ganho, perdido e no-show pelo webhook de volta, `crm/volta.py`),
mas não sabe quanto cada um custou.

O Nicholson "quer ter de tudo um pouco": o produto final é ver, numa tela,
**quanto custou cada lead, cada reunião e cada venda, por campanha** — e o
Google aprendendo com reunião e venda.

## Objetivos

1. **Conversões de volta ao Ads (offline, por gclid):** quando um lead que
   chegou com `gclid` tem reunião agendada ou venda fechada no GrowthHS, o
   MarketingHS envia a conversão ao Google Ads pela API.
2. **Custo no MarketingHS:** gasto, cliques e impressões por campanha por dia,
   puxados da API todo dia.
3. **Painel de mídia paga:** custo por lead, por reunião e por venda, total e
   por campanha, no período escolhido.

## Não-objetivos (agora)

- Tag do site / gtag / Consent Mode (fase 3, depende do GTM da agência com o
  certificado quebrado — ver mensagem de 30/10).
- Conversão aprimorada para leads (e-mail com hash): precisa decisão de
  consentimento (LGPD/R2). Fica para depois.
- Meta (CAPI/Pixel) — outra frente do R10.
- Mexer em campanha, lance, orçamento, anúncio.

## Antiobjetivos (fracasso mesmo que funcione)

- **Contar em dobro.** A tag da agência já conta o formulário. Se mandarmos
  "Lead" como conversão **principal**, o Google passa a ver 2 por lead e o
  lance desanda. Por isso o formulário **não** sobe (ver Decisões).
- **Escrever na conta além da conversão.** A integração só faz duas coisas na
  API: `uploadClickConversions` e `search` (leitura). Nada de `mutate`.
- **Subir a mesma conversão duas vezes.** Unicidade no banco, como os índices
  de não-duplicar do e-mail.
- **Painel zerado parecendo mês fraco.** Sem credencial ou com a sincronização
  falhando, o painel diz isso, não mostra zero.

## Restrições

- **Acesso:** a API exige *developer token* de uma conta gerenciadora (MCC)
  ligada à conta da H&S, OAuth (client id/secret de um projeto no Google
  Cloud) e um refresh token de um usuário com acesso à conta. O token nasce
  com "acesso de teste" (só contas de teste) e precisa de aprovação do Google
  ("Basic", dias a ~2 semanas) para a conta real. **Construção e testes não
  esperam a aprovação:** cliente HTTP isolado e testado com respostas
  gravadas; conta de teste do Google quando houver token.
- **Credencial:** só no env da api/worker, declarada em `Settings` (chave não
  declarada derruba o boot). Vazia ⇒ integração desligada, sem erro. O
  Claude não lê o valor; o Erick grava por script, como os outros segredos.
- **Janela do Google:** clique com mais de 90 dias não aceita conversão; a
  ação de conversão precisa existir **antes** do clique para que conte.
  Conversão de lead antigo é descartada com motivo registrado, não erro.
- **Fuso:** `conversion_date_time` vai no formato `yyyy-mm-dd hh:mm:ss±hh:mm`.
- **Navegador só leitura em produção** e escrita no banco por script do
  Erick. As ações de conversão são criadas **pelo Erick na tela do Ads** (tipo
  "Importar → conversões de cliques"), não pela API.

## Abordagens consideradas

- **A. API do Google Ads (escolhida pelo Erick, 15/12).** Envio e leitura
  automáticos; depende do developer token.
- B. CSV para subir na tela + custo manual. Funciona já, depende de alguém
  lembrar toda semana; o lance aprende devagar.
- C. As duas. Trabalho em dobro; o CSV vira descarte quando o token sair.

## Decisões

1. **Duas ações de conversão, ambas "principais":** `Reunião agendada
   (MarketingHS)` e `Venda (MarketingHS)`. O formulário continua sendo da tag
   da agência. *(Minha decisão; pergunta aberta: o Nicholson pode preferir
   trocar a conversão do formulário para secundária e otimizar só por
   reunião — isso é configuração na tela do Ads, não muda o código.)*
2. **Gatilho:** o evento do webhook de volta (`meeting_scheduled`,
   `deal_won`) já aplicado ao lead enfileira a conversão **na mesma
   transação**. `deal_lost`/`no_show` não sobem. Reagendamento (2º
   `meeting_scheduled`) não sobe de novo.
3. **De onde vem o gclid:** a mesma regra do card do GrowthHS
   (`growthhs.montar_card` / `gclid_da_url`): gclid da conversão/visita mais
   recente com gclid; sem visita, o da `page_url`. Lead sem gclid não gera
   nada (não é erro). Extrair a regra para uma função comum em vez de
   duplicá-la.
4. **Valor:** reunião sem valor; venda com o valor do card do GrowthHS se o
   webhook trouxer, senão sem valor. Moeda BRL. *(Pergunta aberta.)*
5. **Fila, não chamada direta:** tabela `ads_conversoes` com
   `UNIQUE (gclid, acao)`; status `pendente|enviado|descartado|falhou`,
   tentativas, último erro, resposta do Google. Um laço do worker drena a cada
   5 min, em lote, com `partial_failure`; erro por linha fica na linha.
   Tentativas com recuo, como `avisos_de_lead`.
6. **Custo:** tabela `ads_custo_diario` (data, campaign_id, campaign_name,
   custo em micros, cliques, impressões, conversões do Google), chave
   (data, campaign_id). Laço diário reescreve os **últimos 30 dias** (o Google
   ajusta custo retroativo); a primeira execução busca 365 dias.
7. **Casar custo com lead:** pela campanha. As UTMs da agência trazem o id da
   campanha em `utm_campaign` (ex.: `23883284143`, conferido em 23/11).
   Casamento: `utm_campaign` = `campaign_id`; se não for número, pelo nome.
   Lead pago sem campanha casável entra no total, numa linha "sem campanha".
8. **Painel:** seção "Google Ads" no painel (admin e leitura): período,
   gasto, cliques, leads pagos (Google), reuniões, vendas, custo por lead /
   reunião / venda; tabela por campanha. Agregação no servidor. Estado
   explícito quando desligado ou com a última sincronização falha/velha.
9. **Configuração:** card "Google Ads" em Configurações → Integrações: status
   da credencial (só "configurada/não", nunca o valor), customer id, os ids
   das duas ações de conversão (campo editável, admin), última sincronização
   de custo e da fila, botão "Testar conexão" (uma leitura simples).
10. **Cliente HTTP próprio, pela REST da API** (`httpx`, já no projeto), em
    vez da biblioteca `google-ads` (pesada, gRPC). Versão da API: a vigente na
    implementação, numa constante só.
11. **Ambiente:** só produção envia. Homologação sem credencial = desligado.

## Decisões da revisão (15/12, minhas — conferir)

12. **Portas que geram conversão:** reunião = webhook `meeting_scheduled`,
    `/publico/evento-de-contato` do GrowthHS e agendamento direto pela LP
    (`scheduling_widget_booked`, 036); venda = `deal_won` pelas duas
    primeiras. O gancho fica num ponto comum chamado por essas portas.
    **Troca manual de estágio na ficha não sobe** (clique errado viraria
    conversão no Google; é reversível incluir depois).
13. **Identificador:** `gclid`, ou `gbraid`/`wbraid` (clique de iOS) se for o
    que houver. A fila guarda `tipo_id` + `identificador`, único por
    `(identificador, acao)`. A captura passa a guardar `gbraid`/`wbraid` se
    ainda não guarda.
14. **Período do painel = coorte**: leads que entraram no período e o que
    eles viraram até hoje — igual ao Google, que credita a conversão à data
    do clique. Custo do mesmo período. Texto na tela diz isso.
15. **Crédito da campanha:** a da conversão que trouxe o identificador (a
    mesma do card). Lead pago Google = conversão com `gclid`/`gbraid`/`wbraid`
    ou `utm_source=google` + meio pago, novo **ou** da base reconvertido
    (os dois custaram clique).
16. **Casamento pelo id da campanha** é o caminho principal, mas antes de
    construir confiro (só leitura) os `utm_campaign` dos leads pagos das 27
    campanhas; se muitos fugirem do padrão, o nome vira caminho principal e
    isso volta como pergunta.
17. **Valor da venda:** se o corpo do webhook trouxer valor do card, sobe
    com ele; a primeira chegada vale (unicidade), correção de valor não é
    objetivo.

## Dados (migration 040)

- `ads_conversoes` (fila acima) — índice único `(gclid, acao)`.
- `ads_custo_diario`.
- Configuração (customer id, ids das ações) numa linha de configuração, no
  padrão das outras integrações.
- Tolerar reaplicação (`IF NOT EXISTS`), sem `CREATE EXTENSION`.

## O que o Erick precisa conseguir (com o Nicholson)

**Situação em 15/12 (print do Erick):** conta `395-346-9770`; o usuário do
Erick (conta Google do TI) tem acesso **Padrão** direto na conta, válido até
30/11/2029; o Nicholson é **Administrador**. Não há MCC no meio.

Isso basta para a API: o developer token não é preso a conta — vale com
qualquer conta que o usuário do OAuth acesse **diretamente**, e aí não se
manda `login-customer-id`. Padrão pode subir conversão e ler relatório.

1. O Erick **cria uma MCC própria** (grátis, com a conta Google do TI). Não
   precisa vincular a conta da H&S a ela — só serve para pedir o token.
2. Na MCC → Admin → **Central de API**: pedir o developer token. Sai na hora
   com acesso de teste; pedir em seguida o **acesso Basic** (uso: "integração
   interna: conversões offline de reunião e venda vindas do nosso CRM e
   relatório de custo por campanha, uma conta própria").
3. Projeto no **Google Cloud** com a Google Ads API ligada + cliente OAuth
   (Desktop). Gerar o refresh token logado com a conta do TI — monto o script.
4. Criar as duas ações de conversão por importação (Metas → Conversões →
   Importar → cliques). Padrão provavelmente consegue; se a tela recusar, o
   Nicholson cria. Passar os ids.
5. "Incluir gclid automaticamente" já está ligado (os leads chegam com gclid).

## Testes

- Fila: evento gera uma linha; repetido não gera; sem gclid não gera; clique
  > 90 dias vira `descartado`; falha parcial marca só a linha.
- Cliente: corpo de `uploadClickConversions` e de `searchStream` contra
  respostas gravadas; formato da data com fuso.
- Painel: casamento campanha↔lead, "sem campanha", estado desligado.

## Deixado para quem constrói

Nomes de módulo e rota, desenho exato da tela (dentro do Design System),
intervalo de recuo, paginação da leitura de custo.
