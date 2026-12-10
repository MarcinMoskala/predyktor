"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCallback, useEffect, useRef, useState, type FormEvent } from "react";
import { Check, MessageSquare, MessageSquarePlus, X } from "lucide-react";
import { signals, signalsEnabled, widok } from "@/lib/signals";
import type { Cel, Rodzaj } from "@/lib/komentarz-cel";

const EVT = "pk-komentarz";
export const EVT_ODSWIEZ = "pk-wiadomosci-odswiez";

export const rodzaje: Record<Rodzaj, { label: string; hint: string }> = {
  dispute: { label: "Kwestionuję ocenę", hint: "Co jest nie tak z rozstrzygnięciem, wynikiem albo liczbami? Najlepiej z linkiem do źródła." },
  bug: { label: "Błąd na stronie", hint: "Literówka, zepsuty link, coś się źle wyświetla albo nie działa." },
  question: { label: "Pytanie", hint: "Czego nie rozumiesz albo co chcesz wiedzieć?" },
  feedback: { label: "Sugestia", hint: "Co warto zmienić, dodać albo zrobić inaczej?" },
};

/** Otwiera okno komentarza z dowolnego miejsca (przyciski `Komentuj`, inne komponenty klienckie). */
export function otworzKomentarz(cel: Cel) {
  window.dispatchEvent(new CustomEvent<Cel>(EVT, { detail: cel }));
}

/** Mały przycisk „Skomentuj” przy elemencie strony. Bez skonfigurowanego Signals nie rysuje się wcale. */
export function Komentuj({ cel, label, ikona = false }: { cel: Cel; label?: string; ikona?: boolean }) {
  if (!signalsEnabled) return null;
  const text = label ?? (cel.kind === "dispute" ? "Kwestionuję ocenę" : "Skomentuj");
  return (
    <button type="button" className={"pk-komentuj" + (ikona ? " is-icon" : "")} title={`${text}: ${cel.label}`} aria-label={`${text}: ${cel.label}`}
      onClick={e => { e.preventDefault(); e.stopPropagation(); otworzKomentarz(cel); }}>
      <MessageSquarePlus size={14} />{!ikona && <span>{text}</span>}
    </button>
  );
}

function tytulStrony() {
  return document.title.replace(/\s*\|\s*Predyktor$/, "") || "Predyktor";
}

/** Cel z najbliższej oznaczonej sekcji (`data-komentarz`) albo cała strona. */
function celDla(node: Node | null, path: string): Cel {
  const el = node instanceof Element ? node : node?.parentElement;
  const raw = el?.closest("[data-komentarz]")?.getAttribute("data-komentarz");
  if (raw) {
    try { return JSON.parse(raw) as Cel; } catch { /* zepsuty atrybut: cała strona */ }
  }
  return { label: `Strona: ${tytulStrony()}`, entity: widok(path).entity };
}

interface Zaznaczenie { x: number; y: number; text: string; cel: Cel }

/** Montowany raz w `Shell`: odsłony stron, okno komentarza, komentowanie zaznaczonego tekstu i przycisk „Uwagi”. */
export function KomentarzeHost() {
  const path = usePathname() || "/";
  const [cel, setCel] = useState<Cel | null>(null);
  const [zazn, setZazn] = useState<Zaznaczenie | null>(null);

  useEffect(() => {
    try {
      const v = widok(path);
      signals().page(v.key, { entity: v.entity, path });
    } catch { /* telemetria nie psuje strony */ }
  }, [path]);

  useEffect(() => {
    const open = (e: Event) => { setZazn(null); setCel((e as CustomEvent<Cel>).detail); };
    window.addEventListener(EVT, open);
    return () => window.removeEventListener(EVT, open);
  }, []);

  const czytaj = useCallback(() => {
    const s = window.getSelection();
    const text = s?.toString().replace(/\s+/g, " ").trim() ?? "";
    if (!s || s.isCollapsed || text.length < 3 || !s.rangeCount) { setZazn(null); return; }
    const range = s.getRangeAt(0);
    const root = range.commonAncestorContainer;
    const el = root instanceof Element ? root : root.parentElement;
    if (!el?.closest("main") || el.closest("dialog, input, textarea, select, .pk-sel-btn")) { setZazn(null); return; }
    const r = range.getBoundingClientRect();
    if (!r.width && !r.height) { setZazn(null); return; }
    setZazn({ x: Math.min(Math.max(r.left + r.width / 2, 90), window.innerWidth - 90), y: r.top, text: text.slice(0, 2000), cel: celDla(root, path) });
  }, [path]);

  useEffect(() => {
    if (!signalsEnabled) return;
    const later = () => setTimeout(czytaj, 0);
    const hide = () => setZazn(null);
    document.addEventListener("mouseup", later);
    document.addEventListener("keyup", later);
    document.addEventListener("touchend", later);
    window.addEventListener("scroll", hide, { passive: true });
    return () => {
      document.removeEventListener("mouseup", later);
      document.removeEventListener("keyup", later);
      document.removeEventListener("touchend", later);
      window.removeEventListener("scroll", hide);
    };
  }, [czytaj]);

  useEffect(() => setZazn(null), [path]);

  if (!signalsEnabled) return null;
  return (
    <>
      {zazn && (
        <button type="button" className="pk-sel-btn" style={{ left: zazn.x, top: Math.max(zazn.y - 44, 8) }}
          onMouseDown={e => e.preventDefault()}
          onClick={() => { setCel({ ...zazn.cel, fragment: zazn.text }); setZazn(null); }}>
          <MessageSquarePlus size={15} /> Skomentuj zaznaczenie
        </button>
      )}
      <button type="button" className="pk-fab" onClick={() => setCel(celDla(null, path))} aria-label="Wyślij uwagę o tej stronie">
        <MessageSquare size={17} /><span>Uwagi</span>
      </button>
      {cel && <Okno cel={cel} path={path} onClose={() => setCel(null)} />}
    </>
  );
}

const PODPIS = "pk-podpis";

function Okno({ cel, path, onClose }: { cel: Cel; path: string; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const [kind, setKind] = useState<Rodzaj>(cel.kind ?? (cel.fragment ? "bug" : "feedback"));
  const [text, setText] = useState("");
  const [podpis, setPodpis] = useState("");
  const [stan, setStan] = useState<"edycja" | "wysylanie" | "wyslano">("edycja");
  const [blad, setBlad] = useState("");
  const externalId = useRef("");
  const pole = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    ref.current?.showModal();
    pole.current?.focus();
    try { setPodpis(localStorage.getItem(PODPIS) ?? ""); } catch { /* bez localStorage */ }
  }, []);

  async function wyslij(e: FormEvent) {
    e.preventDefault();
    if (stan === "wysylanie" || text.trim().length < 3) return;
    setStan("wysylanie"); setBlad("");
    externalId.current ||= `pk_${crypto.randomUUID()}`;
    const v = widok(path);
    const r = await signals().feedback.submit({
      text: text.trim(), kind, language: "pl", externalId: externalId.current,
      title: cel.label.slice(0, 250),
      authorName: podpis.trim() || undefined,
      target: {
        pageKey: v.key,
        url: location.href,
        entity: cel.entity ?? v.entity,
        source: { repo: "MarcinMoskala/predyktor", ...(cel.path ? { path: cel.path } : {}) },
        context: { label: cel.label, ...(cel.fragment ? { fragmentKind: "text", fragmentText: cel.fragment } : {}) },
      },
    });
    if (r.ok) {
      try { podpis.trim() ? localStorage.setItem(PODPIS, podpis.trim()) : localStorage.removeItem(PODPIS); } catch { /* bez localStorage */ }
      setStan("wyslano");
      window.dispatchEvent(new Event(EVT_ODSWIEZ));
    } else {
      setStan("edycja");
      setBlad(r.error.code === "rate_limited"
        ? "Wysłano zbyt wiele wiadomości w krótkim czasie. Spróbuj za kilka minut."
        : "Nie udało się wysłać wiadomości. Sprawdź połączenie i spróbuj jeszcze raz.");
    }
  }

  return (
    <dialog ref={ref} className="pk-okno" onClose={onClose} onClick={e => { if (e.target === ref.current) ref.current?.close(); }} aria-labelledby="pk-okno-t">
      <div className="pk-okno-in">
        <header>
          <h2 id="pk-okno-t">{stan === "wyslano" ? "Dziękujemy!" : "Napisz do redakcji"}</h2>
          <button type="button" onClick={() => ref.current?.close()} aria-label="Zamknij"><X size={18} /></button>
        </header>
        {stan === "wyslano" ? (
          <div className="pk-okno-ok">
            <p><Check size={18} /> Wiadomość dotarła. Każdą czytamy i odpowiadamy na nie zwykle w ciągu doby, a jeśli uwaga okaże się słuszna, poprawiamy stronę albo ocenę.</p>
            <p>Odpowiedź i status zgłoszenia znajdziesz w zakładce <Link href="/wiadomosci" onClick={() => ref.current?.close()}>Wiadomości</Link> (w tej przeglądarce).</p>
            <div className="pk-okno-act"><button type="button" className="pk-btn solid" onClick={() => ref.current?.close()}>Zamknij</button></div>
          </div>
        ) : (
          <form onSubmit={wyslij}>
            <div className="pk-okno-cel">
              <small>Dotyczy</small>
              <p>{cel.label}</p>
              {cel.fragment && <blockquote>{cel.fragment.length > 400 ? cel.fragment.slice(0, 399) + "…" : cel.fragment}</blockquote>}
            </div>
            <fieldset className="pk-rodzaje">
              <legend>Rodzaj wiadomości</legend>
              {(Object.keys(rodzaje) as Rodzaj[]).map(k => (
                <label key={k} className={kind === k ? "on" : ""}>
                  <input type="radio" name="rodzaj" value={k} checked={kind === k} onChange={() => setKind(k)} />{rodzaje[k].label}
                </label>
              ))}
            </fieldset>
            <label className="pk-pole">
              <span>Treść</span>
              <textarea ref={pole} required minLength={3} maxLength={8000} rows={5} placeholder={rodzaje[kind].hint} value={text} onChange={e => setText(e.target.value)} />
            </label>
            <label className="pk-pole">
              <span>Podpis <small>(opcjonalnie, widoczny dla redakcji)</small></span>
              <input maxLength={80} value={podpis} onChange={e => setPodpis(e.target.value)} autoComplete="nickname" />
            </label>
            {blad && <p className="pk-okno-err" role="alert">{blad}</p>}
            <p className="pk-fine">Wiadomość widzi tylko redakcja. Odpowiedź pojawi się w zakładce Wiadomości w tej przeglądarce. Nie podawaj danych osobowych.</p>
            <div className="pk-okno-act">
              <button type="button" className="pk-btn ghost" onClick={() => ref.current?.close()}>Anuluj</button>
              <button type="submit" className="pk-btn solid" disabled={stan === "wysylanie" || text.trim().length < 3}>{stan === "wysylanie" ? "Wysyłanie…" : "Wyślij"}</button>
            </div>
          </form>
        )}
      </div>
    </dialog>
  );
}
