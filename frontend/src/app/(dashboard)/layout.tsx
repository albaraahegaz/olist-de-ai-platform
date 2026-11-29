import { AppShell } from "@/components/layout/AppShell";
import { dataSource } from "@/lib/api";

export default function DashboardLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <AppShell source={dataSource()}>{children}</AppShell>;
}
