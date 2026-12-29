import type { Measure, SelectionResult } from "../domain/contracts";

export function formatValue(value: number, unit: string | null): string {
  const formatted = new Intl.NumberFormat("en-US", {
    maximumFractionDigits: 2,
  }).format(value);
  return unit === "percent" ? formatted + "%" : formatted;
}
export function periodLabel(period: [string, string] | null): string {
  if (!period) return "Not available";
  const fmt = (iso: string) =>
    new Intl.DateTimeFormat("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      timeZone: "UTC",
    }).format(new Date(iso + "T00:00:00Z"));
  return period[0] === period[1]
    ? fmt(period[0])
    : fmt(period[0]) + " – " + fmt(period[1]);
}
export function measureStatus(m: Measure): string {
  if (m.definition) return "Explore data";
  if (m.slots.some((s) => s.disposition === "reference_only"))
    return "Reference only";
  if (m.slots.some((s) => s.disposition === "blocked")) return "Not cleared";
  return "Not yet reviewed";
}
export function shortPeriod(r: SelectionResult): string {
  if (!r.period) return String(r.selection.year);
  const [start, end] = r.period;
  if (start.slice(0, 7) === end.slice(0, 7))
    return new Intl.DateTimeFormat("en-US", {
      month: "short",
      year: "numeric",
      timeZone: "UTC",
    }).format(new Date(end + "T00:00:00Z"));
  return String(r.selection.year);
}

export function slotLabel(slot: Measure["slots"][number]): string {
  if (slot.period) {
    const [start, end] = slot.period;
    if (start.slice(0, 7) === end.slice(0, 7))
      return new Intl.DateTimeFormat("en-US", {
        month: "short",
        year: "numeric",
        timeZone: "UTC",
      }).format(new Date(end + "T00:00:00Z"));
    return periodLabel(slot.period);
  }
  return slot.year + " · " + slot.disposition.replaceAll("_", " ");
}
