/** "1234.5" -> "1 234.50 ₼" */
export function money(value: string | number | null | undefined): string {
  const n = Number(value ?? 0);
  if (Number.isNaN(n)) return "—";
  const [int, frac] = Math.abs(n).toFixed(2).split(".");
  const grouped = int.replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  return `${n < 0 ? "-" : ""}${grouped}.${frac} ₼`;
}

/** ISO date -> "15.12.2026" */
export function date(value: string | null | undefined): string {
  if (!value) return "—";
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return "—";
  const pad = (x: number) => String(x).padStart(2, "0");
  return `${pad(d.getDate())}.${pad(d.getMonth() + 1)}.${d.getFullYear()}`;
}

export const statusClass: Record<string, string> = {
  OPEN: "badge badge-open",
  COMPLETED: "badge badge-done",
  CANCELLED: "badge badge-cancel",
};

export const paymentClass: Record<string, string> = {
  PAID: "badge badge-paid",
  PARTIAL: "badge badge-partial",
  UNPAID: "badge badge-unpaid",
};
