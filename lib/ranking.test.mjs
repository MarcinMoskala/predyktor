import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { czytaj, domyslny, sortowania, uloz, zapisz } from "./ranking.ts";

const m = (n, traf, ocz, reszta = {}) => ({
  score: n < 8 ? null : Math.round(traf - ocz), ci: [Math.round(traf - ocz) - 5, Math.round(traf - ocz) + 5], exact: [traf, ocz],
  hitRate: traf, expectedRate: ocz, n, predictions: n, unverifiable: 10, clarity: { score: 50, statements: n }, bold: 10, ...reszta,
});
const w = (name, total, domains = {}) => ({ id: name, name, total, domains });
const osoby = [
  w("Jan Żak", m(100, 80, 70), { usa: m(30, 60, 58) }),
  w("Ewa Adamska", m(200, 90, 86), { usa: m(50, 85, 75, { ci: [2, 18] }) }),
  w("Piotr Ćwik", m(50, 75, 71.3, { clarity: { score: null, statements: 0 } }), { usa: m(12, 99, 60) }),
  w("Ola Lis", m(60, 70, 71, { unverifiable: 0 })),
];
const kto = s => uloz(osoby, { ...domyslny, ...s }).lista.map(x => x.w.name.split(" ")[1]);

test("domyślnie od największej przewagi, liczonej przed zaokrągleniem", () => assert.deepEqual(kto({}), ["Żak", "Adamska", "Ćwik", "Lis"]));
test("kategoria używa miar z tej kategorii i ukrywa osoby poniżej progu", () => {
  assert.deepEqual(kto({ kategoria: "usa" }), ["Adamska", "Żak"]);
  assert.deepEqual(kto({ kategoria: "usa", min: 8 }), ["Ćwik", "Adamska", "Żak"]);
  assert.deepEqual(uloz(osoby, { ...domyslny, kategoria: "usa" }).zaMalo.map(x => x.w.name), ["Piotr Ćwik"]);
});
test("inne sortowania; brak danych na końcu", () => {
  assert.deepEqual(kto({ sort: "trafnosc" }), ["Adamska", "Żak", "Ćwik", "Lis"]);
  assert.deepEqual(kto({ sort: "liczba" }), ["Adamska", "Żak", "Lis", "Ćwik"]);
  assert.equal(kto({ sort: "sprawdzalnosc" })[0], "Lis");
  assert.equal(kto({ sort: "jasnosc" }).at(-1), "Ćwik");
  assert.deepEqual(kto({ sort: "nazwisko" }), ["Adamska", "Ćwik", "Lis", "Żak"]);
});
test("tylko pewna przewaga", () => {
  assert.deepEqual(kto({ kategoria: "usa", dodatnia: true }), ["Adamska"]);
  assert.equal(uloz(osoby, { ...domyslny, kategoria: "usa", dodatnia: true }).bezPrzewagi, 1);
});
test("adres strony: zapis i odczyt, nieznane wartości odrzucone", () => {
  const s = { kategoria: "usa", min: 50, sort: "jasnosc", dodatnia: true };
  assert.deepEqual(czytaj(new URLSearchParams(zapisz(s)), ["usa"]), s);
  assert.equal(zapisz(domyslny), "");
  assert.deepEqual(czytaj(new URLSearchParams("kategoria=xyz&min=3&sort=toString"), ["usa"]), domyslny);
});
test("prawdziwe dane mają w każdej dziedzinie wszystko, czego używa ranking", () => {
  const { analysts } = JSON.parse(readFileSync(new URL("./dane/predyktor.json", import.meta.url), "utf8"));
  for (const a of analysts) for (const d of a.metrics.profile.domains) {
    assert.ok(d.clarity && d.bold, `${a.id}/${d.key}`);
    if (d.n) assert.equal(Math.abs(d.exact[0] - d.exact[1] - d.score) <= 0.61, true, `${a.id}/${d.key}`);
  }
  assert.ok(Object.keys(sortowania).length > 1);
});
