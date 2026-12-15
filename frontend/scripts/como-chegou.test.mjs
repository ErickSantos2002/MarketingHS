// Funções puras do "como chegou" (duração até converter, hora em Brasília).
//
//   node --test scripts/como-chegou.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";

const { formatarDuracao, formatarQuando } = await import(
  "../src/components/admin/contacts/comoChegouFormato.ts"
);

test("formatarDuracao: sem dado vira traço", () => {
  assert.equal(formatarDuracao(null), "—");
  assert.equal(formatarDuracao(undefined), "—");
});

test("formatarDuracao: menos de um minuto", () => {
  assert.equal(formatarDuracao(0), "menos de 1 min");
  assert.equal(formatarDuracao(59), "menos de 1 min");
});

test("formatarDuracao: minutos arredondam para baixo", () => {
  assert.equal(formatarDuracao(90), "1 min");
  assert.equal(formatarDuracao(2520), "42 min");
});

test("formatarDuracao: horas, com os minutos se houver", () => {
  assert.equal(formatarDuracao(7200), "2 h");
  assert.equal(formatarDuracao(7500), "2 h 5 min");
});

test("formatarDuracao: dias", () => {
  assert.equal(formatarDuracao(86400), "1 dia");
  assert.equal(formatarDuracao(259200), "3 dias");
  assert.equal(formatarDuracao(259200 + 7200), "3 dias");
});

test("formatarDuracao: negativo (relógio torto) não inventa", () => {
  assert.equal(formatarDuracao(-5), "—");
});

test("formatarQuando: data e hora em Brasília, qualquer que seja o fuso da máquina", () => {
  assert.equal(formatarQuando("2026-12-15T15:30:00+00:00"), "15/12 12:30");
  assert.equal(formatarQuando(null), "—");
});
