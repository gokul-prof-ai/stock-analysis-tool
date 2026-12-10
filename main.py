from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from src.config import load_config
from src.ingestion.service import ingest


def run_cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="stock-analysis-tool",
        description="Stock Analysis Tool v2.0 CLI runner",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--ticker", help="Online ticker to fetch from Screener.in")
    mode.add_argument("--file", help="Local file path to ingest")
    parser.add_argument("--config", help="Optional config.toml path")
    mode.add_argument("--gui", action="store_true", help="Launch Desktop GUI")

    args = parser.parse_args(argv)

    try:
        if args.gui or (not args.ticker and not args.file):
            from src.ui.main_window import launch_app
            if args.config:
                os.environ["STOCK_ANALYSIS_CONFIG"] = str(Path(args.config).resolve())
            return launch_app()

        company_id, normalized = ingest(load_config(args.config), file=args.file, ticker=args.ticker)
        source = "file_upload" if args.file else "screener"
        print(
            f"stored company_id={company_id} ticker={normalized.company.ticker} source={source} "
            f"financial_lines={len(normalized.financials)} prices={len(normalized.prices)} "
            f"shareholding_rows={len(normalized.shareholding)}"
        )
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(run_cli())
