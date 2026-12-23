import raw from "./dane/spory.json";
import type { Outcome } from "./dane";

/** Obrona i zarzut wobec jednego rozstrzygnięcia oraz odpowiedź na ten zarzut. */
export interface Spor {
  obrona: string; atak: string; odpowiedz: string; data: string;
  zrodla?: { title: string; url: string }[];
  /** Ocena sprzed sporu, jeśli zarzut okazał się trafny. */
  przedtem?: Outcome;
}
const spory = raw as unknown as Record<string, Spor>;
export const spor = (id: string): Spor | undefined => spory[id];
