"use client";

import { useMemo, useState } from "react";
import { formatValue, monthLabel, type DisplayFormat } from "@/lib/format";
import styles from "./charts.module.css";

export type AreaPoint = {
  label: string;
  value: number;
};

type AreaChartProps = {
  data: AreaPoint[];
  valueLabel?: string;
  format?: DisplayFormat;
};

const WIDTH = 640;
const HEIGHT = 260;
const PAD = { top: 16, right: 16, bottom: 36, left: 48 };

export function AreaChart({
  data,
  valueLabel = "Value",
  format = "compact",
}: AreaChartProps) {
  const [active, setActive] = useState<number | null>(null);

  const { path, area, points, ticks } = useMemo(() => {
    const plotW = WIDTH - PAD.left - PAD.right;
    const plotH = HEIGHT - PAD.top - PAD.bottom;
    const max = Math.max(...data.map((item) => item.value), 1);
    const coords = data.map((item, index) => {
      const x =
        PAD.left + (data.length === 1 ? plotW / 2 : (index / (data.length - 1)) * plotW);
      const y = PAD.top + plotH - (item.value / max) * plotH;
      return { ...item, x, y };
    });
    const line = coords
      .map((point, index) => `${index === 0 ? "M" : "L"} ${point.x} ${point.y}`)
      .join(" ");
    const fill = `${line} L ${coords.at(-1)?.x ?? PAD.left} ${PAD.top + plotH} L ${coords[0]?.x ?? PAD.left} ${PAD.top + plotH} Z`;
    const yTicks = [0, 0.5, 1].map((ratio) => ({
      y: PAD.top + plotH - ratio * plotH,
      label: formatValue(max * ratio, format),
    }));
    return { path: line, area: fill, points: coords, ticks: yTicks };
  }, [data, format]);

  const activePoint = active === null ? null : points[active];

  return (
    <div className={styles.wrap}>
      <svg
        className={styles.svg}
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        role="img"
        aria-label={`${valueLabel} over time`}
        onMouseLeave={() => setActive(null)}
      >
        {ticks.map((tick) => (
          <g key={tick.y}>
            <line
              className={styles.grid}
              x1={PAD.left}
              x2={WIDTH - PAD.right}
              y1={tick.y}
              y2={tick.y}
            />
            <text className={styles.axis} x={8} y={tick.y + 4}>
              {tick.label}
            </text>
          </g>
        ))}
        <path className={styles.area} d={area} />
        <path className={styles.line} d={path} />
        {points.map((point, index) => (
          <g
            key={point.label}
            onMouseEnter={() => setActive(index)}
            onFocus={() => setActive(index)}
          >
            <rect
              x={point.x - 12}
              y={PAD.top}
              width={24}
              height={HEIGHT - PAD.top - PAD.bottom}
              fill="transparent"
            />
            {index % 3 === 0 || index === points.length - 1 ? (
              <text className={styles.axis} x={point.x} y={HEIGHT - 10} textAnchor="middle">
                {monthLabel(point.label)}
              </text>
            ) : null}
            {active === index ? (
              <circle className={styles.point} cx={point.x} cy={point.y} r={4} />
            ) : null}
          </g>
        ))}
      </svg>
      {activePoint ? (
        <div
          className={styles.tooltip}
          style={{
            left: `${(activePoint.x / WIDTH) * 100}%`,
            top: `${(activePoint.y / HEIGHT) * 100}%`,
          }}
        >
          <div className={styles.tooltipLabel}>{monthLabel(activePoint.label)}</div>
          <div className={styles.tooltipValue}>
            {valueLabel}: {formatValue(activePoint.value, format)}
          </div>
        </div>
      ) : null}
    </div>
  );
}
