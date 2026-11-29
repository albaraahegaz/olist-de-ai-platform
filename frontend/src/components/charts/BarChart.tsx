"use client";

import { formatValue, type DisplayFormat } from "@/lib/format";
import styles from "./charts.module.css";

export type BarPoint = {
  label: string;
  value: number;
};

type BarChartProps = {
  data: BarPoint[];
  format?: DisplayFormat;
  ariaLabel: string;
};

export function BarChart({
  data,
  format = "compact",
  ariaLabel,
}: BarChartProps) {
  const width = 640;
  const rowHeight = 36;
  const height = Math.max(data.length * rowHeight + 8, 80);
  const left = 168;
  const right = 88;
  const max = Math.max(...data.map((item) => item.value), 1);
  const plotWidth = width - left - right;

  return (
    <svg
      className={styles.svg}
      viewBox={`0 0 ${width} ${height}`}
      role="img"
      aria-label={ariaLabel}
    >
      {data.map((item, index) => {
        const y = index * rowHeight + 8;
        const barWidth = (item.value / max) * plotWidth;
        return (
          <g key={item.label}>
            <text className={styles.barLabel} x={0} y={y + 14}>
              {item.label}
            </text>
            <rect
              className={styles.bar}
              x={left}
              y={y}
              width={Math.max(barWidth, 2)}
              height={18}
              rx={4}
            />
            <text className={styles.barValue} x={left + barWidth + 8} y={y + 14}>
              {formatValue(item.value, format)}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
