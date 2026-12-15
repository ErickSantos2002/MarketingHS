// Rótulo do status com o motivo da perda ao lado de "Negócio perdido".
//
//   node --test scripts/status-motivo.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";

const { rotuloDoStatus } = await import(
  "../src/components/admin/contacts/statusRotulo.ts"
);

test("perdido com motivo: motivo ao lado", () => {
  assert.equal(rotuloDoStatus("Negócio perdido", "Lead fora do ICP"),
    "Negócio perdido · Lead fora do ICP");
});

test("perdido sem motivo (null, vazio, só espaços): só o status", () => {
  assert.equal(rotuloDoStatus("Negócio perdido", null), "Negócio perdido");
  assert.equal(rotuloDoStatus("Negócio perdido", undefined), "Negócio perdido");
  assert.equal(rotuloDoStatus("Negócio perdido", ""), "Negócio perdido");
  assert.equal(rotuloDoStatus("Negócio perdido", "   "), "Negócio perdido");
});

test("outro status com motivo (contato reaberto): o status sozinho", () => {
  assert.equal(rotuloDoStatus("Lead", "Sem interesse"), "Lead");
  assert.equal(rotuloDoStatus("SQL - Em negociação", "Sem interesse"), "SQL - Em negociação");
});

test("status vazio vira Lead", () => {
  assert.equal(rotuloDoStatus(null, "x"), "Lead");
  assert.equal(rotuloDoStatus(undefined, null), "Lead");
});

test("motivo é aparado", () => {
  assert.equal(rotuloDoStatus("Negócio perdido", "  Sem timing  "),
    "Negócio perdido · Sem timing");
});
