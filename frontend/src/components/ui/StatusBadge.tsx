import styles from "./ui.module.css";

const STATUS_CLASS: Record<string, string> = {
  delivered: styles.badgeDelivered,
  shipped: styles.badgeShipped,
  canceled: styles.badgeCanceled,
  unavailable: styles.badgeUnavailable,
  processing: styles.badgeProcessing,
  invoiced: styles.badgeInvoiced,
  created: styles.badgeWarning,
  approved: styles.badgeInfo,
};

export function StatusBadge({ status }: { status: string }) {
  const tone = STATUS_CLASS[status] ?? styles.badge;
  return <span className={`${styles.badge} ${tone}`}>{status}</span>;
}
