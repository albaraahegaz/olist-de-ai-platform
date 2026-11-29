import type { Metadata } from "next";
import { AreaChart } from "@/components/charts/AreaChart";
import { BarChart } from "@/components/charts/BarChart";
import { DonutChart } from "@/components/charts/DonutChart";
import { DataTable } from "@/components/tables/DataTable";
import { KpiGrid } from "@/components/ui/KpiCard";
import { PageHeader } from "@/components/ui/PageHeader";
import { SectionCard } from "@/components/ui/SectionCard";
import { getCustomers } from "@/lib/api";
import styles from "../dashboard.module.css";

export const metadata: Metadata = {
  title: "Customers",
};

export default async function CustomersPage() {
  const data = await getCustomers();

  return (
    <div className={styles.stack}>
      <PageHeader
        title="Customer analytics"
        description="Repeat purchase is low in this extract: most people appear once. Use customer_unique_id as the person grain; customer_id is unique per order."
      />
      <p className={styles.note}>{data.meta.note}</p>
      <KpiGrid kpis={data.kpis} />
      <div className={styles.grid}>
        <SectionCard title="New customers by month" hint="First observed order in the extract.">
          <AreaChart
            data={data.monthlyNewCustomers.map((point) => ({
              label: point.label,
              value: point.value,
            }))}
            valueLabel="New customers"
            format="number"
          />
        </SectionCard>
        <SectionCard title="Repeat purchase" hint="Olist is mostly one-and-done in this sample.">
          <DonutChart
            data={data.repeat}
            ariaLabel="Repeat purchase distribution"
            centerLabel="people"
          />
        </SectionCard>
      </div>
      <SectionCard title="Customers by state" hint="Southeast Brazil accounts for most demand.">
        <BarChart
          data={data.states.map((row) => ({
            label: row.state,
            value: row.customers,
          }))}
          format="number"
          ariaLabel="Customers by state"
        />
      </SectionCard>
      <SectionCard title="State table">
        <DataTable
          caption="Customer geography"
          rows={data.states}
          rowKey="state"
          columns={[
            { key: "state", header: "State" },
            { key: "customers", header: "Customers", align: "right", sortable: true, format: "number" },
            { key: "orders", header: "Orders", align: "right", sortable: true, format: "number" },
            { key: "revenue", header: "Revenue", align: "right", sortable: true, format: "currency" },
            { key: "share", header: "Share", align: "right", sortable: true, format: "percent" },
          ]}
        />
      </SectionCard>
      <SectionCard
        title="Highest-frequency customers"
        hint="Illustrative unique IDs. Lifetime value is mock GMV for those people."
      >
        <DataTable
          caption="Repeat customers"
          rows={data.recentCustomers}
          rowKey="customerUniqueId"
          columns={[
            { key: "customerUniqueId", header: "Customer" },
            { key: "state", header: "State" },
            { key: "orders", header: "Orders", align: "right", sortable: true, format: "number" },
            {
              key: "lifetimeValue",
              header: "LTV",
              align: "right",
              sortable: true,
              format: "currencyPrecise",
            },
            { key: "lastOrderAt", header: "Last order", sortable: true },
          ]}
        />
      </SectionCard>
    </div>
  );
}
