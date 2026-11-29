import type { ReactNode } from "react";
import styles from "./ui.module.css";

type SectionCardProps = {
  title: string;
  hint?: string;
  action?: ReactNode;
  children: ReactNode;
};

export function SectionCard({ title, hint, action, children }: SectionCardProps) {
  return (
    <section className={styles.section}>
      <div className={styles.sectionHeader}>
        <div>
          <h2 className={styles.sectionTitle}>{title}</h2>
          {hint ? <p className={styles.sectionHint}>{hint}</p> : null}
        </div>
        {action}
      </div>
      <div className={styles.sectionBody}>{children}</div>
    </section>
  );
}
