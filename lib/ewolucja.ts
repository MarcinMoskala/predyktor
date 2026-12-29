import raw from "./dane/ewolucja.json";

/** Wypowiedź na osi czasu; `stance` to pozycja na skali sprawy (0–4), `page`: czy ma u nas własną stronę. */
export interface Glos { id: string; date: string; stance: number; gist: string; quote: string; title: string; url: string; time: string | null; page: boolean }
export interface Etap { from: string; to: string; title: string; text: string; statementIds: string[] }
export interface Droga { person: string; summary: string; materials: number; statements: Glos[]; stages: Etap[] }
export interface Sprawa { id: string; title: string; lead: string; scale: string[]; events: { date: string; label: string }[]; people: Droga[] }

export const sprawy = raw as unknown as Sprawa[];
export const sprawa = (id: string) => sprawy.find(s => s.id === id);
export const sprawyOsoby = (person: string) => sprawy.filter(s => s.people.some(p => p.person === person));
