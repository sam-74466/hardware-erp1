import os
import webbrowser

from reportlab.lib.pagesizes import A4

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import (
    getSampleStyleSheet
)


class MonthlyReportPrint:

    @staticmethod
    def print_report(
        total_sales,
        total_purchase,
        total_expense,
        profit
    ):

        filename = "Monthly_Report.pdf"

        pdf = SimpleDocTemplate(
            filename,
            pagesize=A4
        )

        styles = getSampleStyleSheet()

        data = []

        data.append(
            Paragraph(
                "PAWAR HARDWARE",
                styles["Title"]
            )
        )

        data.append(
            Paragraph(
                "MONTHLY BUSINESS REPORT",
                styles["Heading2"]
            )
        )

        data.append(
            Spacer(1, 20)
        )

        data.append(
            Paragraph(
                f"Monthly Sales : ₹{total_sales}",
                styles["Normal"]
            )
        )

        data.append(
            Paragraph(
                f"Monthly Purchase : ₹{total_purchase}",
                styles["Normal"]
            )
        )

        data.append(
            Paragraph(
                f"Monthly Expense : ₹{total_expense}",
                styles["Normal"]
            )
        )

        data.append(
            Paragraph(
                f"Monthly Profit : ₹{profit}",
                styles["Heading2"]
            )
        )

        pdf.build(data)

        filepath = os.path.abspath(
            filename
        )

        webbrowser.open(
            filepath
        )

        return filepath