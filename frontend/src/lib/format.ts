const brl = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  maximumFractionDigits: 0,
});

const brlPrecise = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

const compact = new Intl.NumberFormat("en-US", {
  maximumFractionDigits: 0,
});

const compactDecimal = new Intl.NumberFormat("en-US", {
  maximumFractionDigits: 1,
});

export function formatCurrency(value: number, precise = false): string {
  return (precise ? brlPrecise : brl).format(value);
}

export function formatNumber(value: number): string {
  return compact.format(value);
}

export function formatPercent(value: number, digits = 1): string {
  return `${(value * 100).toFixed(digits)}%`;
}

export function formatScore(value: number): string {
  return value.toFixed(2);
}

export function formatDelta(value: number | null): string {
  if (value === null) return "Baseline period";
  const sign = value > 0 ? "+" : "";
  return `${sign}${formatPercent(value)}`;
}

export function formatCompact(value: number): string {
  if (Math.abs(value) >= 1_000_000) {
    return `${compactDecimal.format(value / 1_000_000)}M`;
  }
  if (Math.abs(value) >= 1_000) {
    return `${compactDecimal.format(value / 1_000)}K`;
  }
  return compact.format(value);
}

export function formatKpi(
  value: number,
  format: "currency" | "number" | "percent" | "score",
): string {
  switch (format) {
    case "currency":
      return formatCurrency(value);
    case "percent":
      return formatPercent(value);
    case "score":
      return formatScore(value);
    default:
      return formatNumber(value);
  }
}

export type DisplayFormat =
  | "text"
  | "currency"
  | "currencyPrecise"
  | "number"
  | "percent"
  | "score"
  | "compact"
  | "status"
  | "month";

export function formatValue(
  value: string | number | null | undefined,
  format: DisplayFormat = "text",
): string {
  if (value === null || value === undefined) return "—";
  switch (format) {
    case "currency":
      return formatCurrency(Number(value));
    case "currencyPrecise":
      return formatCurrency(Number(value), true);
    case "number":
      return formatNumber(Number(value));
    case "percent":
      return formatPercent(Number(value));
    case "score":
      return formatScore(Number(value));
    case "compact":
      return formatCompact(Number(value));
    case "month":
      return monthLabel(String(value));
    default:
      return String(value);
  }
}

export function monthLabel(month: string): string {
  const [year, monthPart] = month.split("-");
  const names = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
  ];
  const index = Number(monthPart) - 1;
  return `${names[index] ?? month} ${year?.slice(2) ?? ""}`.trim();
}
