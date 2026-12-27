// Rodzaje rozstrzygnięć. Osobno od lib/dane, bo import tamtego modułu w komponencie klienckim wysyła czytelnikowi cały zbiór danych (ponad 50 MB).
export type Outcome = "sprawdzona" | "chybiona" | "kierunek-zgodny" | "kierunek-niezgodny" | "otwarta" | "nierozstrzygalna";

export const outcomeInfo: Record<Outcome, { label: string; tone: "good" | "bad" | "goodSoft" | "badSoft" | "neutral" | "muted"; desc: string }> = {
  "sprawdzona": { label: "Sprawdzona", tone: "good", desc: "Zdarzenie rozstrzygnęło się tak, jak przewidywał analityk." },
  "chybiona": { label: "Chybiona", tone: "bad", desc: "Zdarzenie rozstrzygnęło się wbrew przewidywaniu." },
  "kierunek-zgodny": { label: "Kierunek zgodny", tone: "goodSoft", desc: "Brak ostatecznego rozstrzygnięcia, ale późniejsze zdarzenia i twarde dane wyraźnie pokazują ruch w przewidywaną stronę." },
  "kierunek-niezgodny": { label: "Kierunek niezgodny", tone: "badSoft", desc: "Brak ostatecznego rozstrzygnięcia, ale późniejsze zdarzenia i twarde dane wyraźnie pokazują ruch w przeciwną stronę." },
  "otwarta": { label: "Otwarta", tone: "neutral", desc: "Termin jeszcze nie minął, zdarzenie nie zaszło albo twarde dane nie pokazują wyraźnego kierunku." },
  "nierozstrzygalna": { label: "Nierozstrzygalna", tone: "muted", desc: "Sformułowanie nie pozwala stwierdzić, czy się spełniło (brak mierzalnego skutku, scenariusz bez wyboru, intencja zamiast zdarzenia)." },
};
