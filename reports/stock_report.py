"""
Stock report generator for creating stock reports in Excel and PDF formats.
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


class StockReportGenerator:
    """Generates stock reports in Excel and PDF formats."""
    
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
        
    def export_to_excel(self, db_manager, file_path):
        """Export stock report to Excel."""
        wb = Workbook()
        ws = wb.active
        ws.title = "Stock Report"
        
        # Header
        ws['A1'] = "Stock Report"
        ws['A1'].font = Font(size=16, bold=True)
        ws['A1'].alignment = Alignment(horizontal='center')
        ws.merge_cells('A1:F1')
        
        # Date
        ws['A2'] = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws['A2'].font = Font(size=10)
        
        # Headers
        headers = ["ID", "Product Name", "Category", "Stock Quantity", "Purchase Price", "Stock Value"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        # Get products data
        products = db_manager.get_products()
        
        # Data rows
        total_stock_value = 0
        for row, product in enumerate(products, 5):
            stock_value = product['qty'] * product['purchase_price']
            total_stock_value += stock_value
            
            ws.cell(row=row, column=1, value=product['id'])
            ws.cell(row=row, column=2, value=product['name'])
            ws.cell(row=row, column=3, value=product['category'])
            ws.cell(row=row, column=4, value=product['qty'])
            ws.cell(row=row, column=5, value=product['purchase_price'])
            ws.cell(row=row, column=6, value=stock_value)
        
        # Total row
        total_row = len(products) + 5
        ws.cell(row=total_row, column=5, value="TOTAL:")
        ws.cell(row=total_row, column=5).font = Font(bold=True)
        ws.cell(row=total_row, column=6, value=total_stock_value)
        ws.cell(row=total_row, column=6).font = Font(bold=True)
        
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
        
    def export_to_pdf(self, db_manager, file_path):
        """Export stock report to PDF."""
        doc = SimpleDocTemplate(file_path, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("Stock Report", self.styles['ReportTitle']))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                              self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Get products data
        products = db_manager.get_products()
        
        # Table headers
        table_data = [["ID", "Product Name", "Category", "Stock", "Purchase Price", "Stock Value"]]
        
        # Add data rows
        total_stock_value = 0
        for product in products:
            stock_value = product['qty'] * product['purchase_price']
            total_stock_value += stock_value
            
            table_data.append([
                str(product['id']),
                product['name'],
                product['category'],
                str(product['qty']),
                f"${product['purchase_price']:.2f}",
                f"${stock_value:.2f}"
            ])
        
        # Add total row
        table_data.append([
            "", "", "", "", "TOTAL:", f"${total_stock_value:.2f}"
        ])
        
        # Create table
        stock_table = Table(table_data, colWidths=[0.5*inch, 2*inch, 1*inch, 0.8*inch, 1*inch, 1*inch])
        stock_table.setStyle(TableStyle([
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
        
        story.append(stock_table)
        story.append(Spacer(1, 20))
        
        # Summary
        summary_text = f"""
        <para align=center>
        <b>Summary:</b><br/>
        Total Products: {len(products)}<br/>
        Total Stock Value: ${total_stock_value:.2f}
        </para>
        """
        story.append(Paragraph(summary_text, self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
