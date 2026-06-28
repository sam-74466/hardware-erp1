# profit_loss_window.py

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QDateEdit,
    QFrame,
    QFileDialog
)
from PySide6.QtCore import (
    QDate,
    Qt
)
from PySide6.QtCharts import (
    QChart,
    QChartView,
    QBarSeries,
    QBarSet,
    QBarCategoryAxis,
    QValueAxis
)
from PySide6.QtGui import QPainter

from app.profit_loss.profit_loss_service import (
    ProfitLossService
)


class ProfitLossWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.service = ProfitLossService()

        self.setWindowTitle(
            "📈 Profit & Loss Dashboard"
        )

        self.resize(
            1100,
            800
        )

        layout = QVBoxLayout()

        # ── Filter Row ───────────────────────────────────────────────
        filter_row = QHBoxLayout()

        self.from_date = QDateEdit()
        self.from_date.setCalendarPopup(True)
        self.from_date.setDate(
            QDate.currentDate().addMonths(-6)
        )

        self.to_date = QDateEdit()
        self.to_date.setCalendarPopup(True)
        self.to_date.setDate(
            QDate.currentDate()
        )

        self.load_btn = QPushButton("🔍 Load Report")
        self.export_btn = QPushButton("📤 Export CSV")

        filter_row.addWidget(QLabel("From:"))
        filter_row.addWidget(self.from_date)
        filter_row.addWidget(QLabel("To:"))
        filter_row.addWidget(self.to_date)
        filter_row.addWidget(self.load_btn)
        filter_row.addWidget(self.export_btn)

        # ── Summary Cards Row ────────────────────────────────────────
        summary_row = QHBoxLayout()

        self.sales_card = self._make_card("Total Sales", "₹0.00", "#1976D2")
        self.purchase_card = self._make_card("Total Purchase", "₹0.00", "#7B1FA2")
        self.expense_card = self._make_card("Total Expense", "₹0.00", "#F57C00")
        self.profit_card = self._make_card("Net Profit", "₹0.00", "#388E3C")

        summary_row.addWidget(self.sales_card)
        summary_row.addWidget(self.purchase_card)
        summary_row.addWidget(self.expense_card)
        summary_row.addWidget(self.profit_card)

        # ── GST Row ──────────────────────────────────────────────────
        gst_row = QHBoxLayout()

        self.output_gst_card = self._make_card("Output GST (on Sales)", "₹0.00", "#0288D1")
        self.input_gst_card = self._make_card("Input GST (on Purchase)", "₹0.00", "#00897B")
        self.gst_payable_card = self._make_card("GST Payable", "₹0.00", "#D32F2F")

        gst_row.addWidget(self.output_gst_card)
        gst_row.addWidget(self.input_gst_card)
        gst_row.addWidget(self.gst_payable_card)

        # ── Chart ────────────────────────────────────────────────────
        self.chart_view = QChartView()
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        self.chart_view.setMinimumHeight(350)

        layout.addLayout(filter_row)
        layout.addLayout(summary_row)
        layout.addLayout(gst_row)
        layout.addWidget(self.chart_view)

        self.setLayout(layout)

        self.load_btn.clicked.connect(self.load_report)
        self.export_btn.clicked.connect(self.export_csv)

        self.current_data = None

        self.load_report()

    def _make_card(self, title, value, color):

        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background-color: {color}; "
            f"border-radius: 8px; padding: 10px; }}"
        )

        v = QVBoxLayout()

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(
            "color: white; font-size: 12px;"
        )

        value_lbl = QLabel(value)
        value_lbl.setStyleSheet(
            "color: white; font-size: 18px; font-weight: bold;"
        )

        v.addWidget(title_lbl)
        v.addWidget(value_lbl)

        card.setLayout(v)
        card.value_label = value_lbl

        return card

    def load_report(self):

        from_date = self.from_date.date().toPython()
        to_date = self.to_date.date().toPython()

        data = self.service.get_summary(from_date, to_date)

        self.current_data = data

        self.sales_card.value_label.setText(f"₹{data['sales']:,.2f}")
        self.purchase_card.value_label.setText(f"₹{data['purchase']:,.2f}")
        self.expense_card.value_label.setText(f"₹{data['expense']:,.2f}")
        self.profit_card.value_label.setText(f"₹{data['profit']:,.2f}")

        self.output_gst_card.value_label.setText(f"₹{data['output_gst']:,.2f}")
        self.input_gst_card.value_label.setText(f"₹{data['input_gst']:,.2f}")
        self.gst_payable_card.value_label.setText(f"₹{data['gst_payable']:,.2f}")

        self._build_chart(data["monthly"])

    def _build_chart(self, monthly):

        if not monthly:
            monthly = {
                "No Data": {
                    "sales": 0,
                    "purchase": 0,
                    "expense": 0
                }
            }

        sales_set = QBarSet("Sales")
        purchase_set = QBarSet("Purchase")
        expense_set = QBarSet("Expense")

        categories = list(monthly.keys())

        for month in categories:
            sales_set.append(monthly[month]["sales"])
            purchase_set.append(monthly[month]["purchase"])
            expense_set.append(monthly[month]["expense"])

        series = QBarSeries()
        series.append(sales_set)
        series.append(purchase_set)
        series.append(expense_set)

        chart = QChart()
        chart.addSeries(series)

        chart.setTitle(
            "Monthly Sales vs Purchase vs Expense"
        )

        chart.setAnimationOptions(
            QChart.SeriesAnimations
        )

        axis_x = QBarCategoryAxis()
        axis_x.append(categories)

        chart.addAxis(
            axis_x,
            Qt.AlignmentFlag.AlignBottom
        )

        series.attachAxis(axis_x)

        axis_y = QValueAxis()
        axis_y.setLabelFormat("%.0f")

        chart.addAxis(
            axis_y,
            Qt.AlignmentFlag.AlignLeft
        )

        series.attachAxis(axis_y)

        chart.legend().setVisible(True)

        self.chart_view.setChart(chart)

    def export_csv(self):

        if not self.current_data:
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Profit & Loss Report",
            "",
            "CSV Files (*.csv)"
        )

        if not path:
            return

        data = self.current_data

        with open(path, "w", encoding="utf-8") as f:

            f.write("Metric,Amount\n")
            f.write(f"Total Sales,{data['sales']:.2f}\n")
            f.write(f"Total Purchase,{data['purchase']:.2f}\n")
            f.write(f"Total Expense,{data['expense']:.2f}\n")
            f.write(f"Net Profit,{data['profit']:.2f}\n")
            f.write(f"Output GST,{data['output_gst']:.2f}\n")
            f.write(f"Input GST,{data['input_gst']:.2f}\n")
            f.write(f"GST Payable,{data['gst_payable']:.2f}\n\n")

            f.write("Month,Sales,Purchase,Expense\n")

            for month, vals in data["monthly"].items():
                f.write(
                    f"{month},{vals['sales']:.2f},"
                    f"{vals['purchase']:.2f},"
                    f"{vals['expense']:.2f}\n"
                )