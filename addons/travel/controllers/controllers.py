import io

import xlsxwriter

from odoo import http
from odoo.http import request
from odoo.http.stream import content_disposition


class TravelManifestReportController(http.Controller):
    @http.route("/travel/manifest_xlsx/<int:package_id>", type="http", auth="user")
    def download_manifest_xlsx(self, package_id, **kw):
        package = request.env["travel.package"].browse(package_id)
        if not package.exists():
            return request.not_found()

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {"in_memory": True})
        sheet = workbook.add_worksheet("Manifest")

        title_fmt = workbook.add_format({
            "bold": True,
            "align": "center",
            "valign": "vcenter",
            "border": 1,
        })
        header_fmt = workbook.add_format({
            "bold": True,
            "font_color": "#FFFFFF",
            "bg_color": "#002060",
            "align": "center",
            "valign": "vcenter",
            "border": 1,
        })
        cell_fmt = workbook.add_format({
            "align": "center",
            "valign": "vcenter",
            "border": 1,
        })
        cell_bold_fmt = workbook.add_format({
            "bold": True,
            "align": "center",
            "valign": "vcenter",
            "border": 1,
        })

        col_widths = [6, 10, 14, 24, 18, 16, 18, 16, 18, 18, 16, 14, 8, 20, 20, 22]
        for idx, width in enumerate(col_widths):
            sheet.set_column(idx, idx, width)

        # Title row (C2: MANIFEST, D2: package reference)
        sheet.write(1, 2, "MANIFEST", title_fmt)
        sheet.write(1, 3, package.name or "", title_fmt)

        # Manifest table header (Row 4)
        manifest_headers = [
            "NO",
            "TITLE",
            "GENDER",
            "FULLNAME",
            "NO. KTP",
            "TEMPAT LAHIR",
            "TANGGAL LAHIR",
            "NO. PASSPOR",
            "PASSPOR ISSUED",
            "PASSPOR EXPIRED",
            "IMIGRASI",
            "TIPE KAMAR",
            "UMUR",
            "MAHROM",
            "AGENT",
            "NOTES",
        ]
        row = 3
        for col, header in enumerate(manifest_headers):
            sheet.write(row, col, header, header_fmt)

        title_selection = dict(request.env["travel.manifest.line"]._fields["title"].selection)
        gender_selection = dict(request.env["res.partner"]._fields["gender"].selection)
        room_selection = dict(request.env["travel.manifest.line"]._fields["room_type"].selection)

        row += 1
        for idx, line in enumerate(package.manifest_line_ids, start=1):
            sheet.write(row, 0, idx, cell_bold_fmt)
            sheet.write(row, 1, title_selection.get(line.title, "") or "", cell_fmt)
            sheet.write(row, 2, gender_selection.get(line.gender, "") or "", cell_fmt)
            sheet.write(row, 3, line.passport_name or line.partner_id.name or "", cell_fmt)
            sheet.write(row, 4, line.no_ktp or "", cell_fmt)
            sheet.write(row, 5, line.birth_place or "", cell_fmt)
            sheet.write(row, 6, line.birth_date.strftime("%d %B %Y") if line.birth_date else "", cell_fmt)
            sheet.write(row, 7, line.passport_number or "", cell_bold_fmt)
            sheet.write(row, 8, line.passport_issue_date.strftime("%d %B %Y") if line.passport_issue_date else "", cell_fmt)
            sheet.write(row, 9, line.passport_expiry.strftime("%d %B %Y") if line.passport_expiry else "", cell_fmt)
            sheet.write(row, 10, line.immigration_office or "", cell_fmt)
            sheet.write(row, 11, room_selection.get(line.room_type, "") or "", cell_fmt)
            sheet.write(row, 12, line.age or 0, cell_fmt)
            sheet.write(row, 13, line.mahrom_id.name or "", cell_fmt)
            sheet.write(row, 14, line.agent_id.name or "", cell_fmt)
            sheet.write(row, 15, line.notes or "", cell_fmt)
            row += 1

        # Airline table (2 blank rows below manifest, starting at column C / index 2)
        row += 2
        airline_headers = [
            "NO",
            "AIRLINE",
            "DEPARTURE DATE",
            "DEPARTURE CITY",
            "ARRIVAL CITY",
        ]
        for offset, header in enumerate(airline_headers):
            sheet.write(row, 2 + offset, header, header_fmt)

        row += 1
        for idx, airline in enumerate(package.airline_line_ids, start=1):
            sheet.write(row, 2, idx, cell_bold_fmt)
            sheet.write(row, 3, airline.partner_id.name or "", cell_fmt)
            sheet.write(row, 4, airline.departure_date.strftime("%d %B %Y") if airline.departure_date else "", cell_fmt)
            sheet.write(row, 5, airline.origin_city or "", cell_fmt)
            sheet.write(row, 6, airline.destination_city or "", cell_fmt)
            row += 1

        workbook.close()
        output.seek(0)

        safe_name = (package.name or "manifest").replace("/", "_")
        filename = f"Manifest_{safe_name}.xlsx"
        return request.make_response(
            output.getvalue(),
            headers=[
                ("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
                ("Content-Disposition", content_disposition(filename)),
            ],
        )
