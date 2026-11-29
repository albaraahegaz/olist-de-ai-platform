export type AppDataSource = "mock" | "gold" | "snapshot";

export function resolveDataSource(
  apiUrl: string,
  publicSnapshot: boolean,
): AppDataSource {
  if (publicSnapshot) return "snapshot";
  if (apiUrl.replace(/\/$/, "")) return "gold";
  return "mock";
}
