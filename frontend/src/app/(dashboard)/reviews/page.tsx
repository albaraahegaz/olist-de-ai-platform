import { BarChart } from "@/components/charts/BarChart";
import { DonutChart } from "@/components/charts/DonutChart";
import { DataTable } from "@/components/tables/DataTable";
import { KpiGrid } from "@/components/ui/KpiCard";
import { PageHeader } from "@/components/ui/PageHeader";
import { SectionCard } from "@/components/ui/SectionCard";
import { getReviews } from "@/lib/api";
import styles from "../dashboard.module.css";

export default async function ReviewsPage() {
  const data = await getReviews();

  return (
    <div className={styles.stack}>
      <PageHeader
        title="Review intelligence"
        description="A Hugging Face multilingual classifier was fine-tuned on Olist comment text. Star ratings were labels during training only; live scores come from the comment. Themes are keyword tags on the same text."
      />
      <p className={styles.note}>{data.meta.note}</p>
      <KpiGrid kpis={data.kpis} />
      <div className={styles.grid}>
        <SectionCard
          title="Predicted sentiment"
          hint={data.model.name ? `${data.model.name} · ${data.model.version}` : "Train the model to populate this chart."}
        >
          <DonutChart
            data={data.sentimentMix}
            ariaLabel="Predicted review sentiment"
            centerLabel="comments"
          />
        </SectionCard>
        <SectionCard
          title="Comment themes"
          hint="Keyword tags (Portuguese + English). One comment can count in several themes. Not the Hugging Face model."
        >
          <BarChart
            data={data.themeMix ?? []}
            format="number"
            ariaLabel="Review comment themes"
          />
        </SectionCard>
      </div>
      <SectionCard title="Highest-confidence examples" hint="Text is truncated. Confidence is the model probability.">
        <DataTable
          caption="Scored review comments"
          rows={data.samples}
          rowKey="reviewId"
          columns={[
            { key: "sentiment", header: "Sentiment" },
            { key: "stars", header: "Stars", align: "right", format: "number" },
            { key: "confidence", header: "Confidence", align: "right", format: "percent" },
            { key: "comment", header: "Comment" },
          ]}
        />
      </SectionCard>
    </div>
  );
}
