"""Generate the Phase 1-3 Data Quality Decision Register PDF."""

from pathlib import Path

from fpdf import FPDF
from fpdf.enums import TableCellFillMode, XPos, YPos
from fpdf.fonts import FontFace

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "DEPI_Data_Quality_Decision_Register.pdf"
FONT_DIR = Path(r"C:\Windows\Fonts")

NAVY = (15, 45, 85)
NAVY_MID = (32, 74, 128)
SLATE = (55, 65, 81)
RULE = (203, 213, 225)
ROW_FILL = (241, 245, 249)
WHITE = (255, 255, 255)
LIGHT = (248, 250, 252)


class DecisionRegisterPDF(FPDF):
    def header(self) -> None:
        self.set_font("Calibri", "B", 8)
        self.set_text_color(*NAVY)
        self.cell(0, 6, "DEPI Graduation Project  |  Data Quality Decision Register  |  27 November 2026", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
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
        self.cell(0, 6, "Approved Silver cleaning rules from Phases 1, 2, and 3. Bronze remains immutable.", new_x=XPos.RIGHT, new_y=YPos.TOP)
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


def build_pdf() -> Path:
    pdf = DecisionRegisterPDF(format="A4", unit="mm")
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
    pdf.cell(170, 8, "Data Quality Decision Register", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(20)
    pdf.set_font("Calibri", "", 10)
    pdf.cell(170, 5, "Approved Silver cleaning rules from Phases 1, 2, and 3", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_xy(pdf.l_margin, banner_y + 32)

    meta = [
        ("Status", "Approved by project owner on 27 November 2026"),
        ("Applies to", "ADLS Gen2 Silver (Parquet), Synapse Lake Database, and downstream Snowflake staging"),
        ("Does not apply to", "Bronze. Bronze remains an immutable copy of the nine Olist CSVs."),
        ("Notebooks", "01_bronze_data_inspection, 02_cross_dataset_analysis, 03_data_quality_assessment"),
        ("Close-out files", "untitled (13).csv, untitled (14).csv, untitled (15).csv, untitled (16).csv"),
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
        "Phase 3 is complete. These rules are locked for Phase 4 Silver implementation. "
        "Do not start cleaning until this register is the source of truth. No Bronze row is deleted."
    )

    pdf.section_title("1", "Governing principles")
    for item in [
        "Preserve every Bronze record. Do not delete rows because of NULLs, timestamp problems, unmatched categories, or rare values.",
        "Change a value only when the rule is supported by evidence and documented in this register.",
        "Prefer quality flags over silent correction. Downstream metrics may exclude flagged rows; the row itself stays.",
        "Keep source spelling and source values in Bronze. Silver may standardize names only where this register says so.",
        "Do not invent business values such as payment methods, timestamps, categories, or coordinates.",
    ]:
        pdf.bullet(item)

    pdf.section_title("2", "Evidence used")
    pdf.add_table(
        ["Phase", "Source", "What it established"],
        [
            ["1", "Notebook 01_bronze_data_inspection", "Row counts, schemas, missing values, duplicates, date ranges, order-status mix"],
            ["2", "Notebook 02_cross_dataset_analysis", "Seven relationships; only category translation is incomplete"],
            ["3", "Notebook 03_data_quality_assessment", "Timestamp anomalies, missing-value profile, candidate keys, categoricals, numeric ranges"],
            ["3 close-out", "untitled (13).csv", "Missing order timestamps grouped by order_status"],
            ["3 close-out", "untitled (14).csv", "Totals: approved 160, carrier 1,783, customer 2,965"],
            ["3 close-out", "untitled (15).csv and screenshot", "610 NULL product categories; full distribution; 32,951 products"],
            ["3 close-out", "untitled (16).csv", "2 unmatched categories covering 13 product rows"],
        ],
        [28, 52, 98],
    )
    pdf.body(
        "Published versus observed row counts match: orders 99,441; customers 99,441; order items 112,650; "
        "payments 103,886; reviews 99,224; products 32,951; sellers 3,095; geolocation 1,000,163; category translation 71."
    )

    pdf.section_title("3", "Record retention")
    pdf.add_table(
        ["ID", "Rule", "Rationale"],
        [
            ["RET-01", "Keep all orders, including canceled, unavailable, created, invoiced, processing, shipped, and delivered.", "Status mix is a business process, not corruption."],
            ["RET-02", "Do not drop rows solely because attributes are NULL.", "Missing review text, product category, and many timestamps are valid or explainable."],
            ["RET-03", "Keep products with NULL category (610) and products with missing dimensions or weight (2).", "1.85% missing category; 0.01% missing physical attributes. Too important to discard."],
            ["RET-04", "Keep the 13 products whose category has no translation row.", "Phase 2 unmatched keys; dropping them would hide real catalog items."],
            ["RET-05", "Keep review rows with NULL title (87,656) and/or NULL message (58,247).", "Score and review identity remain valid; comments are optional."],
            ["RET-06", "Keep rare categories, including cds_dvds_musicais (1) and seguros_e_servicos (2).", "Long tail is real catalog sparsity, not noise."],
        ],
        [22, 88, 68],
    )

    pdf.section_title("4", "Keys, duplicates, and identities")
    pdf.body("All seven candidate keys had zero duplicate key groups.")
    pdf.add_table(
        ["ID", "Entity", "Candidate key", "Silver rule"],
        [
            ["KEY-01", "Orders", "order_id", "Primary key. No dedup."],
            ["KEY-02", "Customers", "customer_id", "Primary key. No dedup."],
            ["KEY-03", "Products", "product_id", "Primary key. No dedup."],
            ["KEY-04", "Sellers", "seller_id", "Primary key. No dedup."],
            ["KEY-05", "Order items", "(order_id, order_item_id)", "Composite key. Multiple items per order are legitimate."],
            ["KEY-06", "Payments", "(order_id, payment_sequential)", "Composite key. Multiple payments per order are legitimate."],
            ["KEY-07", "Category translation", "product_category_name", "Unique lookup key."],
            ["KEY-08", "Customers", "customer_unique_id", "Not a uniqueness constraint. Repeated values identify the same person across customer_id records."],
            ["KEY-09", "Geolocation", "geolocation_zip_code_prefix", "Do not deduplicate by ZIP prefix alone. One prefix can map to multiple coordinates."],
        ],
        [20, 32, 52, 74],
    )
    pdf.body("Phase 2 relationship results to honor in Silver:")
    pdf.add_table(
        ["Child to parent", "Unmatched non-null keys", "Silver rule"],
        [
            ["Orders to Customers", "0", "Join on customer_id is safe."],
            ["Order items to Orders", "0", "Safe."],
            ["Order items to Products", "0", "Safe."],
            ["Order items to Sellers", "0", "Safe."],
            ["Payments to Orders", "0", "Safe."],
            ["Reviews to Orders", "0", "Safe."],
            ["Products to category translation", "13 rows / 2 values", "Left join only. Never drop products."],
        ],
        [58, 48, 72],
    )

    pdf.section_title("5", "Missing timestamps")
    pdf.body(
        "Totals across 99,441 orders: order_purchase_timestamp 0 missing; order_approved_at 160 missing; "
        "order_delivered_carrier_date 1,783 missing; order_delivered_customer_date 2,965 missing; "
        "order_estimated_delivery_date 0 missing."
    )
    pdf.add_table(
        ["order_status", "Total", "Missing approved", "Missing carrier", "Missing customer", "Interpretation"],
        [
            ["delivered", "96,478", "14", "2", "8", "Quality defects. These dates should exist."],
            ["shipped", "1,107", "0", "0", "1,107", "Expected. Left seller, not delivered."],
            ["invoiced", "314", "0", "314", "314", "Expected. Not shipped."],
            ["processing", "301", "0", "301", "301", "Expected. Not shipped."],
            ["unavailable", "609", "0", "609", "609", "Expected. Never fulfilled."],
            ["created", "5", "5", "5", "5", "Expected. Never approved."],
            ["approved", "2", "0", "2", "2", "Expected. Approved, not shipped."],
            ["canceled", "625", "141", "550", "619", "Expected for cancellations. Some canceled after later dates existed."],
        ],
        [28, 22, 28, 28, 30, 42],
    )
    pdf.add_table(
        ["ID", "Rule"],
        [
            ["TS-01", "Leave missing timestamps as NULL. Do not impute, interpolate, or copy another timestamp."],
            ["TS-02", "Do not treat lifecycle NULLs as defects for created, approved, invoiced, processing, shipped, unavailable, and most canceled orders."],
            ["TS-03", "Flag delivered-order defects only: missing order_approved_at (14), missing carrier date (2), missing customer date (8)."],
            ["TS-04", "Keep canceled orders that already have carrier (75) or customer (6) timestamps. That is a valid cancel-after-progress path."],
        ],
        [22, 156],
    )

    pdf.section_title("6", "Timestamp sequence anomalies")
    pdf.add_table(
        ["Anomaly", "Count", "Delivered", "Shipped"],
        [
            ["Carrier date before approval", "1,359", "1,350", "9"],
            ["Customer delivery before carrier", "23", "23", "0"],
            ["Distinct affected orders", "1,382", "-", "-"],
            ["Overlap of the two anomalies", "0", "-", "-"],
        ],
        [70, 36, 36, 36],
    )
    pdf.body(
        "Delivery performance on delivered orders: 88,644 early, 1,292 on time, 6,534 late. "
        "Average actual versus estimated delivery difference is -11.88 days (delivered earlier than estimate on average). "
        "Eight delivered rows have no actual delivery date; these are the same eight rows covered by TS-03."
    )
    pdf.add_table(
        ["ID", "Rule"],
        [
            ["TS-05", "Preserve original source timestamps. Do not swap, clamp, or rewrite out-of-order dates."],
            ["TS-06", "Add quality flags: flag_carrier_before_approval and flag_delivery_before_carrier."],
            ["TS-07", "Exclude flagged invalid sequences from chronological and SLA metrics. Keep the orders in Silver tables."],
            ["TS-08", "Do not recode order_status. Delivered rows with no customer delivery date stay delivered in the source field and are flagged, not rewritten."],
        ],
        [22, 156],
    )

    pdf.section_title("7", "Product categories and translation")
    pdf.body(
        "32,951 products; 610 NULL product_category_name (1.85%); 73 distinct non-null categories; "
        "71 match product_category_name_translation; 2 do not match."
    )
    pdf.add_table(
        ["product_category_name", "Product rows", "Approved English fallback"],
        [
            ["portateis_cozinha_e_preparadores_de_alimentos", "10", "portable_kitchen_food_preparators"],
            ["pc_gamer", "3", "pc_gamer"],
        ],
        [90, 28, 60],
    )
    pdf.add_table(
        ["ID", "Rule"],
        [
            ["CAT-01", "Left-join products to category translation. Never drop unmatched or NULL-category products."],
            ["CAT-02", "NULL category stays NULL in the source column. Set English name to unknown, or NULL plus flag_missing_category. Do not guess a category."],
            ["CAT-03", "Apply the two-row fallback map above. Add category_translation_status: matched / unmatched_fallback / missing_category."],
            ["CAT-04", "Keep Portuguese source names. Do not overwrite product_category_name. English lives in a separate column."],
        ],
        [22, 156],
    )

    pdf.section_title("8", "Missing values other than timestamps")
    pdf.add_table(
        ["Dataset", "Column", "Missing", "%", "Silver rule"],
        [
            ["Reviews", "review_comment_title", "87,656", "88.34%", "Keep NULL. Optional text."],
            ["Reviews", "review_comment_message", "58,247", "58.70%", "Keep NULL. Optional text."],
            ["Products", "product_category_name", "610", "1.85%", "Keep. Flag. See CAT-02."],
            ["Products", "product_name_lenght", "610", "1.85%", "Keep NULL. Same rows as missing category."],
            ["Products", "product_description_lenght", "610", "1.85%", "Keep NULL."],
            ["Products", "product_photos_qty", "610", "1.85%", "Keep NULL."],
            ["Products", "dimensions / weight", "2 each", "0.01%", "Keep NULL. Optional physical-attribute flag."],
            ["Orders", "order_approved_at", "160", "0.16%", "See timestamp rules."],
            ["Orders", "order_delivered_carrier_date", "1,783", "1.79%", "See timestamp rules."],
            ["Orders", "order_delivered_customer_date", "2,965", "2.98%", "See timestamp rules."],
        ],
        [28, 52, 28, 22, 48],
    )
    pdf.add_table(
        ["ID", "Rule"],
        [
            ["NULL-01", "Do not fill missing review comments with empty strings, placeholders, or generated text at Silver."],
            ["NULL-02", "Do not fill missing product attributes from averages or similar products."],
        ],
        [22, 156],
    )

    pdf.section_title("9", "Categorical and numeric values")
    pdf.add_table(
        ["ID", "Rule"],
        [
            ["VAL-01", "Keep all eight observed order statuses: delivered, shipped, canceled, unavailable, invoiced, processing, created, approved."],
            ["VAL-02", "Keep all five payment types. Keep not_defined (3 rows) as not_defined. Do not map it to another method."],
            ["VAL-03", "Review scores are 1 to 5. No clipping or recoding."],
            ["VAL-04", "Price range 0.85 to 6,735.00. No negatives. Keep as-is."],
            ["VAL-05", "Freight range 0 to 409.68. Zero freight is allowed. No negatives."],
            ["VAL-06", "Payment value range 0 to 13,664.08. Zero payment is allowed. No negatives."],
            ["VAL-07", "Do not winsorize, cap, or drop high-value orders or items as outliers."],
        ],
        [22, 156],
    )

    pdf.section_title("10", "Column naming in Silver")
    pdf.add_table(
        ["ID", "Rule"],
        [
            ["NAM-01", "Bronze keeps source spelling, including product_name_lenght and product_description_lenght."],
            ["NAM-02", "Silver renames those two columns to product_name_length and product_description_length. Document the mapping in the Silver notebook."],
            ["NAM-03", "CSV parser must handle quoted commas and embedded newlines in review comments."],
        ],
        [22, 156],
    )

    pdf.section_title("11", "Quality flags to create in Silver")
    pdf.body("Minimum flags:")
    pdf.add_table(
        ["Flag", "Condition"],
        [
            ["flag_delivered_missing_approved_at", "order_status = delivered and order_approved_at is NULL"],
            ["flag_delivered_missing_carrier_date", "order_status = delivered and order_delivered_carrier_date is NULL"],
            ["flag_delivered_missing_customer_date", "order_status = delivered and order_delivered_customer_date is NULL"],
            ["flag_carrier_before_approval", "both timestamps present and carrier < approved"],
            ["flag_delivery_before_carrier", "both timestamps present and customer delivery < carrier"],
            ["flag_missing_category", "product_category_name is NULL"],
            ["category_translation_status", "matched / unmatched_fallback / missing_category"],
        ],
        [70, 108],
    )
    pdf.body("Optional: flag_missing_product_physical_attrs when any of weight, length, height, or width is NULL.")

    pdf.section_title("12", "Explicit non-actions")
    pdf.body("Silver will not:")
    for item in [
        "Edit or overwrite Bronze CSVs.",
        "Delete canceled, unavailable, or anomalous orders.",
        "Swap or fabricate timestamps.",
        "Drop the 13 untranslated products or 610 uncategorized products.",
        "Deduplicate geolocation by ZIP prefix.",
        "Deduplicate customers by customer_unique_id.",
        "Replace not_defined payments.",
        "Generate review text.",
        "Create extra Spark pools, dedicated SQL pools, or other billable resources as part of cleaning.",
    ]:
        pdf.bullet(item)

    pdf.section_title("13", "Phase 4 implementation contract")
    pdf.body(
        "After this register, Phase 4 may start in a new notebook or pipeline. Do not rerun Phase 3 to implement cleaning."
    )
    for item in [
        "Read Bronze CSVs with a robust parser and explicit schemas.",
        "Apply only the rules in this document.",
        "Write cleaned datasets to ADLS Silver as Parquet.",
        "Validate row counts. No row is dropped, so Silver grain matches Bronze.",
        "Validate keys, relationships, null handling, and flags.",
        "Register required Spark-created Lake Database tables and prove they are queryable from Synapse Serverless SQL.",
    ]:
        pdf.bullet(item)

    pdf.ln(4)
    pdf.set_fill_color(*NAVY)
    pdf.set_text_color(*WHITE)
    pdf.set_font("Calibri", "B", 10)
    pdf.multi_cell(0, 8, "  End of register. Phase 3 is complete. Phase 4 Silver may proceed from these locked rules.", fill=True)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUTPUT))
    return OUTPUT


if __name__ == "__main__":
    path = build_pdf()
    print(path)
    print(path.stat().st_size)
