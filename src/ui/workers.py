from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from src.config import load_config
from src.ingestion.screener import ScreenerScraper
from src.ingestion.service import ingest


class SearchWorker(QThread):
    """Background Screener.in company search for autocomplete suggestions."""

    results_ready = Signal(list)
    search_failed = Signal(str)

    def __init__(self, query: str) -> None:
        super().__init__()
        self.query = query

    def run(self) -> None:
        try:
            results = ScreenerScraper(timeout=10).search_companies(self.query, limit=8)
            self.results_ready.emit(results)
        except Exception as exc:
            self.search_failed.emit(str(exc))


class IngestionWorker(QThread):
    """Background thread to prevent UI freezing during data ingestion."""

    finished = Signal(str)
    error = Signal(str)

    def __init__(self, ticker: str | None, file_path: str | None) -> None:
        super().__init__()
        self.ticker = ticker
        self.file_path = file_path

    def run(self) -> None:
        try:
            _, normalized = ingest(load_config(), file=self.file_path, ticker=self.ticker)
            self.finished.emit(normalized.company.ticker)
        except Exception as exc:
            self.error.emit(str(exc))
