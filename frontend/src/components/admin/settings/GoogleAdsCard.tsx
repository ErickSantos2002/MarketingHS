import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { AlertTriangle, Loader2, PlugZap, RefreshCw } from 'lucide-react';
import { toast } from 'sonner';
import { ErroApi } from '@/lib/api';
import { usePodeEditar } from '@/hooks/useAuth';
import { buscarEstado, importarAgora, mensagemEstado, testarConexao } from '@/lib/googleAds';
import { avisarImportacao } from '@/pages/admin/GoogleAds';

// Google Ads (só leitura). Sem campo de segredo: as credenciais entram por
// script do Erick, direto em `integration_secrets`. O card só mostra o estado
// e oferece "Testar conexão" e "Importar agora" ao admin.

/** `3953469770` → `395-346-9770`, o formato que o Google mostra. */
function formatarCustomerId(id: string): string {
  return /^\d{10}$/.test(id) ? `${id.slice(0, 3)}-${id.slice(3, 6)}-${id.slice(6)}` : id;
}

const FORMATO_QUANDO = new Intl.DateTimeFormat('pt-BR', {
  timeZone: 'America/Sao_Paulo', dateStyle: 'short', timeStyle: 'short',
});

const ROTULO_STATUS: Record<string, string> = {
  ok: 'ok', falhou: 'falhou', rodando: 'rodando',
};

function erroDe(e: unknown): string | undefined {
  if (e instanceof ErroApi) return e.message;
  if (e instanceof Error) return e.message;
  return undefined;
}

export default function GoogleAdsCard() {
  const podeEditar = usePodeEditar();
  const queryClient = useQueryClient();
  const estado = useQuery({ queryKey: ['ads-estado'], queryFn: buscarEstado, retry: false });

  const atualizar = () => {
    queryClient.invalidateQueries({ queryKey: ['ads-estado'] });
    queryClient.invalidateQueries({ queryKey: ['ads-resumo'] });
    queryClient.invalidateQueries({ queryKey: ['ads-desperdicio'] });
  };

  const testar = useMutation({
    mutationFn: testarConexao,
    onSuccess: (r) => {
      if (r.ok) {
        toast.success('Conexão com o Google Ads ok', {
          description: `${r.campanhas.toLocaleString('pt-BR')} campanhas na conta.`,
        });
      } else {
        toast.error('O teste não passou', { description: r.erro ?? 'Erro desconhecido' });
      }
    },
    onError: (e) => toast.error('O teste não passou', { description: erroDe(e) }),
  });

  const importar = useMutation({
    mutationFn: importarAgora,
    onSuccess: (r) => {
      avisarImportacao(r);
      atualizar();
    },
    onError: (e) => {
      toast.error('Não foi possível importar', { description: erroDe(e) });
      atualizar();
    },
  });

  const e = estado.data;
  const ultima = e?.ultima ?? null;
  const aviso = e ? mensagemEstado(e) : null;
  const ocupado = testar.isPending || importar.isPending;

  return (
    <Card className="border-border/40">
      <CardHeader className="flex flex-row items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-md flex items-center justify-center bg-[--color-info-700] text-[--color-white] font-bold text-sm">
            G
          </div>
          <div>
            <CardTitle className="text-base">Google Ads</CardTitle>
            <CardDescription className="text-xs">Gasto, cliques e termos de busca (só leitura)</CardDescription>
          </div>
        </div>
        {e && (
          <Badge variant={e.configurado ? 'success' : 'secondary'}>
            {e.configurado ? 'Configurado' : 'Não configurado'}
          </Badge>
        )}
      </CardHeader>
      <CardContent className="space-y-4">
        <p className="text-xs text-muted-foreground leading-relaxed">
          A importação roda uma vez por dia e reescreve os últimos 30 dias. O
          MarketingHS só lê a conta: não cria, não pausa e não altera nada no
          Google. As credenciais não são editadas por esta tela.
        </p>

        {estado.isLoading ? (
          <div className="flex items-center gap-2 text-xs text-muted-foreground py-4">
            <Loader2 className="h-3.5 w-3.5 animate-spin" /> Carregando…
          </div>
        ) : estado.error ? (
          <div className="flex items-start gap-2 p-3 rounded-lg bg-[--tint-danger] border border-danger/30">
            <AlertTriangle className="h-4 w-4 text-[--on-tint-danger] flex-shrink-0 mt-0.5" />
            <p className="text-xs text-[--on-tint-danger]">
              Não foi possível ler o estado do Google Ads ({erroDe(estado.error) ?? 'erro desconhecido'}).
            </p>
          </div>
        ) : e && (
          <>
            {aviso && (
              <div className="flex gap-2 rounded-md border border-warning/30 bg-[--tint-warning] px-3 py-2 text-xs text-[--on-tint-warning]">
                <AlertTriangle className="h-3.5 w-3.5 shrink-0 mt-0.5 text-warning" />
                <span>{aviso}</span>
              </div>
            )}
            <dl className="grid grid-cols-1 gap-x-6 gap-y-2 text-xs sm:grid-cols-[auto_1fr]">
              <dt className="text-muted-foreground">Configurado</dt>
              <dd>{e.configurado ? 'Sim' : 'Não'}</dd>
              <dt className="text-muted-foreground">Customer ID</dt>
              <dd className="font-mono">{e.customer_id ? formatarCustomerId(e.customer_id) : '—'}</dd>
              <dt className="text-muted-foreground">Última importação</dt>
              <dd>
                {ultima ? (
                  <span className="flex flex-wrap items-center gap-2">
                    <Badge variant={ultima.status === 'ok' ? 'success' : ultima.status === 'falhou' ? 'destructive' : 'secondary'}>
                      {ROTULO_STATUS[ultima.status] ?? ultima.status}
                    </Badge>
                    <span>{ultima.fim ? FORMATO_QUANDO.format(new Date(ultima.fim)) : 'em andamento'}</span>
                    {ultima.linhas !== null && (
                      <span className="text-muted-foreground">· {ultima.linhas.toLocaleString('pt-BR')} linhas</span>
                    )}
                  </span>
                ) : 'Nenhuma'}
              </dd>
              {ultima?.erro && (
                <>
                  <dt className="text-muted-foreground">Erro</dt>
                  <dd className="text-[--on-tint-danger] break-words">{ultima.erro}</dd>
                </>
              )}
            </dl>
          </>
        )}

        {podeEditar && (
          <div className="flex flex-wrap items-center gap-2 pt-1">
            <Button
              size="sm"
              variant="outline"
              className="gap-1.5 h-7 text-xs"
              onClick={() => testar.mutate()}
              disabled={ocupado || estado.isLoading}
            >
              {testar.isPending ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <PlugZap className="h-3.5 w-3.5" />}
              {testar.isPending ? 'Testando…' : 'Testar conexão'}
            </Button>
            <Button
              size="sm"
              className="gap-1.5 h-7 text-xs"
              onClick={() => importar.mutate()}
              disabled={ocupado || estado.isLoading}
            >
              {importar.isPending ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <RefreshCw className="h-3.5 w-3.5" />}
              {importar.isPending ? 'Importando…' : 'Importar agora'}
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
