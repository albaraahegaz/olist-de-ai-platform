import { AppShell } from "@/components/layout/AppShell";
import { usesGoldApi } from "@/lib/api";

export default function DashboardLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return <AppShell source={usesGoldApi() ? "gold" : "mock"}>{children}</AppShell>;
}
