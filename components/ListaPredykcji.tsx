"use client";
import Link from "next/link";
import { Komentuj } from "@/components/Komentarze";
import { celPredykcji, dk } from "@/lib/komentarz-cel";
import { useRouter, usePathname, useSearchParams } from "next/navigation";
import { useMemo, useState } from "react";
import { Search } from "lucide-react";
import { wZakresie, zakres } from "@/lib/okresy";
import { norm } from "@/lib/tekst";
import { outcomeInfo, rankInfo, ranks, type Outcome, type Rank } from "@/lib/wyniki";

export interface Item {
  id: string; title: string; outcome: Outcome; kind: "prognoza" | "warunkowa" | "mozliwosc" | "opis"; n: number;
  first: string | null; last: string | null; kinds: ("article" | "video" | "book")[]; chapter?: string; domain?: string; rank?: Rank;
}
const PAGE = 25;
const sorts = {
  "data-malejaco": "Najnowsze",
  "data-rosnaco": "Najstarsze",
} as const;
type Sort = keyof typeof sorts;

const d = (iso: string | null) =>
  iso ? new Intl.DateTimeFormat("pl-PL", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(new Date(iso)) : "brak daty";

export default function ListaPredykcji({ items, domains = {} }: { items: Item[]; domains?: Record<string, string> }) {
  const router = useRouter(), path = usePathname(), params = useSearchParams();
  const wynik = params.get("wynik") ?? "wszystkie";
  const rodzaj = params.get("rodzaj") ?? "prognozy";
  const dziedzina = params.get("dziedzina") ?? "";
  const okres = zakres(params.get("okres") ?? "") ? params.get("okres")! : "";
  const ranga = ranks.find(r => rankInfo[r].key === params.get("ranga"));
  const sort = (params.get("sort") as Sort) in sorts ? (params.get("sort") as Sort) : "data-malejaco";
  const [q, setQ] = useState("");
  const [shown, setShown] = useState(PAGE);

  function set(key: string, value: string, def: string) {
    const next = new URLSearchParams(params.toString());
    if (value === def) next.delete(key); else next.set(key, value);
    setShown(PAGE);
    const qs = next.toString();
    router.replace(path + (qs ? "?" + qs : "") + "#predykcje", { scroll: false });
  }

  const counts = useMemo(() => {
    const c: Record<string, number> = {};
    for (const i of items) c[i.outcome] = (c[i.outcome] ?? 0) + 1;
    return c;
  }, [items]);

  /** Rok pierwszej wypowiedzi, tak samo jak w ocenach w kolejnych latach. */
  const rok = (i: Item) => Number(i.first?.slice(0, 4) ?? 0);
  const lata = useMemo(() => [...new Set(items.map(rok))].filter(Boolean).sort((a, b) => b - a).map(String), [items]);

  const list = useMemo(() => {
    const z = zakres(okres);
    const nq = norm(q.trim());
    const f = items.filter(i => (wynik === "wszystkie" || i.outcome === wynik) && (rodzaj === "wszystkie" || (rodzaj === "mozliwosci" ? i.kind === "mozliwosc" || i.kind === "opis" : i.kind === "prognoza" || i.kind === "warunkowa")) && (!dziedzina || i.domain === dziedzina) && (ranga == null || i.rank === ranga) && (!z || wZakresie(rok(i), z))
      && (!nq || norm(i.title).includes(nq)));
    const dir = sort.endsWith("rosnaco") ? 1 : -1;
    const byDate = (i: Item) => i.last ?? i.first ?? "";
    f.sort((a, b) => byDate(a).localeCompare(byDate(b)) * dir);
    return f;
  }, [items, wynik, rodzaj, dziedzina, okres, ranga, sort, q]);

  return (
    <div className="pk-list" id="predykcje">
      <div className="pk-filters" role="group" aria-label="Filtr wyniku">
        <button className={wynik === "wszystkie" ? "on" : ""} onClick={() => set("wynik", "wszystkie", "wszystkie")}>Wszystkie <b className="mono">{items.length}</b></button>
        {(Object.keys(outcomeInfo) as Outcome[]).filter(o => counts[o]).map(o => (
          <button key={o} className={(wynik === o ? "on " : "") + "tone-" + outcomeInfo[o].tone} onClick={() => set("wynik", o, "wszystkie")}>
            {outcomeInfo[o].label} <b className="mono">{counts[o]}</b>
          </button>
        ))}
      </div>
      <label className="pk-select">Rodzaj:
        <select value={rodzaj} onChange={e => set("rodzaj", e.target.value, "prognozy")}>
          <option value="prognozy">Prognozy i warunkowe</option>
          <option value="mozliwosci">Możliwości i opisy</option>
          <option value="wszystkie">Wszystkie wpisy</option>
        </select>
      </label>
      {dziedzina && (
        <p className="pk-active-filter">Dziedzina: <b>{domains[dziedzina] ?? dziedzina}</b>
          <button onClick={() => set("dziedzina", "", "")} aria-label="Usuń filtr dziedziny">× wyczyść</button></p>
      )}
      <div className="pk-toolbar">
        <label className="pk-search"><Search size={15} />
          <input type="search" placeholder="Szukaj w tytułach predykcji…" value={q} onChange={e => { setQ(e.target.value); setShown(PAGE); }} aria-label="Szukaj w predykcjach" />
        </label>
        {lata.length > 1 && (
          <label className="pk-select">Rok:
            <select value={okres} onChange={e => set("okres", e.target.value, "")}>
              <option value="">wszystkie</option>
              {okres && !lata.includes(okres) && <option value={okres}>{okres.replace(/^(do|od)-/, "$1 ").replace("-", "–")}</option>}
              {lata.map(r => <option key={r} value={r}>{r}</option>)}
            </select>
          </label>
        )}
        {items.some(i => i.rank != null) && (
          <label className="pk-select">Ranga:
            <select value={ranga == null ? "" : rankInfo[ranga].key} onChange={e => set("ranga", e.target.value, "")}>
              <option value="">wszystkie</option>
              {ranks.map(r => <option key={r} value={rankInfo[r].key}>{rankInfo[r].label} ({items.filter(i => i.rank === r).length})</option>)}
            </select>
          </label>
        )}
        <label className="pk-select">Sortuj:
          <select value={sort} onChange={e => set("sort", e.target.value, "data-malejaco")}>
            {Object.entries(sorts).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </label>
      </div>
      <p className="pk-count mono">{list.length} z {items.length} predykcji</p>
      <ul className="pk-rows">
        {list.slice(0, shown).map(i => (
          <li key={i.id} className="pk-row-li" {...dk(celPredykcji(i.id, i.title))}>
            <Link href={"/predykcje/" + encodeURIComponent(i.id)} className="pk-row">
              <span className="pk-row-main">
                <strong>{i.title}</strong>
                <span className="pk-row-meta">
                  <span>{i.first === i.last || !i.last ? d(i.first) : `${d(i.first)} – ${d(i.last)}`}</span>
                  <span>{i.n} {i.n === 1 ? "wypowiedź" : i.n < 5 ? "wypowiedzi" : "wypowiedzi"}</span>
                  <span>{i.kinds.map(k => k === "video" ? "wideo" : k === "book" ? "książka" : "artykuł").join(" + ")}</span>
                  {i.kind !== "prognoza" && <span>{i.kind === "warunkowa" ? "warunkowa" : i.kind === "mozliwosc" ? "możliwość" : "opis"}</span>}
                  {i.rank != null && i.rank !== 1 && <span>{rankInfo[i.rank].label}</span>}
                  {i.chapter && <span>{i.chapter}</span>}
                </span>
              </span>
              <span className="pk-row-side">
                <span className={"pk-badge tone-" + outcomeInfo[i.outcome].tone}>{outcomeInfo[i.outcome].label}</span>
              </span>
            </Link>
            <Komentuj cel={celPredykcji(i.id, i.title)} ikona />
          </li>
        ))}
      </ul>
      {!list.length && <p className="pk-empty">Żadna predykcja nie pasuje do wybranych filtrów.</p>}
      {list.length > shown && (
        <button className="pk-more" onClick={() => setShown(s => s + PAGE)}>Pokaż więcej ({list.length - shown})</button>
      )}
    </div>
  );
}
