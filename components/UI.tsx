import Link from "next/link";
import { ArrowUpRight, CalendarDays } from "lucide-react";
import { dateLabel, Person, snapshot } from "@/lib/data";
export function Heading({
  title,
  desc,
  asOf = false,
}: {
  title: string;
  desc: string;
  asOf?: boolean;
}) {
  return (
    <div className="pageHeading">
      <div>
        <h1>{title}</h1>
        <p>{desc}</p>
      </div>
      {asOf && (
        <span className="date">
          <CalendarDays size={15} />
          {dateLabel(snapshot, true)}
        </span>
      )}
    </div>
  );
}
export function Avatar({ p }: { p: Person }) {
  return (
    <span className="avatar" style={{ background: p.tint, color: p.color }}>
      {p.initials}
    </span>
  );
}
export function Tag({ open }: { open: boolean }) {
  return (
    <span className={"tag " + (open ? "pending" : "resolved")}>
      <i />
      {open ? "Otwarta" : "Rozstrzygnięta"}
    </span>
  );
}
export function More({
  href,
  children,
}: {
  href: string;
  children: React.ReactNode;
}) {
  return (
    <Link href={href} className="more">
      {children}
      <ArrowUpRight size={14} />
    </Link>
  );
}
export function PanelHead({
  title,
  desc,
  extra,
}: {
  title: string;
  desc?: string;
  extra?: React.ReactNode;
}) {
  return (
    <div className="panelHead">
      <div>
        <h2>{title}</h2>
        {desc && <p>{desc}</p>}
      </div>
      {extra}
    </div>
  );
}
