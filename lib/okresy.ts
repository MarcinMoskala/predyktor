// Miary w wybranych latach. Liczone w przeglądarce tym samym sposobem co w scripts/zbuduj.py (zgodność sprawdza ranking.test.mjs),
// więc plik nie może importować danych.
import type { Miary } from "./ranking";

/** Układ pól opisuje os_czasu() w scripts/zbuduj.py. */
export interface OsCzasu {
  theses: [rok: number, dziedzina: number, trafiona: number, szansa: number | null, waga: number, scenariusz: number, flagi: number][];
  explain: [rok: number, dziedzina: number, czesci: [punkty: number, slowa: number][]][];
}
export type Zakres = [od: number, doRoku: number];
export interface Okres { key: string; label: string }
export interface MiaryOkresu extends Miary { explain: { score: number | null; n: number; ci: [number | null, number | null] } }

const JEDNA = 1, OCENIONA = 2, NIESPRAWDZALNA = 4, Z_LEKTURY = 8, W_MIANOWNIKU = 16;
/** Jak MIN_N i BOLD w zbuduj.py. */
export const MIN_N = 8;
const SMIALA = 35;

/** „2022”, „2019-2021”, „do-2018” albo „od-2024” → lata włącznie. Tezy bez daty (rok 0) nie należą do żadnego okresu. */
export function zakres(key: string): Zakres | null {
  const m = /^(?:(do|od)-)?(\d{4})(?:-(\d{4}))?$/.exec(key);
  if (!m) return null;
  const a = Number(m[2]);
  return m[1] === "do" ? [1, a] : m[1] === "od" ? [a, 9999] : [a, m[3] ? Number(m[3]) : a];
}
/** Okresy z danych („do 2018”, „2019–2021”) jako klucze do adresu strony. */
export const okresyZEtykiet = (etykiety: string[]): Okres[] => etykiety.map(label => ({ key: label.replace("–", "-").replace(" ", "-"), label }));
export const wZakresie = (rok: number, z: Zakres) => rok >= z[0] && rok <= z[1];

/** Lata, z których są tezy albo ocenione materiały, od najstarszego. */
export const lata = (osie: OsCzasu[]) =>
  [...new Set(osie.flatMap(t => [...t.theses, ...t.explain].map(x => x[0])))].filter(Boolean).sort((a, b) => a - b);

/** Zaokrąglanie jak w Pythonie: połówki do parzystej. */
const zaokr = (v: number) => { const x = Math.round(v * 1e9) / 1e9, r = Math.round(x); return (Math.abs(x % 1) === 0.5 && r % 2 ? r - 1 : r) || 0; };
const zaokr1 = (x: number) => Number(x.toFixed(1));

/** Losowość z ustalonym ziarnem, żeby ten sam okres zawsze dawał ten sam przedział. */
function losuj(ziarno: number) {
  let s = ziarno;
  return (n: number) => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return Math.floor((((t ^ (t >>> 14)) >>> 0) / 4294967296) * n);
  };
}
/** Bootstrap średniej ważonej: jednostki [suma wartości · waga, suma wag] → posortowane wyniki. */
function losowania(jednostki: [number, number][], ile = 2000) {
  const los = losuj(jednostki.length), out = new Float64Array(ile);
  for (let i = 0; i < ile; i++) {
    let s = 0, w = 0;
    for (let k = 0; k < jednostki.length; k++) { const u = jednostki[los(jednostki.length)]; s += u[0]; w += u[1]; }
    out[i] = s / w;
  }
  return out.sort();
}

/** Miary jednej osoby z wybranych lat, opcjonalnie w jednej dziedzinie. Prognoza należy do roku, w którym padła pierwszy raz. */
export function licz(t: OsCzasu, z: Zakres, dziedzina?: number): MiaryOkresu {
  const calosc = dziedzina == null;
  // Dla dziedziny powtórzone tezy odpadają już na wejściu, a dla całości dopiero przy trafności: tak samo jak w zbuduj.py.
  const tezy = t.theses.filter(x => wZakresie(x[0], z) && (calosc || (x[1] === dziedzina && x[6] & JEDNA && x[6] & OCENIONA)));
  const liczone = tezy.filter(x => x[2] >= 0 && x[3] != null && x[6] & JEDNA);

  const wScenariuszu = new Map<number, number>();
  for (const x of liczone) if (x[5]) wScenariuszu.set(x[5], (wScenariuszu.get(x[5]) ?? 0) + 1);
  const jednostki: [number, number][] = [], scenariusze = new Map<number, [number, number]>();
  let W = 0, traf = 0, ocz = 0;
  for (const [, , y, p, waga, s] of liczone) {
    const w = waga / (wScenariuszu.get(s) ?? 1), szansa = p! / 100;
    W += w; traf += y * w; ocz += szansa * w;
    let u = s ? scenariusze.get(s) : undefined;
    if (!u) { u = [0, 0]; jednostki.push(u); if (s) scenariusze.set(s, u); }
    u[0] += (y - szansa) * w; u[1] += w;
  }
  const n = liczone.length, dosc = n >= MIN_N, b = dosc && jednostki.length >= 3 ? losowania(jednostki) : null;
  const hit = W ? (100 * traf) / W : null, exp = W ? (100 * ocz) / W : null;

  const mianownik = tezy.filter(x => x[6] & OCENIONA && x[6] & W_MIANOWNIKU);
  const sprawdzalne = tezy.filter(x => !(x[6] & NIESPRAWDZALNA) && x[3] != null && (!calosc || x[6] & Z_LEKTURY));
  const smiale = sprawdzalne.filter(x => x[3]! <= SMIALA).length;

  const materialy = t.explain.filter(x => wZakresie(x[0], z) && (calosc || x[1] === dziedzina));
  const czesci = materialy.flatMap(x => x[2]).map(([p, w]): [number, number] => [p * w, w]);
  const wyj = czesci.length >= MIN_N ? losowania(czesci) : null;
  return {
    score: dosc ? zaokr(hit! - exp!) : null, exact: hit == null ? null : [zaokr1(hit), zaokr1(exp!)],
    ci: b ? [zaokr(100 * b[100]), zaokr(100 * b[1899])] : [null, null], band: b ? [zaokr1(100 * b[200]), zaokr1(100 * b[1799])] : [null, null],
    hitRate: hit == null ? null : zaokr(hit), expectedRate: exp == null ? null : zaokr(exp), n, predictions: tezy.length,
    unverifiable: mianownik.length >= MIN_N ? zaokr((100 * mianownik.filter(x => x[6] & NIESPRAWDZALNA).length) / mianownik.length) : null,
    explain: {
      n: materialy.length, score: wyj ? zaokr(czesci.reduce((s, x) => s + x[0], 0) / czesci.reduce((s, x) => s + x[1], 0)) : null,
      ci: wyj ? [zaokr(wyj[100]), zaokr(wyj[1899])] : [null, null],
    },
    bold: sprawdzalne.length >= MIN_N ? zaokr((100 * smiale) / sprawdzalne.length) : null, boldCount: { n: smiale, of: sprawdzalne.length },
  };
}
