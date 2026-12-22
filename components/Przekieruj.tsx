"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

/** Przenosi na nowy adres razem z kotwicą (#jakosc itp.). */
export default function Przekieruj({ cel, nazwa }: { cel: string; nazwa: string }) {
  const router = useRouter();
  useEffect(() => { router.replace(cel + window.location.hash); }, [router, cel]);
  return (
    <div className="pk-page">
      <h1>Ta strona ma nowy adres</h1>
      <p className="pk-lead">Przejdź do: <Link className="pk-inline" href={cel}>{nazwa}</Link></p>
    </div>
  );
}
