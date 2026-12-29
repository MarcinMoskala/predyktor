"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { ArrowUpRight, Menu, Search, X } from "lucide-react";
import { norm } from "@/lib/tekst";
import { KomentarzeHost } from "@/components/Komentarze";
import { WiadomosciLink } from "@/components/Wiadomosci";

const REPO = "https://github.com/MarcinMoskala/predyktor"; // nie z lib/dane: ten moduł wciągnąłby cały zbiór danych do przeglądarki

export interface IndexEntry { t: string; m: string; h: string }

const links = [
  { href: "/", label: "Ranking" },
  { href: "/ewolucja", label: "Ewolucja poglądów" },
  { href: "/metodologia", label: "Metodologia" },
  { href: "/wspoltworz", label: "Współtwórz" },
];

function isActive(href: string, path: string) {
  if (href === "/") return path === "/" || ["/analitycy", "/ksiazki", "/zrodla", "/predykcje", "/wypowiedzi"].some(p => path.startsWith(p));
  return path.startsWith(href);
}

export default function Shell({ children }: { children: React.ReactNode }) {
  const [index, setIndex] = useState<IndexEntry[]>([]);
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const [term, setTerm] = useState("");
  const dialog = useRef<HTMLDialogElement>(null);

  function show() {
    setTerm("");
    dialog.current?.showModal();
    if (!index.length) fetch((process.env.NEXT_PUBLIC_BASE_PATH || "") + "/szukaj.json").then(r => r.json()).then(setIndex).catch(() => {});
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (dialog.current?.open) dialog.current.close(); else show();
      }
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, []);

  const nt = norm(term.trim());
  const matches = index.filter(x => !nt || norm(x.t + " " + x.m).includes(nt)).slice(0, 12);

  return (
    <div className="pk-shell">
      <header className="pk-top">
        <div className="pk-top-in">
          <Link href="/" className="pk-brand" onClick={() => setOpen(false)}>
            <span><svg viewBox="1 1 14 14" width="20" height="20" aria-hidden="true"><rect x="3" y="2" width="2" height="12" rx=".3" fill="currentColor" /><circle cx="8" cy="7" r="4" fill="none" stroke="currentColor" strokeWidth="2" /><rect x="7" y="6" width="2" height="2" rx=".5" fill="currentColor" /></svg></span>Predyktor
          </Link>
          <nav className={"pk-nav" + (open ? " open" : "")} aria-label="Główna nawigacja">
            {links.map(l => (
              <Link key={l.href} href={l.href} aria-current={isActive(l.href, path) ? "page" : undefined} onClick={() => setOpen(false)}>{l.label}</Link>
            ))}
            <WiadomosciLink current={path.startsWith("/wiadomosci")} onClick={() => setOpen(false)} />
          </nav>
          <button className="pk-searchbtn" onClick={show} aria-label="Szukaj">
            <Search size={15} /><span>Szukaj</span><kbd>Ctrl K</kbd>
          </button>
          <button className="pk-burger" onClick={() => setOpen(!open)} aria-label={open ? "Zamknij menu" : "Otwórz menu"} aria-expanded={open}>
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </header>
      <main key={path}>{children}</main>
      <KomentarzeHost />
      <footer className="pk-foot">Predyktor · ocena prognoz analityków geopolitycznych · wszystkie oceny dotyczą wypowiedzi, nie osób.
        <br />Projekt otwartoźródłowy: <a href={REPO} target="_blank" rel="noreferrer">kod, dane i oceny na GitHubie</a> · <Link href="/wspoltworz">zbadaj analityka</Link></footer>
      <dialog ref={dialog} className="searchDialog" onClick={e => { if (e.target === dialog.current) dialog.current?.close(); }}>
        <div className="dialogTitle">
          <Search size={19} />
          <input autoFocus aria-label="Szukaj analityków, źródeł i predykcji" placeholder="Szukaj analityków, źródeł i predykcji…" value={term} onChange={e => setTerm(e.target.value)} />
          <button onClick={() => dialog.current?.close()} aria-label="Zamknij wyszukiwanie"><X size={18} /></button>
        </div>
        <div className="results">
          {matches.map(x => (
            <Link key={x.h} href={x.h} onClick={() => dialog.current?.close()}>
              <span>{x.t}<small>{x.m}</small></span><ArrowUpRight size={15} />
            </Link>
          ))}
          {!matches.length && <p>Brak wyników dla tej frazy.</p>}
        </div>
      </dialog>
    </div>
  );
}
