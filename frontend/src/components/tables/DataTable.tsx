"use client";

import { useMemo, useState } from "react";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { formatValue, type DisplayFormat } from "@/lib/format";
import styles from "./table.module.css";

export type Column = {
  key: string;
  header: string;
  align?: "left" | "right";
  sortable?: boolean;
  format?: DisplayFormat;
};

type DataTableProps<T> = {
  columns: Column[];
  rows: T[];
  rowKey: keyof T & string;
  caption?: string;
};

function cell(row: object, key: string): string | number | null {
  return (row as Record<string, string | number | null>)[key] ?? null;
}

export function DataTable<T extends object>({
  columns,
  rows,
  rowKey,
  caption,
}: DataTableProps<T>) {
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [direction, setDirection] = useState<"asc" | "desc">("desc");

  const sorted = useMemo(() => {
    if (!sortKey) return rows;
    return [...rows].sort((a, b) => {
      const left = cell(a, sortKey);
      const right = cell(b, sortKey);
      if (left === right) return 0;
      if (left === null) return 1;
      if (right === null) return -1;
      const compared = left > right ? 1 : -1;
      return direction === "asc" ? compared : -compared;
    });
  }, [direction, rows, sortKey]);

  function toggleSort(column: Column) {
    if (!column.sortable) return;
    if (sortKey === column.key) {
      setDirection((current) => (current === "asc" ? "desc" : "asc"));
      return;
    }
    setSortKey(column.key);
    setDirection("desc");
  }

  return (
    <div className={styles.wrap}>
      <table className={styles.table}>
        {caption ? <caption className="sr-only">{caption}</caption> : null}
        <thead>
          <tr>
            {columns.map((column) => (
              <th
                key={column.key}
                className={column.align === "right" ? styles.right : undefined}
              >
                {column.sortable ? (
                  <button
                    type="button"
                    className={styles.sort}
                    onClick={() => toggleSort(column)}
                    aria-label={`Sort by ${column.header}`}
                  >
                    {column.header}
                    {sortKey === column.key ? (direction === "asc" ? " ↑" : " ↓") : ""}
                  </button>
                ) : (
                  column.header
                )}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sorted.map((row) => (
            <tr key={String(row[rowKey])}>
              {columns.map((column) => {
                const value = cell(row, column.key);
                return (
                  <td
                    key={column.key}
                    className={column.align === "right" ? styles.right : undefined}
                  >
                    {column.format === "status" && typeof value === "string" ? (
                      <StatusBadge status={value} />
                    ) : (
                      formatValue(value, column.format)
                    )}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
