import { AreaChart } from "@/components/charts/AreaChart";
import { BarChart } from "@/components/charts/BarChart";
import { DonutChart } from "@/components/charts/DonutChart";
import { DataTable } from "@/components/tables/DataTable";
import { KpiGrid } from "@/components/ui/KpiCard";
import { PageHeader } from "@/components/ui/PageHeader";
import { SectionCard } from "@/components/ui/SectionCard";
import { dataSource, getOverview } from "@/lib/api";
import styles from "./dashboard.module.css";

export default async function OverviewPage() {
  const data = await getOverview();

  return (
    <div className={styles.stack}>
      <PageHeader
        title="Marketplace overview"
        description={
          dataSource() === "snapshot"
            ? "Frozen Snowflake Gold snapshot. This public page does not call FastAPI or Snowflake."
            : data.meta.source === "gold"
              ? "Olist order volume, revenue, assortment, and geography from Snowflake Gold via FastAPI."
              : "Olist order volume, revenue, assortment, and geography. Figures are local mock JSON until FastAPI is connected."
        }
      />
      <p className={styles.note}>{data.meta.note}</p>
      <KpiGrid kpis={data.kpis} />
      <div className={styles.grid}>
        <SectionCard
          title="Monthly GMV"
          hint="Price plus freight. November 2017 is the Black Friday peak."
        >
          <AreaChart
            data={data.monthly.map((point) => ({
              label: point.month,
              value: point.revenue,
            }))}
            valueLabel="GMV"
            format="currency"
          />
        </SectionCard>
        <SectionCard title="Payment mix" hint="Primary instrument counts, not installment rows.">
          <DonutChart
            data={data.paymentMix}
            ariaLabel="Payment method mix"
            centerLabel="payments"
          />
        </SectionCard>
      </div>
      <div className={styles.gridEqual}>
        <SectionCard title="Top categories" hint="English labels for the highest-revenue categories.">
          <BarChart
            data={data.topCategories.map((row) => ({
              label: row.category,
              value: row.revenue,
            }))}
            format="currency"
            ariaLabel="Revenue by product category"
          />
        </SectionCard>
        <SectionCard
          title="Top customer states"
          hint="Share of unique customers. São Paulo dominates the extract."
        >
          <BarChart
            data={data.topStates.map((row) => ({
              label: row.state,
              value: row.customers,
            }))}
            format="number"
            ariaLabel="Customers by Brazilian state"
          />
        </SectionCard>
      </div>
      <SectionCard title="Order status" hint="Delivered is the large majority of orders.">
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
      <SectionCard title="Category snapshot" hint="Average ticket is GMV / orders in the category.">
        <DataTable
          caption="Top product categories"
          rows={data.topCategories}
          rowKey="category"
          columns={[
            { key: "category", header: "Category" },
            { key: "orders", header: "Orders", align: "right", sortable: true, format: "number" },
            { key: "revenue", header: "Revenue", align: "right", sortable: true, format: "currency" },
            {
              key: "averageTicket",
              header: "Avg ticket",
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
