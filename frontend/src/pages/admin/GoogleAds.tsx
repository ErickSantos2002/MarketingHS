// Google Ads (só leitura): quanto se gastou, quantos leads, reuniões e vendas
// isso trouxe, e onde o dinheiro vai sem retorno. Tudo calculado no servidor
// (GET /ads/resumo e /ads/desperdicio); aqui só se mostra.
//
// ⚠️ Integração desligada ou importação falha/velha NUNCA aparece como zero
// calado: a faixa de `mensagemEstado` vem acima de tudo. Painel zerado parece
// mês fraco e ninguém investiga.
import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertTriangle, Info, Loader2, RefreshCw } from 'lucide-react';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group';
import {
  Table, TableBody, TableCell, TableFooter, TableHead, TableHeader, TableRow,
} from '@/components/ui/table';
import { usePodeEditar } from '@/hooks/useAuth';
import { ErroApi } from '@/lib/api';
import { formatarDia, periodoDosUltimos } from '@/lib/numeros';
import {
  type LinhaAds, type ResultadoImportacaoAds,
  buscarDesperdicio, buscarResumo, formatarReais, importarAgora, mensagemEstado,
} from '@/lib/googleAds';

const PERIODOS = [7, 30, 90, 365] as const;

const num = (n: number | undefined | null) => (n ?? 0).toLocaleString('pt-BR');

function mensagem(e: unknown): string {
  if (e instanceof Error && e.message) return e.message;
  return 'erro desconhecido';
}

/** A importação responde 200 mesmo quando falha: o status diz o que houve. */
export function avisarImportacao(r: ResultadoImportacaoAds) {
  if (r.status === 'ok') {
    toast.success('Importação concluída', { description: `${num(r.linhas)} linhas importadas.` });
  } else if (r.status === 'desligado') {
    toast.warning('Google Ads não configurado', { description: 'Nada foi importado.' });
  } else {
    toast.error('A importação falhou', { description: r.erro ?? `Status: ${r.status}` });
  }
}

function Numero({ rotulo, valor, detalhe }: { rotulo: string; valor: string; detalhe?: string }) {
  return (
    <Card className="border-border/40">
      <CardContent className="p-4">
        <p className="text-xs text-muted-foreground">{rotulo}</p>
        <p className="mt-1 text-xl font-semibold tabular-nums text-conteudo-heading">{valor}</p>
        {detalhe && <p className="mt-0.5 text-xs text-muted-foreground">{detalhe}</p>}
      </CardContent>
    </Card>
  );
}

function Carregando() {
  return (
    <div className="flex items-center justify-center py-10">
      <Loader2 className="h-5 w-5 animate-spin text-muted-foreground" />
    </div>
  );
}

function Erro({ texto }: { texto: string }) {
  return (
    <div className="flex items-start gap-2 p-3 rounded-lg bg-[--tint-danger] border border-danger/30">
      <AlertTriangle className="h-4 w-4 text-[--on-tint-danger] flex-shrink-0 mt-0.5" />
      <p className="text-xs text-[--on-tint-danger]">{texto}</p>
    </div>
  );
}

const celula = 'py-2 text-xs text-right tabular-nums whitespace-nowrap';
const cabeca = 'text-xs h-9 text-right whitespace-nowrap';

function LinhaCampanha({ l, rotulo, destaque }: { l: LinhaAds; rotulo?: string; destaque?: boolean }) {
  return (
    <TableRow className={destaque ? 'bg-muted/20 hover:bg-muted/20' : undefined}>
      <TableCell className="py-2 text-xs font-medium min-w-[12rem]">
        {rotulo ?? l.nome}
        {destaque && (
          <span className="block font-normal text-muted-foreground">
            Lead pago do Google sem campanha casada
          </span>
        )}
      </TableCell>
      <TableCell className={celula}>{formatarReais(l.gasto)}</TableCell>
      <TableCell className={celula}>{num(l.cliques)}</TableCell>
      <TableCell className={celula}>{num(l.conversoes_google)}</TableCell>
      <TableCell className={celula}>{num(l.leads)}</TableCell>
      <TableCell className={celula}>{num(l.reunioes)}</TableCell>
      <TableCell className={celula}>{num(l.vendas)}</TableCell>
      <TableCell className={celula}>{formatarReais(l.custo_por_lead)}</TableCell>
      <TableCell className={celula}>{formatarReais(l.custo_por_reuniao)}</TableCell>
      <TableCell className={celula}>{formatarReais(l.custo_por_venda)}</TableCell>
    </TableRow>
  );
}

export default function GoogleAds() {
  const podeEditar = usePodeEditar();
  const queryClient = useQueryClient();
  const [dias, setDias] = useState<number>(30);
  const { de, ate } = periodoDosUltimos(dias);

  const resumo = useQuery({
    queryKey: ['ads-resumo', de, ate],
    queryFn: () => buscarResumo(de, ate),
    retry: false,
  });
  const desperdicio = useQuery({
    queryKey: ['ads-desperdicio', de, ate],
    queryFn: () => buscarDesperdicio(de, ate),
    retry: false,
  });

  const importar = useMutation({
    mutationFn: importarAgora,
    onSuccess: (r) => {
      avisarImportacao(r);
      queryClient.invalidateQueries({ queryKey: ['ads-resumo'] });
      queryClient.invalidateQueries({ queryKey: ['ads-desperdicio'] });
      queryClient.invalidateQueries({ queryKey: ['ads-estado'] });
    },
    onError: (e) => {
      toast.error('Não foi possível importar', {
        description: e instanceof ErroApi ? e.message : mensagem(e),
      });
    },
  });

  const dados = resumo.data;
  const aviso = dados ? mensagemEstado(dados.estado) : null;
  const total = dados?.total;
  const semCampanha = dados?.sem_campanha;

  return (
    <div className="space-y-6">
      {aviso && (
        <div role="alert" className="flex items-start gap-3 rounded-lg border border-warning/40 bg-[--tint-warning] px-4 py-3 text-[--on-tint-warning]">
          <AlertTriangle className="h-5 w-5 shrink-0 text-warning" />
          <div className="space-y-0.5">
            <p className="text-sm font-semibold">{aviso}</p>
            <p className="text-xs">
              Os números abaixo são os que já estão no banco e podem estar incompletos ou desatualizados.
            </p>
          </div>
        </div>
      )}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-xs text-muted-foreground">
            {formatarDia(dados?.de ?? de)} a {formatarDia(dados?.ate ?? ate)}
          </p>
          <p className="text-xs text-muted-foreground">
            Período por coorte: leads que entraram no período e o que viraram até hoje.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <ToggleGroup type="single" variant="outline" size="sm" value={String(dias)}
            onValueChange={v => v && setDias(Number(v))} aria-label="Período">
            {PERIODOS.map(p => (
              <ToggleGroupItem key={p} value={String(p)} className="h-9">{p} dias</ToggleGroupItem>
            ))}
          </ToggleGroup>
          {podeEditar && (
            <Button size="sm" variant="outline" className="h-9 gap-1.5"
              onClick={() => importar.mutate()} disabled={importar.isPending}>
              {importar.isPending
                ? <Loader2 className="h-3.5 w-3.5 animate-spin" />
                : <RefreshCw className="h-3.5 w-3.5" />}
              {importar.isPending ? 'Importando…' : 'Importar agora'}
            </Button>
          )}
        </div>
      </div>

      {resumo.isLoading ? <Carregando /> : resumo.error ? (
        <Erro texto={`Não foi possível carregar o resumo do Google Ads (${mensagem(resumo.error)}).`} />
      ) : total && (
        <>
          <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
            <Numero rotulo="Gasto" valor={formatarReais(total.gasto)} detalhe={`${num(total.cliques)} cliques`} />
            <Numero rotulo="Leads" valor={num(total.leads)} />
            <Numero rotulo="Reuniões" valor={num(total.reunioes)} detalhe={`${formatarReais(total.custo_por_reuniao)} por reunião`} />
            <Numero rotulo="Vendas" valor={num(total.vendas)} />
            <Numero rotulo="Custo por lead" valor={formatarReais(total.custo_por_lead)} />
            <Numero rotulo="Custo por venda" valor={formatarReais(total.custo_por_venda)} />
          </div>

          <Card className="border-border/40">
            <CardHeader className="pb-3">
              <CardTitle className="text-base">Por campanha</CardTitle>
              <CardDescription className="text-xs">
                Gasto, cliques e conversões vêm do Google; leads, reuniões e vendas vêm do MarketingHS.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="border border-border/40 rounded-lg overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow className="hover:bg-transparent">
                      <TableHead className="text-xs h-9">Campanha</TableHead>
                      <TableHead className={cabeca}>Gasto</TableHead>
                      <TableHead className={cabeca}>Cliques</TableHead>
                      <TableHead className={cabeca}>Conv. Google</TableHead>
                      <TableHead className={cabeca}>Leads</TableHead>
                      <TableHead className={cabeca}>Reuniões</TableHead>
                      <TableHead className={cabeca}>Vendas</TableHead>
                      <TableHead className={cabeca}>Custo/lead</TableHead>
                      <TableHead className={cabeca}>Custo/reunião</TableHead>
                      <TableHead className={cabeca}>Custo/venda</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {dados.campanhas.length === 0 && (
                      <TableRow className="hover:bg-transparent">
                        <TableCell colSpan={10} className="py-6 text-center text-xs text-muted-foreground">
                          Nenhuma campanha com gasto no período
                        </TableCell>
                      </TableRow>
                    )}
                    {dados.campanhas.map(l => <LinhaCampanha key={l.campaign_id ?? l.nome} l={l} />)}
                    {/* Sempre visível: lead pago que o Google não devolveu
                        (campanha fora da janela, utm vazio) conta aqui e não some. */}
                    {semCampanha && <LinhaCampanha l={semCampanha} rotulo="Sem campanha" destaque />}
                  </TableBody>
                  <TableFooter>
                    <LinhaCampanha l={total} rotulo="Total" />
                  </TableFooter>
                </Table>
              </div>
            </CardContent>
          </Card>
        </>
      )}

      <Card className="border-border/40">
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Onde o dinheiro vai sem retorno</CardTitle>
          <CardDescription className="text-xs">
            Campanhas com gasto e nenhum lead no período, e os 20 termos de busca com mais gasto e zero conversão do Google.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-start gap-2 rounded-md border border-info/30 bg-[--tint-info] px-3 py-2 text-xs text-[--on-tint-info]">
            <Info className="h-3.5 w-3.5 shrink-0 mt-0.5" />
            <span>
              A conversão do Google hoje está subcontada (formulários da agência mal configurados); por isso os termos usam só os números do Google.
            </span>
          </div>

          {desperdicio.isLoading ? <Carregando /> : desperdicio.error ? (
            <Erro texto={`Não foi possível carregar o desperdício (${mensagem(desperdicio.error)}).`} />
          ) : desperdicio.data && (
            <>
              <div className="space-y-2">
                <h3 className="text-sm font-semibold">Campanhas sem lead</h3>
                <div className="border border-border/40 rounded-lg overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow className="hover:bg-transparent">
                        <TableHead className="text-xs h-9">Campanha</TableHead>
                        <TableHead className={cabeca}>Gasto</TableHead>
                        <TableHead className={cabeca}>Cliques</TableHead>
                        <TableHead className={cabeca}>Conv. Google</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {desperdicio.data.campanhas.length === 0 ? (
                        <TableRow className="hover:bg-transparent">
                          <TableCell colSpan={4} className="py-6 text-center text-xs text-muted-foreground">
                            Nenhuma campanha com gasto e sem lead no período
                          </TableCell>
                        </TableRow>
                      ) : desperdicio.data.campanhas.map(c => (
                        <TableRow key={c.campaign_id ?? c.nome}>
                          <TableCell className="py-2 text-xs font-medium whitespace-nowrap">{c.nome}</TableCell>
                          <TableCell className={celula}>{formatarReais(c.gasto)}</TableCell>
                          <TableCell className={celula}>{num(c.cliques)}</TableCell>
                          <TableCell className={celula}>{num(c.conversoes_google)}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
              </div>

              <div className="space-y-2">
                <h3 className="text-sm font-semibold">Termos de busca com gasto e zero conversão</h3>
                <div className="border border-border/40 rounded-lg overflow-x-auto">
                  <Table>
                    <TableHeader>
                      <TableRow className="hover:bg-transparent">
                        <TableHead className="text-xs h-9">Termo</TableHead>
                        <TableHead className="text-xs h-9 whitespace-nowrap">Palavra-chave</TableHead>
                        <TableHead className="text-xs h-9">Campanha</TableHead>
                        <TableHead className={cabeca}>Gasto</TableHead>
                        <TableHead className={cabeca}>Cliques</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {desperdicio.data.termos.length === 0 ? (
                        <TableRow className="hover:bg-transparent">
                          <TableCell colSpan={5} className="py-6 text-center text-xs text-muted-foreground">
                            Nenhum termo com gasto e sem conversão no período
                          </TableCell>
                        </TableRow>
                      ) : desperdicio.data.termos.map((t, i) => (
                        <TableRow key={`${t.campaign_id}:${t.termo}:${t.palavra}:${i}`}>
                          <TableCell className="py-2 text-xs font-medium whitespace-nowrap">{t.termo}</TableCell>
                          <TableCell className="py-2 text-xs text-muted-foreground whitespace-nowrap">{t.palavra || '—'}</TableCell>
                          <TableCell className="py-2 text-xs text-muted-foreground whitespace-nowrap">{t.nome}</TableCell>
                          <TableCell className={celula}>{formatarReais(t.gasto)}</TableCell>
                          <TableCell className={celula}>{num(t.cliques)}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
