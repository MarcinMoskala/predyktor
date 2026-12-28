"use client";
import Link from "next/link";
import { useState } from "react";
import { MIN_N, type MiaryOkresu, type Okres } from "@/lib/okresy";
import { odmiana, signed } from "@/lib/tekst";

export interface Punkt extends Okres { m: MiaryOkresu }
interface Wykres {
  tytul: string; subiektywna?: boolean; opis: string; min: number; max: number; kreski: number[];
  wartosc: (m: MiaryOkresu) => number | null; ci?: (m: MiaryOkresu) => [number | null, number | null];
  pokaz: (v: number) => string; probka: (m: MiaryOkresu) => string;
}
const tez = (n: number) => `${n} ${odmiana(n, "oceniona teza", "ocenione tezy", "ocenionych tez")}`;
const zakresTekst = (w: Wykres, m: MiaryOkresu) => { const [lo, hi] = w.ci?.(m) ?? [null, null]; return lo == null || hi == null ? "" : `90% przedział: ${w.pokaz(lo)} … ${w.pokaz(hi)}`; };

/** Oceny analityka w kolejnych latach albo okresach: trzy wykresy i te same liczby w tabeli. */
export default function OcenyWLatach({ lata, okresy, color }: { lata: Punkt[]; okresy: Punkt[]; color: string }) {
  const [widok, setWidok] = useState<"lata" | "okresy">("lata");
  const punkty = widok === "lata" ? lata : okresy;
  // Skala z obu widoków naraz, żeby wykres nie skakał przy przełączaniu.
  const wszystkie = [...lata, ...okresy].map(p => p.m);
  const R = Math.max(20, ...wszystkie.filter(m => m.score != null).flatMap(m => [m.score!, ...m.ci].map(v => Math.ceil(Math.abs(v ?? 0) / 10) * 10)));
  const S = Math.max(40, ...wszystkie.map(m => Math.ceil((m.bold ?? 0) / 20) * 20));
  const wykresy: Wykres[] = [
    { tytul: "Trafność ponad oczekiwania", opis: "Punkty procentowe; zero to tyle trafień, ile można było oczekiwać.", min: -R, max: R, kreski: [-R, 0, R], wartosc: m => m.score, ci: m => m.ci, pokaz: v => `${signed(v)} pp`, probka: m => tez(m.n) },
    { tytul: "Jakość wyjaśnień", subiektywna: true, opis: "Punkty od 0 do 100.", min: 0, max: 100, kreski: [0, 50, 100], wartosc: m => m.explain.score, ci: m => m.explain.ci, pokaz: v => String(v), probka: m => `${m.explain.n} ${odmiana(m.explain.n, "materiał", "materiały", "materiałów")}` },
    { tytul: "Śmiałe prognozy", opis: "Odsetek śmiałych tez wśród sprawdzalnych.", min: 0, max: S, kreski: [0, S / 2, S], wartosc: m => m.bold, pokaz: v => `${v}%`, probka: m => `${m.boldCount!.n} z ${m.boldCount!.of} tez` },
  ];
  return (
    <>
      <div className="pk-lata-pasek">
        <p className="pk-fine">Prognoza należy do roku, w którym padła po raz pierwszy, a wyjaśnienia do roku publikacji materiału. Pionowa kreska to 90-procentowy przedział niepewności: gdy kreski dwóch lat się nakładają, różnica może być przypadkiem. Kliknij rok, by zobaczyć prognozy.</p>
        <div className="pk-segment" role="group" aria-label="Podział czasu">
          {(["lata", "okresy"] as const).map(w => <button key={w} type="button" aria-pressed={widok === w} className={widok === w ? "on" : ""} onClick={() => setWidok(w)}>{w}</button>)}
        </div>
      </div>
      <div className="pk-lata">{wykresy.map(w => <Panel key={w.tytul} w={w} punkty={punkty} color={color} />)}</div>
      <details className="pk-fold pk-lata-tabela">
        <summary>Te same liczby w tabeli</summary>
        <div className="pk-scroll pk-cala">
          <table className="pk-table pk-domtable">
            <thead><tr><th>{widok === "lata" ? "Rok" : "Okres"}</th><th className="r">Ocenione tezy</th><th className="r">Trafność vs oczekiwana</th><th className="r">Przewaga [90%]</th><th className="r">Wyjaśnienia (subiektywnie)</th><th className="r">Śmiałe tezy</th></tr></thead>
            <tbody>
              {punkty.map(({ key, label, m }) => (
                <tr key={key} className={m.score == null ? "dim" : ""}>
                  <td><Link href={`?okres=${key}#predykcje`} scroll={false}>{label}</Link></td>
                  <td className="r mono">{m.n}</td>
                  <td className="r mono">{m.score == null ? "—" : `${m.hitRate}% vs ${m.expectedRate}%`}</td>
                  <td className="r mono">{m.score == null ? "za mało danych" : `${signed(m.score)} pp`}{m.ci[0] != null && <small>[{signed(m.ci[0])}, {signed(m.ci[1])}]</small>}</td>
                  <td className="r mono">{m.explain.score ?? "—"}<small>z {m.explain.n}</small></td>
                  <td className="r mono">{m.bold == null ? "—" : `${m.bold}%`}<small>{m.boldCount!.n} z {m.boldCount!.of}</small></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </>
  );
}

function Panel({ w, punkty, color }: { w: Wykres; punkty: Punkt[]; color: string }) {
  const y = (v: number) => (100 * (Math.min(w.max, Math.max(w.min, v)) - w.min)) / (w.max - w.min);
  const co = Math.ceil(punkty.length / 7); // podpisy co drugi albo trzeci rok, gdy lat jest dużo; ostatni zawsze
  return (
    <figure className="pk-lata-panel">
      <figcaption><b>{w.tytul}</b>{w.subiektywna && <span className="pk-chip pk-subiektywna">ocena subiektywna</span>}<small>{w.opis}</small></figcaption>
      <div className="pk-lata-wykres">
        {w.kreski.map(k => <span key={k} className={"pk-lata-kreska" + (k === 0 ? " zero" : "")} style={{ bottom: y(k) + "%" }}><i className="mono">{w.min < 0 ? signed(k) : k}</i></span>)}
        <div className="pk-lata-kolumny">
          {punkty.map(({ key, label, m }, i) => {
            const v = w.wartosc(m), [lo, hi] = w.ci?.(m) ?? [null, null];
            const opis = v == null ? `za mało danych (${w.probka(m)})` : w.pokaz(v);
            return (
              <Link key={key} href={`?okres=${key}#predykcje`} scroll={false} aria-label={`${label}: ${opis}`}>
                {v != null && !w.ci && <span className="slupek" style={{ height: y(v) + "%", background: color }} />}
                {lo != null && hi != null && <span className="ci" style={{ bottom: y(lo) + "%", height: y(hi) - y(lo) + "%", background: color }} />}
                {v != null && w.ci && <span className="kropka" style={{ bottom: y(v) + "%", background: color }} />}
                {(punkty.length - 1 - i) % co === 0 && <span className="rok mono">{label}</span>}
                <span className={"dymek" + (i < punkty.length / 3 ? " lewy" : i >= (2 * punkty.length) / 3 ? " prawy" : "")}><b>{label}: {opis}</b>{v != null && <>{zakresTekst(w, m) && <i>{zakresTekst(w, m)}</i>}<i>{w.probka(m)}</i></>}</span>
              </Link>
            );
          })}
        </div>
      </div>
      {punkty.some(p => w.wartosc(p.m) == null) && <small className="pk-lata-brak">Puste miejsce: mniej niż {MIN_N} {w.subiektywna ? "materiałów" : "tez"}.</small>}
    </figure>
  );
}
