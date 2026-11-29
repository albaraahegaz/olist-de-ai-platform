"""Generate the dbt STAGING to GOLD decision register PDF."""

import shutil
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import TableCellFillMode, XPos, YPos
from fpdf.fonts import FontFace

ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = [
    ROOT / "docs" / "DEPI_dbt_Gold_Decision_Register.pdf",
    Path(r"C:\Users\Mosta\Downloads\DEPI_dbt_Gold_Decision_Register.pdf"),
]
FONT_DIR = Path(r"C:\Windows\Fonts")

NAVY = (15, 45, 85)
NAVY_MID = (32, 74, 128)
SLATE = (55, 65, 81)
RULE = (203, 213, 225)
ROW_FILL = (241, 245, 249)
WHITE = (255, 255, 255)
LIGHT = (248, 250, 252)


class GoldRegisterPDF(FPDF):
    def header(self) -> None:
        self.set_font("Calibri", "B", 8)
        self.set_text_color(*NAVY)
        self.cell(
            0,
            6,
            "DEPI Graduation Project  |  dbt Gold Decision Register  |  28 November 2026",
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )
        self.set_draw_color(*NAVY)
        self.set_line_width(0.4)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(6)

    def footer(self) -> None:
        self.set_y(-14)
        self.set_draw_color(*RULE)
        self.set_line_width(0.2)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(2)
        self.set_font("Calibri", "", 8)
        self.set_text_color(*SLATE)
        self.cell(
            0,
            6,
            "dbt models STAGING to GOLD. Spark cleaning is documented separately.",
            new_x=XPos.RIGHT,
            new_y=YPos.TOP,
        )
        self.cell(0, 6, f"Page {self.page_no()}/{{nb}}", align="R")

    def section_title(self, number: str, title: str) -> None:
        if self.will_page_break(28):
            self.add_page()
        self.ln(2)
        self.set_font("Calibri", "B", 13)
        self.set_text_color(*NAVY)
        self.cell(0, 8, f"{number}.  {title}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(*NAVY_MID)
        self.set_line_width(0.25)
        self.line(self.l_margin, self.get_y(), self.l_margin + 48, self.get_y())
        self.ln(3)

    def body(self, text: str) -> None:
        self.set_font("Calibri", "", 10)
        self.set_text_color(*SLATE)
        self.multi_cell(0, 5.2, text, align="L")
        self.ln(1.5)

    def bullet(self, text: str) -> None:
        self.set_font("Calibri", "", 10)
        self.set_text_color(*SLATE)
        if self.will_page_break(12):
            self.add_page()
        self.multi_cell(0, 5.2, f"{chr(8226)}  {text}", align="L")
        self.set_x(self.l_margin)

    def note(self, text: str) -> None:
        self.set_fill_color(*LIGHT)
        self.set_font("Calibri", "I", 9.5)
        self.set_text_color(*NAVY)
        self.multi_cell(0, 5.2, text, align="L", fill=True)
        self.ln(2)

    def add_table(self, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
        heading = FontFace(emphasis="BOLD", color=WHITE, fill_color=NAVY, size_pt=8)
        body = FontFace(color=SLATE, size_pt=8)
        self.set_font("Calibri", "", 8)
        with self.table(
            col_widths=col_widths,
            text_align="LEFT",
            line_height=4.4,
            padding=1.4,
            headings_style=heading,
            first_row_as_headings=True,
            cell_fill_color=ROW_FILL,
            cell_fill_mode=TableCellFillMode.ROWS,
            v_align="TOP",
            markdown=False,
        ) as table:
            row = table.row()
            for header in headers:
                row.cell(header, style=heading)
            for values in rows:
                row = table.row()
                for value in values:
                    row.cell(value, style=body)
        self.ln(3)


def build_pdf() -> list[Path]:
    pdf = GoldRegisterPDF(format="A4", unit="mm")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(16, 18, 16)

    pdf.add_font("Calibri", "", str(FONT_DIR / "calibri.ttf"))
    pdf.add_font("Calibri", "B", str(FONT_DIR / "calibrib.ttf"))
    pdf.add_font("Calibri", "I", str(FONT_DIR / "calibrii.ttf"))
    pdf.add_font("Calibri", "BI", str(FONT_DIR / "calibriz.ttf"))

    pdf.add_page()

    banner_y = pdf.get_y()
    pdf.set_fill_color(*NAVY)
    pdf.rect(16, banner_y, 178, 28, style="F")
    pdf.set_text_color(*WHITE)
    pdf.set_xy(20, banner_y + 4)
    pdf.set_font("Calibri", "", 10)
    pdf.cell(170, 5, "Olist Brazilian E-Commerce  |  Data Engineering and AI Platform", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(20)
    pdf.set_font("Calibri", "B", 18)
    pdf.cell(170, 8, "dbt Gold Decision Register", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(20)
    pdf.set_font("Calibri", "", 10)
    pdf.cell(170, 5, "STAGING to GOLD models, tests, and documentation", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_xy(pdf.l_margin, banner_y + 32)

    meta = [
        ("Status", "dbt seed, run, and test completed successfully on 28 November 2026"),
        ("Input", "OLIST_DB.STAGING (Silver Parquet loaded from ADLS via external stage)"),
        ("Output", "OLIST_DB.STG views, OLIST_DB.INT views, OLIST_DB.GOLD tables, OLIST_DB.SEEDS"),
        ("Tooling", "dbt Core with dbt-snowflake, warehouse COMPUTE_WH (X-Small, auto-suspend 60s)"),
        ("Companion PDF", "DEPI_Data_Quality_Decision_Register.pdf documents Spark Bronze to Silver cleaning"),
    ]
    for label, value in meta:
        y = pdf.get_y()
        pdf.set_xy(pdf.l_margin, y)
        pdf.set_font("Calibri", "B", 10)
        pdf.set_text_color(*NAVY)
        pdf.cell(42, 6, label)
        pdf.set_xy(pdf.l_margin + 42, y)
        pdf.set_font("Calibri", "", 10)
        pdf.set_text_color(*SLATE)
        pdf.multi_cell(136, 6, value, align="L")
        pdf.set_x(pdf.l_margin)

    pdf.ln(2)
    pdf.note(
        "Spark already cleaned the data. dbt does not drop rows, fix timestamps, or recode categories. "
        "dbt models analytics grains and tests that Silver still matches the Phase 3 register."
    )

    pdf.section_title("1", "Boundary: Spark vs dbt")
    pdf.add_table(
        ["Layer", "Owner", "What it does"],
        [
            ["Bronze CSVs", "ADLS + ingestion", "Immutable raw landing zone"],
            ["Silver Parquet + olist_lake", "Synapse Spark", "Cleaning, flags, category fallback, Lake Database"],
            ["STAGING tables", "Snowflake COPY INTO", "Load Silver files into OLIST_DB.STAGING"],
            ["STG / INT / GOLD", "dbt", "Rename columns, build facts/marts, test, document"],
            ["App and AI", "FastAPI then Next.js", "Read Gold only. Never query Bronze or STAGING"],
        ],
        [42, 42, 94],
    )
    pdf.body(
        "A Gold CREATE TABLE worksheet was used once as a shortcut. dbt run replaced those tables. "
        "Gold is produced only by dbt from this point."
    )

    pdf.section_title("2", "Data flow")
    pdf.body(
        "OLIST_DB.STAGING -> dbt sources -> stg_* views (STG) -> int_* views (INT) "
        "-> dim_* / fct_* / mart_* tables (GOLD)."
    )
    pdf.add_table(
        ["Command", "Purpose", "Compute"],
        [
            ["dbt seed", "Load category fallback seed", "Starts COMPUTE_WH briefly"],
            ["dbt run", "Build STG, INT, and GOLD", "Starts COMPUTE_WH briefly"],
            ["dbt test", "Keys, ranges, register checks", "Starts COMPUTE_WH briefly"],
            ["dbt docs generate / serve", "Lineage graph for judges", "Local docs site"],
        ],
        [48, 70, 60],
    )

    pdf.section_title("3", "Staging models (STG)")
    pdf.body(
        "Each stg_* model reads one STAGING table, quotes Spark lowercase column names, "
        "and aliases them to normal Snowflake identifiers. No filters. No row drops."
    )
    pdf.add_table(
        ["Model", "Source", "Grain / note"],
        [
            ["stg_orders", "STAGING.orders", "order_id. Keeps timestamp quality flags"],
            ["stg_customers", "STAGING.customers", "customer_id. unique_id may repeat"],
            ["stg_order_items", "STAGING.order_items", "order_id + order_item_id"],
            ["stg_payments", "STAGING.payments", "order_id + payment_sequential"],
            ["stg_reviews", "STAGING.reviews", "Comments may be null. review_id not unique alone"],
            ["stg_products", "STAGING.products", "Keeps missing and unmatched categories"],
            ["stg_sellers", "STAGING.sellers", "seller_id"],
            ["stg_geolocation", "STAGING.geolocation", "ZIP prefix is not unique"],
            ["stg_category_translation", "STAGING.category_translation", "71 official translations"],
        ],
        [48, 52, 78],
    )

    pdf.section_title("4", "Intermediate models (INT)")
    pdf.add_table(
        ["Model", "Transformation", "Why it exists"],
        [
            ["int_order_item_rollup", "Count items; sum price as GMV; sum freight, by order_id", "Order-level item totals for fct_orders"],
            ["int_order_payments", "Count payments; sum payment_value, by order_id", "Includes not_defined. Does not recode payment type"],
            ["int_order_reviews", "Avg review_score; count comments, by order_id", "Order-level review metrics"],
            ["int_delivery_performance", "SLA eligibility and early / on_time / late", "Implements TS-07 without deleting flagged orders"],
        ],
        [48, 70, 60],
    )
    pdf.body("TS-07 rule implemented in int_delivery_performance:")
    pdf.bullet("is_sla_eligible only if status is delivered, both dates exist, and timestamp flags are false.")
    pdf.bullet("delivery_status is early / on_time / late only for eligible rows; otherwise not_eligible.")
    pdf.bullet("actual_vs_estimated_days uses date difference: negative = early, zero = on time, positive = late.")
    pdf.bullet("Flagged orders remain in fct_orders. They are excluded only from SLA marts.")

    pdf.section_title("5", "Gold dimensions and facts")
    pdf.add_table(
        ["Model", "Grain", "Transformation"],
        [
            ["dim_customers", "customer_id", "Customer attributes. Does not unique-key customer_unique_id"],
            ["dim_products", "product_id", "Includes unknown English name and unmatched_fallback status"],
            ["fct_order_items", "order_id + order_item_id", "Join items to orders. item_total = price + freight. Same row count as Silver items"],
            ["fct_orders", "order_id", "Join rollups + delivery performance. Same row count as Silver orders"],
        ],
        [40, 48, 90],
    )
    pdf.body(
        "fct_orders columns added in dbt: items_count, gmv, freight, payment_value, review_score, "
        "is_sla_eligible, delivery_status, actual_vs_estimated_days. Source flags are preserved."
    )

    pdf.section_title("6", "Marts (app-facing)")
    pdf.add_table(
        ["Mart", "Grain", "Transformation"],
        [
            ["mart_overview", "one row", "Orders, distinct customers, sum GMV, avg review score"],
            ["mart_sales_monthly", "purchase month", "Orders, customers, GMV, payment_value"],
            ["mart_sales_by_state", "customer_state", "Join fct_orders to dim_customers"],
            ["mart_sales_by_category", "English category + translation status", "Join items to dim_products. unknown kept"],
            ["mart_delivery_sla", "delivery_status", "Eligible delivered orders only (TS-07)"],
            ["mart_reviews", "review_score 1-5", "Review counts and comments-present counts"],
        ],
        [44, 58, 76],
    )

    pdf.section_title("7", "Seed")
    pdf.body(
        "category_translation_fallback is a two-row dbt seed. It documents CAT-03. "
        "Spark already applied the English fallback in Silver. dbt does not reclean products. "
        "A test checks unmatched Silver products still match this seed."
    )
    pdf.add_table(
        ["product_category_name", "English fallback", "Product rows"],
        [
            ["portateis_cozinha_e_preparadores_de_alimentos", "portable_kitchen_food_preparators", "10"],
            ["pc_gamer", "pc_gamer", "3"],
        ],
        [90, 64, 24],
    )

    pdf.section_title("8", "Tests that enforce the Spark register")
    pdf.add_table(
        ["Check", "Expected result", "Register ID"],
        [
            ["Unique / not-null keys on orders, customers, products, sellers", "Pass", "KEY-01 to KEY-04"],
            ["Composite unique keys on items and payments", "Pass", "KEY-05, KEY-06"],
            ["fct_orders row count equals stg_orders", "No orders dropped", "RET-01"],
            ["fct_order_items row count equals stg_order_items", "No items dropped", "RET-01"],
            ["price, freight, payment_value >= 0", "Pass", "VAL-04 to VAL-06"],
            ["review_score between 1 and 5", "Pass", "VAL-03"],
            ["payment_type includes not_defined", "Kept, not recoded", "VAL-02"],
            ["order_status in the eight observed values", "Pass", "VAL-01"],
            ["unmatched_fallback product count = 13", "Pass", "CAT-03"],
            ["missing_category product count = 610", "Pass", "CAT-02"],
            ["unmatched names match the fallback seed", "Pass", "CAT-03"],
            ["geolocation ZIP is not unique", "Pass if duplicates exist", "KEY-09"],
            ["SLA-eligible rows have no timestamp flags", "Pass", "TS-07"],
        ],
        [78, 52, 48],
    )

    pdf.section_title("9", "Explicit non-actions")
    pdf.body("dbt will not:")
    for item in [
        "Read Bronze CSVs or ADLS directly.",
        "Drop canceled, unavailable, or flagged orders.",
        "Swap, impute, or rewrite timestamps.",
        "Inner-join products to translation in a way that drops 13 unmatched or 610 uncategorized products.",
        "Deduplicate geolocation by ZIP prefix.",
        "Treat customer_unique_id as a unique customer key.",
        "Replace payment_type not_defined.",
        "Generate review text.",
        "Start Spark. Warehouse COMPUTE_WH is used only while dbt commands run.",
    ]:
        pdf.bullet(item)

    pdf.section_title("10", "Documentation and demo")
    pdf.bullet("YAML descriptions live in models/staging/_staging.yml, intermediate/_intermediate.yml, and gold/_gold.yml.")
    pdf.bullet("Exposures: nextjs_overview, nextjs_sales, nextjs_products, analytics_assistant.")
    pdf.bullet("Judges demo: dbt docs generate then dbt docs serve. Show STAGING -> STG -> INT -> GOLD -> exposure.")
    pdf.bullet("App rule: FastAPI reads GOLD. Next.js never connects to Snowflake.")

    pdf.ln(4)
    pdf.set_fill_color(*NAVY)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Calibri", "B", 10)
    pdf.multi_cell(
        0,
        8,
        "  End of register. dbt Gold is the source of truth for analytics. Next: FastAPI on GOLD.",
        fill=True,
    )

    primary = OUTPUTS[0]
    primary.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(primary))
    written = [primary]
    for output in OUTPUTS[1:]:
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(primary, output)
        written.append(output)
    return written


if __name__ == "__main__":
    for path in build_pdf():
        print(path, path.stat().st_size)
