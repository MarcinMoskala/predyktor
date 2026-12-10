"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { ArrowUpRight, ChevronDown, Inbox, MessageSquare, RefreshCw } from "lucide-react";
import type { FeedbackThread, ThreadStatus } from "insights-hub-sdk";
import { signals, signalsEnabled } from "@/lib/signals";
import { EVT_ODSWIEZ, otworzKomentarz, rodzaje } from "@/components/Komentarze";
import type { Rodzaj } from "@/lib/komentarz-cel";

export const statusy: Record<ThreadStatus, { label: string; desc: string; tone: string }> = {
  open: { label: "Wysłana", desc: "Czeka na odpowiedź redakcji.", tone: "wait" },
  in_progress: { label: "W toku", desc: "Redakcja sprawdza zgłoszenie.", tone: "work" },
  needs_admin: { label: "Przekazana autorowi", desc: "Sprawa wymaga decyzji autora serwisu.", tone: "work" },
  answered: { label: "Odpowiedziano", desc: "Redakcja odpowiedziała. Możesz dopisać kolejną wiadomość.", tone: "ok" },
  resolved: { label: "Załatwiona", desc: "Zgłoszenie zostało rozpatrzone, a jeśli trzeba było – poprawione.", tone: "ok" },
  rejected: { label: "Bez zmian", desc: "Redakcja rozpatrzyła zgłoszenie i nie wprowadziła zmian (uzasadnienie w odpowiedzi).", tone: "no" },
  spam: { label: "Odrzucona", desc: "Wiadomość nie została rozpatrzona.", tone: "no" },
};

const autorzy: Record<string, string> = { user: "Ty", admin: "Redakcja", agent: "Redakcja", ai: "Asystent redakcji", host_ai: "Asystent redakcji", system: "System" };
const PRZECZYTANE = "pk-przeczytane";

function przeczytane(): Record<string, string> {
  try { return JSON.parse(localStorage.getItem(PRZECZYTANE) || "{}"); } catch { return {}; }
}
function oznaczPrzeczytane(t: FeedbackThread) {
  try { localStorage.setItem(PRZECZYTANE, JSON.stringify({ ...przeczytane(), [t.id]: t.updatedAt })); } catch { /* bez localStorage */ }
}
/** Nowa odpowiedź: ostatnia wiadomość nie jest moja i przyszła po ostatnim otwarciu wątku. */
function nowa(t: FeedbackThread, seen: Record<string, string>) {
  const last = t.messages?.[t.messages.length - 1];
  if (!last || last.authorType === "user") return false;
  return !seen[t.id] || seen[t.id] < t.updatedAt;
}

async function mojeWatki(): Promise<FeedbackThread[] | null> {
  const r = await signals().feedback.listMine({ includeMessages: true, limit: 100 });
  return r.ok ? r.data.items : null;
}

/** Link „Wiadomości” w menu z liczbą nieprzeczytanych odpowiedzi. */
export function WiadomosciLink({ onClick, current }: { onClick?: () => void; current?: boolean }) {
  const path = usePathname();
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!signalsEnabled) return;
    let alive = true;
    const run = () => mojeWatki().then(items => { if (alive && items) { const seen = przeczytane(); setN(items.filter(t => nowa(t, seen)).length); } });
    run();
    window.addEventListener(EVT_ODSWIEZ, run);
    const timer = setInterval(run, 5 * 60_000);
    return () => { alive = false; window.removeEventListener(EVT_ODSWIEZ, run); clearInterval(timer); };
  }, [path]);
  if (!signalsEnabled) return null;
  return (
    <Link href="/wiadomosci" aria-current={current ? "page" : undefined} onClick={onClick} className="pk-nav-msg">
      Wiadomości{n > 0 && <b className="pk-dot" aria-label={`${n} nowych odpowiedzi`}>{n}</b>}
    </Link>
  );
}

const data = (iso: string) => new Date(iso).toLocaleString("pl-PL", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });

function etykieta(t: FeedbackThread) {
  const ctx = (t.target.context ?? {}) as Record<string, unknown>;
  return (typeof ctx.label === "string" && ctx.label) || t.title || t.target.pageKey || "Wiadomość";
}

/** Panel „Wiadomości”: wszystkie wątki czytelnika w tej przeglądarce, ze statusem, odpowiedziami i możliwością dopisania. */
export default function Wiadomosci() {
  const [items, setItems] = useState<FeedbackThread[] | null>(null);
  const [blad, setBlad] = useState(false);
  const [otwarty, setOtwarty] = useState<string | null>(null);
  const [seen, setSeen] = useState<Record<string, string>>({});

  const laduj = useCallback(async () => {
    setBlad(false);
    const r = await mojeWatki();
    if (r) setItems([...r].sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))); else setBlad(true);
    setSeen(przeczytane());
  }, []);
  useEffect(() => { if (signalsEnabled) laduj(); }, [laduj]);

  function otworz(t: FeedbackThread) {
    setOtwarty(otwarty === t.id ? null : t.id);
    oznaczPrzeczytane(t);
    setSeen(przeczytane());
    window.dispatchEvent(new Event(EVT_ODSWIEZ));
  }

  if (!signalsEnabled) return <p className="pk-empty">Wiadomości są chwilowo niedostępne.</p>;
  return (
    <div className="pk-msgs">
      <div className="pk-msgs-bar">
        <button type="button" className="pk-btn solid" onClick={() => otworzKomentarz({ label: "Ogólna uwaga o Predyktorze" })}><MessageSquare size={15} /> Nowa wiadomość</button>
        <button type="button" className="pk-btn ghost" onClick={laduj}><RefreshCw size={14} /> Odśwież</button>
      </div>
      {blad && <p className="pk-okno-err">Nie udało się pobrać wiadomości. Spróbuj odświeżyć za chwilę.</p>}
      {items == null && !blad && <p className="pk-count">Wczytywanie…</p>}
      {items?.length === 0 && (
        <div className="pk-empty pk-msgs-empty">
          <Inbox size={28} />
          <p>Z tej przeglądarki nie wysłano jeszcze żadnej wiadomości.</p>
          <p className="pk-fine">Skomentować możesz każdą ocenę, predykcję, wskaźnik i stronę: użyj przycisku „Skomentuj” albo „Kwestionuję ocenę”, zaznacz fragment tekstu albo kliknij „Uwagi” w prawym dolnym rogu.</p>
        </div>
      )}
      <ul className="pk-threads">
        {items?.map(t => {
          const st = statusy[t.status] ?? statusy.open, isNew = nowa(t, seen), open = otwarty === t.id;
          return (
            <li key={t.id} className={(open ? "open " : "") + (isNew ? "is-new" : "")}>
              <button type="button" className="pk-thread-head" onClick={() => otworz(t)} aria-expanded={open}>
                <span className="pk-thread-main">
                  <strong>{etykieta(t)}</strong>
                  <span className="pk-row-meta">
                    <span>{rodzaje[t.kind as Rodzaj]?.label ?? "Wiadomość"}</span>
                    <span>wysłana {data(t.createdAt)}</span>
                    <span>{t.messageCount} {t.messageCount === 1 ? "wiadomość" : t.messageCount < 5 ? "wiadomości" : "wiadomości"}</span>
                  </span>
                </span>
                {isNew && <b className="pk-dot">nowa odpowiedź</b>}
                <span className={"pk-status tone-" + st.tone}>{st.label}</span>
                <ChevronDown size={16} className="pk-chev" />
              </button>
              {open && <Watek t={t} onChange={laduj} />}
            </li>
          );
        })}
      </ul>
      <details className="pk-msgs-help">
        <summary>Co oznaczają statusy?</summary>
        <dl>{Object.values(statusy).filter((s, i, a) => a.findIndex(x => x.label === s.label) === i).map(s => (
          <div key={s.label}><dt><span className={"pk-status tone-" + s.tone}>{s.label}</span></dt><dd>{s.desc}</dd></div>
        ))}</dl>
      </details>
    </div>
  );
}

function Watek({ t, onChange }: { t: FeedbackThread; onChange: () => void }) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [blad, setBlad] = useState("");
  const ctx = (t.target.context ?? {}) as Record<string, unknown>;
  const st = statusy[t.status] ?? statusy.open;
  async function dopisz(e: FormEvent) {
    e.preventDefault();
    if (busy || text.trim().length < 2) return;
    setBusy(true); setBlad("");
    const r = await signals().feedback.reply(t.id, { text: text.trim() });
    setBusy(false);
    if (r.ok) { setText(""); onChange(); } else setBlad("Nie udało się wysłać. Spróbuj jeszcze raz.");
  }
  return (
    <div className="pk-thread-body">
      <p className="pk-fine">{st.desc}{t.target.url && <> · <a href={t.target.url}>strona, której dotyczy <ArrowUpRight size={12} /></a></>}</p>
      {typeof ctx.fragmentText === "string" && <blockquote>{ctx.fragmentText}</blockquote>}
      <ol className="pk-conv">
        {t.messages.filter(m => !m.deletedAt).map(m => (
          <li key={m.id} className={m.authorType === "user" ? "mine" : "them"}>
            <small>{autorzy[m.authorType] ?? "Redakcja"} · {data(m.at)}</small>
            <p>{m.text}</p>
          </li>
        ))}
      </ol>
      {t.status !== "spam" && (
        <form onSubmit={dopisz} className="pk-reply">
          <textarea rows={3} maxLength={8000} placeholder="Dopisz wiadomość…" value={text} onChange={e => setText(e.target.value)} />
          {blad && <p className="pk-okno-err">{blad}</p>}
          <button type="submit" className="pk-btn solid" disabled={busy || text.trim().length < 2}>{busy ? "Wysyłanie…" : "Wyślij"}</button>
        </form>
      )}
    </div>
  );
}
