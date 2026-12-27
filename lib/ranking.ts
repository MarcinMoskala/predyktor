// Filtrowanie i sortowanie rankingu. Bez zależności od danych, bo działa w przeglądarce, a pełny zbiór danych jest na to za duży.

export interface Miary {
  score: number | null; ci: [number | null, number | null]; exact: [number, number] | null;
  hitRate: number | null; expectedRate: number | null;
  /** ocenione tezy */ n: number; predictions: number; /** % tez niesprawdzalnych */ unverifiable: number | null;
  clarity: { score: number | null; statements: number };
  /** Śmiałość: w całym rankingu punkty na 100 tys. słów, w kategorii odsetek śmiałych tez. */ bold: number | null;
  /** tylko w kategorii */ boldCount?: { n: number; of: number };
}
export interface Wiersz { id: string; name: string; total: Miary; domains: Record<string, Miary> }

export const sortowania = {
  przewaga: "Przewaga nad oczekiwaniami (pp)",
  pewna: "Pewna przewaga (dół przedziału)",
  trafnosc: "Odsetek trafionych tez",
  jasnosc: "Jasność",
  smialosc: "Śmiałość",
  liczba: "Liczba ocenionych tez",
  sprawdzalnosc: "Najmniej tez niesprawdzalnych",
  nazwisko: "Nazwisko (A–Z)",
} as const;
export type Sortowanie = keyof typeof sortowania;

/** Najniższy próg to MIN_N ze scripts/zbuduj.py: poniżej niego nie podajemy wyniku. */
export const PROGI = [8, 20, 50, 100] as const;
/** Domyślnie tyle samo, ile musi mieć źródło, żeby dostać kartę (PROG_ZRODLA). */
export const PROG = 20;

export interface Stan { kategoria: string; min: number; sort: Sortowanie; dodatnia: boolean }
export const domyslny: Stan = { kategoria: "", min: PROG, sort: "przewaga", dodatnia: false };

/** Stan z adresu strony; nieznane wartości zastępuje domyślnymi. */
export function czytaj(p: { get(k: string): string | null }, kategorie: string[]): Stan {
  const k = p.get("kategoria") ?? "", min = Number(p.get("min")), sort = p.get("sort") ?? "";
  return {
    kategoria: kategorie.includes(k) ? k : "",
    min: (PROGI as readonly number[]).includes(min) ? min : PROG,
    sort: Object.hasOwn(sortowania, sort) ? (sort as Sortowanie) : "przewaga",
    dodatnia: p.get("dodatnia") === "1",
  };
}
export function zapisz(s: Stan): string {
  const p = new URLSearchParams();
  if (s.kategoria) p.set("kategoria", s.kategoria);
  if (s.min !== PROG) p.set("min", String(s.min));
  if (s.sort !== "przewaga") p.set("sort", s.sort);
  if (s.dodatnia) p.set("dodatnia", "1");
  return p.toString();
}

/** Różnica przed zaokrągleniem, żeby remis na stronie nie dawał przypadkowej kolejności. */
const przewaga = (m: Miary) => (m.score == null || !m.exact ? null : m.exact[0] - m.exact[1]);
const klucze: Record<Exclude<Sortowanie, "nazwisko">, (m: Miary) => number | null> = {
  przewaga,
  pewna: m => (m.score == null ? null : m.ci[0]),
  trafnosc: m => (m.score == null ? null : m.exact?.[0] ?? null),
  jasnosc: m => m.clarity.score,
  smialosc: m => m.bold,
  liczba: m => m.n,
  sprawdzalnosc: m => (m.unverifiable == null ? null : -m.unverifiable),
};
const nazwisko = (w: { name: string }) => w.name.split(" ").at(-1)!;

export interface Pozycja { w: Wiersz; m: Miary }
/** `lista`: kto spełnia warunki, w wybranej kolejności (bez danych na końcu). `zaMalo`: kto ma w kategorii tezy, ale mniej niż próg. */
export function uloz(wiersze: Wiersz[], s: Stan): { lista: Pozycja[]; zaMalo: Pozycja[]; bezPrzewagi: number } {
  const zMiara = wiersze.flatMap(w => { const m = s.kategoria ? w.domains[s.kategoria] : w.total; return m ? [{ w, m }] : []; });
  const dosc = zMiara.filter(x => x.m.n >= s.min);
  const lista = s.dodatnia ? dosc.filter(x => (x.m.ci[0] ?? 0) > 0) : dosc;
  const poNazwisku = (a: Pozycja, b: Pozycja) => nazwisko(a.w).localeCompare(nazwisko(b.w), "pl");
  const malejaco = (f: (m: Miary) => number | null) => (a: Pozycja, b: Pozycja) => {
    const x = f(a.m) ?? -Infinity, y = f(b.m) ?? -Infinity;
    return x === y ? 0 : y - x;
  };
  const glowne = s.sort === "nazwisko" ? poNazwisku : malejaco(klucze[s.sort]);
  return {
    lista: [...lista].sort((a, b) => glowne(a, b) || malejaco(przewaga)(a, b) || poNazwisku(a, b)),
    zaMalo: zMiara.filter(x => x.m.n < s.min).sort((a, b) => b.m.n - a.m.n || poNazwisku(a, b)),
    bezPrzewagi: dosc.length - lista.length,
  };
}
