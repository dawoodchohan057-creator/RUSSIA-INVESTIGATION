import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
import seaborn as sns

TYPE_COL = "type"
PRESIDENT_COL = "president"
INVESTIGATION_COL = "investigation"
INV_DAYS_COL = "investigation_days"
IND_DAYS_COL = "indictment_days"
CP_DAYS_COL = "cp_days"
NAME_COL = "name"

PALETTE = ["#1B4F8A", "#E8450A", "#2E9E6A", "#F5A623", "#9B59B6", "#E74C3C", "#1ABC9C"]
PRIMARY = "#1B4F8A"
ACCENT = "#E8450A"

sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "figure.facecolor": "white",
    "axes.facecolor": "#FAFAFA",
})


def _empty_fig(title: str):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.text(0.5, 0.5, "No data available for selected filters",
            ha="center", va="center", fontsize=13, color=PRIMARY)
    ax.set_title(title, fontsize=14, fontweight="bold", color="#1A1A2E")
    ax.set_axis_off()
    fig.tight_layout()
    return fig


def _finish(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, fontsize=14, fontweight="bold", color="#1A1A2E", pad=12)
    ax.set_xlabel(xlabel, fontsize=11, color="#333")
    ax.set_ylabel(ylabel, fontsize=11, color="#333")
    ax.grid(True, alpha=0.2)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)


# 1. Pie Chart – conviction type distribution
def pie_chart(df: pd.DataFrame):
    if df.empty or TYPE_COL not in df.columns:
        return _empty_fig("Pie Chart: Case Type Distribution")
    counts = df[TYPE_COL].value_counts().dropna()
    if counts.empty:
        return _empty_fig("Pie Chart: Case Type Distribution")
    fig, ax = plt.subplots(figsize=(8, 6))
    colors = PALETTE[:len(counts)]
    wedges, texts, autotexts = ax.pie(
        counts.values, labels=counts.index, autopct="%1.1f%%",
        startangle=90, colors=colors,
        wedgeprops={"linewidth": 1.5, "edgecolor": "white"},
        textprops={"fontsize": 11},
    )
    for at in autotexts:
        at.set_fontsize(10)
        at.set_fontweight("bold")
    ax.set_title("Pie Chart: Case Type Distribution", fontsize=14, fontweight="bold", color="#1A1A2E")
    fig.tight_layout()
    return fig


# 2. Histogram – investigation duration
def histogram(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("Histogram: Investigation Duration Distribution")
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(df[INV_DAYS_COL].dropna(), bins=20, kde=True, ax=ax, color=PRIMARY, edgecolor="white")
    _finish(ax, "Histogram: Investigation Duration Distribution",
            "Investigation Duration (Days)", "Frequency")
    fig.tight_layout()
    return fig


# 3. Line Chart – average indictment days per investigation
def line_chart(df: pd.DataFrame):
    if df.empty or IND_DAYS_COL not in df.columns:
        return _empty_fig("Line Chart: Avg Indictment Days per Investigation")
    grouped = df.groupby(INVESTIGATION_COL)[IND_DAYS_COL].mean().reset_index()
    grouped = grouped.sort_values(IND_DAYS_COL)
    grouped["seq"] = range(1, len(grouped) + 1)
    fig, ax = plt.subplots(figsize=(12, 5))
    sns.lineplot(data=grouped, x="seq", y=IND_DAYS_COL, marker="o", ax=ax, color=PRIMARY, linewidth=2.5)
    ax.set_xticks(grouped["seq"])
    ax.set_xticklabels(
        [inv.replace("-", "\n") for inv in grouped[INVESTIGATION_COL]],
        fontsize=7, rotation=45, ha="right"
    )
    _finish(ax, "Line Chart: Avg Indictment Days per Investigation",
            "Investigation", "Avg Indictment Days")
    fig.tight_layout()
    return fig


# 4. Bar Chart – charges per president
def bar_chart(df: pd.DataFrame):
    if df.empty or PRESIDENT_COL not in df.columns:
        return _empty_fig("Bar Chart: Total Charges per President")
    counts = df.groupby(PRESIDENT_COL).size().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(counts.index, counts.values, color=PALETTE[:len(counts)], edgecolor="white", linewidth=0.7)
    for bar, val in zip(bars, counts.values):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", fontsize=10, fontweight="bold", color="#333")
    _finish(ax, "Bar Chart: Total Charges per President", "Number of Charges", "President")
    fig.tight_layout()
    return fig


# 5. Scatter Plot – indictment days vs cp_days
def scatter_plot(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("Scatter Plot: Indictment Days vs. Conviction/Plea Days")
    plot_df = df[[IND_DAYS_COL, CP_DAYS_COL, PRESIDENT_COL]].dropna()
    if plot_df.empty:
        return _empty_fig("Scatter Plot: Indictment Days vs. Conviction/Plea Days")
    fig, ax = plt.subplots(figsize=(10, 6))
    presidents = plot_df[PRESIDENT_COL].unique()
    colors = {p: PALETTE[i % len(PALETTE)] for i, p in enumerate(presidents)}
    for pres, grp in plot_df.groupby(PRESIDENT_COL):
        ax.scatter(grp[IND_DAYS_COL], grp[CP_DAYS_COL], label=pres,
                   color=colors[pres], s=80, alpha=0.8, edgecolors="white", linewidth=0.7)
    ax.legend(title="President", fontsize=9, title_fontsize=10, frameon=True)
    _finish(ax, "Scatter Plot: Indictment Days vs. Conviction/Plea Days",
            "Indictment Days", "Conviction/Plea Days")
    fig.tight_layout()
    return fig


# 6. Box Plot – investigation days by president
def box_plot(df: pd.DataFrame):
    if df.empty or PRESIDENT_COL not in df.columns:
        return _empty_fig("Box Plot: Investigation Days by President")
    fig, ax = plt.subplots(figsize=(12, 6))
    order = df.groupby(PRESIDENT_COL)[INV_DAYS_COL].median().sort_values().index.tolist()
    sns.boxplot(data=df, x=PRESIDENT_COL, y=INV_DAYS_COL, ax=ax,
                order=order, palette=PALETTE)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha="right", fontsize=9)
    _finish(ax, "Box Plot: Investigation Days by President",
            "President", "Investigation Duration (Days)")
    fig.tight_layout()
    return fig


# 7. Heatmap – numeric correlation matrix
def heatmap(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("Heatmap: Correlation Matrix")
    numeric = df.select_dtypes(include=["number"])
    # Keep only useful columns
    keep = [c for c in [INV_DAYS_COL, IND_DAYS_COL, CP_DAYS_COL, "sequence"] if c in numeric.columns]
    if len(keep) < 2:
        return _empty_fig("Heatmap: Correlation Matrix")
    corr = numeric[keep].corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm",
                linewidths=0.5, ax=ax, square=True,
                annot_kws={"fontsize": 11, "fontweight": "bold"})
    ax.set_title("Heatmap: Correlation Matrix of Key Numerical Features",
                 fontsize=14, fontweight="bold", color="#1A1A2E", pad=12)
    plt.xticks(rotation=30, ha="right")
    plt.yticks(rotation=0)
    fig.tight_layout()
    return fig


# 8. Area Chart – cumulative charges over sequence
def area_chart(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("Area Chart: Cumulative Charges Over Sequence")
    sorted_df = df.sort_values("sequence").reset_index(drop=True)
    sorted_df["cumulative_charges"] = range(1, len(sorted_df) + 1)
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.fill_between(sorted_df["sequence"], sorted_df["cumulative_charges"],
                    alpha=0.35, color=PRIMARY)
    ax.plot(sorted_df["sequence"], sorted_df["cumulative_charges"],
            linewidth=2.5, color=PRIMARY)
    _finish(ax, "Area Chart: Cumulative Charges Over Record Sequence",
            "Record Sequence", "Cumulative Charge Count")
    fig.tight_layout()
    return fig


# 9. Count Plot – charges by era
def count_plot(df: pd.DataFrame):
    if df.empty or "era" not in df.columns:
        return _empty_fig("Count Plot: Charges by Era")
    fig, ax = plt.subplots(figsize=(9, 5))
    era_order = sorted(df["era"].dropna().unique())
    sns.countplot(data=df, x="era", order=era_order, ax=ax, palette=PALETTE[:len(era_order)])
    for p in ax.patches:
        ax.annotate(str(int(p.get_height())),
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha="center", va="bottom", fontsize=10, fontweight="bold")
    _finish(ax, "Count Plot: Number of Charges by Era", "Era", "Number of Charges")
    fig.tight_layout()
    return fig


# 10. Violin Plot – indictment days by case type
def violin_plot(df: pd.DataFrame):
    if df.empty or TYPE_COL not in df.columns:
        return _empty_fig("Violin Plot: Indictment Days Distribution by Case Type")
    plot_df = df[[TYPE_COL, IND_DAYS_COL]].dropna()
    if plot_df.empty or plot_df[TYPE_COL].nunique() < 2:
        return _empty_fig("Violin Plot: Indictment Days Distribution by Case Type")
    fig, ax = plt.subplots(figsize=(10, 5))
    type_order = plot_df.groupby(TYPE_COL)[IND_DAYS_COL].median().sort_values().index.tolist()
    sns.violinplot(data=plot_df, x=TYPE_COL, y=IND_DAYS_COL, ax=ax,
                   order=type_order, inner="quartile", palette=PALETTE[:len(type_order)])
    _finish(ax, "Violin Plot: Indictment Days Distribution by Case Type",
            "Case Type", "Indictment Days")
    fig.tight_layout()
    return fig


# Bonus. Bubble Chart – investigation duration vs indictment days, sized by cp_days
def bubble_chart(df: pd.DataFrame):
    if df.empty:
        return _empty_fig("Bonus Bubble Chart: Investigation Duration vs Indictment Days")
    plot_df = df[[INV_DAYS_COL, IND_DAYS_COL, CP_DAYS_COL, PRESIDENT_COL]].dropna()
    if plot_df.empty:
        return _empty_fig("Bonus Bubble Chart: Investigation Duration vs Indictment Days")
    sizes = plot_df[CP_DAYS_COL].fillna(plot_df[CP_DAYS_COL].median())
    sizes = 60 + 600 * (sizes - sizes.min()) / (sizes.max() - sizes.min() + 1e-9)
    presidents = plot_df[PRESIDENT_COL].unique()
    colors_map = {p: PALETTE[i % len(PALETTE)] for i, p in enumerate(presidents)}
    fig, ax = plt.subplots(figsize=(10, 6))
    for pres, grp in plot_df.groupby(PRESIDENT_COL):
        idx = grp.index
        ax.scatter(grp[INV_DAYS_COL], grp[IND_DAYS_COL],
                   s=sizes.loc[idx], alpha=0.7,
                   color=colors_map[pres], edgecolors="white",
                   linewidth=0.7, label=pres)
    ax.legend(title="President", fontsize=8, title_fontsize=9, frameon=True)
    _finish(ax, "Bonus Bubble Chart: Investigation Duration vs Indictment Days\n(Bubble size = Conviction/Plea Days)",
            "Investigation Duration (Days)", "Indictment Days")
    fig.tight_layout()
    return fig
