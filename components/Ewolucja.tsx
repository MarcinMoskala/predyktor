"use client";
import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";
import { Suspense, type ReactNode } from "react";
import { ArrowUpRight } from "lucide-react";
import { odmiana } from "@/lib/tekst";
import type { Droga, Glos, Sprawa } from "@/lib/ewolucja";

export interface OsobaEwolucji extends Droga { name: string; color: string; avatar: ReactNode }
interface Props { id: string; osoby: OsobaEwolucji[]; skala: string[]; zdarzenia: Sprawa["events"] }

const NA_START = 2; // tyle osób, z największą liczbą wypowiedzi, widać przed wyborem
const data = (d: string) => new Intl.DateTimeFormat("pl-PL", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(new Date(d));
const kotwica = (id: string) => "w-" + id;

export default function Ewolucja(p: Props) {
  return <Suspense fallback={<Widok {...p} wybrane={p.osoby.slice(0, NA_START).map(o => o.person)} />}><ZAdresu {...p} /></Suspense>;
}

function ZAdresu(p: Props) {
  const path = usePathname(), z = (useSearchParams().get("osoby") ?? "").split(",").filter(i => p.osoby.some(o => o.person === i));
  const wybrane = z.length ? z : p.osoby.slice(0, NA_START).map(o => o.person);
  const zmien = (i: string) => {
    const nowe = wybrane.includes(i) ? wybrane.filter(x => x !== i) : [...wybrane, i];
    if (nowe.length) window.history.replaceState(null, "", `${process.env.NEXT_PUBLIC_BASE_PATH ?? ""}${path}?osoby=${nowe.join(",")}`);
  };
  return <Widok {...p} wybrane={wybrane} zmien={zmien} />;
}

function Widok({ osoby, skala, zdarzenia, wybrane, zmien = () => {} }: Props & { wybrane: string[]; zmien?: (i: string) => void }) {
  const widoczne = osoby.filter(o => wybrane.includes(o.person));
  return (
    <>
      <div className="pk-ew-wybor" role="group" aria-label="Osoby do porównania">
        {osoby.map(o => (
          <button key={o.person} type="button" aria-pressed={wybrane.includes(o.person)} onClick={() => zmien(o.person)}>
            <i style={{ background: o.color }} />{o.name}<small className="mono">{o.statements.length}</small>
          </button>
        ))}
      </div>
      <Wykres osoby={widoczne} skala={skala} zdarzenia={zdarzenia} />
      <div className={"pk-ew-drogi" + (widoczne.length > 1 ? " obok" : "")}>{widoczne.map(o => <Droga1 key={o.person} o={o} skala={skala} zdarzenia={zdarzenia} />)}</div>
    </>
  );
}

const W = 1000, WIERSZ = 46, GORA = 12, DOL = 26;
function Wykres({ osoby, skala, zdarzenia }: Pick<Props, "osoby" | "skala" | "zdarzenia">) {
  const t = (d: string) => Date.parse(d), daty = [...osoby.flatMap(o => o.statements.map(s => t(s.date))), ...zdarzenia.map(z => t(z.date))];
  const od = Math.min(...daty), zakres = Math.max(...daty) - od || 1, H = GORA + WIERSZ * skala.length + DOL;
  const x = (d: string | number) => 14 + ((typeof d === "number" ? d : t(d)) - od) / zakres * (W - 28);
  const y = (s: number) => GORA + WIERSZ * (skala.length - 1 - s) + WIERSZ / 2;
  const lata = Array.from({ length: new Date(od + zakres).getUTCFullYear() - new Date(od).getUTCFullYear() }, (_, i) => new Date(od).getUTCFullYear() + 1 + i);
  return (
    <figure className="pk-ew-wykres">
      <div className="pk-ew-osie" aria-hidden>{[...skala].reverse().map(s => <span key={s} style={{ height: WIERSZ }}>{s}</span>)}</div>
      <div className="pk-ew-pole">
        <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" style={{ height: H }} aria-hidden>
          {skala.map((s, i) => <line key={s} x1={0} x2={W} y1={y(i)} y2={y(i)} className="siatka" />)}
          {lata.map(r => <line key={r} x1={x(`${r}-01-01`)} x2={x(`${r}-01-01`)} y1={H - DOL} y2={H - DOL + 6} className="rok" />)}
          {zdarzenia.map(z => <line key={z.date} x1={x(z.date)} x2={x(z.date)} y1={GORA} y2={H - DOL} className="zdarzenie" />)}
        </svg>
        {lata.map(r => <span key={r} className="pk-ew-rok mono" style={{ left: `${x(`${r}-01-01`) / W * 100}%` }}>{r}</span>)}
        {zdarzenia.map((z, i) => <span key={z.date} className="pk-ew-nr mono" style={{ left: `${x(z.date) / W * 100}%` }} title={`${data(z.date)}: ${z.label}`}>{i + 1}</span>)}
        {osoby.flatMap((o, n) => o.statements.map((s, i) => (
          <a key={o.person + s.id} href={"#" + kotwica(s.id)} className="pk-ew-punkt" title={`${o.name}, ${data(s.date)}: ${s.gist}`} aria-label={`${o.name}, ${data(s.date)}: ${s.gist}`}
            onClick={() => document.getElementById("wszystkie-" + o.person)?.setAttribute("open", "")}
            style={{ left: `${x(s.date) / W * 100}%`, top: y(s.stance) + (n - (osoby.length - 1) / 2) * Math.min(9, 30 / osoby.length) + (i % 3 - 1) * 3, background: o.color }} />
        )))}
      </div>
      <figcaption><ol>{zdarzenia.map(z => <li key={z.date}><span className="mono">{data(z.date)}</span> {z.label}</li>)}</ol></figcaption>
    </figure>
  );
}

function Droga1({ o, skala, zdarzenia }: { o: OsobaEwolucji } & Pick<Props, "skala" | "zdarzenia">) {
  const glos = new Map(o.statements.map(s => [s.id, s]));
  // Zdarzenie stoi przed pierwszym etapem, który zaczął się po nim.
  const przed = (i: number) => zdarzenia.filter(z => z.date <= (o.stages[i]?.from ?? "9999") && (i === 0 || z.date > o.stages[i - 1].from));
  return (
    <section className="pk-card pk-ew-droga" aria-label={o.name}>
      <Link href={"/analitycy/" + o.person} className="pk-card-head">{o.avatar}<span><strong>{o.name}</strong><small className="mono">{o.statements.length} {odmiana(o.statements.length, "wypowiedź", "wypowiedzi", "wypowiedzi")} z {o.materials} {odmiana(o.materials, "materiału", "materiałów", "materiałów")}</small></span></Link>
      <p className="pk-ew-skrot">{o.summary}</p>
      <ol className="pk-ew-etapy">
        {o.stages.map((e, i) => (
          <li key={e.from + i}>
            {przed(i).map(z => <p key={z.date} className="pk-ew-zdarzenie"><span className="mono">{data(z.date)}</span> {z.label}</p>)}
            <div className="pk-ew-etap" style={{ borderColor: o.color }}>
              <small className="mono">{data(e.from)}{e.to !== e.from && ` – ${data(e.to)}`}</small>
              <h3>{e.title}</h3>
              <p>{e.text}</p>
              {e.statementIds.map(id => glos.get(id)!).map(s => <blockquote key={s.id}>„{s.quote}”<Zrodlo s={s} /></blockquote>)}
            </div>
          </li>
        ))}
      </ol>
      {przed(o.stages.length).map(z => <p key={z.date} className="pk-ew-zdarzenie"><span className="mono">{data(z.date)}</span> {z.label}</p>)}
      <details id={"wszystkie-" + o.person} className="pk-ew-wszystkie">
        <summary>Wszystkie wypowiedzi ({o.statements.length})</summary>
        <ul>{o.statements.map(s => <li key={s.id} id={kotwica(s.id)}><span className="pk-chip">{skala[s.stance]}</span> {s.gist}<Zrodlo s={s} /></li>)}</ul>
      </details>
    </section>
  );
}

const Zrodlo = ({ s }: { s: Glos }) => (
  <cite>{data(s.date)} · <a href={s.url} target="_blank" rel="noreferrer">{s.title}{s.time && `, ${s.time}`} <ArrowUpRight size={12} /></a>{s.page && <> · <Link href={"/wypowiedzi/" + encodeURIComponent(s.id)}>kontekst</Link></>}</cite>
);
