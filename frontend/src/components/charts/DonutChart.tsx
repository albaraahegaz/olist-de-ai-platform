"use client";

import { formatNumber, formatPercent } from "@/lib/format";
import styles from "./charts.module.css";

export type DonutSlice = {
  label: string;
  value: number;
};

const COLORS = [
  "var(--chart-1)",
  "var(--chart-2)",
  "var(--chart-3)",
  "var(--chart-4)",
  "var(--chart-5)",
];

type DonutChartProps = {
  data: DonutSlice[];
  ariaLabel: string;
  centerLabel?: string;
};

export function DonutChart({
  data,
  ariaLabel,
  centerLabel = "total",
}: DonutChartProps) {
  const total = data.reduce((sum, item) => sum + item.value, 0) || 1;
  const radius = 64;
  const circumference = 2 * Math.PI * radius;
  const slices = data.reduce<
    Array<DonutSlice & { length: number; offset: number; color: string }>
  >((acc, slice, index) => {
    const length = (slice.value / total) * circumference;
    const offset = acc.reduce((sum, item) => sum + item.length, 0);
    acc.push({
      ...slice,
      length,
      offset,
      color: COLORS[index % COLORS.length],
    });
    return acc;
  }, []);

  return (
    <div className={styles.donutRow}>
      <svg
        className={styles.svg}
        viewBox="0 0 180 180"
        width={180}
        height={180}
        role="img"
        aria-label={ariaLabel}
      >
        <g transform="translate(90 90) rotate(-90)">
          {slices.map((slice) => (
            <circle
              key={slice.label}
              r={radius}
              fill="transparent"
              stroke={slice.color}
              strokeWidth="22"
              strokeDasharray={`${slice.length} ${circumference - slice.length}`}
              strokeDashoffset={-slice.offset}
            />
          ))}
        </g>
        <text
          x="90"
          y="86"
          textAnchor="middle"
          className={styles.barLabel}
        >
          {formatNumber(total)}
        </text>
        <text
          x="90"
          y="106"
          textAnchor="middle"
          className={styles.barValue}
        >
          {centerLabel}
        </text>
      </svg>
      <ul className={styles.legend}>
        {data.map((slice, index) => (
          <li className={styles.legendItem} key={slice.label}>
            <span
              className={styles.swatch}
              style={{ background: COLORS[index % COLORS.length] }}
            />
            <span>{slice.label}</span>
            <span className={styles.legendValue}>
              {formatPercent(slice.value / total)} · {formatNumber(slice.value)}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
