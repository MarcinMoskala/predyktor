import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { czytaj, domyslny, naCentylu, sortowania, uloz, zapisz, zKategoria, zOkresem } from "./ranking.ts";
import { licz, zakres } from "./okresy.ts";

const m = (n, traf, ocz, reszta = {}) => ({
  score: n < 8 ? null : Math.round(traf - ocz), ci: [Math.round(traf - ocz) - 5, Math.round(traf - ocz) + 5], band: [traf - ocz - 4, traf - ocz + 4], exact: [traf, ocz],
  hitRate: traf, expectedRate: ocz, n, predictions: n, unverifiable: 10, explain: { score: 50, n }, bold: 10, ...reszta,
});
const w = (name, total, domains = {}) => ({ id: name, name, total, domains });
const osoby = [
  w("Jan Żak", m(100, 80, 70), { usa: m(30, 60, 58) }),
  w("Ewa Adamska", m(200, 90, 86), { usa: m(50, 85, 75) }),
  w("Piotr Ćwik", m(50, 75, 71.3, { explain: { score: null, n: 0 } }), { usa: m(12, 99, 60) }),
  w("Ola Lis", m(60, 70, 71, { unverifiable: 0 })),
];
const kto = s => uloz(osoby, { ...domyslny, ...s }).lista.map(x => x.w.name.split(" ")[1]);

test("domyślnie od największej przewagi, liczonej przed zaokrągleniem", () => assert.deepEqual(kto({}), ["Żak", "Adamska", "Ćwik", "Lis"]));
test("kategoria używa miar z tej kategorii i ukrywa osoby poniżej progu, a mniej niż 20 tez nie daje pierwszego miejsca", () => {
  assert.deepEqual(kto({ kategoria: "usa" }), ["Adamska", "Żak"]);
  assert.deepEqual(kto({ kategoria: "usa", min: 8 }), ["Adamska", "Żak", "Ćwik"]);
  assert.deepEqual(uloz(osoby, { ...domyslny, kategoria: "usa" }).zaMalo.map(x => x.w.name), ["Piotr Ćwik"]);
});
test("inne sortowania; brak danych na końcu", () => {
  assert.deepEqual(kto({ sort: "trafnosc" }), ["Adamska", "Żak", "Ćwik", "Lis"]);
  assert.deepEqual(kto({ sort: "liczba" }), ["Adamska", "Żak", "Lis", "Ćwik"]);
  assert.equal(kto({ sort: "sprawdzalnosc" })[0], "Lis");
  assert.equal(kto({ sort: "wyjasnienia" }).at(-1), "Ćwik");
  assert.deepEqual(kto({ sort: "nazwisko" }), ["Adamska", "Ćwik", "Lis", "Żak"]);
});
test("centyl zmienia wartość i kolejność, a 50 to zwykły wynik", () => {
  const dwoje = [w("Mało Tez", m(25, 80, 70, { band: [1, 19] })), w("Dużo Tez", m(500, 78, 70, { band: [7, 9] }))];
  const pierwszy = centyl => uloz(dwoje, { ...domyslny, centyl }).lista[0].w.name;
  assert.deepEqual([10, 50, 90].map(pierwszy), ["Dużo Tez", "Mało Tez", "Mało Tez"]);
  assert.equal(naCentylu(dwoje[0].total, 50), 10);
  assert.equal(naCentylu(m(5, 80, 70), 10), null);
});
test("centyl działa tylko przy sortowaniu według przewagi", () => {
  assert.equal(zapisz({ ...domyslny, sort: "wyjasnienia", centyl: 10 }), "sort=wyjasnienia");
  assert.deepEqual(czytaj(new URLSearchParams("sort=wyjasnienia&centyl=10"), []), { ...domyslny, sort: "wyjasnienia" });
});
test("adres strony: zapis i odczyt, nieznane wartości odrzucone", () => {
  const s = { kategoria: "usa", okres: "2022", min: 50, sort: "przewaga", centyl: 10 };
  assert.deepEqual(czytaj(new URLSearchParams(zapisz(s)), ["usa"], ["2022"]), s);
  assert.equal(czytaj(new URLSearchParams(zapisz(s)), ["usa"], ["2021"]).okres, "");
  assert.equal(zapisz(domyslny), "");
  assert.deepEqual(czytaj(new URLSearchParams("kategoria=xyz&min=3&sort=toString&centyl=40"), ["usa"]), domyslny);
});
test("domyślny próg: 20 w całym rankingu, 8 w kategorii, własny zostaje", () => {
  const usa = zKategoria(domyslny, "usa");
  assert.equal(usa.min, 8);
  assert.equal(zapisz(usa), "kategoria=usa");
  assert.deepEqual(czytaj(new URLSearchParams("kategoria=usa"), ["usa"]), usa);
  assert.deepEqual(zKategoria(usa, ""), domyslny);
  assert.equal(zKategoria({ ...domyslny, min: 50 }, "usa").min, 50);
  assert.equal(czytaj(new URLSearchParams(zapisz({ ...usa, min: 20 })), ["usa"]).min, 20);
});
test("prawdziwe dane mają w każdej dziedzinie wszystko, czego używa ranking", () => {
  const { analysts } = JSON.parse(readFileSync(new URL("./dane/predyktor.json", import.meta.url), "utf8"));
  for (const a of analysts) for (const d of a.metrics.profile.domains) {
    assert.ok(d.explain && d.bold, `${a.id}/${d.key}`);
    if (d.enough) assert.ok(d.band[0] <= d.score + 1 && d.band[1] >= d.score - 1, `${a.id}/${d.key} ${d.band} ${d.score}`);
    if (d.n) assert.equal(Math.abs(d.exact[0] - d.exact[1] - d.score) <= 0.61, true, `${a.id}/${d.key}`);
  }
  assert.ok(Object.keys(sortowania).length > 1);
});
test("śmiałość to odsetek śmiałych tez wśród sprawdzalnych, a tempo jest osobną liczbą", () => {
  const { analysts } = JSON.parse(readFileSync(new URL("./dane/predyktor.json", import.meta.url), "utf8"));
  for (const a of analysts) {
    const { score, per100k, classes: c } = a.metrics.frequency;
    assert.equal(score, Math.round((100 * c.smiala) / (c.smiala + c.umiarkowana + c.oczywista)), a.id);
    assert.ok(per100k > 0, a.id);
  }
});
test("okres obniża domyślny próg tak jak kategoria", () => {
  const rok = zOkresem(domyslny, "2022");
  assert.equal(rok.min, 8);
  assert.equal(zapisz(rok), "okres=2022");
  assert.equal(zKategoria(zOkresem(rok, ""), "").min, 20);
  assert.equal(zKategoria(rok, "usa").min, 8);
});
test("zakres lat z klucza okresu", () => {
  assert.deepEqual(["2022", "do-2018", "2019-2021", "od-2024", "x"].map(zakres), [[2022, 2022], [1, 2018], [2019, 2021], [2024, 9999], null]);
});
test("miary liczone w przeglądarce z całego czasu zgadzają się z policzonymi w zbuduj.py", () => {
  const { analysts, domainKeys } = JSON.parse(readFileSync(new URL("./dane/predyktor.json", import.meta.url), "utf8"));
  const blisko = (a, b, opis) => assert.ok(a === b || Math.abs(a - b) <= 2, `${opis}: ${a} i ${b}`);
  const ulamek = (a, b, opis) => assert.ok(Math.abs(a - b) < 0.11, `${opis}: ${a} i ${b}`); // połówki zaokrąglają się różnie
  for (const a of analysts) {
    const { quality: q, explain: e, frequency: f, predictions, profile } = a.metrics, x = licz(a.timeline, [0, 9999]);
    const rowne = (m, w, opis) => assert.deepEqual([m.score, m.n, m.predictions, m.unverifiable, m.explain.score, m.explain.n, m.bold], w, opis);
    rowne(a.pending ? { ...x, unverifiable: null, bold: null } : x, [q.score, q.n, predictions, q.unverifiable.share, e.score, e.n, f.score], a.id);
    [0, 1].forEach(i => { ulamek(x.exact[i], q.exact[i], a.id); blisko(x.ci[i], q.ci[i], a.id); blisko(x.band[i], q.band[i], a.id); blisko(x.explain.ci[i], e.ci[i], a.id); });
    for (const d of profile.domains) {
      const y = licz(a.timeline, [0, 9999], domainKeys.indexOf(d.key));
      rowne(y, [d.enough ? d.score : null, d.n, d.predictions, d.unverifiable, d.explain.score, d.explain.n, d.bold.share], `${a.id}/${d.key}`);
      if (d.n) [0, 1].forEach(i => ulamek(y.exact[i], d.exact[i], `${a.id}/${d.key}`));
    }
  }
});
