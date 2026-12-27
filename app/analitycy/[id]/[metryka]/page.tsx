import { notFound } from "next/navigation";
import Przekieruj from "@/components/Przekieruj";
import StronaOceny from "@/components/StronaOceny";
import { analyst, analysts, analystSubject, metricInfo, type MetricKey } from "@/lib/dane";
import { metricKeys } from "@/components/Widok";

type Props = { params: Promise<{ id: string; metryka: string }> };
export const generateStaticParams = () => analysts.flatMap(a => [...metricKeys, "jasnosc"].map(metryka => ({ id: a.id, metryka })));
export const dynamicParams = false;
export async function generateMetadata({ params }: Props) {
  const { id, metryka } = await params, a = analyst(id);
  return { title: a && metricKeys.includes(metryka as MetricKey) ? `${metricInfo[metryka as MetricKey].label} – ${a.name}` : "Ocena" };
}

export default async function Page({ params }: Props) {
  const { id, metryka } = await params, a = analyst(id) ?? notFound();
  if (metryka === "jasnosc") return <Przekieruj cel={`/analitycy/${id}/wyjasnienia`} nazwa={metricInfo.wyjasnienia.label} />; // dawna miara
  if (!metricKeys.includes(metryka as MetricKey)) notFound();
  return <StronaOceny a={analystSubject(a)} k={metryka as MetricKey} />;
}
