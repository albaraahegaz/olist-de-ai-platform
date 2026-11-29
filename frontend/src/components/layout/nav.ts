export function normalizePath(pathname: string): string {
  if (!pathname || pathname === "/") return "/";
  const trimmed = pathname.replace(/\/+$/, "");
  return trimmed === "" ? "/" : trimmed;
}

export const NAV_ITEMS = [
  { href: "/", label: "Overview" },
  { href: "/sales", label: "Sales" },
  { href: "/products", label: "Products" },
  { href: "/customers", label: "Customers" },
  { href: "/reviews", label: "Reviews" },
  { href: "/assistant", label: "Assistant" },
] as const;

export const PAGE_TITLES: Record<string, string> = {
  "/": "Dashboard",
  "/sales": "Sales & orders",
  "/products": "Products",
  "/customers": "Customers",
  "/reviews": "Review intelligence",
  "/assistant": "Analytics assistant",
};
