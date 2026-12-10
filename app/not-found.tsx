import Link from "next/link";
export default function NotFound() {
  return (
    <div className="pk-page">
      <h1>Nie znaleziono strony</h1>
      <p className="pk-lead">Ten adres nie prowadzi do żadnej predykcji, wypowiedzi ani oceny.</p>
      <Link className="pk-link" href="/">Wróć do rankingu</Link>
    </div>
  );
}
