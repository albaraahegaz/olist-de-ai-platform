import styles from "./dashboard.module.css";

export default function Loading() {
  return (
    <div className={styles.stack} aria-busy="true" aria-label="Loading dashboard">
      <div className={styles.skeletonTitle} />
      <div className={styles.skeletonGrid}>
        <div className={styles.skeletonCard} />
        <div className={styles.skeletonCard} />
        <div className={styles.skeletonCard} />
      </div>
      <div className={styles.skeletonPanel} />
    </div>
  );
}
