import type { Metadata } from "next";
import { AreaChart } from "@/components/charts/AreaChart";
import { BarChart } from "@/components/charts/BarChart";
import { DonutChart } from "@/components/charts/DonutChart";
import { DataTable } from "@/components/tables/DataTable";
import { KpiGrid } from "@/components/ui/KpiCard";
import { PageHeader } from "@/components/ui/PageHeader";
import { SectionCard } from "@/components/ui/SectionCard";
import { getSales } from "@/lib/api";
import { formatPercent } from "@/lib/format";
import styles from "../dashboard.module.css";

export const metadata: Metadata = {
  title: "Sales",
};

export default async function SalesPage() {
  const data = await getSales();

  return (
    <div className={styles.stack}>
      <PageHeader
        title="Sales and orders"
        description="Order volume, payment mix, delivery punctuality, and high-value orders. One order can contain several items and more than one payment instrument."
      />
      <p className={styles.note}>{data.meta.note}</p>
      <KpiGrid kpis={data.kpis} />
      <div className={styles.grid}>
        <SectionCard title="Monthly orders" hint="Count of order_id, all statuses.">
          <AreaChart
            data={data.monthly.map((point) => ({
              label: point.month,
              value: point.orders,
            }))}
            valueLabel="Orders"
            format="number"
          />
        </SectionCard>
        <SectionCard title="Monthly GMV" hint="Same window as the overview, in BRL.">
          <AreaChart
            data={data.monthly.map((point) => ({
              label: point.month,
              value: point.revenue,
            }))}
            valueLabel="GMV"
            format="currency"
          />
        </SectionCard>
      </div>
      <div className={styles.grid}>
        <SectionCard title="Fulfillment" hint="On-time uses estimated versus actual delivery date.">
          <BarChart
            data={data.delivery.estimatedVsActual}
            format="number"
            ariaLabel="Delivery punctuality"
          />
          <p className={styles.note} style={{ marginTop: 12 }}>
            On time {formatPercent(data.delivery.onTimeShare)} · Late{" "}
            {formatPercent(data.delivery.lateShare)} · Average transit{" "}
            {data.delivery.averageDays} days
          </p>
        </SectionCard>
        <SectionCard title="Payment instruments" hint="credit_card is the majority method.">
          <DonutChart
            data={data.paymentMix}
            ariaLabel="Payment instruments"
            centerLabel="payments"
          />
        </SectionCard>
      </div>
      <SectionCard title="Order status mix">
        <DataTable
          caption="Orders by status"
          rows={data.orderStatus}
          rowKey="status"
          columns={[
            { key: "status", header: "Status", format: "status" },
            { key: "orders", header: "Orders", align: "right", sortable: true, format: "number" },
            { key: "share", header: "Share", align: "right", sortable: true, format: "percent" },
          ]}
        />
      </SectionCard>
      <SectionCard
        title="High-value orders"
        hint="Illustrative rows, not a sample from the local CSV files."
      >
        <DataTable
          caption="High-value mock orders"
          rows={data.topOrders}
          rowKey="orderId"
          columns={[
            { key: "orderId", header: "Order" },
            { key: "purchasedAt", header: "Purchased", sortable: true },
            { key: "status", header: "Status", format: "status" },
            { key: "items", header: "Items", align: "right", sortable: true, format: "number" },
            { key: "paymentType", header: "Payment" },
            {
              key: "gmv",
              header: "GMV",
              align: "right",
              sortable: true,
              format: "currencyPrecise",
            },
          ]}
        />
      </SectionCard>
    </div>
  );
}
