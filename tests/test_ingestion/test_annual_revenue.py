import pytest

from src.calculations.financial_extractor import FinancialExtractor, map_line_item
from src.calculations.forensic import ForensicAnalyzer
from src.calculations.ratios import RatioCalculator
from src.calculations.scenario import ScenarioAnalyzer
from src.calculations.valuation import ValuationExtractor
from src.ingestion.normalizer import DataNormalizer
from src.ingestion.screener import ScreenerScraper


@pytest.mark.parametrize("ticker, label, sales, growth", [
    ("RELIANCE", "Sales", 504026, -2),
    ("TCS", "Sales", 220938, 3),
    ("HDFCBANK", "Revenue", 307522, 2),
])
def test_annual_amount_reaches_calculations(ticker, label, sales, growth):
    html = f"""
    <h1>{ticker}</h1><h2>Profit &amp; Loss</h2><table>
    <tr><th></th><th>Mar 2025</th><th>Mar 2026</th><th>TTM</th></tr>
    <tr><td>{label} growth</td><td>10%</td><td>{growth}%</td><td>8%</td></tr>
    <tr><td>{label}<span>+</span></td><td>400,000</td><td>{sales:,}</td><td>999,999</td></tr>
    <tr><td>Operating Profit</td><td>45000</td><td>54455</td><td>60000</td></tr>
    <tr><td>Net Profit+</td><td>40000</td><td>43851</td><td>50000</td></tr></table>
    <h2>Balance Sheet</h2><table>
    <tr><th></th><th>Mar 2025</th><th>Mar 2026</th><th>Sep 2026</th></tr>
    <tr><td>Total Assets</td><td>1000000</td><td>1165809</td><td>1220204</td></tr></table>
    <h2>Cash Flows</h2><table>
    <tr><th></th><th>Mar 2025</th><th>Mar 2026</th></tr>
    <tr><td>CFO/EBITDA Share of operating profit</td><td>50%</td><td>160%</td></tr></table>
    """
    company = DataNormalizer().normalize(ScreenerScraper().parse_html(html, ticker))
    snapshot = FinancialExtractor(company).snapshot(2026)
    assert snapshot.get("revenue") == sales
    assert snapshot.get("total_assets") == 1165809
    ratios = RatioCalculator().calculate_all(company)
    assert ratios.get("net_profit_margin").value == pytest.approx(43851 / sales)
    assert ratios.get("operating_margin").value == pytest.approx(54455 / sales)
    assert ratios.get("asset_turnover").value == pytest.approx(sales / 1165809)
    assert ValuationExtractor(company).inputs().revenue == sales
    assert ForensicAnalyzer().analyze(company).altman.inputs["x5"] == pytest.approx(sales / 1165809)
    scenario = ScenarioAnalyzer().analyze(company)
    assert scenario.historical[-1].revenue == sales
    for case in scenario.scenarios:
        assert case.revenue[0].value == pytest.approx(sales * (1 + case.growth_rate))


@pytest.mark.parametrize("label", ["Sales growth", "Revenue growth", "Revenue %", "Cost of sales", "Sales per share", "Price / Sales"])
def test_derived_labels_are_never_revenue(label):
    assert map_line_item(label) != "revenue"
