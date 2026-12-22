import Przekieruj from "@/components/Przekieruj";

/** Dawny adres: treść jest teraz w metodologii. Statyczny eksport nie obsługuje przekierowań serwera, więc robi to przeglądarka. */
export const metadata = { title: "Metodologia", robots: { index: false } };
export default function Page() {
  return <Przekieruj cel="/metodologia" nazwa="Metodologia" />;
}
