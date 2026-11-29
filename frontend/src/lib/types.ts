export type DataSourceMeta = {
  source: "mock" | "gold";
  dataset: string;
  periodStart: string;
  periodEnd: string;
  currency: "BRL";
  note: string;
  cache?: "snapshot" | "gold";
  snapshotAt?: string;
};

export type Kpi = {
  id: string;
  label: string;
  value: number;
  format: "currency" | "number" | "percent" | "score";
  delta: number | null;
  hint: string;
};

export type NamedValue = {
  label: string;
  value: number;
};

export type MonthlyPoint = {
  month: string;
  revenue: number;
  orders: number;
};

export type StatusRow = {
  status: string;
  orders: number;
  share: number;
};

export type CategoryRow = {
  category: string;
  orders: number;
  revenue: number;
  averageTicket: number;
};

export type CustomerStateRow = {
  state: string;
  customers: number;
  orders: number;
  revenue: number;
  share: number;
};

export type OverviewData = {
  meta: DataSourceMeta;
  kpis: Kpi[];
  monthly: MonthlyPoint[];
  orderStatus: StatusRow[];
  paymentMix: NamedValue[];
  topCategories: CategoryRow[];
  topStates: CustomerStateRow[];
};

export type SalesData = {
  meta: DataSourceMeta;
  kpis: Kpi[];
  monthly: MonthlyPoint[];
  orderStatus: StatusRow[];
  paymentMix: NamedValue[];
  delivery: {
    onTimeShare: number;
    lateShare: number;
    averageDays: number;
    estimatedVsActual: NamedValue[];
  };
  topOrders: {
    orderId: string;
    purchasedAt: string;
    status: string;
    items: number;
    paymentType: string;
    gmv: number;
  }[];
};

export type ProductsData = {
  meta: DataSourceMeta;
  kpis: Kpi[];
  categories: CategoryRow[];
  catalog: {
    productId: string;
    category: string;
    orders: number;
    revenue: number;
    averageReview: number | null;
  }[];
};

export type CustomersData = {
  meta: DataSourceMeta;
  kpis: Kpi[];
  states: CustomerStateRow[];
  repeat: NamedValue[];
  monthlyNewCustomers: NamedValue[];
  recentCustomers: {
    customerUniqueId: string;
    state: string;
    orders: number;
    lifetimeValue: number;
    lastOrderAt: string;
  }[];
};

export type ReviewsData = {
  meta: DataSourceMeta;
  kpis: Kpi[];
  sentimentMix: (NamedValue & { confidence: number })[];
  themeMix: (NamedValue & { mentions: number })[];
  model: {
    name: string;
    version: string;
    processedAt: string;
  };
  samples: {
    reviewId: string;
    orderId: string;
    stars: number;
    sentiment: string;
    confidence: number;
    comment: string;
  }[];
};

export type AssistantResponse = {
  question: string;
  sql: string;
  answer: string;
  rows: Record<string, unknown>[];
  cached: boolean;
  model: string;
};
