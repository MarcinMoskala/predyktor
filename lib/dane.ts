import raw from "./dane/predyktor.json";

export type Outcome = "sprawdzona" | "chybiona" | "kierunek-zgodny" | "kierunek-niezgodny" | "otwarta" | "nierozstrzygalna";
export type CriterionKey = "podmiot" | "rozstrzygalnosc" | "termin" | "kierunek";
export type MetricKey = "jakosc" | "jasnosc" | "czestotliwosc";

export interface Context { before: string; paragraph: string; after: string; start?: number; exact?: boolean; index?: number }
export interface Source {
  id: string; kind: "article" | "video"; person: string; title: string; date: string | null; url: string;
  publisher: string | null; words: number; fullyRead: boolean; duration?: number; subtitleKind?: string;
  speakerShare?: number | null; analysisNotes?: string | null; statementCount?: number;
}
export interface Statement {
  id: string; person: string; sourceId: string; date: string | null; quote: string; claim: string | null;
  context: Context | null; time: number | null; type: string; horizon: string | null;
  certainty: string | null; certaintyWords: string | null;
  clarity: Record<CriterionKey, [boolean, string]> | null; clarityScore: number | null;
  interpretation: string | null; origin: "artykuly-v1" | "pelna-lektura"; speaker?: string; topic?: string | null;
}
export interface Prediction {
  id: string; person: string; title: string; claim: string | null; topic?: string | null;
  statementIds: string[]; outcome: Outcome; outcomeNote: string; evidence: { title: string; url: string }[];
  horizon?: string | null; statementNotes?: Record<string, { stance: string; interpretation: string }>;
  clarity: number | null; firstDate: string | null; lastDate: string | null; unreviewed?: boolean;
  /** Pierwotne pytanie kontrolne (tytuł sprzed ślepej oceny). */
  question?: string; thesis?: string; outcomeDate?: string | null;
  /** Wynik z pierwszej oceny, jeśli ślepa ocena go zmieniła. */
  outcomeV1?: Outcome; blindGraded?: boolean; blindOutcomeUnverified?: Outcome;
  /** Audyt „tylko fakty”: zdarzenia i dane, które rozliczają tezę; `before`, gdy audyt zmienił wynik. */
  audit?: { date: string; facts: { fact: string; date?: string | null; title?: string | null; url: string }[]; before?: Outcome; reason?: string };
  /** Co analityk mówił o tej tezie później (cytaty); nie wpływa na wynik. */
  later?: { stance: "podtrzymuje" | "precyzuje" | "zmienil" | "przyznaje-blad"; summary: string; quotes: { date: string; quote: string; source: string; url: string }[] };
  outcomeBeforeCorrection?: Outcome; correction?: { date: string; reason: string };
  /** Szansa tezy w oczach dobrze poinformowanego obserwatora w dniu pierwszej wypowiedzi. */
  prior?: number; priorConfidence?: "wysoka" | "srednia" | "niska" | null; priorContext?: string | null;
  priorReference?: { title: string; url: string; date?: string | null }[];
  scenario?: { id: string; label: string; size: number };
  /** Dziedzina tezy (przypisana w ślepej klasyfikacji). */
  domain?: string;
}
export interface ProfileGroup {
  n: number; hard: number; score: number | null; hitRate: number | null; expectedRate: number | null;
  ci: [number | null, number | null]; predictions: number; enough: boolean;
}
export interface Profile {
  domains: (ProfileGroup & { key: string; label: string; share: number; unverifiable: number })[];
  boldness: (ProfileGroup & { key: string; label: string })[];
  types: Record<"prognoza" | "warunkowa" | "scenariusz" | "ostrzezenie", number>;
  certainty: Record<"wysoka" | "srednia" | "niska" | "brak", number>;
  horizon: Record<"termin" | "bez-terminu", number>;
  unclassified: number; graded: number; best: string | null; worst: string | null;
}
export interface Metrics {
  quality: {
    score: number | null; ci: [number | null, number | null]; hitRate: number | null; expectedRate: number | null;
    n: number; units: number; counts: Record<Outcome, number>; legacy: number | null;
    bold: { n: number; hits: number }; meanPrior: number | null;
    withDirection: { score: number | null; ci: [number | null, number | null]; hitRate: number | null; expectedRate: number | null; n: number; units: number };
    unverifiable: { n: number; of: number; share: number | null };
  };
  clarity: { score: number | null; statements: number; criteria: Record<CriterionKey, number | null> };
  frequency: {
    score: number | null; boldSum: number; allPer100k: number | null; statements: number; analystWords: number;
    classes: Record<"smiala" | "umiarkowana" | "oczywista" | "nieoceniona" | "niesprawdzalna", number>;
    byKind: Record<"video" | "article", { sources: number; analystWords: number; statements: number; per100k: number | null }>;
  };
  predictions: number; statements: number;
  profile?: Profile;
}
export interface Analyst { id: string; name: string; bio: string; metrics: Metrics }
interface Dataset {
  snapshot: string; analysts: Analyst[]; sources: Record<string, Source>;
  statements: Record<string, Statement>; predictions: Prediction[];
}
const data = raw as unknown as Dataset;
export const { snapshot, analysts, sources, statements, predictions } = data;

export const REPO = "https://github.com/MarcinMoskala/predyktor";

/** Kolory dla analityków dodanych przez współtwórców: stałe dla danego id, czytelne na białym tle. */
function kolor(id: string, name: string) {
  let h = 0;
  for (const c of id) h = (h * 31 + c.charCodeAt(0)) % 360;
  return { initials: name.split(/\s+/).map(w => w[0]).slice(0, 2).join("").toUpperCase(), color: `hsl(${h} 45% 34%)`, tint: `hsl(${h} 50% 91%)` };
}
export const palette: Record<string, { initials: string; color: string; tint: string }> = {
  ...Object.fromEntries(analysts.map(a => [a.id, kolor(a.id, a.name)])),
  "krzysztof-wojczal": { initials: "KW", color: "#006b6b", tint: "#d9eeea" },
  "jacek-bartosiak": { initials: "JB", color: "#385d9a", tint: "#e1e9fa" },
  "jakub-dymek": { initials: "JD", color: "#8a622d", tint: "#f6ead4" },
  "pawel-jezowski": { initials: "PJ", color: "#7a3b6e", tint: "#f3e3ef" },
};

export const outcomeInfo: Record<Outcome, { label: string; tone: "good" | "bad" | "goodSoft" | "badSoft" | "neutral" | "muted"; desc: string }> = {
  "sprawdzona": { label: "Sprawdzona", tone: "good", desc: "Zdarzenie rozstrzygnęło się tak, jak przewidywał analityk." },
  "chybiona": { label: "Chybiona", tone: "bad", desc: "Zdarzenie rozstrzygnęło się wbrew przewidywaniu." },
  "kierunek-zgodny": { label: "Kierunek zgodny", tone: "goodSoft", desc: "Brak ostatecznego rozstrzygnięcia, ale późniejsze zdarzenia i twarde dane wyraźnie pokazują ruch w przewidywaną stronę." },
  "kierunek-niezgodny": { label: "Kierunek niezgodny", tone: "badSoft", desc: "Brak ostatecznego rozstrzygnięcia, ale późniejsze zdarzenia i twarde dane wyraźnie pokazują ruch w przeciwną stronę." },
  "otwarta": { label: "Otwarta", tone: "neutral", desc: "Termin jeszcze nie minął, zdarzenie nie zaszło albo twarde dane nie pokazują wyraźnego kierunku." },
  "nierozstrzygalna": { label: "Nierozstrzygalna", tone: "muted", desc: "Sformułowanie nie pozwala stwierdzić, czy się spełniło (brak mierzalnego skutku, scenariusz bez wyboru, intencja zamiast zdarzenia)." },
};

export const criteria: { key: CriterionKey; label: string; question: string }[] = [
  { key: "podmiot", label: "Konkretny podmiot i zdarzenie", question: "Czy wiadomo, kto lub co i jakie zdarzenie jest przewidywane?" },
  { key: "rozstrzygalnosc", label: "Rozstrzygalność", question: "Czy da się obiektywnie stwierdzić, że się spełniło lub nie?" },
  { key: "termin", label: "Termin", question: "Czy podano okno czasowe albo jednoznacznie wynika ono z kontekstu?" },
  { key: "kierunek", label: "Jednoznaczny kierunek i pewność", question: "Czy analityk jasno mówi „stanie się / nie stanie się” i jak bardzo jest pewny, bez asekuracji „może tak, może nie”?" },
];

export const metricInfo: Record<MetricKey, { label: string; short: string; unit: string; question: string }> = {
  jakosc: { label: "Trafność ponad oczekiwania", short: "Trafność", unit: "pp", question: "O ile częściej twardo rozstrzygnięte predykcje analityka się sprawdzały, niż można było oczekiwać w dniu wypowiedzi?" },
  jasnosc: { label: "Jasność predykcji", short: "Jasność", unit: "/100", question: "Czy predykcje są stawiane jasno i sprawdzalnie, czy mgliście i asekuracyjnie?" },
  czestotliwosc: { label: "Śmiałe prognozy", short: "Śmiałość", unit: "pkt na 100 tys. słów", question: "Jak często analityk stawia nieoczywiste, sprawdzalne tezy – zamiast zapowiadać to, czego i tak wszyscy się spodziewali?" },
};

export const analyst = (id: string) => analysts.find(a => a.id === id);
export const predictionsOf = (person: string) => predictions.filter(p => p.person === person);
export const prediction = (id: string) => predictions.find(p => p.id === id);
export const predictionOfStatement = (sid: string) => predictions.find(p => p.statementIds.includes(sid));
export const statementUrl = (sid: string) => "/wypowiedzi/" + encodeURIComponent(sid);
export const predictionUrl = (id: string) => "/predykcje/" + encodeURIComponent(id);

export function youtubeEmbed(src: Source, start: number | null) {
  const id = new URL(src.url).searchParams.get("v");
  return id ? `https://www.youtube-nocookie.com/embed/${id}?start=${Math.max(0, (start ?? 0) - 5)}` : null;
}
export function youtubeLink(src: Source, start: number | null) {
  return start == null ? src.url : `${src.url}&t=${Math.max(0, start - 5)}s`;
}
export function timeLabel(sec: number | null | undefined) {
  if (sec == null) return "";
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
  return (h ? h + ":" + String(m).padStart(2, "0") : String(m)) + ":" + String(s).padStart(2, "0");
}
export function dateLabel(iso: string | null, long = false) {
  if (!iso) return "data nieustalona";
  return new Intl.DateTimeFormat("pl-PL", { day: "numeric", month: long ? "long" : "short", year: "numeric", timeZone: "UTC" }).format(new Date(iso));
}

export const pct = (x: number | null | undefined) => (x == null ? "—" : Math.round(x * 100) + "%");
export const signed = (n: number | null | undefined) => (n == null ? "—" : (n > 0 ? "+" : n < 0 ? "−" : "±") + Math.abs(n));
export function boldness(prior: number | undefined) {
  if (prior == null) return null;
  return prior <= 0.35 ? { label: "śmiała", tone: "good" } : prior >= 0.8 ? { label: "oczywista", tone: "muted" } : { label: "umiarkowana", tone: "neutral" };
}
