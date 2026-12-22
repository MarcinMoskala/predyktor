import { analysts, books, predictions, predictionUrl } from "@/lib/dane";

export const dynamic = "force-static";

// Indeks wyszukiwarki (Ctrl K) – ładowany dopiero po otwarciu okna, żeby nie powiększać każdej strony.
export function GET() {
  const index = [
    ...analysts.map(a => ({ t: a.name, m: "Profil analityka", h: "/analitycy/" + a.id })),
    ...books.map(b => ({ t: b.title, m: `Książka · ${b.author}`, h: "/ksiazki/" + b.id })),
    ...predictions.map(p => ({ t: p.title, m: [analysts.find(a => a.id === p.person)?.name, ...(p.bookIds ?? []).map(id => `„${books.find(b => b.id === id)?.title}”`)].filter(Boolean).join(" · "), h: predictionUrl(p.id) })),
  ];
  return Response.json(index);
}
