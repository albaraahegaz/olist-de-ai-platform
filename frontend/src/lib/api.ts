import mockCustomers from "@/data/mock/customers.json";
import mockOverview from "@/data/mock/overview.json";
import mockProducts from "@/data/mock/products.json";
import mockSales from "@/data/mock/sales.json";
import snapshotCustomers from "@/data/snapshot/customers.json";
import snapshotOverview from "@/data/snapshot/overview.json";
import snapshotProducts from "@/data/snapshot/products.json";
import snapshotReviews from "@/data/snapshot/reviews.json";
import snapshotSales from "@/data/snapshot/sales.json";
import type {
  AssistantResponse,
  CustomersData,
  OverviewData,
  ProductsData,
  ReviewsData,
  SalesData,
} from "@/lib/types";
import { resolveDataSource, type AppDataSource } from "@/lib/source";

export type { AppDataSource };
export { resolveDataSource };

/**
 * Analytics data access. Never queries Snowflake.
 * - NEXT_PUBLIC_API_BASE_URL set: FastAPI (local / live Gold)
 * - NEXT_PUBLIC_PUBLIC_SNAPSHOT=1: baked Gold JSON (GitHub Pages)
 * - otherwise: illustrative mock JSON
 */

function apiBase(): string {
  if (isPublicSnapshot()) return "";
  return process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ?? "";
}

export function usesGoldApi(): boolean {
  return Boolean(apiBase());
}

export function isPublicSnapshot(): boolean {
  return process.env.NEXT_PUBLIC_PUBLIC_SNAPSHOT === "1";
}

export function dataSource(): AppDataSource {
  return resolveDataSource(apiBase(), isPublicSnapshot());
}

async function loadGold<T>(path: string): Promise<T> {
  const response = await fetch(`${apiBase()}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Gold API ${path} failed: ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function getOverview(): Promise<OverviewData> {
  if (usesGoldApi()) return loadGold<OverviewData>("/v1/overview");
  if (isPublicSnapshot()) return snapshotOverview as OverviewData;
  return mockOverview as OverviewData;
}

export async function getSales(): Promise<SalesData> {
  if (usesGoldApi()) return loadGold<SalesData>("/v1/sales");
  if (isPublicSnapshot()) return snapshotSales as SalesData;
  return mockSales as SalesData;
}

export async function getProducts(): Promise<ProductsData> {
  if (usesGoldApi()) return loadGold<ProductsData>("/v1/products");
  if (isPublicSnapshot()) return snapshotProducts as ProductsData;
  return mockProducts as ProductsData;
}

export async function getCustomers(): Promise<CustomersData> {
  if (usesGoldApi()) return loadGold<CustomersData>("/v1/customers");
  if (isPublicSnapshot()) return snapshotCustomers as CustomersData;
  return mockCustomers as CustomersData;
}

export async function getReviews(): Promise<ReviewsData> {
  if (usesGoldApi()) return loadGold<ReviewsData>("/v1/reviews");
  if (isPublicSnapshot()) return snapshotReviews as ReviewsData;
  throw new Error("Review intelligence requires NEXT_PUBLIC_API_BASE_URL");
}

export type GoldStatus = {
  snapshotAt: string | null;
  ready: boolean;
  pages: Record<string, string | null>;
  errors?: Record<string, string>;
};

export async function getGoldStatus(): Promise<GoldStatus> {
  if (usesGoldApi()) {
    return loadGold<GoldStatus>("/v1/gold/status");
  }
  if (isPublicSnapshot()) {
    return {
      snapshotAt: (snapshotOverview as OverviewData).meta.snapshotAt ?? null,
      ready: true,
      pages: {},
    };
  }
  return { snapshotAt: null, ready: false, pages: {} };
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
