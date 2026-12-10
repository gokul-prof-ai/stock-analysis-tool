from __future__ import annotations

import math
from typing import Optional

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QAbstractItemView, QLabel, QVBoxLayout, QWidget


def clear_layout(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        if item.layout() is not None:
            clear_layout(item.layout())
        elif item.widget() is not None:
            item.widget().hide()
            item.widget().deleteLater()


def size_table(table, visible_rows=8) -> None:
    table.setShowGrid(False)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.verticalHeader().setDefaultSectionSize(34)
    table.verticalHeader().hide()
    for col in range(table.columnCount()):
        items = [table.item(row, col) for row in range(table.rowCount())]
        values = [item.text().strip() for item in items if item and item.text() not in ("N/A", "")]
        numeric = all(
            value.replace(",", "").rstrip("%").lstrip("+-").replace(".", "", 1).isdigit()
            for value in values
        )
        alignment = Qt.AlignRight if numeric and items else Qt.AlignLeft
        table.horizontalHeaderItem(col).setTextAlignment(alignment | Qt.AlignVCenter)
        if alignment == Qt.AlignRight:
            for item in items:
                if item:
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
    height = table.horizontalHeader().sizeHint().height()
    height += table.verticalHeader().defaultSectionSize() * min(visible_rows, table.rowCount())
    table.setMinimumHeight(height + 2 * table.frameWidth() + table.horizontalScrollBar().sizeHint().height())


class StatTile(QWidget):
    """Small KPI tile: label above value."""

    def __init__(self, label: str, value: str, positive: bool | None = None, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("MetricCard")
        self.setAttribute(Qt.WA_StyledBackground)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(2)

        top = QLabel(label)
        top.setObjectName("StatLabel")
        layout.addWidget(top)

        bottom = QLabel(value)
        if positive is True:
            bottom.setObjectName("PosValue")
        elif positive is False:
            bottom.setObjectName("NegValue")
        else:
            bottom.setObjectName("StatValue")
        layout.addWidget(bottom)


class GaugeWidget(QWidget):
    """TradingView-style semicircular decision gauge (0-100)."""

    def __init__(self, score: Optional[float], parent=None) -> None:
        super().__init__(parent)
        self._score = score
        self.setFixedHeight(150)
        self.setMinimumWidth(260)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        width = self.width()
        height = self.height()
        side = min(width - 14, (height - 32) * 2)
        rect = QRectF((width - side) / 2, height - 24 - side / 2, side, side)

        pen = QPen()
        pen.setWidthF(12)
        pen.setCapStyle(Qt.RoundCap)

        zones = [(0, 40, "#a43d48"), (40, 60, "#9ba8a1"), (60, 100, "#00695a")]

        for low, high, color in zones:
            pen.setColor(QColor(color))
            painter.setPen(pen)
            start = 180 - low * 1.8
            span = -(high - low) * 1.8
            painter.drawArc(rect, int(start * 16), int(span * 16))

        if self._score is not None:
            clamped = max(0.0, min(100.0, self._score))
            angle = 180 - clamped * 1.8
            center_x = rect.center().x()
            center_y = rect.center().y()
            radius = side / 2 - 12
            tip_x = center_x + radius * math.cos(math.radians(angle))
            tip_y = center_y - radius * math.sin(math.radians(angle))

            painter.setPen(QPen(QColor("#1b3932"), 3))
            painter.drawLine(QPointF(center_x, center_y), QPointF(tip_x, tip_y))

            painter.setPen(QPen(QColor("#1b3932")))
            painter.drawText(QRectF(0, height - 22, width, 20), Qt.AlignCenter, f"{clamped:.0f} / 100")

        painter.end()
