/** Wspólna kolumna treści dla działów, których strony same jej nie ustawiają (używana w layout.tsx działu). */
export default function Kolumna({ children }: { children: React.ReactNode }) {
  return <div className="pk-page">{children}</div>;
}
