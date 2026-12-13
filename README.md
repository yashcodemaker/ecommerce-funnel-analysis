# E-Commerce Funnel & Cart Abandonment Analysis

A complete end-to-end data analysis project ready to open and run in **VS Code**.

## Folder Structure
- `data/ecommerce_events.csv` — E-commerce session event logs (`product_view`, `add_to_cart`, `checkout_start`, `purchase`)
- `sql/funnel_queries.sql` — Clean SQL queries using CTEs for funnel conversion and drop-off analysis
- `run_analysis.py` — Python script that cleans data, loads SQLite, runs SQL queries, exports summary CSVs, and saves charts
- `outputs/` — Generated charts (`.png`), SQLite database (`ecommerce.db`), and Power BI/Tableau ready CSVs

## How to Run in VS Code
1. Unzip this folder and open `ecommerce_funnel_analysis` in **VS Code** (`File > Open Folder`).
2. Open the VS Code Terminal (`Ctrl + ~`) and install packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Open `run_analysis.py` and click the **Run Python File (▶)** button at the top right (or run `python run_analysis.py` in the terminal).
4. View your results in the terminal and check the `outputs/` folder for generated charts and summary CSVs.
