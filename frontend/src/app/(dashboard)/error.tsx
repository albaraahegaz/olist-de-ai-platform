"use client";

import { PageHeader } from "@/components/ui/PageHeader";
import styles from "./dashboard.module.css";

export default function DashboardError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className={styles.stack}>
      <PageHeader
        title="This view could not be loaded"
        description={error.message || "An unexpected error occurred while rendering analytics."}
      />
      <p className={styles.note}>
        If you are using Snowflake Gold, confirm FastAPI is running on port 8001
        and restart the Next.js dev server so it picks up .env.local.
      </p>
      <button type="button" className={styles.reset} onClick={reset}>
        Try again
      </button>
    </div>
  );
}
