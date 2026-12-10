import dataset from "./analiza/publikacja.json";

export const people = [
  { id: "krzysztof-wojczal", name: "Krzysztof Wojczal", initials: "KW", color: "#006b6b", tint: "#d9eeea" },
  { id: "jacek-bartosiak", name: "Jacek Bartosiak", initials: "JB", color: "#385d9a", tint: "#e1e9fa" },
  { id: "jakub-dymek", name: "Jakub Dymek", initials: "JD", color: "#8a622d", tint: "#f6ead4" },
];
export type Person = typeof people[number];
export type Verdict = "tak" | "nie" | "otwarta" | "niejednoznaczna" | "warunkowa" | "poza-punktacja" | "liczbowa";
export type Direction = "tak" | "nie";
type Evidence = { title: string; url: string };
export interface Card {
  id: string; person: string; sourceId: string; title: string; quote: string;
  interpretation: string; horizon: string; probability: number | null;
  verdict: Verdict; direction: Direction | null; ruling: string; rationale: string;
  evidence: Evidence[]; clarity: (string | null)[]; reasoning: (string | null)[];
  observation?: { direction: "aligned" | "opposed"; date: string; note: string; url: string };
  measurements?: {label:string;relation:"point"|"below";estimate:number;observed:number;includingPublicationDay?:number;unit?:string}[];
  measurementNote?: string;
  version: string; verifiedBeforeOutcome: boolean; scoreEligible: boolean; scoreNote: string; paragraph: number; family: string;
}
export interface Source {
  title: string; person: string; date: string | null; url: string; publisher: string;
  archive: string | null; modified: string | null; file: string; sha256: string;
}
export interface Review {
  eligible: number; screened: number; manual: number; description: string;
}
interface Dataset {
  cards: Card[]; sources: Record<string, Source>; reviews: Record<string, Review>;
}
export const { cards, sources, reviews } = dataset as unknown as Dataset;
export const snapshot = "2026-12-01";
export function dateLabel(iso: string | null, long = false) {
  if (!iso) return "Data dzienna nieustalona";
  return new Intl.DateTimeFormat("pl-PL", { day: "numeric", month: long ? "long" : "short", year: "numeric", timeZone: "UTC" }).format(new Date(iso));
}
export const assessmentLabels = {
  hit: "Sprawdzona predykcja",
  miss: "Chybiona predykcja",
  aligned: "Kierunek zgodny",
  opposed: "Kierunek niezgodny",
} as const;
export type Assessment = keyof typeof assessmentLabels;

export function assessment(c: Card): Assessment | null {
  if (c.scoreEligible) return c.direction === c.verdict ? "hit" : "miss";
  return c.observation?.direction ?? null;
}
export function result(c: Card) {
  const key = assessment(c);
  if (key) return assessmentLabels[key];
  const labels = { tak: "Zdarzenie potwierdzone", nie: "Zdarzenie wykluczone", liczbowa: "Rozliczona liczbowo", otwarta: "Otwarta", niejednoznaczna: "Niejednoznaczna", warunkowa: "Warunkowa", "poza-punktacja": "Poza punktacją" };
  return labels[c.verdict];
}
export const resolved = (c: Card) => c.verdict === "tak" || c.verdict === "nie";
export function brier(c: Card) {
  if (!resolved(c) || c.probability === null || !c.scoreEligible) return null;
  return (c.probability - Number(c.verdict === "tak")) ** 2;
}
export function points(criteria: (string | null)[]) {
  return criteria.length ? Math.round(criteria.filter(Boolean).length * 100 / criteria.length) : null;
}
export const cardUrl = (c: Card) => "/prognozy/" + c.id;
export const ofPerson = (id: string) => cards.filter(c => c.person === id);
export const distinctSources = (list: Card[]) => new Set(list.map(c => c.sourceId)).size;
