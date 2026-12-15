"""O worker: drena a fila de e-mail, promove campanhas agendadas, roda as
jornadas, drena a caixa de saída delas (aviso e webhook) e entrega os leads
ao GrowthHS.

Substitui o `pg_cron` por um laço `asyncio`, no padrão do `guardiao_crons.py` do
HS.OS. Roda como processo separado (`python -m app.worker`) porque reiniciar a
API não pode pausar um disparo em andamento, e uma exceção no envio não pode
derrubar o admin.

⚠️ Sem `RESEND_API_KEY` o worker NÃO reivindica nada e diz por quê. Fingir que
enviou seria o pior comportamento possível: as linhas sairiam de 'pending', a
campanha fecharia como enviada, e ninguém receberia nada.
"""

import asyncio
import logging
import signal
from datetime import datetime, timezone

import asyncpg

from app import fila, integracoes, ritmo
from app.config import settings
from app.crm import entrega
from app.database import close_db, init_db, sessao
from app.jornadas import modo_teste
from app.email import resend
from app.email.montagem import (
    aplicar_merge_tags,
    cabecalhos_rfc8058,
    garantir_rodape,
    url_de_descadastro,
)
from app.texto import html_para_texto

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("worker")

REMETENTE_PADRAO = "MarketingHS <noreply@localhost>"

# O agendador roda num ritmo próprio: não adianta varrer campanha agendada a
# cada dois segundos, e a granularidade útil do agendamento é o minuto.
AGENDADOR_INTERVALO = 60

# As jornadas têm ritmo próprio: um `delay` de um minuto é a menor unidade que
# o construtor oferece, então varrer com mais frequência que isso não adianta.
JORNADAS_INTERVALO = 20
# A fila do agendamento de reunião (frente agendamento, 28/10).
AGENDAMENTOS_INTERVALO = 15
# O aviso de lead a vendas (frente aviso-de-lead, 18/11): nasce 60 s depois da
# captura, então varrer a cada 15 s basta.
AVISOS_INTERVALO = 15
MOTIVOS_PERDA_INTERVALO = 60
ADS_INTERVALO = 60
JORNADAS_LOTE = 25
JORNADAS_LEASE = 300
EVENTOS_LOTE = 50

_parar = asyncio.Event()
# Avisa "não configurado" uma vez só — não a cada passada do laço, senão o
# log vira ruído a cada JORNADAS_INTERVALO segundos para sempre.
_growthhs_avisado = False
# Os segredos sem os quais a fila não anda e cuja falta JÁ foi avisada. Mesma
# ideia do `_growthhs_avisado`, mas o segredo pode voltar e sumir de novo sem
# reiniciar o worker (ele é relido a cada passada): então avisa na falta, avisa
# na volta, e avisa de novo se faltar outra vez — nunca a cada 2 s.
_ausentes: set[str] = set()

# O ritmo das chamadas ao Resend (ver app/ritmo.py). Um por processo: o
# espaçamento e o `retry-after` de um 429 valem entre uma passada e outra.
_compasso = ritmo.Compasso()
# Mesma ideia do `_ausentes`: avisa quando o teto é atingido e quando libera,
# não a cada passada.
_no_teto = False

# Campanha pausada entre a reivindicação e o processamento: a mensagem volta
# para a fila sem gastar tentativa e é revisitada depois disto. Enquanto a
# campanha seguir pausada, `fila.reivindicar` nem a enxerga.
PAUSA_REVISITA = 30


def _registrar_teto(atingido: bool, uso: "ritmo.Uso", r: "ritmo.Ritmo") -> None:
    global _no_teto
    if atingido and not _no_teto:
        _no_teto = True
        logger.warning(
            "teto de envio atingido (hora %s/%s, dia %s/%s) — o resto espera "
            "na fila", uso.enviados_hora, r.teto_hora, uso.enviados_dia,
            ritmo.teto_de_hoje(r, uso.hoje, uso.primeiro_dia))
    elif not atingido and _no_teto:
        _no_teto = False
        logger.info("teto de envio liberado — a fila volta a andar")


def _registrar_presenca(nome: str, presente: bool, dica: str = "") -> None:
    """Loga só a MUDANÇA de estado do segredo `nome`. Não decide nada sobre a
    fila: quem chama continua retornando sem reivindicar."""
    if not presente and nome not in _ausentes:
        _ausentes.add(nome)
        logger.warning("%s ausente — a fila NÃO será consumida. %s",
                       nome, dica)
    elif presente and nome in _ausentes:
        _ausentes.discard(nome)
        logger.info("%s presente de novo — a fila volta a ser consumida.", nome)


async def _remetente() -> str:
    """A MESMA ordem de prioridade do `send-test-email`: o valor gravado vence
    o ambiente. Divergir faria o e-mail de teste sair de um remetente
    diferente do que a campanha real usa — ou seja, testaria a coisa errada."""
    return (await integracoes.ler_segredo("EMAIL_FROM")) or REMETENTE_PADRAO


async def _responder_para() -> str:
    """O reply-to (segredo EMAIL_REPLY_TO), lido uma vez por passada como o
    remetente. Vazio = sem reply-to: a resposta vai ao próprio remetente."""
    return (await integracoes.ler_segredo("EMAIL_REPLY_TO")) or ""


# A regra do modo teste mora em `app/jornadas/modo_teste.py` — a mesma do
# executor e da caixa de saída.
_na_lista_do_modo_teste = modo_teste.na_lista


async def _processar(conn, m: fila.Mensagem, chave: str, de: str,
                     segredo_descadastro: str, por_segundo: float,
                     responder_para: str = "") -> None:
    """Processa uma mensagem. Levanta se o envio falhar — quem chama devolve.
    `resend.LimiteDoResend` (429) também sobe: quem chama adia sem contar
    tentativa."""
    # (a) A linha ainda está 'pending'? Se não, outra passagem já enviou.
    # É o que torna o reprocessamento inofensivo.
    # `campaigns.body` guarda o HTML exportado do Unlayer (o `design` é o JSON
    # do editor, que não se envia). Ver CampaignWizard: body = emailHtml.
    #
    # ⚠️ LEFT JOIN, não JOIN. E-mail de JORNADA não tem campanha — o nó
    # `send_email` do fluxo cria a linha com `journey_run_id` e `campaign_id`
    # nulo. Com JOIN a linha simplesmente não voltaria, o envio seria concluído
    # como se já tivesse saído, e o fluxo pareceria funcionar enquanto ninguém
    # recebia nada.
    #
    # O assunto e o corpo do e-mail de fluxo vêm do TEMPLATE que o nó aponta.
    envio = await conn.fetchrow(
        """SELECT cs.status, cs.journey_node_id, cs.journey_run_id::text,
                  c.status AS campanha,
                  COALESCE(c.subject, '')  AS subject,
                  COALESCE(c.body, '')     AS body,
                  l.email, l.nome, l.empresa
             FROM campaign_sends cs
             LEFT JOIN campaigns c ON c.id = cs.campaign_id
             JOIN leads l ON l.id = cs.lead_id
            WHERE cs.id = $1::uuid""",
        m.send_id)
    if envio is None or envio["status"] != "pending":
        await fila.concluir(conn, m.fila_id)
        return

    # (b) Se HÁ campanha, ela tem de estar enviando — cancelada não continua
    # saindo. Se não há, é e-mail de fluxo e segue.
    #
    # ⚠️ Pausada NÃO é cancelada: a mensagem foi reivindicada antes do clique
    # em "Pausar" e volta para a fila sem gastar tentativa. Tratá-la como as
    # outras a marcaria 'failed' e "retomar" não teria o que retomar.
    if envio["campanha"] == "paused":
        await fila.adiar(conn, m.fila_id, PAUSA_REVISITA)
        return
    if envio["campanha"] is not None and envio["campanha"] != "sending":
        await conn.execute(
            """UPDATE campaign_sends SET status = 'failed', sent_at = now(),
                   error = 'campanha não está em envio'
                WHERE id = $1::uuid AND status = 'pending'""", m.send_id)
        await fila.concluir(conn, m.fila_id)
        return

    assunto_bruto, corpo_bruto = envio["subject"], envio["body"]
    if envio["journey_run_id"] is not None:
        # E-mail de fluxo: o conteúdo vem do template apontado pelo nó.
        conteudo = await conn.fetchrow(
            """SELECT n->'config'->>'subject' AS subject,
                      t.html AS body,
                      to_jsonb(j)->'allowed_emails' AS allowed_emails
                 FROM journey_runs r
                 JOIN journeys j ON j.id = r.journey_id
                 CROSS JOIN LATERAL jsonb_array_elements(j.nodes) AS n
                 LEFT JOIN email_templates t
                        ON t.id = (n->'config'->>'template_id')::uuid
                WHERE r.id = $1::uuid AND n->>'id' = $2""",
            envio["journey_run_id"], envio["journey_node_id"])
        if conteudo is not None and not _na_lista_do_modo_teste(
                conteudo["allowed_emails"], envio["email"]):
            # A segunda trava do modo teste (a primeira é o executor, que nem
            # cria a linha). A lista pode ter mudado entre o nó e o envio, ou
            # a linha ter nascido por outro caminho: o Resend não é chamado.
            await conn.execute(
                """UPDATE campaign_sends SET status = 'failed', sent_at = now(),
                       error = 'modo teste: fora da lista'
                    WHERE id = $1::uuid AND status = 'pending'""", m.send_id)
            await fila.concluir(conn, m.fila_id)
            return
        if conteudo is None or not (conteudo["body"] or "").strip():
            # Sem template resolvido não há o que enviar. Falha visível: um
            # e-mail vazio saindo seria pior que um envio marcado como falho.
            await conn.execute(
                """UPDATE campaign_sends SET status = 'failed', sent_at = now(),
                       error = 'nó de fluxo sem template com conteúdo'
                    WHERE id = $1::uuid AND status = 'pending'""", m.send_id)
            await fila.concluir(conn, m.fila_id)
            return
        assunto_bruto = conteudo["subject"] or "(sem assunto)"
        corpo_bruto = conteudo["body"]

    email = (envio["email"] or "").strip().lower()

    # (c) Supressão. ⚠️ 'suppressed', NÃO 'failed': não é erro, é a lista de
    # descadastro funcionando — e o finalize conta os dois separados.
    suprimido = await conn.fetchval(
        "SELECT 1 FROM email_suppressions WHERE email = $1", email)
    if suprimido:
        await conn.execute(
            """UPDATE campaign_sends SET status = 'suppressed', sent_at = now(),
                   error = 'endereço na lista de descadastro'
                WHERE id = $1::uuid AND status = 'pending'""", m.send_id)
        await fila.concluir(conn, m.fila_id)
        return

    # (d) Montar e enviar.
    url = url_de_descadastro(settings.FRONTEND_URL, m.lead_id, email,
                             segredo_descadastro)
    contato = {"nome": envio["nome"], "empresa": envio["empresa"], "email": email}
    html = garantir_rodape(aplicar_merge_tags(corpo_bruto or "", contato, url), url)
    # ⚠️ O ASSUNTO também leva merge tags. O campo da tela sugere isso
    # explicitamente ("Ex: {{nome}}, confira esta novidade!"), e sem esta linha o
    # contato recebe um e-mail com "Oi {{nome}}" na caixa de entrada — o
    # esqueleto do template, no lugar mais visível que existe.
    assunto = aplicar_merge_tags(assunto_bruto or "(sem assunto)", contato, url)
    # O ritmo vale só para o que vai ao Resend: supressão e falha local acima
    # não gastam a vez de ninguém.
    await _compasso.esperar_vez(por_segundo)
    resend_id = await resend.enviar(
        chave=chave, de=de, para=email,
        assunto=assunto,
        html=html, texto=html_para_texto(html),
        cabecalhos=cabecalhos_rfc8058(settings.FRONTEND_URL, m.lead_id, email,
                                      segredo_descadastro),
        responder_para=responder_para,
        # Estes três nomes exatos são os que o webhook procura. Qualquer outro
        # deixa a correlação no fallback do resend_email_id.
        #
        # ⚠️ Tag de valor nulo é OMITIDA. E-mail de jornada não tem campanha, e
        # o Resend recusa o ENVIO INTEIRO — não só a tag — quando um valor não
        # é string. O `send_id` sozinho já correlaciona de forma exata.
        tags=[{"name": nome, "value": valor} for nome, valor in
              (("send_id", m.send_id), ("campaign_id", m.campaign_id),
               ("lead_id", m.lead_id)) if valor])

    # (e) Só agora sai da fila.
    await conn.execute(
        """UPDATE campaign_sends SET status = 'sent', sent_at = now(),
               resend_email_id = $2
            WHERE id = $1::uuid AND status = 'pending'""",
        m.send_id, resend_id)
    await fila.concluir(conn, m.fila_id)


async def _tick() -> int:
    """Uma passada. Devolve quantas mensagens foram tratadas."""
    chave = await integracoes.ler_segredo("RESEND_API_KEY")
    _registrar_presenca(
        "RESEND_API_KEY", bool(chave),
        "Grave o segredo em integration_secrets ou no ambiente.")
    if not chave:
        # ⚠️ Não reivindica NADA. Ver o aviso no topo do módulo.
        return 0

    segredo = await integracoes.ler_segredo("UNSUBSCRIBE_SECRET")
    _registrar_presenca("UNSUBSCRIBE_SECRET", bool(segredo))
    if not segredo:
        # Sem ele o link de descadastro não pode ser assinado, e enviar e-mail
        # de campanha sem saída é o que queima a reputação do remetente.
        return 0

    if _compasso.segurado():
        # O Resend devolveu 429 e pediu para esperar. Reivindicar agora só
        # prenderia mensagens enquanto o compasso dorme.
        return 0

    de = await _remetente()
    responder_para = await _responder_para()
    r = await ritmo.ler()

    async with sessao(role="service_role") as conn:
        if not await fila.ha_pronta(conn):
            return 0
        # ⚠️ O teto limita o que se REIVINDICA. O que passa dele continua na
        # fila, intocado, e sai na hora ou no dia seguinte — nunca 'failed'.
        # ⚠️ A trava da cota: o laço das saídas (aviso por e-mail) mede e
        # reivindica sob a MESMA chave. Medir sem ela deixaria os dois
        # gastarem a última vaga do teto. Solta no fim desta transação, com a
        # reivindicação já gravada (e contada em `uso.reservados`).
        await ritmo.travar_cota(conn)
        uso = await ritmo.medir(conn)
        limite = ritmo.cota_de(r, uso, lote=settings.FILA_LOTE,
                               visibilidade=settings.FILA_VISIBILIDADE_SEGUNDOS)
        _registrar_teto(limite <= 0, uso, r)
        if limite <= 0:
            return 0
        mensagens = await fila.reivindicar(
            conn, limite=limite,
            visibilidade=settings.FILA_VISIBILIDADE_SEGUNDOS)

    if not mensagens:
        return 0

    campanhas = set()
    for i, m in enumerate(mensagens):
        campanhas.add(m.campaign_id)
        try:
            async with sessao(role="service_role") as conn:
                await _processar(conn, m, chave, de, segredo, r.por_segundo,
                                 responder_para=responder_para)
        except resend.LimiteDoResend as e:
            # 429: não é falha do envio. Esta mensagem e as que vinham atrás
            # voltam para a fila SEM gastar tentativa, e ninguém envia até o
            # `retry-after` passar.
            logger.warning("Resend pediu para esperar %ss (429) — %s mensagens "
                           "de volta à fila", e.espera, len(mensagens) - i)
            _compasso.segurar(e.espera)
            async with sessao(role="service_role") as conn:
                for resto in mensagens[i:]:
                    await fila.adiar(conn, resto.fila_id, e.espera)
            break
        except Exception as e:  # noqa: BLE001 — uma falha não derruba o lote
            logger.warning("envio %s falhou: %s", m.send_id, e)
            async with sessao(role="service_role") as conn:
                destino = await fila.devolver(
                    conn, m.fila_id, str(e)[:500],
                    max_tentativas=settings.FILA_MAX_TENTATIVAS)
                if destino == "morta":
                    # A mensagem saiu da fila; a linha precisa sair de 'pending'
                    # ou a campanha nunca fecha.
                    await conn.execute(
                        """UPDATE campaign_sends SET status = 'failed',
                               sent_at = now(), error = $2
                            WHERE id = $1::uuid AND status = 'pending'""",
                        m.send_id, str(e)[:500])

    # O fechamento é do banco: só ele sabe se `pending` chegou a zero.
    async with sessao(role="service_role") as conn:
        for campanha in campanhas:
            # ⚠️ E-mail de fluxo não tem campanha para fechar.
            if campanha is not None:
                await conn.fetchval(
                    "SELECT finalize_campaign_if_drained($1::uuid)", campanha)
    return len(mensagens)


async def _promover_agendadas() -> int:
    """Promove as campanhas cujo horário chegou.

    ⚠️ Isto é o `pg_cron` do Supabase, e a função do banco agora SÓ SELECIONA —
    quem dispara é este laço. A versão herdada chamava `invoke_edge_function`
    (o banco falando com a aplicação por HTTP) e quebrava, porque essa função
    foi apagada no lote 0. Apagar a indireção em vez de portá-la é a decisão
    nº 4 da spec.

    ⚠️ NÃO duplicar o claim: o enfileirador já faz o CAS de `scheduled` para
    `sending`. Duas instâncias do worker chamando a mesma campanha resultam num
    409 para a perdedora, que é o comportamento certo.
    """
    from app.routers.envio import enfileirar

    async with sessao(role="service_role") as conn:
        vencidas = [r["id"] for r in
                    await conn.fetch("SELECT id FROM promote_scheduled_campaigns()")]
    promovidas = 0
    for campanha_id in vencidas:
        try:
            resultado = await enfileirar(str(campanha_id))
            logger.info("campanha agendada %s promovida: %s na fila",
                        campanha_id, resultado["queued"])
            promovidas += 1
        except Exception as e:  # noqa: BLE001 — uma campanha não derruba as outras
            logger.warning("falha ao promover a campanha %s: %s", campanha_id, e)
    return promovidas


# None = ainda não sabemos se o banco tem a `journey_enroll_event` de 3
# argumentos (migration 026); False = não tem, usar a de 2 até reiniciar.
_ENROLL_COM_METADATA: bool | None = None


async def _matricular_por_evento(conn, e) -> int:
    """Matrícula por evento, passando o metadata (é nele que vem a página).

    ⚠️ Sem a 026 aplicada a função de 3 argumentos não existe: cai na de 2,
    que é a de antes — e IGNORA o filtro de página (por isso a 026 vai antes
    do deploy). A tentativa roda num SAVEPOINT próprio: a função inexistente
    aborta só ele, não o SAVEPOINT do evento nem o lote.
    """
    global _ENROLL_COM_METADATA
    import asyncpg

    if _ENROLL_COM_METADATA is not False:
        try:
            async with conn.transaction():
                n = await conn.fetchval(
                    "SELECT journey_enroll_event($1::uuid, $2, $3::jsonb)",
                    e["lead_id"], e["event_type"], e["metadata"] or {})
            _ENROLL_COM_METADATA = True
            return int(n or 0)
        except asyncpg.UndefinedFunctionError as exc:
            # Só a AUSÊNCIA da própria função desliga o filtro. Outra função
            # inexistente lá dentro é defeito, e sobe como erro do evento.
            if "journey_enroll_event" not in str(exc):
                raise
            _ENROLL_COM_METADATA = False
            logger.warning("journey_enroll_event(uuid, text, jsonb) não existe — "
                           "a migration 026 não foi aplicada; o filtro de página "
                           "das jornadas está DESLIGADO até aplicar e reiniciar")
    return int(await conn.fetchval(
        "SELECT journey_enroll_event($1::uuid, $2)",
        e["lead_id"], e["event_type"]) or 0)


async def _rodar_jornadas() -> dict:
    """Uma passada das jornadas, em três blocos — a mesma ordem do original.

    A) matrícula por segmento — quem passou a atender às regras entra
    B) a fila de eventos — acorda quem esperava e matricula quem entra por evento
    C) os runs vencidos — o executor de nós

    ⚠️ A ordem importa: matricular antes de rodar faz o contato novo já andar
    nesta passada, em vez de esperar a próxima.
    """
    from app.jornadas import executor

    resumo = {"matriculados": 0, "acordados": 0, "runs": 0}

    # ---- A. Matrícula por segmento ------------------------------------------
    async with sessao(role="service_role") as conn:
        fluxos = await conn.fetch(
            "SELECT id FROM journeys WHERE status = 'active' AND entry_type = 'segment'")
        for f in fluxos:
            try:
                # SAVEPOINT pelo mesmo motivo do bloco B: um fluxo que levanta
                # erro não pode levar a matrícula dos outros junto.
                async with conn.transaction():
                    n = await conn.fetchval(
                        "SELECT journey_enroll_segment($1::uuid, $2)", f["id"], 200)
                    resumo["matriculados"] += int(n or 0)
            except Exception as e:  # noqa: BLE001
                logger.warning("matrícula do fluxo %s falhou: %s", f["id"], e)

    # ---- B. A fila de eventos -----------------------------------------------
    # ⚠️ O trigger só INSERE aqui; o trabalho de acordar fluxos é nosso, fora da
    # transação de quem gravou o evento.
    async with sessao(role="service_role") as conn:
        eventos = await conn.fetch(
            """DELETE FROM journey_events
                WHERE id IN (SELECT id FROM journey_events
                              WHERE visivel_em <= now()
                              ORDER BY id LIMIT $1
                              FOR UPDATE SKIP LOCKED)
              RETURNING lead_id::text, event_type, occurred_at, metadata""",
            EVENTOS_LOTE)
        for e in eventos:
            try:
                # ⚠️ SAVEPOINT por evento. `sessao()` abre UMA transação para o
                # lote inteiro: sem isto, o primeiro evento que levanta erro
                # aborta a transação e os outros 19 morrem em cadeia com
                # "current transaction is aborted" -- inclusive o DELETE que os
                # reivindicou, que volta atrás e devolve o lote à fila para
                # falhar de novo no próximo tick, para sempre. O try/except
                # sozinho não protege nada: ele captura o erro, mas a transação
                # continua envenenada.
                async with conn.transaction():
                    acordados = await conn.fetchval(
                        "SELECT journey_wake_on_event($1::uuid, $2, $3::timestamptz, $4::jsonb)",
                        e["lead_id"], e["event_type"], e["occurred_at"],
                        e["metadata"] or {})
                    if isinstance(acordados, str):
                        import json as _json
                        acordados = _json.loads(acordados)
                    resumo["acordados"] += int((acordados or {}).get("woken") or 0)
                    n = await _matricular_por_evento(conn, e)
                    resumo["matriculados"] += int(n or 0)
            except Exception as exc:  # noqa: BLE001
                # ⚠️ O evento já saiu da fila (o DELETE ... RETURNING é o claim),
                # e o SAVEPOINT preserva esse claim ao voltar atrás — só o
                # trabalho deste evento é desfeito. Perder um evento é ruim, mas
                # repô-lo para falhar em laço é pior; o log é o rastro.
                logger.warning("evento de jornada %s/%s falhou: %s",
                               e["lead_id"], e["event_type"], exc)

    # ---- C. Os runs vencidos ------------------------------------------------
    async with sessao(role="service_role") as conn:
        runs = await conn.fetch(
            "SELECT * FROM journey_claim_due_runs($1, $2)",
            JORNADAS_LOTE, JORNADAS_LEASE)
    for linha in runs:
        run = {"run_id": str(linha["run_id"]), "journey_id": str(linha["journey_id"]),
               "lead_id": str(linha["lead_id"]),
               "current_node_id": linha["current_node_id"], "state": linha["state"],
               "waiting_event": linha["waiting_event"], "context": linha["context"],
               "lock_token": str(linha["lock_token"]), "nodes": linha["nodes"],
               "reentry": linha["reentry"]}
        try:
            async with sessao(role="service_role") as conn:
                await executor.rodar_cadeia(conn, run)
            resumo["runs"] += 1
        except Exception:  # noqa: BLE001 — um run não derruba os outros
            logger.exception("falha ao rodar a jornada do run %s", run["run_id"])
    return resumo


async def _laco_entregas() -> None:
    """A entrega ao GrowthHS, num laço PRÓPRIO — achado I2 do round 1 de
    revisão do 8D/Tarefa 4: dentro do laço principal, um GrowthHS lento ou
    fora do ar (até `limite` × `TIMEOUT` segundos por passada) atrasava o
    envio de e-mail e as jornadas atrás dela na fila. Correndo à parte, o
    pior caso do GrowthHS nunca afeta o resto do worker.

    Mesmo ritmo das jornadas (`JORNADAS_INTERVALO`: nenhum dos três caminhos
    que enfileiram — regra, jornada, botão manual — precisa de mais que
    isso) e o mesmo evento de parada do laço principal.
    """
    global _growthhs_avisado
    while not _parar.is_set():
        try:
            # I5 (revisão final do 8D): a entrega confere `_parar` entre um
            # pedido e outro, e devolve à fila o que não chegou a tentar.
            resultado = await entrega.rodar_entregas(parar=_parar)
            if resultado.get("desligado"):
                # Uma vez por processo — não a cada passada, para sempre.
                if not _growthhs_avisado:
                    logger.warning(
                        "[crm] GrowthHS não configurado — a fila de entrega espera")
                    _growthhs_avisado = True
            elif any(resultado.values()):
                logger.info("[crm] entrega ao GrowthHS: %s", resultado)
        except Exception:  # noqa: BLE001 — este laço não pode morrer
            logger.exception("falha na passada da entrega ao GrowthHS")
        try:
            await asyncio.wait_for(_parar.wait(), timeout=JORNADAS_INTERVALO)
        except asyncio.TimeoutError:
            pass


async def _laco_agendamentos() -> None:
    """A fila do agendamento de reunião (frente agendamento, 28/10), num laço
    PRÓPRIO pelo mesmo motivo do `_laco_entregas`: o GrowthHS lento não pode
    atrasar o resto. A cada `AGENDAMENTOS_INTERVALO` segundos — o lead já leu
    "confirmado" e espera o convite."""
    from app.agendamento import execucao

    while not _parar.is_set():
        try:
            resultado = await execucao.rodar_agendamentos(parar=_parar)
            if not resultado.get("desligado") and any(resultado.values()):
                logger.info("[agendamento] fila: %s", resultado)
        except Exception:  # noqa: BLE001 — este laço não pode morrer
            logger.exception("falha na passada da fila do agendamento")
        try:
            await asyncio.wait_for(_parar.wait(), timeout=AGENDAMENTOS_INTERVALO)
        except asyncio.TimeoutError:
            pass


async def _laco_avisos() -> None:
    """O aviso de lead a vendas, num laço PRÓPRIO (o Resend lento não atrasa o
    resto). O `_compasso` é o MESMO do laço principal: um 429 segura os dois.
    Sem `RESEND_API_KEY` não reivindica; loga na falta e na volta, não a cada
    passada."""
    from app.avisos import fila as fila_avisos

    nome = "RESEND_API_KEY (aviso de lead)"
    tabela = "tabela avisos_de_lead (038)"
    while not _parar.is_set():
        try:
            resultado = await fila_avisos.rodar_avisos(parar=_parar, compasso=_compasso)
            _registrar_presenca(tabela, True)
            if not resultado.get("desligado"):
                _registrar_presenca(
                    nome, not resultado.get("sem_chave"),
                    "O aviso de lead a vendas espera a chave.")
            if any(v is not True and v for v in resultado.values()):
                logger.info("[aviso-de-lead] fila: %s", resultado)
        except asyncpg.exceptions.UndefinedTableError:
            # Migration 038 ainda não aplicada: avisa uma vez, não a cada passada.
            _registrar_presenca(tabela, False, "Aplique a migration 038.")
        except Exception:  # noqa: BLE001 — este laço não pode morrer
            logger.exception("falha na passada do aviso de lead")
        try:
            await asyncio.wait_for(_parar.wait(), timeout=AVISOS_INTERVALO)
        except asyncio.TimeoutError:
            pass


async def _laco_motivos_perda() -> None:
    """O motivo da perda (frente motivo-perda): lê o card no GrowthHS depois do
    `deal_lost`, que dispara antes de o vendedor gravar o motivo. Laço PRÓPRIO:
    o GrowthHS lento não atrasa o resto. Só leitura lá."""
    from app.crm import motivo_perda

    tabela = "tabela motivos_perda_pendentes (041)"
    while not _parar.is_set():
        try:
            resultado = await motivo_perda.rodar()
            _registrar_presenca(tabela, True)
            if any(v is not True and v for v in resultado.values()):
                logger.info("[motivo-perda] fila: %s", resultado)
        except asyncpg.exceptions.UndefinedTableError:
            _registrar_presenca(tabela, False, "Aplique a migration 041.")
        except Exception:  # noqa: BLE001 — este laço não pode morrer
            logger.exception("falha na passada do motivo da perda")
        try:
            await asyncio.wait_for(_parar.wait(), timeout=MOTIVOS_PERDA_INTERVALO)
        except asyncio.TimeoutError:
            pass


async def _laco_ads() -> None:
    """A importação diária do Google Ads (só leitura), num laço PRÓPRIO: o
    Google lento não atrasa a fila. Roda às 06:00 de Brasília e na subida se a
    última `ok` tem mais de 24 h (ver `importacao.deve_importar`). Falha e
    credencial ausente não derrubam o laço; avisa na mudança, não a cada passada."""
    from app.ads import importacao

    tabela = "tabela ads_* (040)"
    ultima_tentativa = None
    while not _parar.is_set():
        try:
            agora = datetime.now(timezone.utc)
            ultima_ok = await importacao.ultima_ok_fim()
            _registrar_presenca(tabela, True)
            if importacao.deve_importar(agora, ultima_ok, ultima_tentativa):
                # Marca ANTES: exceção que escape de importar() não pode
                # virar consulta ao Google a cada passada.
                ultima_tentativa = agora
                r = await importacao.importar()
                _registrar_presenca(
                    "GOOGLE_ADS_* (Google Ads)", r["status"] != "desligado",
                    "O painel de custo do Google Ads espera as quatro chaves.")
                if r["status"] in ("ok", "desligado"):
                    ultima_tentativa = None
                if r["status"] != "desligado":
                    logger.info("[ads] importação: %s", r)
        except asyncpg.exceptions.UndefinedTableError:
            _registrar_presenca(tabela, False, "Aplique a migration 040.")
        except Exception:  # noqa: BLE001 — este laço não pode morrer
            logger.exception("falha na passada da importação do Google Ads")
        try:
            await asyncio.wait_for(_parar.wait(), timeout=ADS_INTERVALO)
        except asyncio.TimeoutError:
            pass


async def _laco_saidas() -> None:
    """A caixa de saída das jornadas (aviso por e-mail e webhook, prova do
    RD), num laço PRÓPRIO pelo mesmo motivo do `_laco_entregas`: um webhook
    lento (até `saidas.TIMEOUT_WEBHOOK` por pedido) não pode atrasar o envio
    de e-mail nem as jornadas.

    O `_compasso` é o MESMO do laço principal: o aviso também sai pelo
    Resend, e um 429 segura os dois. O teto é medido em cada passada
    (`ritmo.SQL_USO` já conta os avisos).
    """
    from app.jornadas import saidas

    while not _parar.is_set():
        try:
            resultado = await saidas.rodar_saidas(parar=_parar, compasso=_compasso)
            if any(resultado.values()):
                logger.info("[saidas] jornadas: %s", resultado)
        except Exception:  # noqa: BLE001 — este laço não pode morrer
            logger.exception("falha na passada da caixa de saída das jornadas")
        try:
            await asyncio.wait_for(_parar.wait(), timeout=JORNADAS_INTERVALO)
        except asyncio.TimeoutError:
            pass


async def principal() -> None:
    await init_db()
    logger.info("worker no ar — lote de %s, intervalo de %ss",
                settings.FILA_LOTE, settings.WORKER_INTERVALO_SEGUNDOS)
    tarefa_entregas = asyncio.create_task(_laco_entregas())
    tarefa_saidas = asyncio.create_task(_laco_saidas())
    tarefa_agendamentos = asyncio.create_task(_laco_agendamentos())
    tarefa_avisos = asyncio.create_task(_laco_avisos())
    tarefa_ads = asyncio.create_task(_laco_ads())
    tarefa_motivos = asyncio.create_task(_laco_motivos_perda())
    proximo_agendador = 0.0
    proximo_jornadas = 0.0
    try:
        while not _parar.is_set():
            agora = asyncio.get_running_loop().time()
            if agora >= proximo_agendador:
                proximo_agendador = agora + AGENDADOR_INTERVALO
                try:
                    await _promover_agendadas()
                except Exception:  # noqa: BLE001
                    logger.exception("falha na passada do agendador")
                # A rede da campanha presa em 'sending': ver
                # `fila.fechar_campanhas_drenadas`. No ritmo do agendador —
                # é conserto de exceção, não precisa de pressa.
                try:
                    async with sessao(role="service_role") as conn:
                        await fila.fechar_campanhas_drenadas(conn)
                except Exception:  # noqa: BLE001
                    logger.exception("falha na varredura de campanhas drenadas")
                # Agendamento: rascunho abandonado vira lead comum; reunião
                # que passou sai dos índices únicos (`realizada`).
                try:
                    from app.agendamento import execucao
                    r = await execucao.varrer(datetime.now(timezone.utc))
                    if any(r.values()):
                        logger.info("[agendamento] varredura: %s", r)
                except Exception:  # noqa: BLE001
                    logger.exception("falha na varredura do agendamento")
            if agora >= proximo_jornadas:
                proximo_jornadas = agora + JORNADAS_INTERVALO
                try:
                    r = await _rodar_jornadas()
                    if any(r.values()):
                        logger.info("jornadas: %s", r)
                except Exception:  # noqa: BLE001
                    logger.exception("falha na passada das jornadas")
            try:
                tratadas = await _tick()
            except Exception:  # noqa: BLE001 — o laço não morre por uma passada
                logger.exception("falha na passada do worker")
                tratadas = 0
            # Fila vazia espera o intervalo; fila cheia volta na hora.
            espera = 0 if tratadas else settings.WORKER_INTERVALO_SEGUNDOS
            try:
                await asyncio.wait_for(_parar.wait(), timeout=espera or 0.01)
            except asyncio.TimeoutError:
                pass
    finally:
        # O laço de entregas escuta o MESMO `_parar` — setá-lo de novo aqui é
        # inofensivo (idempotente) e cobre o caso raro do laço principal
        # sair por outro motivo que não o sinal de parada.
        _parar.set()
        for tarefa in (tarefa_entregas, tarefa_saidas, tarefa_agendamentos,
                       tarefa_avisos, tarefa_ads, tarefa_motivos):
            try:
                await asyncio.wait_for(tarefa, timeout=30)
            except asyncio.TimeoutError:
                tarefa.cancel()
        await close_db()
        logger.info("worker encerrado")


def _pedir_parada(*_):
    _parar.set()


if __name__ == "__main__":
    for s in (signal.SIGINT, signal.SIGTERM):
        signal.signal(s, _pedir_parada)
    asyncio.run(principal())
