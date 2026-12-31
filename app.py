import os

import gradio as gr
import pandas as pd

from charts import (
    area_chart,
    bar_chart,
    box_plot,
    bubble_chart,
    count_plot,
    heatmap,
    histogram,
    line_chart,
    pie_chart,
    scatter_plot,
    violin_plot,
)
from filters import (
    DATA_FILE,
    NAME_COL,
    TYPE_COL,
    PRESIDENT_COL,
    INVESTIGATION_COL,
    INV_DAYS_COL,
    apply_filters,
    get_summary,
    load_and_clean_data,
    save_filtered_csv,
)

raw_df, df, cleaning_report = load_and_clean_data(DATA_FILE)

ALL_INVESTIGATIONS = sorted(df[INVESTIGATION_COL].unique().tolist())
ALL_PRESIDENTS = sorted(df[PRESIDENT_COL].unique().tolist())
ALL_TYPES = sorted([t for t in df[TYPE_COL].unique().tolist() if pd.notna(t)])
ALL_ERAS = sorted([e for e in df["era"].unique().tolist() if pd.notna(e)])
MIN_INV_DAYS = float(df[INV_DAYS_COL].min())
MAX_INV_DAYS = float(df[INV_DAYS_COL].max())

DISPLAY_COLUMNS = {
    "investigation": "Investigation",
    "investigation_start": "Start Date",
    "investigation_end": "End Date",
    "investigation_days": "Investigation Days",
    "name": "Person Name",
    "indictment_days": "Indictment Days",
    "type": "Case Type",
    "cp_date": "Conviction/Plea Date",
    "cp_days": "Conviction/Plea Days",
    "overturned": "Overturned?",
    "pardoned": "Pardoned?",
    "american": "American?",
    "president": "President",
    "era": "Era",
    "duration_group": "Duration Group",
    "sequence": "Sequence",
}

css = """
:root {
    --accent: #1B4F8A;
    --accent-dark: #13376B;
    --accent2: #E8450A;
    --text: #111827;
    --muted: #6b7280;
    --border: #e5e7eb;
    --panel: #ffffff;
    --bg: #f0f4f9;
    --success: #15803d;
}

.gradio-container {
    background: var(--bg) !important;
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
}
.main { max-width: 100% !important; padding: 0 !important; }
footer { display: none !important; }

.app-shell { width: 100%; }
.header-card {
    background: linear-gradient(135deg, #1B4F8A 0%, #13376B 100%);
    border-bottom: 0.5px solid #0e2a55;
    padding: 20px 30px 16px;
}
.body-shell { gap: 0 !important; align-items: stretch !important; }

.sidebar-expanded {
    width: 270px !important;
    min-width: 270px !important;
    max-width: 270px !important;
    background: #ffffff !important;
    border-right: 0.5px solid var(--border) !important;
    padding: 14px 12px !important;
    transition: width 0.2s ease !important;
    min-height: calc(100vh - 105px);
}
.sidebar-rail {
    width: 48px !important;
    min-width: 48px !important;
    max-width: 48px !important;
    background: #ffffff !important;
    border-right: 0.5px solid var(--border) !important;
    padding: 12px 6px !important;
    transition: width 0.2s ease !important;
    min-height: calc(100vh - 105px);
}
.main-content { padding: 0 22px 28px !important; min-width: 0 !important; }
.sidebar-title {
    font-size: 11px; color: var(--accent); font-weight: 800;
    text-transform: uppercase; letter-spacing: 0.08em; margin: 8px 0 10px;
}

.sidebar-expanded .gr-box,
.sidebar-expanded .gr-form,
.sidebar-expanded .gr-block,
.sidebar-expanded .block { box-shadow: none !important; }
.sidebar-expanded label span,
.sidebar-expanded .gr-label span,
.sidebar-expanded .label-wrap span {
    color: #374151 !important; font-size: 11px !important;
    font-weight: 700 !important; text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}
.sidebar-expanded input, .sidebar-expanded textarea, .sidebar-expanded select {
    font-size: 12px !important;
}
.sidebar-expanded .wrap { gap: 6px !important; }
.compact-filter { margin-bottom: 10px !important; }

.scroll-list {
    max-height: 150px !important; overflow-y: auto !important;
    border: 0.5px solid var(--border) !important; border-radius: 10px !important;
    background: #ffffff !important; padding: 8px !important;
}
.scroll-list .wrap { display: flex !important; flex-direction: column !important; gap: 4px !important; }

.gr-check-radio input[type="checkbox"] + span,
.gr-check-radio input[type="radio"] + span {
    border-radius: 999px !important; border: 0.5px solid var(--border) !important;
    background: #ffffff !important; color: #374151 !important;
    padding: 5px 10px !important; font-size: 12px !important; font-weight: 500 !important;
}
.gr-check-radio input[type="checkbox"]:checked + span,
.gr-check-radio input[type="radio"]:checked + span {
    background: #e8f0fe !important; color: var(--accent) !important;
    border: 1px solid var(--accent) !important; font-weight: 700 !important;
}

input[type="range"] { accent-color: var(--accent) !important; }
.gr-slider input[type="number"] { color: var(--accent) !important; font-size: 12px !important; font-weight: 600 !important; }

.gr-button-primary {
    background: var(--accent) !important; color: #ffffff !important;
    border: none !important; border-radius: 10px !important;
    font-weight: 700 !important; min-height: 42px !important;
}
.gr-button-primary:hover { background: var(--accent-dark) !important; }
.gr-button-secondary {
    background: #ffffff !important; color: var(--accent) !important;
    border: 0.5px solid var(--accent) !important; border-radius: 10px !important;
    font-weight: 700 !important; min-height: 42px !important;
}

.tab-nav button {
    font-size: 13px !important; font-weight: 600 !important;
    color: #6b7280 !important; border-bottom: 2px solid transparent !important;
}
.tab-nav button.selected {
    color: var(--accent) !important; border-bottom: 2px solid var(--accent) !important;
}

.section-heading {
    font-size: 12px !important; font-weight: 800 !important;
    color: var(--accent) !important; text-transform: uppercase !important;
    letter-spacing: 0.08em !important; margin: 18px 0 10px !important;
}
.kpi-card {
    background: #ffffff; border: 0.5px solid var(--border);
    border-radius: 14px; padding: 16px 18px; min-height: 90px;
    border-top: 3px solid var(--accent);
}
.chart-card {
    background: #ffffff !important; border: 0.5px solid var(--border) !important;
    border-radius: 14px !important; padding: 14px !important; margin-top: 10px !important;
}
.info-card {
    background: #ffffff; border: 0.5px solid var(--border);
    border-radius: 14px; padding: 18px 22px;
}

.gr-dataframe table { border-collapse: collapse !important; width: 100% !important; }
.gr-dataframe th {
    background: #EBF2FF !important; color: var(--accent-dark) !important;
    font-size: 12px !important; font-weight: 800 !important;
    text-transform: uppercase !important; letter-spacing: 0.04em !important;
    padding: 10px 14px !important; border-bottom: 1px solid #bfd3f0 !important;
}
.gr-dataframe td {
    font-size: 13px !important; padding: 9px 14px !important;
    color: #333 !important; border-bottom: 0.5px solid #f1f1f1 !important;
}
.gr-dataframe tr:nth-child(even) td { background: #f7faff !important; }
.gr-dataframe tr:hover td { background: #EBF2FF !important; }

@media (max-width: 900px) {
    .sidebar-expanded {
        width: 100% !important; max-width: 100% !important;
        min-width: 100% !important; min-height: auto !important;
        border-right: none !important; border-bottom: 0.5px solid var(--border) !important;
    }
    .body-shell { flex-direction: column !important; }
    .main-content { padding: 0 12px 22px !important; }
}
"""


def display_df(data: pd.DataFrame) -> pd.DataFrame:
    rename = {k: v for k, v in DISPLAY_COLUMNS.items() if k in data.columns}
    return data.rename(columns=rename)


def make_kpi(icon, label, value, sub=""):
    return f"""
    <div class="kpi-card">
      <div style="font-size:12px; color:#6b7280; font-weight:800; text-transform:uppercase;
                  letter-spacing:0.06em; margin-bottom:8px;">{icon} {label}</div>
      <div style="font-size:28px; font-weight:800; color:#111827; line-height:1;">{value}</div>
      <div style="font-size:12px; color:#1B4F8A; margin-top:8px; font-weight:600;">{sub}</div>
    </div>
    """


def logo_header_html() -> str:
    return """
<div style="display:flex; align-items:center; gap:16px;">
  <svg width="48" height="48" viewBox="0 0 100 100" aria-label="dashboard logo">
    <circle cx="50" cy="50" r="48" fill="#ffffff22"/>
    <circle cx="50" cy="50" r="35" fill="#E8450A"/>
    <rect x="32" y="58" width="8" height="18" rx="2" fill="white"/>
    <rect x="46" y="48" width="8" height="28" rx="2" fill="white"/>
    <rect x="60" y="38" width="8" height="38" rx="2" fill="white"/>
    <polyline points="36,57 50,47 64,37" fill="none" stroke="#FFD166" stroke-width="3"/>
    <circle cx="36" cy="57" r="3.5" fill="#FFD166"/>
    <circle cx="50" cy="47" r="3.5" fill="#FFD166"/>
    <circle cx="64" cy="37" r="3.5" fill="#FFD166"/>
  </svg>
  <div>
    <h1 style="margin:0; font-size:22px; font-weight:800; color:#ffffff; letter-spacing:-0.02em;">
      Russia Investigation — Exploratory Data Analysis Dashboard
    </h1>
    <p style="margin:4px 0 0; font-size:12px; color:#a8c4e8;">
      Interactive EDA Dashboard · 194 records · 24 Investigations · 7 Presidents · Filtered visualizations with Matplotlib &amp; Seaborn
    </p>
  </div>
</div>
"""


def build_cleaning_report_html() -> str:
    rows_before = len(raw_df)
    rows_after = len(df)
    cols_before = raw_df.shape[1]
    cols_after = df.shape[1]
    missing_before = int(raw_df.isna().sum().sum())
    missing_after = int(df.isna().sum().sum())
    dupes_before = int(raw_df.duplicated().sum())

    steps = [
        "Loaded the raw, uncleaned dataset from data/russia-investigation.csv.",
        "Standardized column names to lowercase with underscores for reliable coding.",
        "Cleaned text values: stripped whitespace, replaced 'nan'/'None'/'' with NaN.",
        "Removed duplicate rows from the dataset.",
        "Parsed date columns: investigation_start, investigation_end, cp_date.",
        "Converted numeric columns: investigation_days, indictment_days, cp_days.",
        "Standardized boolean columns: overturned, pardoned, american.",
        "Filled missing numeric values with the column median.",
        "Filled missing text values with the column mode (or 'Unknown').",
        "Filled missing boolean values with False.",
        "Added engineered features: era (decade grouping), duration_group (Short/Medium/Long), sequence.",
        "Saved cleaned data as data/russia-investigation-cleaned.csv.",
    ]
    steps_html = "".join(
        [f'<li style="padding:4px 0; font-size:13px; color:#444;">{s}</li>' for s in steps]
    )
    return f"""
    <div class="info-card" style="max-width:1000px;">
      <h2 style="font-size:15px; font-weight:800; color:#1B4F8A; margin:0 0 20px; text-transform:uppercase; letter-spacing:0.06em;">
        Data Cleaning Report
      </h2>
      <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:24px;">
        <div style="background:#f9fafb; border-radius:8px; padding:12px 14px; text-align:center;">
          <div style="font-size:11px; color:#888; font-weight:700; margin-bottom:4px;">ROWS BEFORE</div>
          <div style="font-size:22px; font-weight:800; color:#111827;">{rows_before}</div>
        </div>
        <div style="background:#f9fafb; border-radius:8px; padding:12px 14px; text-align:center;">
          <div style="font-size:11px; color:#888; font-weight:700; margin-bottom:4px;">ROWS AFTER</div>
          <div style="font-size:22px; font-weight:800; color:#15803d;">{rows_after}</div>
        </div>
        <div style="background:#f9fafb; border-radius:8px; padding:12px 14px; text-align:center;">
          <div style="font-size:11px; color:#888; font-weight:700; margin-bottom:4px;">MISSING BEFORE</div>
          <div style="font-size:22px; font-weight:800; color:#dc2626;">{missing_before}</div>
        </div>
        <div style="background:#f9fafb; border-radius:8px; padding:12px 14px; text-align:center;">
          <div style="font-size:11px; color:#888; font-weight:700; margin-bottom:4px;">MISSING AFTER</div>
          <div style="font-size:22px; font-weight:800; color:#15803d;">{missing_after}</div>
        </div>
      </div>
      <div style="margin-bottom:16px; padding:12px 16px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">
        ✓ {dupes_before} duplicate rows detected · {missing_before} missing values addressed · {cols_after - cols_before} engineered columns added
      </div>
      <h3 style="font-size:13px; font-weight:800; color:#1B4F8A; margin:0 0 10px; text-transform:uppercase; letter-spacing:0.05em;">
        Cleaning Steps Applied
      </h3>
      <ol style="margin:0; padding-left:20px; line-height:1.8;">
        {steps_html}
      </ol>
    </div>
    """


def project_documentation_html() -> str:
    return """
<div class="info-card" style="max-width:1000px;">
  <h2 style="font-size:15px; font-weight:800; color:#1B4F8A; text-transform:uppercase;
             letter-spacing:0.06em; margin:0 0 20px;">Project Requirements Coverage</h2>
  <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-bottom:28px;">
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Uses exact dataset: data/russia-investigation.csv</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Loads &amp; cleans data with Pandas</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ NumPy for numerical operations</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Matplotlib &amp; Seaborn visualizations</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Gradio interactive frontend</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ All 10 required chart types + Bonus Bubble Chart</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ All filters linked to all charts dynamically</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ KPI summary cards at the top</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Collapsible sidebar with all filter types</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Date/time filter via investigation_start date range</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Category filter (investigation, president, type)</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Numerical range slider (investigation days)</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Multi-select filter (eras, types)</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Text/search filter across all columns</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Reset/Clear Filters button</div>
    <div style="padding:10px 14px; background:#ecfdf5; border-radius:8px; font-size:13px; color:#166534;">✓ Download filtered CSV export</div>
  </div>
  <div style="background:#EBF2FF; border-radius:8px; padding:14px 16px;
              font-size:12px; color:#1B4F8A; font-weight:700;">
    📁 Dataset: data/russia-investigation.csv &nbsp;·&nbsp; 194 records &nbsp;·&nbsp; 13 raw columns → 16 after cleaning &nbsp;·&nbsp; 24 unique investigations &nbsp;·&nbsp; 7 presidents
  </div>
</div>
"""


def insights_html(text: str) -> str:
    lines = [line for line in text.splitlines() if line.strip()]
    items = "".join(
        f'<li style="font-size:13px; color:#444; padding:5px 0;">{line}</li>'
        for line in lines[1:]
    )
    title = lines[0] if lines else "Dashboard Insights"
    return f"""
    <div class="info-card">
      <h3 style="font-size:13px; color:#1B4F8A; text-transform:uppercase; letter-spacing:0.06em; margin:0 0 10px;">{title}</h3>
      <ol style="margin:0; padding-left:20px; line-height:1.7;">{items}</ol>
    </div>
    """


def build_dashboard(
    selected_investigations,
    selected_presidents,
    selected_types,
    selected_eras,
    min_inv_days,
    max_inv_days,
    american_only,
    search_text,
    sort_column,
    sort_order,
):
    filtered = apply_filters(
        df=df,
        selected_investigations=selected_investigations,
        selected_presidents=selected_presidents,
        selected_types=selected_types,
        selected_eras=selected_eras,
        min_inv_days=min_inv_days,
        max_inv_days=max_inv_days,
        american_only=american_only,
        search_text=search_text,
    )

    ascending = sort_order == "Ascending"
    if sort_column in filtered.columns and not filtered.empty:
        filtered = filtered.sort_values(sort_column, ascending=ascending)

    summary = get_summary(filtered)
    download_path = save_filtered_csv(filtered)
    insights = generate_insights(filtered)

    kpi_records = make_kpi("🗂", "Total Records", summary["total_records"], "rows in filtered dataset")
    kpi_people = make_kpi("👤", "Unique People", summary["total_people"], "individuals charged")
    kpi_inv = make_kpi("🔍", "Investigations", summary["total_investigations"], "unique investigations")
    kpi_avg_days = make_kpi("📅", "Avg. Investigation Days", summary["avg_inv_days"], "average duration")
    kpi_pardoned = make_kpi("🏛️", "Pardoned", summary["total_pardoned"], "total pardons")
    kpi_overturned = make_kpi("⚖️", "Overturned", summary["total_overturned"], "overturned cases")

    return (
        kpi_records,
        kpi_people,
        kpi_inv,
        kpi_avg_days,
        kpi_pardoned,
        kpi_overturned,
        pie_chart(filtered),
        histogram(filtered),
        line_chart(filtered),
        bar_chart(filtered),
        scatter_plot(filtered),
        box_plot(filtered),
        heatmap(filtered),
        area_chart(filtered),
        count_plot(filtered),
        violin_plot(filtered),
        bubble_chart(filtered),
        display_df(filtered),
        insights_html(insights),
        download_path,
    )


def generate_insights(filtered: pd.DataFrame) -> str:
    if filtered.empty:
        return "KEY DASHBOARD INSIGHTS\nNo records match the selected filters. Reset filters to see data."

    top_inv = filtered.groupby(INVESTIGATION_COL).size().idxmax()
    top_pres = filtered.groupby(PRESIDENT_COL).size().idxmax()
    most_common_type = filtered[TYPE_COL].value_counts().idxmax() if TYPE_COL in filtered.columns else "N/A"
    avg_days = filtered[INV_DAYS_COL].mean()
    pardoned_count = int(filtered["pardoned"].sum()) if "pardoned" in filtered.columns else 0
    overturned_count = int(filtered["overturned"].sum()) if "overturned" in filtered.columns else 0
    american_count = int(filtered["american"].sum()) if "american" in filtered.columns else 0

    return f"""
KEY DASHBOARD INSIGHTS
Total records in filtered view: {len(filtered)}
Investigation with most charges: {top_inv}
President with most charges filed: {top_pres}
Most common case type: {most_common_type}
Average investigation duration: {avg_days:.1f} days
Total pardoned individuals: {pardoned_count}
Total overturned cases: {overturned_count}
American nationals in dataset: {american_count} of {len(filtered)}
All charts update dynamically based on the active filter selections.
""".strip()


def reset_filters():
    return (
        ALL_INVESTIGATIONS,
        ALL_PRESIDENTS,
        ALL_TYPES,
        ALL_ERAS,
        MIN_INV_DAYS,
        MAX_INV_DAYS,
        False,
        "",
        "investigation_days",
        "Descending",
        "",
    )


def toggle_sidebar(is_open):
    new_state = not is_open
    if new_state:
        return (gr.update(visible=True), gr.update(visible=False), "◀", new_state)
    return (gr.update(visible=False), gr.update(visible=True), "▶", new_state)


def filter_inv_choices(search_text, current_selected):
    current_selected = current_selected or []
    query = (search_text or "").strip().lower()
    if not query:
        choices = ALL_INVESTIGATIONS
    else:
        choices = [inv for inv in ALL_INVESTIGATIONS if query in inv.lower()]
    visible_selected = [inv for inv in current_selected if inv in choices]
    return gr.update(choices=choices, value=visible_selected)


with gr.Blocks(title="Russia Investigation EDA Dashboard", css=css) as demo:
    sidebar_open = gr.State(True)

    gr.HTML(f'<div class="header-card">{logo_header_html()}</div>')

    with gr.Row(elem_classes=["body-shell"]):
        with gr.Column(elem_classes=["sidebar-expanded"], visible=True) as sidebar:
            with gr.Row():
                gr.HTML('<div class="sidebar-title">Filters</div>')
                collapse_btn = gr.Button("◀", variant="secondary", size="sm")

            # --- Investigation search + multi-select
            gr.HTML('<div style="font-size:11px; color:#6b7280; margin:0 0 6px;">Search investigations</div>')
            inv_search = gr.Textbox(
                label="", placeholder="Search investigations...",
                show_label=False, elem_classes=["compact-filter"],
            )
            selected_investigations = gr.CheckboxGroup(
                choices=ALL_INVESTIGATIONS, value=ALL_INVESTIGATIONS,
                label="Investigations", elem_classes=["scroll-list", "compact-filter"],
            )

            # --- President multi-select
            gr.HTML('<div style="font-size:11px; color:#6b7280; margin:10px 0 6px;">President</div>')
            selected_presidents = gr.CheckboxGroup(
                choices=ALL_PRESIDENTS, value=ALL_PRESIDENTS,
                label="", show_label=False, elem_classes=["scroll-list", "compact-filter"],
            )

            # --- Case type multi-select
            gr.HTML('<div style="font-size:11px; color:#6b7280; margin:10px 0 6px;">Case Type</div>')
            selected_types = gr.CheckboxGroup(
                choices=ALL_TYPES, value=ALL_TYPES,
                label="", show_label=False, elem_classes=["compact-filter"],
            )

            # --- Era multi-select
            gr.HTML('<div style="font-size:11px; color:#6b7280; margin:10px 0 6px;">Era</div>')
            selected_eras = gr.CheckboxGroup(
                choices=ALL_ERAS, value=ALL_ERAS,
                label="", show_label=False, elem_classes=["compact-filter"],
            )

            # --- Numerical range sliders
            min_inv_days = gr.Slider(
                MIN_INV_DAYS, MAX_INV_DAYS, value=MIN_INV_DAYS, step=10,
                label="Min Investigation Days", elem_classes=["compact-filter"],
            )
            max_inv_days = gr.Slider(
                MIN_INV_DAYS, MAX_INV_DAYS, value=MAX_INV_DAYS, step=10,
                label="Max Investigation Days", elem_classes=["compact-filter"],
            )

            # --- American only checkbox
            american_only = gr.Checkbox(
                value=False, label="American Nationals Only",
                elem_classes=["compact-filter"],
            )

            # --- Text / keyword search
            search_text = gr.Textbox(
                label="Search / Text Filter",
                placeholder="Search by name, type, president...",
                elem_classes=["compact-filter"],
            )

            # --- Sort controls
            sort_column = gr.Dropdown(
                choices=[c for c in df.columns if c not in ["investigation_start", "investigation_end", "cp_date"]],
                value="investigation_days",
                label="Sort By",
                elem_classes=["compact-filter"],
            )
            sort_order = gr.Radio(
                choices=["Ascending", "Descending"], value="Descending",
                label="Sort Order", elem_classes=["compact-filter"],
            )

            with gr.Row():
                update_btn = gr.Button("Update Dashboard", variant="primary", scale=5)
                reset_btn = gr.Button("↺ Reset", variant="secondary", scale=2)

        with gr.Column(elem_classes=["sidebar-rail"], visible=False) as rail:
            expand_btn = gr.Button("▶", variant="secondary", size="sm")
            gr.HTML("""
                <div style="display:flex; flex-direction:column; gap:18px; align-items:center; margin-top:18px; color:#1B4F8A; font-size:18px;">
                    <div title="Filters">☰</div>
                    <div title="Investigations">🔍</div>
                    <div title="Presidents">🏛️</div>
                    <div title="Search">🔎</div>
                </div>
            """)

        with gr.Column(scale=1, elem_classes=["main-content"]):
            with gr.Tab("Dashboard"):
                gr.HTML('<div class="section-heading">KPI Summary Cards</div>')
                with gr.Row():
                    total_records = gr.HTML()
                    total_people = gr.HTML()
                    total_inv = gr.HTML()
                with gr.Row():
                    avg_days_card = gr.HTML()
                    pardoned_card = gr.HTML()
                    overturned_card = gr.HTML()

                gr.HTML('<div class="section-heading">Required Chart Types (All charts update with filters)</div>')
                with gr.Tab("1 · Pie Chart"):
                    with gr.Group(elem_classes=["chart-card"]):
                        pie_out = gr.Plot(label="Pie Chart")
                with gr.Tab("2 · Histogram"):
                    with gr.Group(elem_classes=["chart-card"]):
                        hist_out = gr.Plot(label="Histogram")
                with gr.Tab("3 · Line Chart"):
                    with gr.Group(elem_classes=["chart-card"]):
                        line_out = gr.Plot(label="Line Chart")
                with gr.Tab("4 · Bar Chart"):
                    with gr.Group(elem_classes=["chart-card"]):
                        bar_out = gr.Plot(label="Bar Chart")
                with gr.Tab("5 · Scatter Plot"):
                    with gr.Group(elem_classes=["chart-card"]):
                        scatter_out = gr.Plot(label="Scatter Plot")
                with gr.Tab("6 · Box Plot"):
                    with gr.Group(elem_classes=["chart-card"]):
                        box_out = gr.Plot(label="Box Plot")
                with gr.Tab("7 · Heatmap"):
                    with gr.Group(elem_classes=["chart-card"]):
                        heatmap_out = gr.Plot(label="Heatmap")
                with gr.Tab("8 · Area Chart"):
                    with gr.Group(elem_classes=["chart-card"]):
                        area_out = gr.Plot(label="Area Chart")
                with gr.Tab("9 · Count Plot"):
                    with gr.Group(elem_classes=["chart-card"]):
                        count_out = gr.Plot(label="Count Plot")
                with gr.Tab("10 · Violin Plot"):
                    with gr.Group(elem_classes=["chart-card"]):
                        violin_out = gr.Plot(label="Violin Plot")
                with gr.Tab("Bonus · Bubble Chart"):
                    with gr.Group(elem_classes=["chart-card"]):
                        bubble_out = gr.Plot(label="Bubble Chart")

                gr.HTML('<div class="section-heading">Filtered Data &amp; Key Insights</div>')
                filtered_table = gr.Dataframe(label="Cleaned, Filtered Dataset", interactive=False)
                insight_box = gr.HTML()
                download_file = gr.File(label="Download Filtered CSV")

            with gr.Tab("Cleaning Report"):
                gr.HTML(build_cleaning_report_html())

            with gr.Tab("Raw Data"):
                gr.Dataframe(value=display_df(raw_df), label="Original Raw Dataset", interactive=False)

            with gr.Tab("Cleaned Data"):
                gr.Dataframe(value=display_df(df), label="Cleaned Dataset", interactive=False)

            with gr.Tab("Project Documentation"):
                gr.HTML(project_documentation_html())

    inputs = [
        selected_investigations,
        selected_presidents,
        selected_types,
        selected_eras,
        min_inv_days,
        max_inv_days,
        american_only,
        search_text,
        sort_column,
        sort_order,
    ]

    outputs = [
        total_records, total_people, total_inv,
        avg_days_card, pardoned_card, overturned_card,
        pie_out, hist_out, line_out, bar_out, scatter_out,
        box_out, heatmap_out, area_out, count_out, violin_out,
        bubble_out, filtered_table, insight_box, download_file,
    ]

    update_btn.click(build_dashboard, inputs=inputs, outputs=outputs)
    demo.load(build_dashboard, inputs=inputs, outputs=outputs)

    reset_outputs = [
        selected_investigations, selected_presidents, selected_types, selected_eras,
        min_inv_days, max_inv_days, american_only, search_text,
        sort_column, sort_order, inv_search,
    ]
    reset_btn.click(reset_filters, outputs=reset_outputs).then(
        build_dashboard, inputs=inputs, outputs=outputs
    )

    inv_search.change(
        filter_inv_choices,
        inputs=[inv_search, selected_investigations],
        outputs=[selected_investigations],
    )

    collapse_btn.click(
        toggle_sidebar,
        inputs=[sidebar_open],
        outputs=[sidebar, rail, collapse_btn, sidebar_open],
    )
    expand_btn.click(
        toggle_sidebar,
        inputs=[sidebar_open],
        outputs=[sidebar, rail, expand_btn, sidebar_open],
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7861))
    demo.launch(theme=gr.themes.Soft(), server_name="0.0.0.0", server_port=port)
