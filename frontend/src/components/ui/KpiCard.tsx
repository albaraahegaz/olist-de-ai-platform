import { formatDelta, formatKpi } from "@/lib/format";
import type { Kpi } from "@/lib/types";
import styles from "./ui.module.css";

type KpiCardProps = {
  kpi: Kpi;
};

export function KpiCard({ kpi }: KpiCardProps) {
  const deltaClass =
    kpi.delta === null
      ? styles.deltaFlat
      : kpi.delta >= 0
        ? styles.deltaUp
        : styles.deltaDown;

  return (
    <article className={styles.kpi}>
      <p className={styles.kpiLabel}>{kpi.label}</p>
      <p className={styles.kpiValue}>{formatKpi(kpi.value, kpi.format)}</p>
      <div className={styles.kpiMeta}>
        <span className={`${styles.delta} ${deltaClass}`}>
          {formatDelta(kpi.delta)}
        </span>
        <span>{kpi.hint}</span>
      </div>
    </article>
  );
}

export function KpiGrid({ kpis }: { kpis: Kpi[] }) {
  return (
    <section className={styles.kpiGrid} aria-label="Key performance indicators">
      {kpis.map((kpi) => (
        <KpiCard key={kpi.id} kpi={kpi} />
      ))}
    </section>
  );
}
