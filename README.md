# Stock Analysis Tool

A Python desktop application for analyzing company financials and price history. Import a local dataset or fetch an Indian listed company, review its ratios, valuation, forensic indicators, scenarios and charts, then export the analysis as PDF and Word reports.

## Run on Windows

From the repository root, use Python 3.12 and PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python main.py --gui
```

For an offline walkthrough, choose **Import a financial report**, select `tests/fixtures/full_sample.json`, and wait for the summary. Use the navigation buttons to inspect the analysis and **Export PDF / DOCX** to save both reports under `data/reports/`. The fixture contains synthetic data.

## Command-line import

```powershell
.\.venv\Scripts\python main.py --file tests/fixtures/full_sample.json
.\.venv\Scripts\python main.py --ticker RELIANCE
```

The CLI prints the stored ticker and row counts. Local imports support JSON, CSV, XLS, XLSX and text-based financial PDFs. See the sample JSON for financial statement, price and shareholding fields. Online imports depend on Screener.in and price-history availability. Some indicators require multiple reporting periods or a longer price history.

Online searches use the standalone company page on Screener. The financial snapshot shows annual statement amounts in ₹ crore. Sales growth and trailing-twelve-month values are separate from annual sales. Re-fetch companies imported by an older version to refresh their year-end balance sheets, then export any reports you want to update.

## Storage and configuration

`config.toml` sets the SQLite path, upload size limit and permitted extensions. Use `--config PATH` or the `STOCK_ANALYSIS_CONFIG` environment variable to choose another configuration. Relative database paths resolve from that file's directory.

A successful import replaces the stored financials, prices and shareholding for that ticker. Use a separate database when trying examples against your own data. Reports use the working directory's `data/reports/` folder.

## Run the tests

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
.\.venv\Scripts\python -m pytest -q
```

The suite covers ingestion, persistence, financial calculations, desktop analysis and report export. GitHub Actions runs it on Windows for pushes and pull requests.
