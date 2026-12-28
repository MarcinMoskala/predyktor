import raw from "./dane/predyktor.json";
import { signed } from "./tekst";
import type { OsCzasu } from "./okresy";
import { outcomeInfo, rankInfo, type Outcome, type Rank } from "./wyniki";

export { outcomeInfo, rankInfo, signed, type Outcome, type Rank };

export type ExplainKey = "fakty" | "mechanizm" | "wiedza" | "inne" | "sygnaly";
export type MetricKey = "jakosc" | "wyjasnienia" | "czestotliwosc";

export interface Context { before: string; paragraph: string; after: string; start?: number; exact?: boolean; index?: number }
/** Jakość wyjaśnień jednego materiału albo rozdziału książki (0–100); `words` to słowa autora, czyli waga w średniej. */
export interface Explained {
  score: number; words: number; /** ile niezależnych przebiegów */ runs: number;
  theses: { text: string; score: number; /** 0–2 w kolejności `explainCriteria` */ points: number[]; why: string;
    items: { kind: keyof typeof itemLabel; text: string }[];
    /** potwierdzone wady wyjaśnienia i ile punktów kosztowały */ flaws: { kind: keyof typeof flawLabel; text: string; quote: string; cost: number }[] }[];
}
export type SourceKind = "article" | "video" | "book";
export interface Source {
  id: string; kind: SourceKind; person: string; title: string; date: string | null; url: string;
  publisher: string | null; words: number; fullyRead: boolean; duration?: number; subtitleKind?: string;
  speakerShare?: number | null; analysisNotes?: string | null; statementCount?: number;
  /** Książka analizowana w całości: ma własną stronę /ksiazki/<bookId>. */
  bookId?: string;
  /** Główne źródło (kanał, blog, portal), z którego pochodzi materiał: ma stronę /zrodla/<outlet>. */
  outlet?: string;
  /** Książka zamiast tez ma ocenione rozdziały. */
  explain?: Explained & { chapters?: (Explained & { chapter: string })[] };
}
export interface Statement {
  id: string; person: string; sourceId: string; date: string | null; quote: string; claim: string | null;
  context: Context | null; time: number | null; type: string; horizon: string | null;
  certainty: string | null; certaintyWords: string | null;
  interpretation: string | null; origin: "artykuly-v1" | "pelna-lektura"; speaker?: string; topic?: string | null;
  /** Książka: rozdział i podrozdział, z którego pochodzą akapity w `context.paragraph` (oddzielone pustą linią). */
  chapter?: string; section?: string;
}
export interface Prediction {
  kind: "prognoza" | "warunkowa" | "mozliwosc" | "opis";
  id: string; person: string; title: string; claim: string | null; topic?: string | null;
  statementIds: string[]; outcome: Outcome; outcomeNote: string; evidence: { title: string; url: string }[];
  horizon?: string | null; statementNotes?: Record<string, { stance: string; interpretation: string }>;
  firstDate: string | null; lastDate: string | null; unreviewed?: boolean;
  /** Pierwotne pytanie kontrolne (tytuł sprzed ślepej oceny). */
  question?: string; thesis?: string; outcomeDate?: string | null;
  /** Wynik z pierwszej oceny, jeśli ślepa ocena go zmieniła. */
  outcomeV1?: Outcome; blindGraded?: boolean; blindOutcomeUnverified?: Outcome;
  /** Audyt „tylko fakty”: zdarzenia i dane, które rozliczają tezę; `before`, gdy audyt zmienił wynik. */
  audit?: { date: string; facts: { fact: string; date?: string | null; title?: string | null; url: string }[]; before?: Outcome; reason?: string; context?: boolean; causes?: { verdict: "trafne" | "czesciowo" | "bledne"; note: string } };
  /** Co analityk mówił o tej tezie później (cytaty); nie wpływa na wynik. */
  later?: { stance: "podtrzymuje" | "precyzuje" | "zmienil" | "przyznaje-blad"; summary: string; quotes: { date: string; quote: string; source: string; url: string }[] };
  outcomeBeforeCorrection?: Outcome; correction?: { date: string; reason: string; recheck?: boolean };
  /** Data, kiedy osoba nieznająca autora sprawdziła ocenę w niezależnym źródle. */
  verified?: string;
  /** Szansa tezy w oczach dobrze poinformowanego obserwatora w dniu pierwszej wypowiedzi. */
  /** priorBlind: oszacowana osobno, bez znajomości wyniku. */
  priorBlind?: boolean;
  /** prior po korekcie zbyt ostrożnych szans (KOREKTA_SZANS w zbuduj.py), priorRaw przed nią */
  priorRaw?: number;
  prior?: number; priorConfidence?: "wysoka" | "srednia" | "niska" | null; priorContext?: string | null;
  priorReference?: { title: string; url: string; date?: string | null }[];
  /** Miejsce tezy w materiale: 2 główna, 1 uzasadniona, 0 mimochodem. Tylko tezy, które wchodzą do trafności. */
  rank?: Rank;
  scenario?: { id: string; label: string; size: number };
  /** Książki, w których postawiono tę predykcję. */
  bookIds?: string[];
  /** Ta sama teza w innym materiale autora – w ocenie analityka liczy się raz. */
  sameAs?: string | null;
  /** Dziedzina tezy (przypisana w ślepej klasyfikacji). */
  domain?: string;
}
export interface ProfileGroup {
  n: number; hard: number; score: number | null; hitRate: number | null; expectedRate: number | null;
  /** to samo bez tez kierunkowych */
  hardScore: number | null; hardHitRate: number | null; hardExpectedRate: number | null;
  ci: [number | null, number | null]; /** 10. i 90. centyl przewagi */ band: [number | null, number | null]; predictions: number; enough: boolean;
  /** [trafność, trafność oczekiwana] z jednym miejscem po przecinku */ exact: [number, number] | null;
}
export interface DomainGroup extends ProfileGroup {
  key: string; label: string; share: number; /** bez materiałów, z których oceniamy tylko wylosowane prognozy */ unverifiable: number | null;
  explain: { score: number | null; ci: [number | null, number | null]; n: number };
  /** Ile tez z tej dziedziny było śmiałych (szansa najwyżej 35%) spośród sprawdzalnych. */
  bold: { n: number; of: number; share: number | null };
}
export interface Profile {
  total: ProfileGroup;
  domains: DomainGroup[];
  boldness: (ProfileGroup & { key: string; label: string })[];
  types: Record<"prognoza" | "warunkowa" | "scenariusz" | "ostrzezenie", number>;
  certainty: Record<"wysoka" | "srednia" | "niska" | "brak", number>;
  horizon: Record<"termin" | "bez-terminu", number>;
  unclassified: number; graded: number; best: string | null; worst: string | null;
}
export interface Metrics {
  quality: {
    score: number | null; ci: [number | null, number | null]; /** 10. i 90. centyl przewagi */ band: [number | null, number | null];
    hitRate: number | null; expectedRate: number | null;
    /** [trafność, trafność oczekiwana] z jednym miejscem po przecinku */ exact: [number, number] | null;
    n: number; units: number; counts: Record<Outcome, number>; legacy: number | null;
    bold: { n: number; hits: number }; meanPrior: number | null;
    /** ile ocenionych tez ma daną rangę */ ranks: Record<"glowna" | "uzasadniona" | "mimochodem", number>;
    /** wynik, gdyby każda teza ważyła tyle samo, bez względu na rangę */ equalScore: number | null;
    /** bez tez kierunkowych; główny wynik liczy je z wagą ½ */
    hardOnly: { score: number | null; ci: [number | null, number | null]; hitRate: number | null; expectedRate: number | null; n: number; units: number };
    nonObvious: { score: number | null; ci: [number | null, number | null]; band: [number | null, number | null]; hitRate: number | null; expectedRate: number | null; exact: [number, number] | null; n: number; units: number };
    causes: { n: number; trafne: number; czesciowo: number; bledne: number; share: number | null };
    /** of: wszystkie ocenione tezy (także otwarte) z materiałów ocenionych w całości */ unverifiable: { n: number; of: number; share: number | null };
  };
  /** Średnia z materiałów ważona liczbą słów autora. `criteria`: % tez, które spełniają kryterium [częściowo, w pełni]; `flawed`: % tez z potwierdzoną wadą. */
  explain: { score: number | null; ci: [number | null, number | null]; n: number; words: number; theses: number; criteria: Record<ExplainKey, [number, number] | null>; flawed: number | null };
  frequency: {
    /** odsetek tez śmiałych (szansa najwyżej 35%) wśród sprawdzalnych */ score: number | null;
    /** tempo: punkty śmiałości na 100 tys. słów analityka */ per100k: number | null;
    boldSum: number; allPer100k: number | null; statements: number; analystWords: number;
    /** materiały, z których oceniamy tylko wylosowane prognozy */ sampled?: number;
    classes: Record<"smiala" | "umiarkowana" | "oczywista" | "nieoceniona" | "niesprawdzalna", number>;
    byKind: Record<SourceKind, { sources: number; analystWords: number; statements: number; per100k: number | null }>;
  };
  predictions: number; statements: number;
  kinds: { ocenione: number; otwarte: number; warunkowe: number; mozliwosci: number; niesprawdzalne: number };
  profile?: Profile;
}
/** Jeden rodzaj materiałów analityka: ile przeczytano, w ilu są prognozy i z ilu prognozy weszły do trafności, także w podziale na okresy (jak w `periods`). */
export interface CoverageRow {
  label: string; kind: SourceKind; own: boolean; outlet?: string; read: number; withForecasts: number; graded: number; /** bez ustalonej daty */ undated: number;
  periods: [read: number, withForecasts: number, graded: number][];
  /** Wszystkie materiały z tego kanału lub blogu, także nieprzeczytane; brak, gdy nie da się ich policzyć. `partial`: ile z nieprzeczytanych znamy tylko z fragmentu, bo są płatne. */
  all?: { total: number; periods: number[]; date: string; partial?: number; note?: string };
}
export interface Coverage { /** redakcje i cudze kanały, z których pochodzi najwięcej materiałów */ places: { name: string; read: number }[]; rows: CoverageRow[]; /** materiały pomijanego typu, które zostały w wyniku */ exceptions: number }
/** Wzorzec w prognozach jednej osoby: `support` i `against` to identyfikatory prognoz, które go potwierdzają i które mu przeczą. */
export interface Insight { title: string; text: string; kind: "mocna-strona" | "powtarzany-blad" | "warunek"; support: string[]; against: string[]; date: string }
export interface Analyst { id: string; name: string; bio: string; /** Jak wybrano materiały i na co uważać. */ scope?: string;
  /** Czego nie oceniamy: typy materiałów i powód braków z danych lat. */ outside?: { types: string; periods?: string }; coverage: Coverage; insights: Insight[]; /** Predykcje jeszcze bez oceny – nie wchodzą do wyników. */ pending: number; metrics: Metrics; /** Dane do miar w wybranych latach. */ timeline: OsCzasu }
export interface Book {
  id: string; person: string; title: string; subtitle: string | null; author: string; publisher: string; isbn: string;
  date: string; released: string | null; url: string; dateNote: string | null; frame: string | null;
  /** Strona pokazuje tylko zdania potrzebne do zrozumienia prognozy, bo całe akapity byłyby zbyt dużą częścią książki. */ trimmed?: boolean;
  words: number; paragraphs: number; /** Predykcje jeszcze bez oceny – nie wchodzą do wyników. */ pending: number; metrics: Metrics;
}
/** Źródło w całości jednego autora (własny kanał, blog, książka), z którego mamy dość ocenionych prognoz (PROG_ZRODLA w zbuduj.py). Od najlepszego wyniku. */
export interface Outlet {
  id: string; name: string; kind: string; media: SourceKind; url: string | null; bookId?: string; from: string | null; to: string | null;
  /** przeczytane materiały */ read: number; pending: number; metrics: Metrics;
  /** Czyje prognozy, od największej liczby ocenionych (n); score tylko, gdy ocenionych jest dość. */
  people: { person: string; read: number; predictions: number; n: number; score: number | null; ci: [number | null, number | null] }[];
}
interface Dataset {
  snapshot: string; periods: string[]; domainKeys: string[]; analysts: Analyst[]; books: Book[]; outlets: Outlet[]; sources: Record<string, Source>;
  statements: Record<string, Statement>; predictions: Prediction[];
}
const data = raw as unknown as Dataset;
export const { snapshot, periods, domainKeys, analysts, books, outlets, sources, statements, predictions } = data;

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

export const explainCriteria: { key: ExplainKey; label: string; question: string }[] = [
  { key: "fakty", label: "Fakty", question: "Czy tezę wprost podpierają konkretne, sprawdzalne fakty?" },
  { key: "mechanizm", label: "Mechanizm", question: "Czy można prześledzić krok po kroku, jak z przyczyny wynika skutek?" },
  { key: "wiedza", label: "Wiedza ogólna", question: "Czy autor wyjaśnia zasadę lub porównanie, którego można użyć w innych sytuacjach?" },
  { key: "inne", label: "Inne możliwości", question: "Czy autor rozważa, dlaczego mogłoby być inaczej?" },
  { key: "sygnaly", label: "Sygnały", question: "Czy wiadomo, po czym poznać, że teza się potwierdza albo upada?" },
];
export const itemLabel = { fakt: "Fakt", twierdzenie: "Twierdzenie bez dowodu", mechanizm: "Mechanizm", wiedza: "Wiedza ogólna", "inna-mozliwosc": "Inna możliwość", sygnal: "Sygnał" };
export const flawLabel = { "blad-faktyczny": "Błąd faktyczny", sprzecznosc: "Sprzeczność", "blad-logiczny": "Błąd logiczny", chaos: "Chaos" };
/** Punkty bez ułamka: dokładniejszy zapis udawałby precyzję, której ta ocena nie ma. */
export const pts = (v: number) => Math.round(v);
/** Słowny opis punktów. */
export const explainLabel = (v: number) => (v >= 60 ? "bardzo dobre" : v >= 45 ? "dobre" : v >= 30 ? "częściowe" : "skąpe");

export const metricInfo: Record<MetricKey, { label: string; short: string; unit: string; question: string; /** Ocena, której nie da się rozliczyć faktami; oznaczamy ją wszędzie, gdzie stoi wynik. */ subjective?: boolean }> = {
  jakosc: { label: "Trafność ponad oczekiwania", short: "Trafność", unit: "pp", question: "O ile częściej predykcje się sprawdzały, niż można było oczekiwać w dniu wypowiedzi?" },
  wyjasnienia: { label: "Jakość wyjaśnień", short: "Wyjaśnienia", unit: "/ 100", question: "Ile można się nauczyć z tego, jak autor uzasadnia swoje tezy?", subjective: true },
  czestotliwosc: { label: "Śmiałe prognozy", short: "Śmiałość", unit: "%", question: "Jaka część sprawdzalnych tez była śmiała, czyli w dniu wypowiedzi mało kto by się ich spodziewał?" },
};

export const analyst = (id: string) => analysts.find(a => a.id === id);
export const predictionsOf = (person: string) => predictions.filter(p => p.person === person);
export const prediction = (id: string) => predictions.find(p => p.id === id);
export const book = (id: string) => books.find(b => b.id === id);
export const predictionsOfBook = (id: string) => predictions.filter(p => p.bookIds?.includes(id));

export const outlet = (id: string) => outlets.find(z => z.id === id && !z.bookId);
export const outletUrl = (z: Outlet) => (z.bookId ? "/ksiazki/" + z.bookId : "/zrodla/" + z.id);
export const outletYears = (z: Outlet) => (z.from === z.to ? z.from : `${z.from}–${z.to}`) ?? "";
/** Tyle ocenionych prognoz jednej osoby musi mieć źródło, żeby pokazać je na jej stronie (jak MIN_N w zbuduj.py). */
const MIN_PROGNOZ_OSOBY = 8;
export const outletsOf = (person: string) => {
  const n = (z: Outlet) => z.people.find(p => p.person === person)?.n ?? 0;
  return outlets.filter(z => n(z) >= MIN_PROGNOZ_OSOBY); // kolejność z danych: od najlepszego wyniku
};

/** To, co oceniamy: analityk (cały dorobek), pojedyncza książka albo źródło (kanał, blog, portal). Te strony używają tych samych miar i komponentów. */
export interface Subject {
  type: "analyst" | "book" | "source"; id: string; name: string; pending: number; metrics: Metrics; base: string; person: string;
  predictions: Prediction[]; statements: Statement[]; sources: Source[];
}
export const analystSubject = (a: Analyst): Subject => ({
  type: "analyst", id: a.id, name: a.name, pending: a.pending, metrics: a.metrics, base: "/analitycy/" + a.id, person: a.id, predictions: predictionsOf(a.id),
  statements: Object.values(statements).filter(s => s.person === a.id), sources: Object.values(sources).filter(s => s.person === a.id),
});
export const bookSubject = (b: Book): Subject => ({
  type: "book", id: b.id, name: `„${b.title}”`, pending: b.pending, metrics: b.metrics, base: "/ksiazki/" + b.id, person: b.person, predictions: predictionsOfBook(b.id),
  statements: Object.values(statements).filter(s => sources[s.sourceId]?.bookId === b.id), sources: Object.values(sources).filter(s => s.bookId === b.id),
});
/** Predykcja należy do źródła, w którym padła najpierw. Osoba jest pusta, gdy w źródle są prognozy kilku osób. */
export const outletSubject = (z: Outlet): Subject => ({
  type: "source", id: z.id, name: z.name, pending: z.pending, metrics: z.metrics, base: "/zrodla/" + z.id, person: z.people.length === 1 ? z.people[0].person : "",
  predictions: predictions.filter(p => sources[statements[p.statementIds[0]].sourceId]?.outlet === z.id),
  statements: Object.values(statements).filter(s => sources[s.sourceId]?.outlet === z.id), sources: Object.values(sources).filter(s => s.outlet === z.id),
});
export const predictionOfStatement = (sid: string) => predictions.find(p => p.statementIds.includes(sid));
export const statementUrl = (sid: string) => "/wypowiedzi/" + encodeURIComponent(sid);
export const materialUrl = (id: string) => "/materialy/" + encodeURIComponent(id);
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
export function boldness(prior: number | undefined) {
  if (prior == null) return null;
  return prior <= 0.35 ? { label: "śmiała", tone: "good" } : prior >= 0.8 ? { label: "oczywista", tone: "muted" } : { label: "umiarkowana", tone: "neutral" };
}
