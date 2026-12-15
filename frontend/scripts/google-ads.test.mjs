// Funções puras do Google Ads (formato em reais e faixa de aviso do estado).
//
//   node --test scripts/google-ads.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";

const { formatarReais, mensagemEstado } = await import("../src/lib/googleAdsPuro.ts");

test("formatarReais: null vira traço, valor vira R$ com espaço normal", () => {
  assert.equal(formatarReais(null), "—");
  assert.equal(formatarReais(1040.69), "R$ 1.040,69");
  assert.equal(formatarReais(0), "R$ 0,00");
  assert.equal(formatarReais(12.5), "R$ 12,50");
});

const base = { configurado: true, customer_id: "3953469770", atrasado: false,
  ultima_ok_fim: "2026-12-15T15:30:00+00:00",
  ultima: { status: "ok", fim: "2026-12-15T15:30:00+00:00", erro: null, linhas: 3, de: "2026-12-01", ate: "2026-12-14" } };

test("mensagemEstado: não configurado", () => {
  assert.equal(mensagemEstado({ ...base, configurado: false, customer_id: null, ultima: null }),
    "Google Ads não configurado");
});

test("mensagemEstado: ok e recente não avisa", () => {
  assert.equal(mensagemEstado(base), null);
});

test("mensagemEstado: atrasado mostra a última importação em Brasília", () => {
  // 15:30 UTC = 12:30 em Brasília, qualquer que seja o fuso da máquina
  assert.equal(mensagemEstado({ ...base, atrasado: true }),
    "Dados de mais de 2 dias — última importação em 15/12 12:30");
  // virada de dia: 02:10 UTC de 16/12 = 23:10 de 15/12 em Brasília
  assert.equal(mensagemEstado({ ...base, atrasado: true, ultima: { ...base.ultima, fim: "2026-12-16T02:10:00Z" }, ultima_ok_fim: "2026-12-16T02:10:00Z" }),
    "Dados de mais de 2 dias — última importação em 15/12 23:10");
});

test("mensagemEstado: atrasado sem nenhuma importação", () => {
  assert.equal(mensagemEstado({ ...base, atrasado: true, ultima: null, ultima_ok_fim: null }),
    "Dados de mais de 2 dias — nenhuma importação concluída");
});

test("mensagemEstado: falhou mostra o erro", () => {
  assert.equal(mensagemEstado({ ...base, ultima: { ...base.ultima, status: "falhou", erro: "token expirado" } }),
    "Última importação falhou: token expirado");
});

test("mensagemEstado: prioridade não configurado > falhou > atrasado", () => {
  const falhou = { ...base.ultima, status: "falhou", erro: "x" };
  assert.equal(mensagemEstado({ ...base, atrasado: true, ultima: falhou }), "Última importação falhou: x");
  assert.equal(mensagemEstado({ ...base, configurado: false, atrasado: true, ultima: falhou }),
    "Google Ads não configurado");
});

test("mensagemEstado: última rodando (sem fim) mostra a hora da ok antiga", () => {
  const rodando = { ...base.ultima, status: "rodando", fim: null };
  assert.equal(mensagemEstado({ ...base, atrasado: true, ultima: rodando }),
    "Dados de mais de 2 dias — última importação em 15/12 12:30");
});
