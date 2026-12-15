// Google Ads (só leitura): chamadas à API. Tipos e funções puras em
// `googleAdsPuro.ts` (testáveis em node).
import { toast } from 'sonner';
import { api } from '@/lib/api';
import type {
  DesperdicioAds, EstadoAds, ResultadoImportacaoAds, ResultadoTesteAds, ResumoAds,
} from '@/lib/googleAdsPuro';

export * from '@/lib/googleAdsPuro';

// `de`/`ate`: "AAAA-MM-DD" (inclusivos). Sem eles o servidor usa os últimos 30 dias.
function periodo(de?: string, ate?: string): string {
  const q = new URLSearchParams();
  if (de) q.set('de', de);
  if (ate) q.set('ate', ate);
  const s = q.toString();
  return s ? `?${s}` : '';
}

export const buscarResumo = (de?: string, ate?: string) =>
  api.get<ResumoAds>(`/ads/resumo${periodo(de, ate)}`);

export const buscarDesperdicio = (de?: string, ate?: string) =>
  api.get<DesperdicioAds>(`/ads/desperdicio${periodo(de, ate)}`);

export const buscarEstado = () => api.get<EstadoAds>('/ads/estado');

// Só admin. 409 (importação em andamento) sobe como ErroApi.
export const importarAgora = () => api.post<ResultadoImportacaoAds>('/ads/importar');

export const testarConexao = () => api.post<ResultadoTesteAds>('/ads/testar');

/** A importação responde 200 mesmo quando falha: o status diz o que houve. */
export function avisarImportacao(r: ResultadoImportacaoAds) {
  if (r.status === 'ok') {
    toast.success('Importação concluída', {
      description: `${(r.linhas ?? 0).toLocaleString('pt-BR')} linhas importadas.`,
    });
  } else if (r.status === 'desligado') {
    toast.warning('Google Ads não configurado', { description: 'Nada foi importado.' });
  } else {
    toast.error('A importação falhou', { description: r.erro ?? `Status: ${r.status}` });
  }
}
