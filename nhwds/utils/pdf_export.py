"""
PDF export utilities using WeasyPrint.
Generates professional PDF reports from HTML templates.
"""

from django.template.loader import render_to_string
from django.http import HttpResponse
import tempfile
import os

# Defer WeasyPrint import to runtime to avoid startup warnings on Windows
WEASYPRINT_AVAILABLE = None
HTML = None
CSS = None
FontConfiguration = None

def _ensure_weasyprint():
    """Lazily import WeasyPrint and set availability flag."""
    global WEASYPRINT_AVAILABLE, HTML, CSS, FontConfiguration
    if WEASYPRINT_AVAILABLE is None:
        try:
            from weasyprint import HTML as _HTML, CSS as _CSS
            from weasyprint.text.fonts import FontConfiguration as _FontConfiguration
            HTML, CSS, FontConfiguration = _HTML, _CSS, _FontConfiguration
            WEASYPRINT_AVAILABLE = True
        except (ImportError, OSError):
            WEASYPRINT_AVAILABLE = False


class PDFExporter:
    """Generate PDF reports from Django templates."""

    def __init__(self):
        _ensure_weasyprint()
        if WEASYPRINT_AVAILABLE:
            self.font_config = FontConfiguration()
        else:
            self.font_config = None

    def generate_pdf_response(self, template_name, context, filename):
        """
        Generate PDF from template and return as HTTP response.

        Args:
            template_name: Path to Django template
            context: Context dictionary for template
            filename: Suggested filename for download

        Returns:
            HttpResponse with PDF content
        """
        if not WEASYPRINT_AVAILABLE:
            _ensure_weasyprint()
        if not WEASYPRINT_AVAILABLE:
            # Return error response if WeasyPrint is not available
            response = HttpResponse(
                "PDF generation is not available. WeasyPrint requires GTK libraries. "
                "Please install GTK for Windows from https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases "
                "or use Excel export instead.",
                content_type='text/plain',
                status=503
            )
            return response

        # Render HTML template
        html_string = render_to_string(template_name, context)

        # Create PDF
        html = HTML(string=html_string)

        # Custom CSS for better PDF layout
        css = CSS(string='''
            @page {
                size: A4;
                margin: 2cm;
            }
            body {
                font-family: Arial, sans-serif;
                font-size: 11pt;
            }
            h1 {
                color: #2c3e50;
                font-size: 20pt;
                margin-bottom: 1cm;
            }
            h2 {
                color: #34495e;
                font-size: 16pt;
                margin-top: 0.8cm;
                margin-bottom: 0.5cm;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 1cm;
            }
            th {
                background-color: #3498db;
                color: white;
                padding: 8pt;
                text-align: left;
            }
            td {
                padding: 6pt;
                border-bottom: 1px solid #ddd;
            }
            tr:nth-child(even) {
                background-color: #f8f9fa;
            }
            .stat-card {
                border: 1px solid #ddd;
                padding: 10pt;
                margin-bottom: 0.5cm;
                background-color: #ecf0f1;
            }
            .badge {
                padding: 3pt 6pt;
                border-radius: 3pt;
                font-size: 9pt;
                font-weight: bold;
            }
            .bg-success {
                background-color: #27ae60;
                color: white;
            }
            .bg-danger {
                background-color: #e74c3c;
                color: white;
            }
            .bg-warning {
                background-color: #f39c12;
                color: white;
            }
            .bg-info {
                background-color: #3498db;
                color: white;
            }
        ''', font_config=self.font_config)

        # Generate PDF
        pdf = html.write_pdf(stylesheets=[css], font_config=self.font_config)

        # Create response
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        return response

    def generate_quarterly_report_pdf(self, report_data, quarter_start, quarter_end):
        """Generate quarterly posting report PDF."""
        context = {
            'report': report_data,
            'quarter_start': quarter_start,
            'quarter_end': quarter_end,
            'title': 'Quarterly Posting Report',
            'generated_date': __import__('datetime').datetime.now()
        }
        return self.generate_pdf_response(
            'nhwds/reports/pdf/quarterly.html',
            context,
            f'quarterly_report_{quarter_start.strftime("%Y%m%d")}_{quarter_end.strftime("%Y%m%d")}.pdf'
        )

    def generate_vacancy_analysis_pdf(self, report_data):
        """Generate vacancy analysis report PDF."""
        context = {
            'report': report_data,
            'title': 'Vacancy Analysis Report',
            'generated_date': __import__('datetime').datetime.now()
        }
        return self.generate_pdf_response(
            'nhwds/reports/pdf/vacancy_analysis.html',
            context,
            f'vacancy_analysis_{__import__("datetime").datetime.now().strftime("%Y%m%d")}.pdf'
        )

    def generate_workforce_distribution_pdf(self, report_data):
        """Generate workforce distribution report PDF."""
        context = {
            'report': report_data,
            'title': 'Workforce Distribution Report',
            'generated_date': __import__('datetime').datetime.now()
        }
        return self.generate_pdf_response(
            'nhwds/reports/pdf/workforce_distribution.html',
            context,
            f'workforce_distribution_{__import__("datetime").datetime.now().strftime("%Y%m%d")}.pdf'
        )

    def generate_nhwa_indicators_pdf(self, report_data):
        """Generate NHWA indicators report PDF."""
        context = {
            'report': report_data,
            'title': 'NHWA Indicators Report',
            'generated_date': __import__('datetime').datetime.now()
        }
        return self.generate_pdf_response(
            'nhwds/reports/pdf/nhwa_indicators.html',
            context,
            f'nhwa_indicators_{__import__("datetime").datetime.now().strftime("%Y%m%d")}.pdf'
        )
