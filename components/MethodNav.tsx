import Link from "next/link";
import { ArrowRight, ChevronRight } from "lucide-react";
import { rules } from "@/lib/method";
export function RuleLink({ slug, label }: { slug: string; label?: string }) {
  const rule = rules.find((r) => r.slug === slug);
  if (!rule) throw new Error("Nieznana reguła: " + slug);
  return (
    <Link className="ruleLink" href={"/metodologia/" + slug}>
      {label || rule.title}
      <ChevronRight size={14} />
    </Link>
  );
}
export function ReadLink({
  href,
  children,
}: {
  href: string;
  children: React.ReactNode;
}) {
  return (
    <Link className="readLink" href={href}>
      {children}
      <ArrowRight size={15} />
    </Link>
  );
}
