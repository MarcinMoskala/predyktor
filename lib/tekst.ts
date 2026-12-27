// Funkcje tekstowe bez zależności od danych – bezpieczne także w komponentach klienckich.
export const norm = (s: string) =>
  s.toLocaleLowerCase("pl").normalize("NFD").replace(/[̀-ͯ]/g, "").replaceAll("ł", "l");

export function decodeId(raw: string) {
  try { return decodeURIComponent(raw); } catch { return raw; }
}

/** Dopasowuje cytat do akapitu bez rozróżniania wielkości liter i interpunkcji. Zwraca [początek, koniec) w akapicie lub null. */
export function findQuote(paragraph: string, quote: string): [number, number] | null {
  const fold = (s: string) => {
    let text = "";
    const map: number[] = [];
    let i = 0;
    for (const ch of s) {
      if (/[\p{L}\p{N}]/u.test(ch)) {
        const low = ch.toLocaleLowerCase("pl");
        for (let k = 0; k < low.length; k++) { text += low[k]; map.push(i); }
      }
      i += ch.length;
    }
    return { text, map };
  };
  const p = fold(paragraph), q = fold(quote);
  if (q.text.length < 8) return null;
  const at = p.text.indexOf(q.text);
  if (at < 0) return null;
  const start = p.map[at], last = p.map[at + q.text.length - 1];
  const lastLen = String.fromCodePoint(paragraph.codePointAt(last)!).length;
  return [start, last + lastLen];
}

/** Forma rzeczownika przy liczbie: 1 materiał, 2 materiały, 5 materiałów. */
export const odmiana = (n: number, jeden: string, kilka: string, wiele: string) =>
  n === 1 ? jeden : n % 10 >= 2 && n % 10 <= 4 && !(n % 100 >= 12 && n % 100 <= 14) ? kilka : wiele;

export const shorten = (s: string, n = 220) => (s.length > n ? s.slice(0, n).replace(/\s+\S*$/, "") + "…" : s);

export const signed = (n: number | null | undefined) => (n == null ? "—" : (n > 0 ? "+" : n < 0 ? "−" : "±") + Math.abs(n));

export const fmt = (n: number | null | undefined, digits = 0) =>
  n == null ? "—" : n.toLocaleString("pl-PL", { maximumFractionDigits: digits, minimumFractionDigits: digits });
