export type Entry = {
  sourceId:string; author:string; title:string; url:string; published:string; quote:string;
  context:string; event:string; horizonType:string; horizon:string; test:string; evidence:string;
};
export type LogItem = {id:number; parent:number|null; kind:"interpretation"|"observation"; recorded:string; data:Record<string,string>};
export function windowDate(iso:string, years:number) {
  const d = new Date(iso+"T00:00:00Z");
  const month = d.getUTCMonth();
  d.setUTCFullYear(d.getUTCFullYear()+years);
  if(d.getUTCMonth() !== month) d.setUTCDate(0);
  return d.toISOString().slice(0,10);
}
