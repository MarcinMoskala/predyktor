import { notFound } from "next/navigation";
import Przekieruj from "@/components/Przekieruj";
import StronaOceny from "@/components/StronaOceny";
import { metricInfo, outlet, outlets, outletSubject, type MetricKey } from "@/lib/dane";
import { metricKeys } from "@/components/Widok";

type Props = { params: Promise<{ id: string; metryka: string }> };
export const generateStaticParams = () => outlets.filter(z => !z.bookId).flatMap(z => [...metricKeys, "jasnosc"].map(metryka => ({ id: z.id, metryka })));
export const dynamicParams = false;
export async function generateMetadata({ params }: Props) {
  const { id, metryka } = await params, z = outlet(id);
  return { title: z && metricKeys.includes(metryka as MetricKey) ? `${metricInfo[metryka as MetricKey].label} – ${z.name}` : "Ocena" };
}

export default async function Page({ params }: Props) {
  const { id, metryka } = await params, z = outlet(id) ?? notFound();
  if (metryka === "jasnosc") return <Przekieruj cel={`/zrodla/${id}/wyjasnienia`} nazwa={metricInfo.wyjasnienia.label} />; // dawna miara
  if (!metricKeys.includes(metryka as MetricKey)) notFound();
  return <StronaOceny a={outletSubject(z)} k={metryka as MetricKey} />;
}
