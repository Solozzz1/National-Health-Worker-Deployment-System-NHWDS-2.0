"""
Excel export utilities using openpyxl.
Generates professional Excel workbooks with formatting.
"""

from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime


class ExcelExporter:
    """Generate Excel reports with formatting."""

    def __init__(self):
        self.header_fill = PatternFill(start_color="3498DB", end_color="3498DB", fill_type="solid")
        self.header_font = Font(bold=True, color="FFFFFF", size=12)
        self.title_font = Font(bold=True, size=16, color="2C3E50")
        self.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def style_header_row(self, ws, row=1):
        """Apply styling to header row."""
        for cell in ws[row]:
            cell.fill = self.header_fill
            cell.font = self.header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.border

    def auto_size_columns(self, ws):
        """Auto-size columns to fit content."""
        for column_cells in ws.columns:
            length = max(len(str(cell.value or "")) for cell in column_cells)
            ws.column_dimensions[get_column_letter(column_cells[0].column)].width = min(length + 2, 50)

    def generate_excel_response(self, workbook, filename):
        """Generate HTTP response with Excel file."""
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        workbook.save(response)
        return response

    def generate_quarterly_report_excel(self, report_data, quarter_start, quarter_end):
        """Generate quarterly posting report Excel."""
        wb = Workbook()

        # Summary Sheet
        ws_summary = wb.active
        ws_summary.title = "Summary"

        # Title
        ws_summary['A1'] = "QUARTERLY POSTING REPORT"
        ws_summary['A1'].font = self.title_font
        ws_summary['A2'] = f"Period: {quarter_start.strftime('%Y-%m-%d')} to {quarter_end.strftime('%Y-%m-%d')}"

        # Summary stats
        ws_summary['A4'] = "Total Postings"
        ws_summary['B4'] = report_data['total_postings']
        ws_summary['A5'] = "Approved"
        ws_summary['B5'] = report_data['approved_postings']
        ws_summary['A6'] = "Rejected"
        ws_summary['B6'] = report_data['rejected_postings']
        ws_summary['A7'] = "Pending"
        ws_summary['B7'] = report_data['pending_postings']
        ws_summary['A8'] = "Average Time to Approval (days)"
        ws_summary['B8'] = report_data['average_time_to_approval']

        # By Province Sheet
        ws_province = wb.create_sheet("By Province")
        ws_province['A1'] = "Province"
        ws_province['B1'] = "Count"
        self.style_header_row(ws_province)

        row = 2
        for province, count in report_data['by_province'].items():
            ws_province[f'A{row}'] = province
            ws_province[f'B{row}'] = count
            row += 1

        self.auto_size_columns(ws_province)

        # By Qualification Sheet
        ws_qual = wb.create_sheet("By Qualification")
        ws_qual['A1'] = "Qualification"
        ws_qual['B1'] = "Count"
        self.style_header_row(ws_qual)

        row = 2
        for qual, count in report_data['by_qualification'].items():
            ws_qual[f'A{row}'] = qual
            ws_qual[f'B{row}'] = count
            row += 1

        self.auto_size_columns(ws_qual)

        # Detailed Postings Sheet
        if 'postings' in report_data and report_data['postings']:
            ws_details = wb.create_sheet("Posting Details")
            headers = ['Posting ID', 'Worker', 'Qualification', 'Facility', 'Province', 'Status', 'Date', 'Score']

            for col, header in enumerate(headers, 1):
                ws_details.cell(1, col, header)

            self.style_header_row(ws_details)

            row = 2
            for posting in report_data['postings']:
                ws_details[f'A{row}'] = posting['posting_id']
                ws_details[f'B{row}'] = posting['worker_name']
                ws_details[f'C{row}'] = posting['worker_qualification']
                ws_details[f'D{row}'] = posting['facility_name']
                ws_details[f'E{row}'] = posting['province']
                ws_details[f'F{row}'] = posting['status']
                ws_details[f'G{row}'] = posting['date_posted']
                ws_details[f'H{row}'] = posting['matching_score']
                row += 1

            self.auto_size_columns(ws_details)

        self.auto_size_columns(ws_summary)

        filename = f'quarterly_report_{quarter_start.strftime("%Y%m%d")}_{quarter_end.strftime("%Y%m%d")}.xlsx'
        return self.generate_excel_response(wb, filename)

    def generate_vacancy_analysis_excel(self, report_data):
        """Generate vacancy analysis Excel report."""
        wb = Workbook()
        ws = wb.active
        ws.title = "Vacancy Analysis"

        # Title
        ws['A1'] = "VACANCY ANALYSIS REPORT"
        ws['A1'].font = self.title_font
        ws['A2'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        # Summary
        ws['A4'] = "Total Vacancies"
        ws['B4'] = report_data['total_vacancies']
        ws['A5'] = "Open Vacancies"
        ws['B5'] = report_data['open_vacancies']
        ws['A6'] = "Filled Vacancies"
        ws['B6'] = report_data['filled_vacancies']
        ws['A7'] = "High Hardship Vacancies"
        ws['B7'] = report_data['high_hardship_vacancies']
        ws['A8'] = "Rural Vacancies"
        ws['B8'] = report_data['rural_vacancies']

        # By Province
        ws['A10'] = "Province"
        ws['B10'] = "Open"
        ws['C10'] = "Filled"
        self.style_header_row(ws, 10)

        row = 11
        for province, data in report_data['by_province'].items():
            ws[f'A{row}'] = province
            ws[f'B{row}'] = data.get('open', 0)
            ws[f'C{row}'] = data.get('filled', 0)
            row += 1

        self.auto_size_columns(ws)

        filename = f'vacancy_analysis_{datetime.now().strftime("%Y%m%d")}.xlsx'
        return self.generate_excel_response(wb, filename)

    def generate_workforce_distribution_excel(self, report_data):
        """Generate workforce distribution Excel report."""
        wb = Workbook()

        # Summary Sheet
        ws_summary = wb.active
        ws_summary.title = "Summary"

        ws_summary['A1'] = "WORKFORCE DISTRIBUTION REPORT"
        ws_summary['A1'].font = self.title_font
        ws_summary['A2'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        ws_summary['A4'] = "Total Workers"
        ws_summary['B4'] = report_data['total_workers']
        ws_summary['A5'] = "Available Workers"
        ws_summary['B5'] = report_data['available_workers']
        ws_summary['A6'] = "Assigned Workers"
        ws_summary['B6'] = report_data['assigned_workers']
        ws_summary['A7'] = "Average Experience (years)"
        ws_summary['B7'] = report_data['average_experience']
        ws_summary['A8'] = "High Hardship Assignments"
        ws_summary['B8'] = report_data['high_hardship_assignments']

        # By Province Sheet
        ws_province = wb.create_sheet("By Province")
        ws_province['A1'] = "Province"
        ws_province['B1'] = "Worker Count"
        self.style_header_row(ws_province)

        row = 2
        for province, count in report_data['workers_by_province'].items():
            ws_province[f'A{row}'] = province
            ws_province[f'B{row}'] = count
            row += 1

        self.auto_size_columns(ws_province)

        # By Qualification Sheet
        ws_qual = wb.create_sheet("By Qualification")
        ws_qual['A1'] = "Qualification"
        ws_qual['B1'] = "Worker Count"
        self.style_header_row(ws_qual)

        row = 2
        for qual, count in report_data['workers_by_qualification'].items():
            ws_qual[f'A{row}'] = qual
            ws_qual[f'B{row}'] = count
            row += 1

        self.auto_size_columns(ws_qual)

        # Facility Fill Rates Sheet
        if 'facility_fill_rates' in report_data and report_data['facility_fill_rates']:
            ws_facilities = wb.create_sheet("Facility Fill Rates")
            headers = ['Facility', 'Province', 'Fill Rate %', 'Capacity', 'Current Staff', 'Hardship Index']

            for col, header in enumerate(headers, 1):
                ws_facilities.cell(1, col, header)

            self.style_header_row(ws_facilities)

            row = 2
            for facility in report_data['facility_fill_rates']:
                ws_facilities[f'A{row}'] = facility['facility_name']
                ws_facilities[f'B{row}'] = facility['province']
                ws_facilities[f'C{row}'] = facility['fill_rate']
                ws_facilities[f'D{row}'] = facility['capacity']
                ws_facilities[f'E{row}'] = facility['current_staff']
                ws_facilities[f'F{row}'] = facility['hardship_index']
                row += 1

            self.auto_size_columns(ws_facilities)

        self.auto_size_columns(ws_summary)

        filename = f'workforce_distribution_{datetime.now().strftime("%Y%m%d")}.xlsx'
        return self.generate_excel_response(wb, filename)

    def generate_nhwa_indicators_excel(self, report_data):
        """Generate NHWA indicators Excel report."""
        wb = Workbook()
        ws = wb.active
        ws.title = "NHWA Indicators"

        ws['A1'] = "NHWA INDICATORS REPORT"
        ws['A1'].font = self.title_font
        ws['A2'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        row = 4

        # Stock Indicators
        ws[f'A{row}'] = "STOCK INDICATORS"
        ws[f'A{row}'].font = Font(bold=True, size=14)
        row += 1

        stock = report_data['stock_indicators']
        for key, value in stock.items():
            ws[f'A{row}'] = key.replace('_', ' ').title()
            ws[f'B{row}'] = value
            row += 1

        row += 1

        # Distribution Indicators
        ws[f'A{row}'] = "DISTRIBUTION INDICATORS"
        ws[f'A{row}'].font = Font(bold=True, size=14)
        row += 1

        dist = report_data['distribution_indicators']
        ws[f'A{row}'] = "Urban Workers"
        ws[f'B{row}'] = dist['urban_workers']
        row += 1
        ws[f'A{row}'] = "Rural Workers"
        ws[f'B{row}'] = dist['rural_workers']
        row += 1
        ws[f'A{row}'] = "High Hardship Posts"
        ws[f'B{row}'] = dist['high_hardship_posts']
        row += 2

        # Flow Indicators
        ws[f'A{row}'] = "FLOW INDICATORS"
        ws[f'A{row}'].font = Font(bold=True, size=14)
        row += 1

        flow = report_data['flow_indicators']
        for key, value in flow.items():
            ws[f'A{row}'] = key.replace('_', ' ').title()
            ws[f'B{row}'] = value
            row += 1

        row += 1

        # Performance Indicators
        ws[f'A{row}'] = "PERFORMANCE INDICATORS"
        ws[f'A{row}'].font = Font(bold=True, size=14)
        row += 1

        perf = report_data['performance_indicators']
        for key, value in perf.items():
            ws[f'A{row}'] = key.replace('_', ' ').title()
            ws[f'B{row}'] = value
            row += 1

        self.auto_size_columns(ws)

        filename = f'nhwa_indicators_{datetime.now().strftime("%Y%m%d")}.xlsx'
        return self.generate_excel_response(wb, filename)
