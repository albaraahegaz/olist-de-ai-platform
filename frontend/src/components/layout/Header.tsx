"use client";

import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { getGoldStatus, refreshGold, type AppDataSource } from "@/lib/api";
import { PAGE_TITLES, normalizePath } from "./nav";
import styles from "./shell.module.css";

type HeaderProps = {
  onMenu: () => void;
  source: AppDataSource;
};

export function Header({ onMenu, source }: HeaderProps) {
  const pathname = usePathname();
  const router = useRouter();
  const title = PAGE_TITLES[normalizePath(pathname)] ?? "Analytics";
  const live = source === "gold";
  const snapshot = source === "snapshot";
  const [refreshing, setRefreshing] = useState(false);
  const [snapshotAt, setSnapshotAt] = useState<string | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (source === "mock") return;
    getGoldStatus()
      .then((status) => setSnapshotAt(status.snapshotAt))
      .catch(() => setSnapshotAt(null));
  }, [source]);

  async function onRefresh() {
    setRefreshing(true);
    setError("");
    try {
      const status = await refreshGold();
      setSnapshotAt(status.snapshotAt);
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Refresh failed");
    } finally {
      setRefreshing(false);
    }
  }

  const snapshotLabel = snapshotAt
    ? `Snapshot ${new Date(snapshotAt).toLocaleString()}`
    : "No snapshot yet";

  return (
    <header className={styles.header}>
      <div className={styles.headerLeft}>
        <button
          type="button"
          className={styles.menuButton}
          onClick={onMenu}
          aria-label="Open navigation"
        >
          <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
            <path d="M2 4h12M2 8h12M2 12h12" stroke="currentColor" strokeWidth="1.5" />
          </svg>
        </button>
        <div>
          <p className={styles.eyebrow}>Olist Brazilian E-Commerce</p>
          <p className={styles.headerTitle}>{title}</p>
        </div>
      </div>
      <div className={styles.pills}>
        <span className={styles.pill}>Jan 2017 – Aug 2018</span>
        <span
          className={`${styles.pill} ${live || snapshot ? styles.pillGold : styles.pillAccent}`}
        >
          {live ? "Snowflake Gold" : snapshot ? "Public snapshot" : "Mock data"}
        </span>
        {live || snapshot ? <span className={styles.pill}>{snapshotLabel}</span> : null}
        {live ? (
          <button
            type="button"
            className={styles.refreshButton}
            onClick={onRefresh}
            disabled={refreshing}
          >
            {refreshing ? "Refreshing Gold…" : "Refresh Gold"}
          </button>
        ) : null}
      </div>
      {error ? <p className={styles.refreshError}>{error}</p> : null}
    </header>
  );
}
