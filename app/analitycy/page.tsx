import Przekieruj from "@/components/Przekieruj";

/** Dawny adres: analitycy są teraz na stronie głównej. Statyczny eksport nie obsługuje przekierowań serwera, więc robi to przeglądarka. */
export const metadata = { title: "Ranking", robots: { index: false } };
export default function Page() {
  return <Przekieruj cel="/" nazwa="Ranking" />;
}
