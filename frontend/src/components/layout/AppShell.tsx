"use client";

import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";
import type { AppDataSource } from "@/lib/api";
import { Header } from "./Header";
import { Sidebar } from "./Sidebar";
import styles from "./shell.module.css";

type AppShellProps = {
  children: ReactNode;
  source: AppDataSource;
};

export function AppShell({ children, source }: AppShellProps) {
  const [open, setOpen] = useState(false);
  const pathname = usePathname();

  return (
    <div className={styles.shell}>
      <Sidebar open={open} onNavigate={() => setOpen(false)} source={source} />
      {open ? (
        <button
          type="button"
          className={styles.backdrop}
          aria-label="Close navigation"
          onClick={() => setOpen(false)}
        />
      ) : null}
      <div className={styles.main}>
        <Header onMenu={() => setOpen(true)} source={source} />
        <div className={styles.content} key={pathname}>
          {children}
        </div>
      </div>
    </div>
  );
}
