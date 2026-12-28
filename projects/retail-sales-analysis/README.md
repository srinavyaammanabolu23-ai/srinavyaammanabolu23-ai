# Retail Sales & Profit Analysis | Excel + SQL

**Worked practice project** using 240 synthetic orders across Hyderabad, Bengaluru and Chennai, Sep–Nov 2026. Eight products, two channels. The dataset is fictional and does not describe an actual business. This is an AI-assisted reference for learning and verification; independently reproduce and explain the analysis before presenting it as your own work.

## Business objective
Identify the sales and profit drivers, compare regions, products, channels and discounts, and communicate the results in a dashboard.

![Dashboard overview](outputs/dashboard.svg)

## Files
- `build_workbook.py`: creates the Excel workbook with formula-driven dashboard, transaction calculations, product lookup, summaries, QA and learning guide.
- `outputs/dashboard.svg`: dashboard preview, based on the verified metrics.
- `data/orders.csv`, `data/products.csv`: original synthetic data.
- `data/retail_sales.sqlite`: generated source database with product and order tables.
- `sql/analysis.sql`: executable SQLite analysis, from data checks through KPIs and drill-downs.

## Reproduce the project

Download the project folder, install Python 3, and run these commands from the folder.

```bash
python -m pip install -r requirements.txt
python build_workbook.py
```

The script creates `Retail-Sales-Analysis.xlsx` and `data/retail_sales.sqlite`. Open the workbook in Excel and the SQLite database in DB Browser for SQLite or SQLite CLI, then run `sql/analysis.sql`. Inspect the formulas and compare the results. You can view the dashboard preview above without installing any software.

## Verified findings
| Metric | Result |
|---|---:|
| Orders | 240 |
| Net sales | ₹316,922.25 |
| Gross profit (before other operating expenses) | ₹115,634.25 |
| Profit margin | 36.49% |

- Hyderabad accounts for ₹154,079.15 in net sales (48.62%), with ₹56,086.15 gross profit. It is the largest sales region.
- Net sales grew from ₹95,209.75 in September to ₹121,886.90 in November (28.02%), while November's margin (35.44%) was below October's 38.57%.
- The wireless mouse has the highest net sales (₹76,135.85); sticky notes have a higher profit margin (47.55%) than the mouse (34.14%).
- Orders without a discount have 41.84% gross margin; orders with 20% discounts have 26.81%. This is a descriptive association, not proof of causation. Product mix varies across discount groups.

## Recommendations
Review promotions by product and margin, investigate the October-to-November margin drop, and compare order volumes alongside region and channel revenue. These suggestions illustrate how to turn analysis into questions; they are not real-world business conclusions.

## Validate and explain it yourself
1. Open the original starter workbook and reproduce the first row's product name and category using VLOOKUP. Fill price and cost and calculate the three metrics. Excel is used for formulas and charts; these summaries are formula-driven, not PivotTables.
2. Reproduce the sales/profit totals in Excel with SUM and SQL with JOIN, SUM and GROUP BY. Verify both match.
3. Build a PivotTable of region vs. net sales and profit. Explain why margin is SUM(profit)/SUM(net_sales), not AVERAGE(row_margin).
4. Explain two findings without reading this guide. Keep the synthetic-data caveat and describe your own contribution honestly.

## Interactive web dashboard

The `web/` folder contains the deploy-ready static RetailLens dashboard. It uses the same synthetic transactions and product costs, offers city/month/channel/category filters, interactive KPI and bar-chart summaries, transaction browsing, filtered CSV export, and the complete workbook download. No backend, account data or API keys are needed.

To preview locally, open `web/index.html`. For Vercel, import this repository and set the Root Directory to `projects/retail-sales-analysis/web`, framework preset Other (static), no build command, and output directory `.`. A public deployment URL will be added once deployment is confirmed.

### Analyze your own shop data

Open the web dashboard, choose **Download CSV template**, replace the two example transactions with your own data in Excel, save as CSV UTF-8, and choose **Upload sales CSV**. It supports up to 10,000 rows and 5 MB per file. Required columns are `Order_ID`, `Order_Date` (YYYY-MM-DD), `City`, `Channel`, `Product`, `Category`, `Quantity` (positive whole number), `Unit_Price_INR`, `Unit_Cost_INR`, `Discount_Pct` (0–100). Rows with the same order ID can represent multiple line items; the order KPI counts distinct IDs. Prices and costs support two decimal places in INR. All custom data is processed in memory in the visitor's browser, not transmitted to a backend or persisted. Do not include customer names or contacts. No direct connection to POS or e-commerce systems is implemented; export CSV from the shop first. Filters, charts, insights and filtered CSV exports work for the uploaded dataset. The downloadable Excel workbook is the original synthetic demo; use the filtered CSV export for personal data. Reset to demo at any time.

Verified via automated JavaScript checks: original totals, custom CSV with quoted fields, distinct order count, combined filters, negative gross profit, zero sales, validation error without overwriting prior data, filtered downloads, demo restoration, workbook bytes. Live Vercel verification is separate.

### Optional Google account (configuration pending)
RetailLens remains fully usable as a guest. The optional account module uses Firebase Authentication's Google popup and persistent browser auth state. To activate it, create a dedicated Firebase project, add a Web app, enable Google as a sign-in provider, add the stable public Vercel production hostname to Authentication → Settings → Authorized domains, and place the app's public Firebase Web configuration in `web/auth-config.js` (never a service-account key or OAuth secret). The account panel is hidden until configuration is supplied. On sign-out or switching accounts, the app clears the uploaded dataset and restores the fictional demo. No business data is written to Firebase or any server. Mock-adapter tests passed for guest mode, creating a signed-in profile, sign-out/reset, and popup errors; real OAuth requires project setup and live testing.
