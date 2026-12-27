"use client";
/**
 * Połączenie ze Signals (Insights Hub): komentarze czytelników, ich wątki z odpowiedziami,
 * odsłony stron i błędy przeglądarki. Klucz publiczny (pk_…) nie jest tajny – trafia do
 * przeglądarki z założenia. Pusty klucz = integracja wyłączona (żadnych żądań, brak przycisków).
 */
import { createInsights, type InsightsClient } from "insights-hub-sdk";
import type { Encja } from "@/lib/komentarz-cel";

export const SIGNALS_URL = process.env.NEXT_PUBLIC_SIGNALS_URL || "https://signals.marcinmoskala.com";
export const SIGNALS_KEY = process.env.NEXT_PUBLIC_SIGNALS_KEY ?? "pk_gYvzJ6yP1Kmu0eHhdpaE6AgzYGLaux10";
export const signalsEnabled = Boolean(SIGNALS_URL && SIGNALS_KEY);

const lokalnie = () => typeof location !== "undefined" && ["localhost", "127.0.0.1"].includes(location.hostname);

let client: InsightsClient | null = null;

/** Jeden klient na załadowanie strony. Poza przeglądarką (SSR) SDK zwraca klienta, który nic nie robi. */
export function signals(): InsightsClient {
  if (!client) {
    const dnt = typeof navigator !== "undefined" &&
      ((navigator as Navigator & { globalPrivacyControl?: boolean }).globalPrivacyControl === true || navigator.doNotTrack === "1");
    client = createInsights({
      // Signals przyjmuje żądania tylko z adresu strony; lokalnie każde kończyłoby się błędem 403, więc pusty adres wyłącza SDK.
      baseUrl: signalsEnabled && !lokalnie() ? SIGNALS_URL : "",
      projectKey: SIGNALS_KEY,
      app: "predyktor",
      // Identyfikator w localStorage: dzięki niemu czytelnik widzi swoje wiadomości i odpowiedzi po powrocie.
      identity: "persistent",
      autoErrors: !dnt,
      autoClicks: false,
    });
  }
  return client;
}

/** Stabilny klucz widoku zamiast surowej ścieżki: statystyki liczą np. wszystkie predykcje razem, a o którą chodzi, mówi encja. */
export function widok(pathname: string): { key: string; entity?: Encja } {
  const path = pathname.length > 1 ? pathname.replace(/\/+$/, "") : pathname;
  const seg = path.split("/").filter(Boolean).map(s => { try { return decodeURIComponent(s); } catch { return s; } });
  if (!seg.length) return { key: "ranking" };
  const [a, b, c] = seg;
  if (a === "analitycy" && b && c) return { key: "metryka", entity: { type: "metric", key: `${b}/${c}`, parentKey: b } };
  if (a === "analitycy" && b) return { key: "analityk", entity: { type: "analyst", key: b } };
  if (a === "ksiazki" && b && !c) return { key: "ksiazka", entity: { type: "book", key: b } };
  if (a === "zrodla" && b) return c ? { key: "metryka", entity: { type: "metric", key: `${b}/${c}` } } : { key: "zrodlo", entity: { type: "source", key: b } };
  if (a === "predykcje" && b) return { key: "predykcja", entity: { type: "prediction", key: b } };
  if (a === "wypowiedzi" && b) return { key: "wypowiedz", entity: { type: "statement", key: b } };
  if (a === "prognozy" && b) return { key: "prognoza", entity: { type: "forecast", key: b } };
  if (a === "metodologia") return { key: "metodologia", entity: b ? { type: "method", key: seg.slice(1).join("/") } : undefined };
  if (["analitycy", "jak-oceniamy", "obserwatorium", "wiadomosci", "prognozy", "wspoltworz"].includes(a)) return { key: a };
  return { key: "inne" };
}
