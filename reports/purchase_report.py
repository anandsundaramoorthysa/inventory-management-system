"""
Purchase report generator for creating purchase reports in Excel and PDF formats.
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from datetime import datetime


class PurchaseReportGenerator:
    """Generates purchase reports in Excel and PDF formats."""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
    def setup_custom_styles(self):
        """Setup custom styles for the report."""
        # Report title style
        self.styles.add(ParagraphStyle(
            name='ReportTitle',
            parent=self.styles['Heading1'],
            fontSize=20,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceAfter=10,
            textColor=colors.darkblue
        ))
        
    def export_to_excel(self, db_manager, file_path, from_date, to_date):
        """Export purchase report to Excel."""
        wb = Workbook()
        ws = wb.active
        ws.title = "Purchase Report"
        
        # Header
        ws['A1'] = "Purchase Report"
        ws['A1'].font = Font(size=16, bold=True)
        ws['A1'].alignment = Alignment(horizontal='center')
        ws.merge_cells('A1:E1')
        
        # Date range
        ws['A2'] = f"Period: {from_date} to {to_date}"
        ws['A2'].font = Font(size=10)
        
        # Generated date
        ws['A3'] = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws['A3'].font = Font(size=10)
        
        # Headers
        headers = ["ID", "Date", "Supplier", "Items", "Total"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=5, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        # Get purchases data
        purchases = db_manager.get_purchases(from_date, to_date)
        
        # Data rows
        total_purchases = 0
        for row, purchase in enumerate(purchases, 6):
            # Get item count
            items = db_manager.get_purchase_items(purchase['id'])
            item_count = len(items)
            
            # Format date
            date_str = datetime.fromisoformat(purchase['date']).strftime("%Y-%m-%d %H:%M")
            
            total_purchases += purchase['total']
            
            ws.cell(row=row, column=1, value=purchase['id'])
            ws.cell(row=row, column=2, value=date_str)
            ws.cell(row=row, column=3, value=purchase['supplier'] or "Unknown")
            ws.cell(row=row, column=4, value=item_count)
            ws.cell(row=row, column=5, value=purchase['total'])
        
        # Total row
        total_row = len(purchases) + 6
        ws.cell(row=total_row, column=4, value="TOTAL:")
        ws.cell(row=total_row, column=4).font = Font(bold=True)
        ws.cell(row=total_row, column=5, value=total_purchases)
        ws.cell(row=total_row, column=5).font = Font(bold=True)
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Save file
        wb.save(file_path)
        
    def export_to_pdf(self, db_manager, file_path, from_date, to_date):
        """Export purchase report to PDF."""
        doc = SimpleDocTemplate(file_path, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("Purchase Report", self.styles['ReportTitle']))
        story.append(Paragraph(f"Period: {from_date} to {to_date}", self.styles['Normal']))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                              self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Get purchases data
        purchases = db_manager.get_purchases(from_date, to_date)
        
        # Table headers
        table_data = [["ID", "Date", "Supplier", "Items", "Total"]]
        
        # Add data rows
        total_purchases = 0
        for purchase in purchases:
            # Get item count
            items = db_manager.get_purchase_items(purchase['id'])
            item_count = len(items)
            
            # Format date
            date_str = datetime.fromisoformat(purchase['date']).strftime("%Y-%m-%d %H:%M")
            
            total_purchases += purchase['total']
            
            table_data.append([
                str(purchase['id']),
                date_str,
                purchase['supplier'] or "Unknown",
                str(item_count),
                f"${purchase['total']:.2f}"
            ])
        
        # Add total row
        table_data.append([
            "", "", "", "TOTAL:", f"${total_purchases:.2f}"
        ])
        
        # Create table
        purchases_table = Table(table_data, colWidths=[0.5*inch, 1.5*inch, 2*inch, 0.8*inch, 1*inch])
        purchases_table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -2), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            
            # Total row
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 10),
            ('LINEABOVE', (0, -1), (-1, -1), 2, colors.black),
        ]))
        
        story.append(purchases_table)
        story.append(Spacer(1, 20))
        
        # Summary
        summary_text = f"""
        <para align=center>
        <b>Summary:</b><br/>
        Total Purchases: {len(purchases)}<br/>
        Total Amount: ${total_purchases:.2f}
        </para>
        """
        story.append(Paragraph(summary_text, self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
