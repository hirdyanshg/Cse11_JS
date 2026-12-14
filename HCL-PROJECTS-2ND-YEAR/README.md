# IT Help-Desk Ticket Analysis

An end-to-end data analytics pipeline diagnosing internal IT support delays, SLA breach hotspots, and escalation bottlenecks across a 1,200-employee organization.

## Folder Structure
- `data/raw/` & `data/clean/`: Synthetic datasets and `data_quality_log.csv`
- `src/`: Python scripts for data generation, cleaning, SQLite loading, and chart generation
- `sql/`: Star-schema DDL (`schema.sql`) and 7 analytical queries (`queries.sql`)
- `tests/`: Automated pipeline validation (`test_pipeline.py`)
- `reports/`: KPIs (`kpis.json`), SQL CSV outputs, PNG charts, and dashboard screenshots

## How to Run
```bash
git clone [https://github.com/hirdyanshg/HCL-PROJECTS-2ND-YEAR.git](https://github.com/hirdyanshg/HCL-PROJECTS-2ND-YEAR.git)
cd HCL-PROJECT-
pip install pandas numpy matplotlib
python src/generate_raw_data.py
python src/clean_data.py
python src/run_sql_pipeline.py
python src/analyze_and_plot.py
python tests/test_pipeline.py

