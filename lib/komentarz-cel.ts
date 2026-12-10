/**
 * Opis tego, czego dotyczy komentarz czytelnika. Moduł bez "use client": `dk()` wolno wołać
 * w komponentach serwerowych, żeby oznaczyć sekcję strony (zaznaczenie tekstu w jej środku
 * zostanie przypisane do tej sekcji, a nie tylko do całej strony).
 */
export interface Encja { type: string; key: string; parentKey?: string }
export type Rodzaj = "dispute" | "bug" | "question" | "feedback";
export interface Cel {
  /** Czego dotyczy komentarz – widzi to czytelnik w oknie i redakcja w zgłoszeniu. */
  label: string;
  entity?: Encja;
  /** Zaznaczony fragment tekstu. */
  fragment?: string;
  /** Plik w repozytorium, z którego pochodzi treść (wskazówka dla automatyzacji). */
  path?: string;
  /** Rodzaj zgłoszenia wybrany na starcie. */
  kind?: Rodzaj;
}

export const OCENY = "lib/analiza/predykcje/slepa-ocena.json";

/** Atrybut sekcji: `<section {...dk({ label: "…" })}>`. */
export function dk(cel: Cel): { "data-komentarz": string } {
  return { "data-komentarz": JSON.stringify(cel) };
}

export const celPredykcji = (id: string, title: string, person?: string): Cel => ({
  label: `Ocena predykcji: „${title.length > 140 ? title.slice(0, 139) + "…" : title}”`,
  entity: { type: "prediction", key: id, parentKey: person },
  path: OCENY,
  kind: "dispute",
});
