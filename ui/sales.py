"""
Sales widget for Inventory Management System.
Handles sales transactions and invoice generation.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QLineEdit, QPushButton, QTableWidget,
                             QTableWidgetItem, QHeaderView, QMessageBox,
                             QDialog, QFormLayout, QDoubleSpinBox, QSpinBox,
                             QComboBox, QDialogButtonBox, QGroupBox, QDateEdit,
                             QTextEdit, QFrame)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont
from datetime import datetime
import os

# No invoice generation needed for now - just data entry


class SaleItemDialog(QDialog):
    """Dialog for adding items to a sale."""
    
    def __init__(self, parent=None, products=None):
        super().__init__(parent)
        self.products = products or []
        self.init_ui()
        
    def init_ui(self):
        """Initialize the dialog UI."""
        self.setWindowTitle("Add Item to Sale")
        self.setModal(True)
        self.resize(400, 200)
        
        layout = QVBoxLayout(self)
        
        # Form group
        form_group = QGroupBox("Item Information")
        form_layout = QFormLayout(form_group)
        
        # Product selection
        self.product_combo = QComboBox()
        for product in self.products:
            self.product_combo.addItem(f"{product['name']} (Stock: {product['qty']})", product)
        form_layout.addRow("Product:", self.product_combo)
        
        # Quantity
        self.qty_spin = QSpinBox()
        self.qty_spin.setMinimum(1)
        self.qty_spin.setMaximum(999)
        form_layout.addRow("Quantity:", self.qty_spin)
        
        # Price (auto-filled from product)
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setMinimum(0.0)
        self.price_spin.setMaximum(999999.99)
        self.price_spin.setDecimals(2)
        self.price_spin.setPrefix("₹")
        form_layout.addRow("Price:", self.price_spin)
        
        layout.addWidget(form_group)
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        # Connect product selection to price update
        self.product_combo.currentIndexChanged.connect(self.on_product_changed)
        self.on_product_changed()  # Initialize price
        
    def on_product_changed(self):
        """Update price when product selection changes."""
        if self.product_combo.currentData():
            product = self.product_combo.currentData()
            self.price_spin.setValue(product['sell_price'])
            self.qty_spin.setMaximum(product['qty'])
            
    def get_item_data(self):
        """Get item data from the form."""
        product = self.product_combo.currentData()
        return {
            'product_id': product['id'],
            'product_name': product['name'],
            'qty': self.qty_spin.value(),
            'price': self.price_spin.value()
        }


class NewSaleDialog(QDialog):
    """Dialog for creating a new sale."""
    
    def __init__(self, parent=None, db_manager=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.sale_items = []
        self.init_ui()
        self.load_products()
        
    def init_ui(self):
        """Initialize the dialog UI."""
        self.setWindowTitle("New Sale")
        self.setModal(True)
        self.resize(600, 500)
        
        layout = QVBoxLayout(self)
        
        # Customer information
        customer_group = QGroupBox("Customer Information")
        customer_layout = QFormLayout(customer_group)
        
        self.customer_edit = QLineEdit()
        self.customer_edit.setPlaceholderText("Enter customer name (optional)")
        customer_layout.addRow("Customer:", self.customer_edit)
        
        layout.addWidget(customer_group)
        
        # Sale items
        items_group = QGroupBox("Sale Items")
        items_layout = QVBoxLayout(items_group)
        
        # Items table
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(5)
        self.items_table.setHorizontalHeaderLabels([
            "Product", "Quantity", "Price", "Total", "Action"
        ])
        self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.items_table.setMaximumHeight(200)
        items_layout.addWidget(self.items_table)
        
        # Add item button
        self.add_item_button = QPushButton("Add Item")
        self.add_item_button.clicked.connect(self.add_item)
        items_layout.addWidget(self.add_item_button)
        
        layout.addWidget(items_group)
        
        # Totals section
        totals_group = QGroupBox("Sale Totals")
        totals_layout = QGridLayout(totals_group)
        
        totals_layout.addWidget(QLabel("Subtotal:"), 0, 0)
        self.subtotal_label = QLabel("₹0.00")
        self.subtotal_label.setFont(QFont("Arial", 10, QFont.Bold))
        totals_layout.addWidget(self.subtotal_label, 0, 1)
        
        totals_layout.addWidget(QLabel("Discount:"), 1, 0)
        self.discount_spin = QDoubleSpinBox()
        self.discount_spin.setMinimum(0.0)
        self.discount_spin.setMaximum(999999.99)
        self.discount_spin.setDecimals(2)
        self.discount_spin.setPrefix("₹")
        self.discount_spin.valueChanged.connect(self.update_totals)
        totals_layout.addWidget(self.discount_spin, 1, 1)
        
        totals_layout.addWidget(QLabel("Tax:"), 2, 0)
        self.tax_spin = QDoubleSpinBox()
        self.tax_spin.setMinimum(0.0)
        self.tax_spin.setMaximum(999999.99)
        self.tax_spin.setDecimals(2)
        self.tax_spin.setPrefix("₹")
        self.tax_spin.valueChanged.connect(self.update_totals)
        totals_layout.addWidget(self.tax_spin, 2, 1)
        
        totals_layout.addWidget(QLabel("Total:"), 3, 0)
        self.total_label = QLabel("₹0.00")
        self.total_label.setFont(QFont("Arial", 12, QFont.Bold))
        totals_layout.addWidget(self.total_label, 3, 1)
        
        layout.addWidget(totals_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_button = QPushButton("Save Sale")
        self.save_button.setStyleSheet("""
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
        self.save_button.clicked.connect(self.save_sale)
        button_layout.addWidget(self.save_button)
        
        button_box = QDialogButtonBox(QDialogButtonBox.Cancel)
        button_box.rejected.connect(self.reject)
        button_layout.addWidget(button_box)
        
        layout.addLayout(button_layout)
        
    def load_products(self):
        """Load available products."""
        try:
            self.products = self.db_manager.get_products()
            # Filter products with stock > 0
            self.products = [p for p in self.products if p['qty'] > 0]
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load products: {str(e)}")
            self.products = []
            
    def add_item(self):
        """Add an item to the sale."""
        if not self.products:
            QMessageBox.warning(self, "No Products", "No products available with stock.")
            return
            
        dialog = SaleItemDialog(self, self.products)
        if dialog.exec_() == QDialog.Accepted:
            item_data = dialog.get_item_data()
            
            # Check if product already exists in sale
            for i, existing_item in enumerate(self.sale_items):
                if existing_item['product_id'] == item_data['product_id']:
                    # Update existing item
                    self.sale_items[i]['qty'] += item_data['qty']
                    self.update_items_table()
                    self.update_totals()
                    return
                    
            # Add new item
            self.sale_items.append(item_data)
            self.update_items_table()
            self.update_totals()
            
    def update_items_table(self):
        """Update the items table display."""
        self.items_table.setRowCount(len(self.sale_items))
        
        for row, item in enumerate(self.sale_items):
            self.items_table.setItem(row, 0, QTableWidgetItem(item['product_name']))
            self.items_table.setItem(row, 1, QTableWidgetItem(str(item['qty'])))
            self.items_table.setItem(row, 2, QTableWidgetItem(f"₹{item['price']:.2f}"))
            self.items_table.setItem(row, 3, QTableWidgetItem(f"₹{item['qty'] * item['price']:.2f}"))
            
            # Remove button
            remove_button = QPushButton("Remove")
            remove_button.clicked.connect(lambda checked, r=row: self.remove_item(r))
            self.items_table.setCellWidget(row, 4, remove_button)
            
    def remove_item(self, row):
        """Remove an item from the sale."""
        if 0 <= row < len(self.sale_items):
            del self.sale_items[row]
            self.update_items_table()
            self.update_totals()
            
    def update_totals(self):
        """Update the totals display."""
        subtotal = sum(item['qty'] * item['price'] for item in self.sale_items)
        discount = self.discount_spin.value()
        tax = self.tax_spin.value()
        total = subtotal - discount + tax
        
        self.subtotal_label.setText(f"₹{subtotal:.2f}")
        self.total_label.setText(f"₹{total:.2f}")
        
    def save_sale(self):
        """Save the sale to database."""
        if not self.sale_items:
            QMessageBox.warning(self, "No Items", "Please add at least one item to the sale.")
            return
            
        try:
            customer = self.customer_edit.text().strip() or "Walk-in Customer"
            discount = self.discount_spin.value()
            tax = self.tax_spin.value()
            
            # Save to database
            sale_id = self.db_manager.add_sale(customer, self.sale_items, discount, tax)
            
            QMessageBox.information(self, "Success", "Sale saved successfully!")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save sale: {str(e)}")
            



class SalesWidget(QWidget):
    """Sales management widget."""
    
    # Signal emitted when data changes
    data_changed = pyqtSignal(str)
    
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
        self.refresh_data()
        
    def init_ui(self):
        """Initialize the sales UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Header section with title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(0)
        
        # Title
        title = QLabel("Sales Management")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin: 0;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Controls section
        self.create_controls_section(layout)
        
        # Sales table
        self.create_sales_table(layout)
        
    def create_controls_section(self, parent_layout):
        """Create the controls section with filters and buttons."""
        controls_frame = QFrame()
        controls_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 12px;
            }
        """)
        
        controls_layout = QHBoxLayout(controls_frame)
        controls_layout.setSpacing(12)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        
        # Date filters
        date_layout = QHBoxLayout()
        date_layout.setSpacing(8)
        
        from_label = QLabel("From:")
        from_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        from_label.setStyleSheet("color: #495057;")
        date_layout.addWidget(from_label)
        
        self.from_date = QDateEdit()
        self.from_date.setDate(QDate.currentDate().addDays(-30))
        self.from_date.setStyleSheet("""
            QDateEdit {
                padding: 6px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: white;
                font-size: 9px;
                min-width: 100px;
            }
            QDateEdit:focus {
                border-color: #007bff;
            }
        """)
        self.from_date.dateChanged.connect(self.on_date_filter_changed)
        date_layout.addWidget(self.from_date)
        
        to_label = QLabel("To:")
        to_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        to_label.setStyleSheet("color: #495057;")
        date_layout.addWidget(to_label)
        
        self.to_date = QDateEdit()
        self.to_date.setDate(QDate.currentDate())
        self.to_date.setStyleSheet("""
            QDateEdit {
                padding: 6px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: white;
                font-size: 9px;
                min-width: 100px;
            }
            QDateEdit:focus {
                border-color: #007bff;
            }
        """)
        self.to_date.dateChanged.connect(self.on_date_filter_changed)
        date_layout.addWidget(self.to_date)
        
        # Add "Show All" button to reset date filters
        show_all_btn = QPushButton("Show All")
        show_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                border: none;
                padding: 4px 8px;
                border-radius: 3px;
                font-weight: bold;
                font-size: 8px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #138496;
            }
        """)
        show_all_btn.clicked.connect(self.show_all_sales)
        date_layout.addWidget(show_all_btn)
        
        controls_layout.addLayout(date_layout)
        controls_layout.addStretch()
        
        # Action buttons
        self.new_sale_button = QPushButton("New Sale")
        self.new_sale_button.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 9px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.new_sale_button.clicked.connect(self.new_sale)
        controls_layout.addWidget(self.new_sale_button)
        
        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 9px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        self.refresh_button.clicked.connect(self.refresh_data)
        controls_layout.addWidget(self.refresh_button)
        
        parent_layout.addWidget(controls_frame)
        
    def create_sales_table(self, parent_layout):
        """Create the sales table."""
        table_frame = QFrame()
        table_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 6px;
            }
        """)
        
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)
        
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(6)
        self.sales_table.setHorizontalHeaderLabels([
            "ID", "Date", "Customer", "Items", "Total", "Action"
        ])
        
        # Configure table
        header = self.sales_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Date
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # Customer
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Items
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Total
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Action
        
        self.sales_table.setAlternatingRowColors(True)
        self.sales_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.sales_table.setSelectionMode(QTableWidget.SingleSelection)
        
        # Professional table styling
        self.sales_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #dee2e6;
                background-color: white;
                alternate-background-color: #f8f9fa;
                selection-background-color: #e3f2fd;
                border: none;
            }
            QHeaderView::section {
                background-color: #e9ecef;
                color: #495057;
                font-weight: bold;
                padding: 8px 6px;
                border: none;
                border-bottom: 1px solid #dee2e6;
                font-size: 9px;
            }
            QTableWidget::item {
                padding: 6px;
                border-bottom: 1px solid #f1f3f4;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: #212529;
            }
        """)
        
        table_layout.addWidget(self.sales_table)
        parent_layout.addWidget(table_frame)
        
    def refresh_data(self):
        """Refresh sales data from database."""
        try:
            # Get date range
            from_date = self.from_date.date().toString("yyyy-MM-dd")
            to_date = self.to_date.date().toString("yyyy-MM-dd")
            
            print(f"Refreshing sales data from {from_date} to {to_date}")
            
            # Get sales from database
            sales = self.db_manager.get_sales(from_date, to_date)
            
            print(f"Found {len(sales)} sales in date range")
            
            # Update table
            self.sales_table.setRowCount(len(sales))
            
            for row, sale in enumerate(sales):
                # Format date
                date_str = datetime.fromisoformat(sale['date']).strftime("%Y-%m-%d %H:%M")
                
                # Get item count
                items = self.db_manager.get_sale_items(sale['id'])
                item_count = len(items)
                
                self.sales_table.setItem(row, 0, QTableWidgetItem(str(sale['id'])))
                self.sales_table.setItem(row, 1, QTableWidgetItem(date_str))
                self.sales_table.setItem(row, 2, QTableWidgetItem(sale['customer'] or "Walk-in"))
                self.sales_table.setItem(row, 3, QTableWidgetItem(str(item_count)))
                self.sales_table.setItem(row, 4, QTableWidgetItem(f"₹{sale['total']:.2f}"))
                
                # View details button
                view_button = QPushButton("View Details")
                view_button.clicked.connect(lambda checked, s=sale: self.view_sale_details(s))
                self.sales_table.setCellWidget(row, 5, view_button)
                
        except Exception as e:
            print(f"Error refreshing sales data: {e}")
            QMessageBox.critical(self, "Error", f"Failed to refresh sales: {str(e)}")
            
    def on_date_filter_changed(self):
        """Handle date filter changes."""
        self.refresh_data()
        
    def show_all_sales(self):
        """Show all sales regardless of date range."""
        try:
            # Get all sales from database
            sales = self.db_manager.get_all_sales()
            
            print(f"show_all_sales: Found {len(sales)} total sales")
            
            # Update table
            self.sales_table.setRowCount(len(sales))
            
            for row, sale in enumerate(sales):
                # Format date
                date_str = datetime.fromisoformat(sale['date']).strftime("%Y-%m-%d %H:%M")
                
                # Get item count
                items = self.db_manager.get_sale_items(sale['id'])
                item_count = len(items)
                
                self.sales_table.setItem(row, 0, QTableWidgetItem(str(sale['id'])))
                self.sales_table.setItem(row, 1, QTableWidgetItem(date_str))
                self.sales_table.setItem(row, 2, QTableWidgetItem(sale['customer'] or "Walk-in"))
                self.sales_table.setItem(row, 3, QTableWidgetItem(str(item_count)))
                self.sales_table.setItem(row, 4, QTableWidgetItem(f"₹{sale['total']:.2f}"))
                
                # View details button
                view_button = QPushButton("View Details")
                view_button.clicked.connect(lambda checked, s=sale: self.view_sale_details(s))
                self.sales_table.setCellWidget(row, 5, view_button)
                
        except Exception as e:
            print(f"Error in show_all_sales: {e}")
            QMessageBox.critical(self, "Error", f"Failed to load all sales: {str(e)}")
        
    def new_sale(self):
        """Create a new sale."""
        dialog = NewSaleDialog(self, self.db_manager)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_data()
            # Emit signal to notify other widgets (affects stock)
            self.data_changed.emit('sale')
            
    def view_sale_details(self, sale):
        """View details of a specific sale."""
        try:
            items = self.db_manager.get_sale_items(sale['id'])
            
            # Create details dialog
            dialog = QDialog(self)
            dialog.setWindowTitle(f"Sale Details - #{sale['id']}")
            dialog.setModal(True)
            dialog.resize(500, 400)
            
            layout = QVBoxLayout(dialog)
            
            # Sale info
            info_text = f"""
            <h3>Sale #{sale['id']}</h3>
            <p><b>Date:</b> {datetime.fromisoformat(sale['date']).strftime('%Y-%m-%d %H:%M')}</p>
            <p><b>Customer:</b> {sale['customer'] or 'Walk-in'}</p>
                            <p><b>Discount:</b> ₹{sale['discount']:.2f}</p>
                <p><b>Tax:</b> ₹{sale['tax']:.2f}</p>
                <p><b>Total:</b> ₹{sale['total']:.2f}</p>
            """
            
            info_label = QLabel(info_text)
            layout.addWidget(info_label)
            
            # Items table
            items_table = QTableWidget()
            items_table.setColumnCount(4)
            items_table.setHorizontalHeaderLabels(["Product", "Quantity", "Price", "Total"])
            items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            
            items_table.setRowCount(len(items))
            for row, item in enumerate(items):
                items_table.setItem(row, 0, QTableWidgetItem(item['product_name']))
                items_table.setItem(row, 1, QTableWidgetItem(str(item['qty'])))
                items_table.setItem(row, 2, QTableWidgetItem(f"₹{item['price']:.2f}"))
                items_table.setItem(row, 3, QTableWidgetItem(f"₹{item['qty'] * item['price']:.2f}"))
                
            layout.addWidget(items_table)
            
            # Close button
            close_button = QPushButton("Close")
            close_button.clicked.connect(dialog.accept)
            layout.addWidget(close_button)
            
            dialog.exec_()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load sale details: {str(e)}")
