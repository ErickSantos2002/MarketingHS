// Rótulo do status para exibir. Arquivo puro (sem JSX nem `@/`) para o node
// testar: node --test scripts/status-motivo.test.mjs

const STATUS_PERDIDO = 'Negócio perdido';

/** "Negócio perdido · <motivo>" só quando perdido e com motivo; senão o status. */
export function rotuloDoStatus(
  status: string | null | undefined,
  motivo?: string | null,
): string {
  const s = status || 'Lead';
  const m = (motivo ?? '').trim();
  return s === STATUS_PERDIDO && m ? `${s} · ${m}` : s;
}
