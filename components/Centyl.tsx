"use client";
import { createContext, useContext } from "react";
import { CiBar, type Przedzial } from "@/components/Miary";
import { CENTYL, naCentylu, type Centyl } from "@/lib/ranking";
import { signed } from "@/lib/tekst";

/** Którą wartość z przedziału pokazać. Poza rankingiem nikt go nie ustawia, więc zostaje zwykły wynik. */
export const CentylKontekst = createContext<Centyl>(CENTYL);

export const nazwyCentyli: Record<Centyl, string> = { 10: "ostrożnie", 50: "domyślnie", 90: "optymistycznie" };

/** Liczba i pasek przewagi na wybranym centylu; działa też w kartach zbudowanych na serwerze. */
export default function Przewaga({ score, ci, band, color }: { score: number; ci: Przedzial; band: Przedzial; color: string }) {
  const centyl = useContext(CentylKontekst), v = naCentylu({ score, band }, centyl);
  const wynik = v == null ? null : Math.round(v);
  return (
    <>
      <strong className="pk-tile-value"><span className="mono">{signed(wynik)}</span><em> pp</em></strong>
      <CiBar score={wynik} ci={ci} color={color} />
      {centyl !== CENTYL && <small className="pk-tile-note mono">{centyl}. centyl ({nazwyCentyli[centyl]}); wynik: {signed(score)} pp</small>}
    </>
  );
}
