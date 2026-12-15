import { useState, type ReactNode } from 'react';
import { useQuery } from '@tanstack/react-query';
import { ChevronDown, Info } from 'lucide-react';
import { Skeleton } from '@/components/ui/skeleton';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible';
import { comoChegou, type ComoChegouConversao, type UtmsComoChegou } from '@/lib/leitura';
import { formatarDuracao, formatarQuando } from './comoChegouFormato';

/** URL sem o protocolo: "healthsafety.com.br/bafometros". */
const semProtocolo = (url: string) => url.replace(/^https?:\/\//i, '').replace(/\/$/, '') || url;

const UTM_ROTULO: [keyof UtmsComoChegou, string][] = [
  ['utm_source', 'Source'],
  ['utm_medium', 'Medium'],
  ['utm_campaign', 'Campaign'],
  ['utm_term', 'Term'],
  ['utm_content', 'Content'],
];

/** "Como chegou": a conversão mais recente em detalhe (frase, entrada, caminho,
 *  tempo até converter), as anteriores e os detalhes técnicos recolhidos. */
export function ComoChegou({ leadId }: { leadId: string }) {
  const { data, isLoading, error } = useQuery({
    queryKey: ['ficha-como-chegou', leadId],
    queryFn: () => comoChegou(leadId),
    retry: false,
  });

  if (isLoading) {
    return (
      <div className="space-y-2">
        <Skeleton className="h-5 w-3/4" />
        <Skeleton className="h-4 w-1/2" />
        <Skeleton className="h-16 w-full" />
      </div>
    );
  }
  if (error) {
    return <p className="text-xs text-muted-foreground">Não foi possível carregar como o contato chegou.</p>;
  }
  if (!data || !data.conversao) {
    return <p className="text-xs text-muted-foreground">Sem conversão registrada.</p>;
  }

  const c = data.conversao;
  return (
    <div className="space-y-3">
      <div className="p-4 rounded-lg bg-muted/30 border border-border/30 space-y-2">
        <p className="text-sm font-semibold text-foreground break-words">{c.frase}</p>
        <ResumoDaVisita c={c} />
        {c.sem_trilha && (
          <p className="flex items-start gap-1.5 text-xs text-muted-foreground">
            <Info className="h-3.5 w-3.5 mt-0.5 flex-shrink-0" />
            <span>Página sem o rastreio do MarketingHS — só a origem do clique é conhecida.</span>
          </p>
        )}
      </div>

      {!c.sem_trilha && c.caminho.length > 0 && <Caminho c={c} />}

      {data.anteriores.length > 0 && (
        <Recolhido titulo={`Ver conversões anteriores (${data.anteriores.length})`}>
          <ul className="space-y-1.5">
            {data.anteriores.map((a, i) => (
              <li key={`${a.quando}-${i}`} className="text-xs">
                <span className="text-muted-foreground tabular-nums">{formatarQuando(a.quando)}</span>
                {' · '}
                <span className="text-foreground break-words">{a.frase}</span>
                {a.formulario && (
                  <span className="text-muted-foreground break-all"> · {a.formulario}</span>
                )}
              </li>
            ))}
          </ul>
        </Recolhido>
      )}

      <Recolhido titulo="Ver detalhes técnicos">
        <DetalhesTecnicos c={c} />
      </Recolhido>
    </div>
  );
}

function ResumoDaVisita({ c }: { c: ComoChegouConversao }) {
  const partes: ReactNode[] = [];
  if (c.entrada?.url) {
    partes.push(
      <span key="entrada">
        Entrou em <span className="text-foreground break-all">{semProtocolo(c.entrada.url)}</span>
      </span>,
    );
  }
  const convertidoEm = c.formulario || (c.pagina_conversao ? semProtocolo(c.pagina_conversao) : null);
  if (convertidoEm) {
    partes.push(
      <span key="conversao">
        {partes.length ? 'converteu em ' : 'Converteu em '}
        <span className="text-foreground break-all">{convertidoEm}</span>
      </span>,
    );
  }
  if (c.segundos_ate_converter !== null && c.segundos_ate_converter >= 0) {
    partes.push(<span key="duracao">{formatarDuracao(c.segundos_ate_converter)}</span>);
  }
  partes.push(<span key="quando" className="tabular-nums">{formatarQuando(c.quando)}</span>);

  return (
    <p className="text-xs text-muted-foreground">
      {partes.map((p, i) => (
        <span key={i}>
          {i > 0 && ' · '}
          {p}
        </span>
      ))}
    </p>
  );
}

function Caminho({ c }: { c: ComoChegouConversao }) {
  return (
    <div className="space-y-1.5">
      <p className="text-xs font-medium text-muted-foreground uppercase tracking-wide">
        Caminho até o formulário
      </p>
      <ol className="space-y-1 border-l border-border/50 pl-3">
        {c.paginas_omitidas > 0 && (
          <li className="text-xs text-muted-foreground">
            +{c.paginas_omitidas} {c.paginas_omitidas === 1 ? 'página anterior' : 'páginas anteriores'}
          </li>
        )}
        {c.caminho.map((v, i) => (
          <li key={`${v.quando}-${i}`} className="flex gap-2 text-xs">
            <span className="text-muted-foreground tabular-nums flex-shrink-0">{formatarQuando(v.quando)}</span>
            <span className="text-foreground min-w-0 break-words" title={v.path}>
              {v.titulo || <span className="break-all">{v.path}</span>}
            </span>
          </li>
        ))}
      </ol>
    </div>
  );
}

function Recolhido({ titulo, children }: { titulo: string; children: ReactNode }) {
  const [aberto, setAberto] = useState(false);
  return (
    <Collapsible open={aberto} onOpenChange={setAberto}>
      <CollapsibleTrigger className="flex items-center gap-1 text-xs font-medium text-primary hover:underline rounded-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">
        <ChevronDown className={`h-3.5 w-3.5 transition-transform ${aberto ? 'rotate-180' : ''}`} />
        {titulo}
      </CollapsibleTrigger>
      <CollapsibleContent className="pt-2">{children}</CollapsibleContent>
    </Collapsible>
  );
}

function Utms({ titulo, utms }: { titulo: string; utms: UtmsComoChegou }) {
  const preenchidas = UTM_ROTULO.filter(([k]) => utms[k]);
  return (
    <div className="space-y-0.5">
      <p className="text-xs font-medium text-foreground">{titulo}</p>
      {preenchidas.length === 0 ? (
        <p className="text-xs text-muted-foreground">Nenhuma</p>
      ) : (
        <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-xs">
          {preenchidas.map(([k, rotulo]) => (
            <div key={k} className="contents">
              <dt className="text-muted-foreground">{rotulo}</dt>
              <dd className="text-foreground break-all">{utms[k]}</dd>
            </div>
          ))}
        </dl>
      )}
    </div>
  );
}

function DetalhesTecnicos({ c }: { c: ComoChegouConversao }) {
  const t = c.tecnico;
  return (
    <div className="p-3 rounded-lg bg-muted/20 border border-border/20 space-y-3">
      <Utms titulo="UTMs da conversão" utms={t.utm_conversao} />
      <Utms titulo="UTMs do primeiro toque do contato" utms={t.utm_lead} />
      <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-xs">
        <dt className="text-muted-foreground">Referrer</dt>
        <dd className="text-foreground break-all">{t.referrer || '—'}</dd>
        <dt className="text-muted-foreground">Tinha gclid</dt>
        <dd className="text-foreground">{t.tinha_gclid ? 'sim' : 'não'}</dd>
        <dt className="text-muted-foreground">form_id</dt>
        <dd className="text-foreground break-all">{t.form_id || '—'}</dd>
      </dl>
    </div>
  );
}
