import Link from "next/link";
import { PageHeader } from "@/components/ui/PageHeader";
import styles from "./dashboard.module.css";

export default function NotFound() {
  return (
    <div className={styles.stack}>
      <PageHeader
        title="Page not found"
        description="That analytics view is not part of the frontend foundation yet."
      />
      <Link href="/" className={styles.reset}>
        Back to overview
      </Link>
    </div>
  );
}
