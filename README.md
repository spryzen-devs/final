# Education Fair Aid

Schema-agnostic fairness engine for education aid distribution. Works with any CSV—no fixed column names required.

## Features

- **Universal CSV Reader** – Any CSV, any columns, handles missing values
- **Semantic Mapping** – Infers column meaning (region, aid, population, poverty, etc.)
- **Derived Indicators** – Fills missing columns (e.g. dropout ≈ 1 − literacy)
- **Education Need Score** – Transparent formula: 0.4×poverty + 0.4×dropout + 0.2×literacy_deficit
- **Fairness Measurement** – Need-adjusted aid per student, 0–100 score
- **Left-Out Detection** – Identifies neglected regions
- **Conservative Reallocation** – ≤10% surplus, ≤5% loss per region
- **Disaster Mode** – Reprioritizes crisis-affected areas

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
streamlit run app/main.py
```

Or from the project root:

```bash
python -m streamlit run app/main.py
```

## Sample Data

Use `sample_data.csv` to test the pipeline:

```
district_name,total_funds_2023,student_count,income_index,literacy_pct
North District,450000,12000,0.72,78
...
```

## Tech Stack

- Python 3.10+
- Streamlit, Pandas, NumPy, Scikit-learn
