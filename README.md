# Russia Investigation — EDA Dashboard

An interactive Exploratory Data Analysis (EDA) dashboard built with **Gradio**, **Pandas**, **Matplotlib**, and **Seaborn** for the *russia-investigation* dataset.

---

## Dataset

- File: `data/russia-investigation.csv` (**do not rename**)
- 194 records, 13 columns, covering 24 investigations across 7 US presidents
- Columns: investigation, investigation-start, investigation-end, investigation-days, name, indictment-days, type, cp-date, cp-days, overturned, pardoned, american, president

---

## Project Structure

```
dashboard_project/
├── data/
│   └── russia-investigation.csv       ← exact file name required
├── notebooks/
│   └── analysis.ipynb                 ← EDA notebook
├── app.py                             ← Main dashboard application
├── charts.py                          ← Chart/visualization functions
├── filters.py                         ← Filter & data processing functions
├── requirements.txt                   ← Python dependencies
└── README.md                          ← This file
```

---

## Installation & Running

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the dashboard (from the project root folder)
python app.py
```

Then open your browser at: **http://localhost:7861**

---

## Features

### 10 Required Chart Types
1. **Pie Chart** — Case type distribution (conviction, guilty-plea, indictment)
2. **Histogram** — Distribution of investigation duration in days
3. **Line Chart** — Average indictment days per investigation (trend)
4. **Bar Chart** — Total charges filed per president
5. **Scatter Plot** — Indictment days vs. conviction/plea days, colored by president
6. **Box Plot** — Investigation days spread by president
7. **Heatmap** — Correlation matrix of all numerical features
8. **Area Chart** — Cumulative charges over record sequence
9. **Count Plot** — Number of charges by era (1970s–2010s)
10. **Violin Plot** — Indictment days distribution by case type

**Bonus:** Bubble Chart — Investigation duration vs indictment days, bubble size = conviction/plea days

### Dashboard Filters
- **Investigation multi-select** with live search
- **President multi-select**
- **Case Type multi-select**
- **Era multi-select**
- **Numerical range sliders** for investigation days
- **American Nationals Only** checkbox
- **Keyword / text search** across all columns
- **Sort by column** with ascending/descending toggle
- **Reset / Clear Filters** button

All filters are connected to all charts — updates are simultaneous.

### KPI Summary Cards
- Total records, unique people, investigations count
- Average investigation days, total pardoned, total overturned

### Additional Tabs
- **Cleaning Report** — detailed before/after cleaning stats
- **Raw Data** — original unmodified dataset view
- **Cleaned Data** — post-processing dataset view
- **Project Documentation** — requirements coverage checklist

---

## Brief Data Insights

- The **Russia** investigation (Mueller probe) accounts for the most recent and largest cluster of charges
- **Donald Trump's** presidency has the most total charges in the filtered dataset
- **Convictions** are the most common case type overall
- Average investigation lasts ~1,730 days (~4.7 years)
- Several Watergate-era convictions were **overturned**, while more recent ones were **pardoned**

---

## Technical Stack

| Tool | Role |
|------|------|
| Python 3.x | Core language |
| Pandas | Data loading, cleaning, filtering |
| NumPy | Numerical operations |
| Matplotlib | Core chart creation |
| Seaborn | Statistical visualizations |
| Gradio | Interactive dashboard frontend |

---

*Course: Exploratory Data Analysis | Instructor: Ali Hassan Sherazi | Submission: 05-June-2026*
