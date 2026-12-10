from pathlib import Path

from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QMessageBox, QScrollArea, QTableWidget
from src.ui.widgets import StatTile

from main import run_cli
from src.ui.analysis_bundle import AnalysisWorker
from src.ui.main_window import MainWindow


def test_import_analyze_and_export(tmp_path, monkeypatch):
    sample = Path(__file__).resolve().parents[1] / "fixtures" / "full_sample.json"
    config = tmp_path / "config.toml"
    config.write_text('[database]\npath = "stocks.db"')
    monkeypatch.setenv("STOCK_ANALYSIS_CONFIG", str(config))
    assert run_cli(["--file", str(sample)]) == 0

    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    worker = AnalysisWorker("FULL")
    bundles = []
    worker.done.connect(bundles.append)
    worker.run()
    window._on_bundle(bundles[0])
    window.resize(1160, 720)
    window.show()
    window._on_bundle(bundles[0])
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    app.processEvents()
    assert len(window.summary_page.findChildren(StatTile)) == 6
    summary = window.stack.currentWidget()
    assert isinstance(summary, QScrollArea)
    summary.setMaximumHeight(240)
    app.processEvents()
    assert summary.verticalScrollBar().maximum() > 0
    table = window.summary_page.findChild(QTableWidget)
    assert table.viewport().height() >= table.rowHeight(0)
    assert window.export_btn.isEnabled()
    assert "FULL" in window.status_label.text()

    monkeypatch.chdir(tmp_path)
    messages = []
    monkeypatch.setattr(QMessageBox, "information", lambda *args: messages.append(args[1]))
    monkeypatch.setattr(QMessageBox, "critical", lambda *args: messages.append(args[2]))
    window._export_report()
    assert messages == ["Export Successful"]
    directory = tmp_path / "data/reports/FULL"
    assert (directory / "FULL_analysis_report.pdf").read_bytes().startswith(b"%PDF")
    assert (directory / "FULL_analysis_report.docx").read_bytes().startswith(b"PK")
    window.close()
