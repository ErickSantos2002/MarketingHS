// Google Ads (só leitura) — tipos e funções puras. Fica separado de
// `googleAds.ts` porque o teste em node não resolve o alias `@/` do cliente de
// API (mesmo padrão de `destino.ts`).
//
// Os tipos espelham `backend/app/routers/ads.py` e `backend/app/ads/painel.py`.
// Dinheiro chega em reais (float), não em micros.

export interface LinhaAds {
  campaign_id: string | null;
  nome: string;
  gasto: number;
  cliques: number;
  conversoes_google: number;
  leads: number;
  reunioes: number;
  vendas: number;
  // null quando a quantidade é zero ou o gasto é zero (a tela mostra "—").
  custo_por_lead: number | null;
  custo_por_reuniao: number | null;
  custo_por_venda: number | null;
}

export interface UltimaImportacaoAds {
  status: 'ok' | 'falhou' | 'rodando' | string;
  fim: string | null; // ISO
  erro: string | null;
  linhas: number | null;
  de: string | null;
  ate: string | null;
}

export interface EstadoAds {
  configurado: boolean;
  customer_id: string | null; // só dígitos, sem hífen
  ultima: UltimaImportacaoAds | null;
  atrasado: boolean;
  // fim (ISO) da última importação `ok`; null se nunca houve. A `ultima` pode
  // ser uma `rodando` ou `falhou` mais recente.
  ultima_ok_fim: string | null;
}

export interface ResumoAds {
  total: LinhaAds;
  campanhas: LinhaAds[];
  sem_campanha: LinhaAds;
  de: string;
  ate: string;
  estado: EstadoAds;
}

export interface TermoDesperdicioAds {
  termo: string;
  palavra: string;
  campaign_id: string;
  nome: string;
  gasto: number;
  cliques: number;
  conversoes_google: number;
}

export interface DesperdicioAds {
  campanhas: LinhaAds[];
  termos: TermoDesperdicioAds[];
  de: string;
  ate: string;
}

export interface ResultadoImportacaoAds {
  status: string;
  linhas: number;
  de: string | null;
  ate: string | null;
  erro: string | null;
}

export interface ResultadoTesteAds {
  ok: boolean;
  erro: string | null;
  campanhas: number;
}

const FORMATO_REAIS = new Intl.NumberFormat('pt-BR', {
  style: 'currency', currency: 'BRL',
});

/** `null` → "—"; `1040.69` → "R$ 1.040,69". O Intl põe espaço sem quebra
 * depois do "R$"; troca por espaço normal. */
export function formatarReais(v: number | null): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '—';
  return FORMATO_REAIS.format(v).replace(/[  ]/g, ' ');
}

const FORMATO_DATA_HORA = new Intl.DateTimeFormat('pt-BR', {
  timeZone: 'America/Sao_Paulo', day: '2-digit', month: '2-digit',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
});

function dataHora(iso: string): string {
  const p = Object.fromEntries(
    FORMATO_DATA_HORA.formatToParts(new Date(iso)).map((x) => [x.type, x.value]));
  return `${p.day}/${p.month} ${p.hour}:${p.minute}`;
}

/** O aviso que a tela mostra, ou `null` se está tudo bem. Prioridade quando
 * vários valem: não configurado > falhou > atrasado. */
export function mensagemEstado(e: EstadoAds): string | null {
  if (!e.configurado) return 'Google Ads não configurado';
  if (e.ultima?.status === 'falhou') {
    return `Última importação falhou: ${e.ultima.erro ?? 'erro desconhecido'}`;
  }
  if (e.atrasado) {
    return e.ultima_ok_fim
      ? `Dados de mais de 2 dias — última importação em ${dataHora(e.ultima_ok_fim)}`
      : 'Dados de mais de 2 dias — nenhuma importação concluída';
  }
  return null;
}
