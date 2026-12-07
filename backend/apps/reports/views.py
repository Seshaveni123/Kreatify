import csv
import io
from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.models import Expense, RevenueRecord
from common.permissions import IsFinanceAuthorized


class ReportExportView(APIView):
    permission_classes = [IsFinanceAuthorized]

    def get(self, request):
        fmt = (request.query_params.get("export_format") or request.query_params.get("type") or "csv").lower()
        ws = request.active_workspace
        revs = RevenueRecord.objects.filter(workspace=ws)
        exps = Expense.objects.filter(workspace=ws)

        rows = [["Type", "Date", "Description / Vendor", "Category / Source", "Amount", "Status"]]
        for r in revs:
            rows.append(["Revenue", r.accrued_date.isoformat(), r.description, r.source, float(r.amount), r.status])
        for e in exps:
            rows.append(["Expense", e.expense_date.isoformat(), e.vendor, e.category, float(e.amount), "paid" if e.is_paid else "unpaid"])

        if fmt == "csv":
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerows(rows)
            resp = HttpResponse(buf.getvalue(), content_type="text/csv")
            resp["Content-Disposition"] = 'attachment; filename="musepilot-financial-report.csv"'
            return resp

        if fmt == "xlsx":
            wb = Workbook()
            sheet = wb.active
            sheet.title = "MusePilot Ledger"
            for row in rows:
                sheet.append(row)
            buf = io.BytesIO()
            wb.save(buf)
            buf.seek(0)
            resp = HttpResponse(
                buf.getvalue(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp["Content-Disposition"] = 'attachment; filename="musepilot-financial-report.xlsx"'
            return resp

        if fmt == "pdf":
            buf = io.BytesIO()
            p = canvas.Canvas(buf, pagesize=A4)
            p.setFont("Helvetica-Bold", 14)
            p.drawString(48, 790, f"MusePilot Financial Report — {ws.name}")
            p.setFont("Helvetica", 9)
            y = 760
            for row in rows[:40]:
                p.drawString(48, y, " | ".join(str(c) for c in row)[:95])
                y -= 16
                if y < 60:
                    p.showPage()
                    y = 780
            p.showPage()
            p.save()
            buf.seek(0)
            resp = HttpResponse(buf.getvalue(), content_type="application/pdf")
            resp["Content-Disposition"] = 'attachment; filename="musepilot-financial-report.pdf"'
            return resp

        return Response({"rows": rows[1:]})
