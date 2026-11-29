"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import type { AppDataSource } from "@/lib/api";
import { NAV_ITEMS, normalizePath } from "./nav";
import styles from "./shell.module.css";

const ICONS: Record<string, ReactNode> = {
  "/": (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <rect x="1.5" y="1.5" width="6" height="6" rx="1.5" stroke="currentColor" />
      <rect x="8.5" y="1.5" width="6" height="6" rx="1.5" stroke="currentColor" />
      <rect x="1.5" y="8.5" width="6" height="6" rx="1.5" stroke="currentColor" />
      <rect x="8.5" y="8.5" width="6" height="6" rx="1.5" stroke="currentColor" />
    </svg>
  ),
  "/sales": (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <path d="M2 12.5 6 8l3 3 5-7" stroke="currentColor" strokeWidth="1.5" />
    </svg>
  ),
  "/products": (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <path d="M3 5.5 8 3l5 2.5v5L8 13l-5-2.5v-5Z" stroke="currentColor" />
      <path d="M8 8v5M8 8 3 5.5M8 8l5-2.5" stroke="currentColor" />
    </svg>
  ),
  "/customers": (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <circle cx="8" cy="6" r="2.2" stroke="currentColor" />
      <path d="M3.5 13c.8-2.2 2.4-3.3 4.5-3.3S11.7 10.8 12.5 13" stroke="currentColor" />
    </svg>
  ),
  "/reviews": (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <path d="M3 4.5h10M3 8h7M3 11.5h5" stroke="currentColor" />
    </svg>
  ),
  "/assistant": (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <circle cx="8" cy="8" r="5.5" stroke="currentColor" />
      <path d="M6.2 8.8 7.4 10l2.6-3.2" stroke="currentColor" />
    </svg>
  ),
};

type SidebarProps = {
  open: boolean;
  onNavigate: () => void;
  source: AppDataSource;
};

export function Sidebar({ open, onNavigate, source }: SidebarProps) {
  const pathname = normalizePath(usePathname());

  return (
    <aside className={`${styles.sidebar} ${open ? styles.sidebarOpen : ""}`}>
      <div className={styles.brand}>
        <span className={styles.mark}>Ol</span>
        <div className={styles.brandCopy}>
          <span className={styles.brandName}>Olist Analytics</span>
          <span className={styles.brandMeta}>DEPI graduation project</span>
        </div>
      </div>
      <nav className={styles.nav} aria-label="Primary">
        {NAV_ITEMS.map((item) => {
          const active =
            item.href === "/"
              ? pathname === "/"
              : pathname.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`${styles.link} ${active ? styles.linkActive : ""}`}
              aria-current={active ? "page" : undefined}
              onClick={onNavigate}
            >
              {ICONS[item.href]}
              {item.label}
            </Link>
          );
        })}
      </nav>
      <p className={styles.sidebarFoot}>
        {source === "gold"
          ? "This app reads FastAPI. FastAPI reads Snowflake Gold. The browser never connects to Snowflake."
          : source === "snapshot"
            ? "Frozen Gold snapshot. This public site does not call FastAPI, Snowflake, or the assistant."
            : "Frontend reads mock JSON. Set NEXT_PUBLIC_API_BASE_URL to use FastAPI Gold."}
      </p>
    </aside>
  );
}
