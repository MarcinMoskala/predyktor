import { analyst, analysts, books, outlets, outletUrl, predictions, predictionUrl } from "@/lib/dane";
import { sprawy } from "@/lib/ewolucja";

export const dynamic = "force-static";

// Indeks wyszukiwarki (Ctrl K) – ładowany dopiero po otwarciu okna, żeby nie powiększać każdej strony.
export function GET() {
  const index = [
    ...sprawy.map(s => ({ t: s.title, m: "Ewolucja poglądów", h: "/ewolucja/" + s.id })),
    ...analysts.map(a => ({ t: a.name, m: "Profil analityka", h: "/analitycy/" + a.id })),
    ...outlets.map(z => ({ t: z.name, m: `Źródło: ${z.kind} · ${z.people.map(p => analyst(p.person)?.name).join(", ")}`, h: outletUrl(z) })),
    ...predictions.map(p => ({ t: p.title, m: [analysts.find(a => a.id === p.person)?.name, ...(p.bookIds ?? []).map(id => `„${books.find(b => b.id === id)?.title}”`)].filter(Boolean).join(" · "), h: predictionUrl(p.id) })),
  ];
  return Response.json(index);
}
