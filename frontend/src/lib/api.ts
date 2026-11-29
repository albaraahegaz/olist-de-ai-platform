import customers from "@/data/mock/customers.json";
import overview from "@/data/mock/overview.json";
import products from "@/data/mock/products.json";
import sales from "@/data/mock/sales.json";
import type {
  AssistantResponse,
  CustomersData,
  OverviewData,
  ProductsData,
  ReviewsData,
  SalesData,
} from "@/lib/types";

/**
 * Analytics data access. Mock JSON is used when NEXT_PUBLIC_API_BASE_URL is empty.
 * When set, this module calls FastAPI. It never queries Snowflake.
 */

function apiBase(): string {
  return process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ?? "";
}

export function usesGoldApi(): boolean {
  return Boolean(apiBase());
}

async function loadGold<T>(path: string): Promise<T> {
  const response = await fetch(`${apiBase()}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Gold API ${path} failed: ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function getOverview(): Promise<OverviewData> {
  if (!usesGoldApi()) {
    return overview as OverviewData;
  }
  return loadGold<OverviewData>("/v1/overview");
}

export async function getSales(): Promise<SalesData> {
  if (!usesGoldApi()) {
    return sales as SalesData;
  }
  return loadGold<SalesData>("/v1/sales");
}

export async function getProducts(): Promise<ProductsData> {
  if (!usesGoldApi()) {
    return products as ProductsData;
  }
  return loadGold<ProductsData>("/v1/products");
}

export async function getCustomers(): Promise<CustomersData> {
  if (!usesGoldApi()) {
    return customers as CustomersData;
  }
  return loadGold<CustomersData>("/v1/customers");
}

export async function getReviews(): Promise<ReviewsData> {
  if (!usesGoldApi()) {
    throw new Error("Review intelligence requires NEXT_PUBLIC_API_BASE_URL");
  }
  return loadGold<ReviewsData>("/v1/reviews");
}

export type GoldStatus = {
  snapshotAt: string | null;
  ready: boolean;
  pages: Record<string, string | null>;
  errors?: Record<string, string>;
};

export async function getGoldStatus(): Promise<GoldStatus> {
  if (!usesGoldApi()) {
    return { snapshotAt: null, ready: false, pages: {} };
  }
  return loadGold<GoldStatus>("/v1/gold/status");
}

export async function refreshGold(): Promise<GoldStatus> {
  if (!usesGoldApi()) {
    throw new Error("Refresh Gold requires NEXT_PUBLIC_API_BASE_URL");
  }
  const response = await fetch(`${apiBase()}/v1/gold/refresh`, {
    method: "POST",
    cache: "no-store",
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Refresh Gold failed: ${response.status}`);
  }
  return (await response.json()) as GoldStatus;
}

export async function askAssistant(question: string): Promise<AssistantResponse> {
  if (!usesGoldApi()) {
    throw new Error("The assistant requires NEXT_PUBLIC_API_BASE_URL");
  }
  const response = await fetch(`${apiBase()}/v1/assistant`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
    cache: "no-store",
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Assistant failed: ${response.status}`);
  }
  return (await response.json()) as AssistantResponse;
}
