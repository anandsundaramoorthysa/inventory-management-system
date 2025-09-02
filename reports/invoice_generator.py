"""
Invoice generator for creating PDF invoices.
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime


class InvoiceGenerator:
    """Generates PDF invoices for sales."""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
    def setup_custom_styles(self):
        """Setup custom styles for the invoice."""
        # Company name style
        self.styles.add(ParagraphStyle(
            name='CompanyName',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Invoice title style
        self.styles.add(ParagraphStyle(
            name='InvoiceTitle',
            parent=self.styles['Heading2'],
            fontSize=18,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=colors.black
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceAfter=10,
            textColor=colors.darkblue
        ))
        
    def generate_invoice(self, sale_data, items, file_path):
        """Generate a PDF invoice."""
        doc = SimpleDocTemplate(file_path, pagesize=A4)
        story = []
        
        # Company header
        story.append(Paragraph("Inventory System", self.styles['CompanyName']))
        story.append(Paragraph("123 Business Street<br/>City, State 12345<br/>Phone: (555) 123-4567", 
                              self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Invoice title and number
        story.append(Paragraph(f"INVOICE #{sale_data['id']}", self.styles['InvoiceTitle']))
        story.append(Spacer(1, 20))
        
        # Invoice details
        invoice_date = datetime.fromisoformat(sale_data['date']).strftime("%B %d, %Y")
        
        invoice_info = [
            ["Invoice Date:", invoice_date],
            ["Customer:", sale_data['customer'] or "Walk-in Customer"],
            ["Invoice #:", str(sale_data['id'])]
        ]
        
        invoice_table = Table(invoice_info, colWidths=[2*inch, 3*inch])
        invoice_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(invoice_table)
        story.append(Spacer(1, 30))
        
        # Items table
        story.append(Paragraph("Items", self.styles['SectionHeader']))
        
        # Table headers
        table_data = [["Product", "Quantity", "Price", "Total"]]
        
        # Add items
        subtotal = 0
        for item in items:
            total = item['qty'] * item['price']
            subtotal += total
            table_data.append([
                item['product_name'],
                str(item['qty']),
                f"${item['price']:.2f}",
                f"${total:.2f}"
            ])
        
        # Create items table
        items_table = Table(table_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
        items_table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(items_table)
        story.append(Spacer(1, 20))
        
        # Totals section
        discount = sale_data.get('discount', 0)
        tax = sale_data.get('tax', 0)
        total = sale_data['total']
        
        totals_data = [
            ["Subtotal:", f"${subtotal:.2f}"],
            ["Discount:", f"-${discount:.2f}"],
            ["Tax:", f"${tax:.2f}"],
            ["", ""],
            ["TOTAL:", f"${total:.2f}"]
        ]
        
        totals_table = Table(totals_data, colWidths=[4*inch, 2*inch])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('FONTSIZE', (0, -1), (-1, -1), 12),  # Make total row larger
            ('LINEABOVE', (0, -1), (-1, -1), 1, colors.black),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(totals_table)
        story.append(Spacer(1, 30))
        
        # Footer
        footer_text = """
        <para align=center>
        Thank you for your business!<br/>
        For questions about this invoice, please contact us at (555) 123-4567
        </para>
        """
        story.append(Paragraph(footer_text, self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
