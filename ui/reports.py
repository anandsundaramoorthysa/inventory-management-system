"""
Reports widget for Inventory Management System.
Handles report generation and export functionality.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox, QComboBox, QDateEdit,
                             QGroupBox, QFormLayout, QFileDialog)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from datetime import datetime, timedelta

# Import reports modules
from reports.stock_report import StockReportGenerator
from reports.sales_report import SalesReportGenerator
from reports.purchase_report import PurchaseReportGenerator


class ReportsWidget(QWidget):
    """Reports management widget."""
    
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
        
    def refresh_data(self):
        """Refresh reports data - placeholder method for tab switching."""
        # This method is called when switching to the reports tab
        # No specific refresh needed as reports are generated on demand
        pass
        
    def init_ui(self):
        """Initialize the reports UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("📊 Reports & Analytics")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Information section
        self.create_info_section(layout)
        
        # Report selection section
        self.create_report_selection(layout)
        
        # Date filters section
        self.create_date_filters(layout)
        
        # Report actions section
        self.create_report_actions(layout)
        
        # Report preview section
        self.create_report_preview(layout)
        
    def create_report_selection(self, parent_layout):
        """Create report type selection."""
        selection_group = QGroupBox("Select Report Type")
        selection_layout = QHBoxLayout(selection_group)
        
        selection_layout.addWidget(QLabel("Report Type:"))
        
        self.report_type_combo = QComboBox()
        self.report_type_combo.addItems([
            "Stock Report",
            "Sales Report", 
            "Purchase Report"
        ])
        self.report_type_combo.currentTextChanged.connect(self.on_report_type_changed)
        selection_layout.addWidget(self.report_type_combo)
        
        selection_layout.addStretch()
        
        parent_layout.addWidget(selection_group)
        
    def create_date_filters(self, parent_layout):
        """Create date filter controls."""
        date_group = QGroupBox("Date Range")
        date_layout = QFormLayout(date_group)
        
        # From date
        self.from_date = QDateEdit()
        self.from_date.setDate(QDate.currentDate().addDays(-30))
        date_layout.addRow("From Date:", self.from_date)
        
        # To date
        self.to_date = QDateEdit()
        self.to_date.setDate(QDate.currentDate())
        date_layout.addRow("To Date:", self.to_date)
        
        # Quick date buttons
        quick_layout = QHBoxLayout()
        
        today_btn = QPushButton("Today")
        today_btn.clicked.connect(lambda: self.set_quick_date_range("today"))
        quick_layout.addWidget(today_btn)
        
        week_btn = QPushButton("This Week")
        week_btn.clicked.connect(lambda: self.set_quick_date_range("week"))
        quick_layout.addWidget(week_btn)
        
        month_btn = QPushButton("This Month")
        month_btn.clicked.connect(lambda: self.set_quick_date_range("month"))
        quick_layout.addWidget(month_btn)
        
        year_btn = QPushButton("This Year")
        year_btn.clicked.connect(lambda: self.set_quick_date_range("year"))
        quick_layout.addWidget(year_btn)
        
        date_layout.addRow("Quick Select:", quick_layout)
        
        parent_layout.addWidget(date_group)
        
    def create_report_actions(self, parent_layout):
        """Create report action buttons."""
        actions_group = QGroupBox("Report Actions")
        actions_layout = QHBoxLayout(actions_group)
        
        self.generate_btn = QPushButton("Generate Report")
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        self.generate_btn.clicked.connect(self.generate_report)
        actions_layout.addWidget(self.generate_btn)
        
        self.export_excel_btn = QPushButton("Export to Excel")
        self.export_excel_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.export_excel_btn.clicked.connect(self.export_to_excel)
        actions_layout.addWidget(self.export_excel_btn)
        
        self.export_pdf_btn = QPushButton("Export to PDF")
        self.export_pdf_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        self.export_pdf_btn.clicked.connect(self.export_to_pdf)
        actions_layout.addWidget(self.export_pdf_btn)
        
        parent_layout.addWidget(actions_group)
        
    def create_info_section(self, parent_layout):
        """Create information section explaining report functionality."""
        info_group = QGroupBox("ℹ️ Report Information")
        info_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 11px;
                border: 2px solid #17a2b8;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #17a2b8;
            }
        """)
        
        info_layout = QVBoxLayout(info_group)
        info_layout.setSpacing(8)
        
        info_text = QLabel(
            "📋 <b>Reports are generated from your SQLite database data</b><br>"
            "💾 <b>Data Storage:</b> All business data (products, sales, purchases) is permanently saved in SQLite<br>"
            "📄 <b>Report Purpose:</b> Generate PDF/Excel reports for analysis, printing, or sharing<br>"
            "🔄 <b>Real-time:</b> Reports always show current data from your database<br>"
            "💡 <b>Tip:</b> Use reports to analyze trends, prepare for meetings, or share with stakeholders"
        )
        info_text.setFont(QFont("Segoe UI", 9))
        info_text.setStyleSheet("color: #495057; line-height: 1.4;")
        info_text.setWordWrap(True)
        info_layout.addWidget(info_text)
        
        parent_layout.addWidget(info_group)
        
    def create_report_preview(self, parent_layout):
        """Create report preview table."""
        preview_group = QGroupBox("Report Preview")
        preview_layout = QVBoxLayout(preview_group)
        
        self.report_table = QTableWidget()
        self.report_table.setAlternatingRowColors(True)
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        preview_layout.addWidget(self.report_table)
        
        parent_layout.addWidget(preview_group)
        
    def set_quick_date_range(self, period):
        """Set date range based on quick select buttons."""
        today = QDate.currentDate()
        
        if period == "today":
            self.from_date.setDate(today)
            self.to_date.setDate(today)
        elif period == "week":
            self.from_date.setDate(today.addDays(-7))
            self.to_date.setDate(today)
        elif period == "month":
            self.from_date.setDate(today.addDays(-30))
            self.to_date.setDate(today)
        elif period == "year":
            self.from_date.setDate(today.addDays(-365))
            self.to_date.setDate(today)
            
    def on_report_type_changed(self):
        """Handle report type change."""
        # Clear the table when report type changes
        self.report_table.clear()
        self.report_table.setRowCount(0)
        self.report_table.setColumnCount(0)
        
    def generate_report(self):
        """Generate and display the selected report."""
        try:
            report_type = self.report_type_combo.currentText()
            from_date = self.from_date.date().toString("yyyy-MM-dd")
            to_date = self.to_date.date().toString("yyyy-MM-dd")
            
            if report_type == "Stock Report":
                self.generate_stock_report()
            elif report_type == "Sales Report":
                self.generate_sales_report(from_date, to_date)
            elif report_type == "Purchase Report":
                self.generate_purchase_report(from_date, to_date)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate report: {str(e)}")
            
    def generate_stock_report(self):
        """Generate stock report."""
        try:
            products = self.db_manager.get_products()
            
            # Set up table
            self.report_table.setColumnCount(6)
            self.report_table.setHorizontalHeaderLabels([
                "ID", "Name", "Category", "Stock", "Purchase Price", "Stock Value"
            ])
            
            self.report_table.setRowCount(len(products))
            
            total_stock_value = 0
            
            for row, product in enumerate(products):
                stock_value = product['qty'] * product['purchase_price']
                total_stock_value += stock_value
                
                self.report_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
                self.report_table.setItem(row, 1, QTableWidgetItem(product['name']))
                self.report_table.setItem(row, 2, QTableWidgetItem(product['category']))
                self.report_table.setItem(row, 3, QTableWidgetItem(str(product['qty'])))
                self.report_table.setItem(row, 4, QTableWidgetItem(f"${product['purchase_price']:.2f}"))
                self.report_table.setItem(row, 5, QTableWidgetItem(f"${stock_value:.2f}"))
                
            # Add summary row
            self.report_table.insertRow(len(products))
            self.report_table.setItem(len(products), 4, QTableWidgetItem("TOTAL:"))
            self.report_table.setItem(len(products), 5, QTableWidgetItem(f"${total_stock_value:.2f}"))
            
            # Style the total row
            for col in range(6):
                item = self.report_table.item(len(products), col)
                if item:
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                    
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate stock report: {str(e)}")
            
    def generate_sales_report(self, from_date, to_date):
        """Generate sales report."""
        try:
            sales = self.db_manager.get_sales(from_date, to_date)
            
            # Set up table
            self.report_table.setColumnCount(5)
            self.report_table.setHorizontalHeaderLabels([
                "ID", "Date", "Customer", "Items", "Total"
            ])
            
            self.report_table.setRowCount(len(sales))
            
            total_sales = 0
            
            for row, sale in enumerate(sales):
                # Get item count
                items = self.db_manager.get_sale_items(sale['id'])
                item_count = len(items)
                
                # Format date
                date_str = datetime.fromisoformat(sale['date']).strftime("%Y-%m-%d %H:%M")
                
                total_sales += sale['total']
                
                self.report_table.setItem(row, 0, QTableWidgetItem(str(sale['id'])))
                self.report_table.setItem(row, 1, QTableWidgetItem(date_str))
                self.report_table.setItem(row, 2, QTableWidgetItem(sale['customer'] or "Walk-in"))
                self.report_table.setItem(row, 3, QTableWidgetItem(str(item_count)))
                self.report_table.setItem(row, 4, QTableWidgetItem(f"${sale['total']:.2f}"))
                
            # Add summary row
            self.report_table.insertRow(len(sales))
            self.report_table.setItem(len(sales), 3, QTableWidgetItem("TOTAL:"))
            self.report_table.setItem(len(sales), 4, QTableWidgetItem(f"${total_sales:.2f}"))
            
            # Style the total row
            for col in range(5):
                item = self.report_table.item(len(sales), col)
                if item:
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                    
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate sales report: {str(e)}")
            
    def generate_purchase_report(self, from_date, to_date):
        """Generate purchase report."""
        try:
            purchases = self.db_manager.get_purchases(from_date, to_date)
            
            # Set up table
            self.report_table.setColumnCount(5)
            self.report_table.setHorizontalHeaderLabels([
                "ID", "Date", "Supplier", "Items", "Total"
            ])
            
            self.report_table.setRowCount(len(purchases))
            
            total_purchases = 0
            
            for row, purchase in enumerate(purchases):
                # Get item count
                items = self.db_manager.get_purchase_items(purchase['id'])
                item_count = len(items)
                
                # Format date
                date_str = datetime.fromisoformat(purchase['date']).strftime("%Y-%m-%d %H:%M")
                
                total_purchases += purchase['total']
                
                self.report_table.setItem(row, 0, QTableWidgetItem(str(purchase['id'])))
                self.report_table.setItem(row, 1, QTableWidgetItem(date_str))
                self.report_table.setItem(row, 2, QTableWidgetItem(purchase['supplier'] or "Unknown"))
                self.report_table.setItem(row, 3, QTableWidgetItem(str(item_count)))
                self.report_table.setItem(row, 4, QTableWidgetItem(f"${purchase['total']:.2f}"))
                
            # Add summary row
            self.report_table.insertRow(len(purchases))
            self.report_table.setItem(len(purchases), 3, QTableWidgetItem("TOTAL:"))
            self.report_table.setItem(len(purchases), 4, QTableWidgetItem(f"${total_purchases:.2f}"))
            
            # Style the total row
            for col in range(5):
                item = self.report_table.item(len(purchases), col)
                if item:
                    item.setFont(QFont("Arial", 10, QFont.Bold))
                    
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate purchase report: {str(e)}")
            
    def export_to_excel(self):
        """Export current report to Excel."""
        if self.report_table.rowCount() == 0:
            QMessageBox.warning(self, "No Data", "Please generate a report first.")
            return
            
        try:
            # Ask user for save location
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Save Excel Report", 
                f"{self.report_type_combo.currentText().lower().replace(' ', '_')}.xlsx",
                "Excel Files (*.xlsx)"
            )
            
            if file_path:
                report_type = self.report_type_combo.currentText()
                from_date = self.from_date.date().toString("yyyy-MM-dd")
                to_date = self.to_date.date().toString("yyyy-MM-dd")
                
                if report_type == "Stock Report":
                    generator = StockReportGenerator()
                    generator.export_to_excel(self.db_manager, file_path)
                elif report_type == "Sales Report":
                    generator = SalesReportGenerator()
                    generator.export_to_excel(self.db_manager, file_path, from_date, to_date)
                elif report_type == "Purchase Report":
                    generator = PurchaseReportGenerator()
                    generator.export_to_excel(self.db_manager, file_path, from_date, to_date)
                    
                QMessageBox.information(self, "Success", f"Report exported to: {file_path}")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export to Excel: {str(e)}")
            
    def export_to_pdf(self):
        """Export current report to PDF."""
        if self.report_table.rowCount() == 0:
            QMessageBox.warning(self, "No Data", "Please generate a report first.")
            return
            
        try:
            # Ask user for save location
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Save PDF Report", 
                f"{self.report_type_combo.currentText().lower().replace(' ', '_')}.pdf",
                "PDF Files (*.pdf)"
            )
            
            if file_path:
                report_type = self.report_type_combo.currentText()
                from_date = self.from_date.date().toString("yyyy-MM-dd")
                to_date = self.to_date.date().toString("yyyy-MM-dd")
                
                if report_type == "Stock Report":
                    generator = StockReportGenerator()
                    generator.export_to_pdf(self.db_manager, file_path)
                elif report_type == "Sales Report":
                    generator = SalesReportGenerator()
                    generator.export_to_pdf(self.db_manager, file_path, from_date, to_date)
                elif report_type == "Purchase Report":
                    generator = PurchaseReportGenerator()
                    generator.export_to_pdf(self.db_manager, file_path, from_date, to_date)
                    
                QMessageBox.information(self, "Success", f"Report exported to: {file_path}")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export to PDF: {str(e)}")
