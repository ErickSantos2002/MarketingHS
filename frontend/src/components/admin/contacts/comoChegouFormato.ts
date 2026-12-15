// "Como chegou" — funções puras de formato. Fica separado de `ComoChegou.tsx`
// porque o teste em node (`scripts/como-chegou.test.mjs`) não resolve o alias
// `@/` (mesmo padrão de `lib/googleAdsPuro.ts`).

const MINUTO = 60;
const HORA = 60 * MINUTO;
const DIA = 24 * HORA;

/** Tempo da primeira visita até a conversão: "42 min", "2 h 5 min", "3 dias". */
export function formatarDuracao(segundos: number | null | undefined): string {
  if (segundos === null || segundos === undefined || !Number.isFinite(segundos) || segundos < 0) {
    return "—";
  }
  if (segundos < MINUTO) return "menos de 1 min";
  if (segundos < HORA) return `${Math.floor(segundos / MINUTO)} min`;
  if (segundos < DIA) {
    const h = Math.floor(segundos / HORA);
    const min = Math.floor((segundos % HORA) / MINUTO);
    return min ? `${h} h ${min} min` : `${h} h`;
  }
  const dias = Math.floor(segundos / DIA);
  return dias === 1 ? "1 dia" : `${dias} dias`;
}

const FORMATO_QUANDO = new Intl.DateTimeFormat("pt-BR", {
  timeZone: "America/Sao_Paulo",
  day: "2-digit",
  month: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
});

/** "15/12 12:30", sempre no horário de Brasília. */
export function formatarQuando(iso: string | null | undefined): string {
  if (!iso) return "—";
  const data = new Date(iso);
  if (Number.isNaN(data.getTime())) return "—";
  return FORMATO_QUANDO.format(data).replace(",", "");
}
