import type { Metadata } from "next";
import { BarChart } from "@/components/charts/BarChart";
import { DataTable } from "@/components/tables/DataTable";
import { KpiGrid } from "@/components/ui/KpiCard";
import { PageHeader } from "@/components/ui/PageHeader";
import { SectionCard } from "@/components/ui/SectionCard";
import { getProducts } from "@/lib/api";
import styles from "../dashboard.module.css";

export const metadata: Metadata = {
  title: "Products",
};

export default async function ProductsPage() {
  const data = await getProducts();

  return (
    <div className={styles.stack}>
      <PageHeader
        title="Product analytics"
        description="Category mix, item-level revenue, and a short catalog of frequently ordered products. English labels stand in for the Portuguese source names."
      />
      <p className={styles.note}>{data.meta.note}</p>
      <KpiGrid kpis={data.kpis} />
      <div className={styles.grid}>
        <SectionCard title="Revenue by category" hint="Top ten categories by GMV.">
          <BarChart
            data={data.categories.map((row) => ({
              label: row.category,
              value: row.revenue,
            }))}
            format="currency"
            ariaLabel="Product category revenue"
          />
        </SectionCard>
        <SectionCard
          title="Average ticket by category"
          hint="Watches and computers run above the catalog average."
        >
          <BarChart
            data={[...data.categories]
              .sort((a, b) => b.averageTicket - a.averageTicket)
              .map((row) => ({
                label: row.category,
                value: row.averageTicket,
              }))}
            format="currencyPrecise"
            ariaLabel="Average ticket by category"
          />
        </SectionCard>
      </div>
      <SectionCard title="Category table">
        <DataTable
          caption="Product categories"
          rows={data.categories}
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
      <SectionCard
        title="Frequently ordered products"
        hint="IDs are shortened. Review scores are order-item averages where a survey exists."
      >
        <DataTable
          caption="Top catalog products"
          rows={data.catalog}
          rowKey="productId"
          columns={[
            { key: "productId", header: "Product" },
            { key: "category", header: "Category" },
            { key: "orders", header: "Orders", align: "right", sortable: true, format: "number" },
            { key: "revenue", header: "Revenue", align: "right", sortable: true, format: "currency" },
            {
              key: "averageReview",
              header: "Review",
              align: "right",
              sortable: true,
              format: "score",
            },
          ]}
        />
      </SectionCard>
    </div>
  );
}
