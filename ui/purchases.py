"""
Purchases widget for Inventory Management System.
Handles purchase transactions and stock management.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QLineEdit, QPushButton, QTableWidget,
                             QTableWidgetItem, QHeaderView, QMessageBox,
                             QDialog, QFormLayout, QDoubleSpinBox, QSpinBox,
                             QComboBox, QDialogButtonBox, QGroupBox, QDateEdit, QFrame)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont
from datetime import datetime


class PurchaseItemDialog(QDialog):
    """Dialog for adding items to a purchase."""
    
    def __init__(self, parent=None, products=None, db_manager=None):
        super().__init__(parent)
        self.products = products or []
        self.db_manager = db_manager
        self.init_ui()
        
    def init_ui(self):
        """Initialize the dialog UI."""
        self.setWindowTitle("Add Item to Purchase")
        self.setModal(True)
        self.resize(500, 300)
        
        layout = QVBoxLayout(self)
        
        # Product selection group
        product_group = QGroupBox("Product Selection")
        product_layout = QVBoxLayout(product_group)
        
        # Existing product selection
        existing_label = QLabel("Select Existing Product:")
        existing_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        product_layout.addWidget(existing_label)
        
        self.product_combo = QComboBox()
        self.product_combo.addItem("-- Select Existing Product --", None)
        for product in self.products:
            self.product_combo.addItem(f"{product['name']} (Current Stock: {product['qty']})", product)
        self.product_combo.setStyleSheet("""
            QComboBox {
                padding: 6px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: white;
                font-size: 9px;
                min-width: 200px;
            }
            QComboBox:focus {
                border-color: #007bff;
            }
        """)
        self.product_combo.currentIndexChanged.connect(self.on_product_changed)
        product_layout.addWidget(self.product_combo)
        
        # OR separator
        or_label = QLabel("OR")
        or_label.setAlignment(Qt.AlignCenter)
        or_label.setStyleSheet("color: #6c757d; font-weight: bold; margin: 10px 0;")
        product_layout.addWidget(or_label)
        
        # New product creation
        new_label = QLabel("Create New Product:")
        new_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        product_layout.addWidget(new_label)
        
        # New product form
        new_product_layout = QFormLayout()
        new_product_layout.setSpacing(8)
        
        self.new_product_name = QLineEdit()
        self.new_product_name.setPlaceholderText("Enter new product name")
        self.new_product_name.setStyleSheet("""
            QLineEdit {
                padding: 6px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: #f8f9fa;
                color: #6c757d;
            }
            QLineEdit:enabled {
                background-color: white;
                color: #212529;
            }
        """)
        self.new_product_name.textChanged.connect(self.on_new_product_changed)
        new_product_layout.addRow("Product Name:", self.new_product_name)
        
        self.new_product_category = QLineEdit()
        self.new_product_category.setPlaceholderText("Enter category")
        self.new_product_category.setStyleSheet("""
            QLineEdit {
                padding: 6px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: #f8f9fa;
                color: #6c757d;
            }
            QLineEdit:enabled {
                background-color: white;
                color: #212529;
            }
        """)
        self.new_product_category.textChanged.connect(self.on_new_product_changed)
        new_product_layout.addRow("Category:", self.new_product_category)
        
        product_layout.addLayout(new_product_layout)
        layout.addWidget(product_group)
        
        # Item details group
        details_group = QGroupBox("Purchase Details")
        details_layout = QFormLayout(details_group)
        
        # Quantity
        self.qty_spin = QSpinBox()
        self.qty_spin.setMinimum(1)
        self.qty_spin.setMaximum(9999)
        details_layout.addRow("Quantity:", self.qty_spin)
        
        # Purchase price
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setMinimum(0.0)
        self.price_spin.setMaximum(999999.99)
        self.price_spin.setDecimals(2)
        self.price_spin.setPrefix("₹")
        details_layout.addRow("Purchase Price:", self.price_spin)
        
        layout.addWidget(details_group)
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        # Initialize state
        self.is_new_product = False
        self.on_product_changed()
        
    def on_product_changed(self):
        """Update price when existing product selection changes."""
        if self.product_combo.currentData():
            product = self.product_combo.currentData()
            self.price_spin.setValue(product['purchase_price'])
            self.is_new_product = False
            # Disable new product fields
            self.new_product_name.setEnabled(False)
            self.new_product_category.setEnabled(False)
        else:
            self.is_new_product = True
            # Enable new product fields
            self.new_product_name.setEnabled(True)
            self.new_product_category.setEnabled(True)
            self.price_spin.setValue(0.0)
            
    def on_new_product_changed(self):
        """Handle new product field changes."""
        if self.new_product_name.text().strip() and self.new_product_category.text().strip():
            self.is_new_product = True
            # Clear existing product selection
            self.product_combo.setCurrentIndex(0)
            
    def get_item_data(self):
        """Get item data from the form."""
        if self.is_new_product:
            # Create new product
            name = self.new_product_name.text().strip()
            category = self.new_product_category.text().strip()
            qty = self.qty_spin.value()
            price = self.price_spin.value()
            
            if not name or not category:
                return None
                
            # Add new product to database
            try:
                product_id = self.db_manager.add_product(name, category, qty, price, price)
                return {
                    'product_id': product_id,
                    'product_name': name,
                    'qty': qty,
                    'price': price,
                    'is_new': True
                }
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create new product: {str(e)}")
                return None
        else:
            # Use existing product
            product = self.product_combo.currentData()
            if not product:
                return None
            return {
                'product_id': product['id'],
                'product_name': product['name'],
                'qty': self.qty_spin.value(),
                'price': self.price_spin.value(),
                'is_new': False
            }
            
    def accept(self):
        """Validate and accept the dialog."""
        # Check if we have valid data
        if self.is_new_product:
            if not self.new_product_name.text().strip():
                QMessageBox.warning(self, "Validation Error", "Product name is required!")
                return
            if not self.new_product_category.text().strip():
                QMessageBox.warning(self, "Validation Error", "Category is required!")
                return
        else:
            if not self.product_combo.currentData():
                QMessageBox.warning(self, "Validation Error", "Please select a product or create a new one!")
                return
                
        if self.qty_spin.value() <= 0:
            QMessageBox.warning(self, "Validation Error", "Quantity must be greater than 0!")
            return
            
        if self.price_spin.value() <= 0:
            QMessageBox.warning(self, "Validation Error", "Price must be greater than 0!")
            return
            
        super().accept()


class NewPurchaseDialog(QDialog):
    """Dialog for creating a new purchase."""
    
    def __init__(self, parent=None, db_manager=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.purchase_items = []
        self.init_ui()
        self.load_products()
        
    def init_ui(self):
        """Initialize the dialog UI."""
        self.setWindowTitle("New Purchase")
        self.setModal(True)
        self.resize(600, 500)
        
        layout = QVBoxLayout(self)
        
        # Supplier information
        supplier_group = QGroupBox("Supplier Information")
        supplier_layout = QFormLayout(supplier_group)
        
        self.supplier_edit = QLineEdit()
        self.supplier_edit.setPlaceholderText("Enter supplier name")
        supplier_layout.addRow("Supplier:", self.supplier_edit)
        
        layout.addWidget(supplier_group)
        
        # Purchase items
        items_group = QGroupBox("Purchase Items")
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
        totals_group = QGroupBox("Purchase Totals")
        totals_layout = QGridLayout(totals_group)
        
        totals_layout.addWidget(QLabel("Total:"), 0, 0)
        self.total_label = QLabel("₹0.00")
        self.total_label.setFont(QFont("Arial", 12, QFont.Bold))
        totals_layout.addWidget(self.total_label, 0, 1)
        
        layout.addWidget(totals_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_button = QPushButton("Save Purchase")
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
        self.save_button.clicked.connect(self.save_purchase)
        button_layout.addWidget(self.save_button)
        
        button_box = QDialogButtonBox(QDialogButtonBox.Cancel)
        button_box.rejected.connect(self.reject)
        button_layout.addWidget(button_box)
        
        layout.addLayout(button_layout)
        
    def load_products(self):
        """Load available products."""
        try:
            self.products = self.db_manager.get_products()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load products: {str(e)}")
            self.products = []
            
        # Update the dialog's product list if it exists
        if hasattr(self, 'purchase_item_dialog') and self.purchase_item_dialog:
            self.purchase_item_dialog.products = self.products
            
    def add_item(self):
        """Add an item to the purchase."""
        dialog = PurchaseItemDialog(self, self.products, self.db_manager)
        if dialog.exec_() == QDialog.Accepted:
            item_data = dialog.get_item_data()
            
            if not item_data:
                return
                
            # Check if product already exists in purchase
            for i, existing_item in enumerate(self.purchase_items):
                if existing_item['product_id'] == item_data['product_id']:
                    # Update existing item
                    self.purchase_items[i]['qty'] += item_data['qty']
                    self.purchase_items[i]['price'] = item_data['price']  # Update to latest price
                    self.update_items_table()
                    self.update_totals()
                    return
                    
            # Add new item
            self.purchase_items.append(item_data)
            self.update_items_table()
            self.update_totals()
            
            # If this was a new product, refresh the products list
            if item_data.get('is_new', False):
                self.load_products()
            
    def update_items_table(self):
        """Update the items table display."""
        self.items_table.setRowCount(len(self.purchase_items))
        
        for row, item in enumerate(self.purchase_items):
            self.items_table.setItem(row, 0, QTableWidgetItem(item['product_name']))
            self.items_table.setItem(row, 1, QTableWidgetItem(str(item['qty'])))
            self.items_table.setItem(row, 2, QTableWidgetItem(f"₹{item['price']:.2f}"))
            self.items_table.setItem(row, 3, QTableWidgetItem(f"₹{item['qty'] * item['price']:.2f}"))
            
            # Remove button
            remove_button = QPushButton("Remove")
            remove_button.clicked.connect(lambda checked, r=row: self.remove_item(r))
            self.items_table.setCellWidget(row, 4, remove_button)
            
    def remove_item(self, row):
        """Remove an item from the purchase."""
        if 0 <= row < len(self.purchase_items):
            del self.purchase_items[row]
            self.update_items_table()
            self.update_totals()
            
    def update_totals(self):
        """Update the totals display."""
        total = sum(item['qty'] * item['price'] for item in self.purchase_items)
        self.total_label.setText(f"₹{total:.2f}")
        
    def save_purchase(self):
        """Save the purchase to database."""
        if not self.purchase_items:
            QMessageBox.warning(self, "No Items", "Please add at least one item to the purchase.")
            return
            
        supplier = self.supplier_edit.text().strip()
        if not supplier:
            QMessageBox.warning(self, "Missing Information", "Please enter supplier name.")
            return
            
        try:
            # Save to database
            purchase_id = self.db_manager.add_purchase(supplier, self.purchase_items)
            
            QMessageBox.information(self, "Success", "Purchase saved successfully!")
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save purchase: {str(e)}")


class PurchasesWidget(QWidget):
    """Purchases management widget."""
    
    # Signal emitted when data changes
    data_changed = pyqtSignal(str)
    
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
        self.refresh_data()
        
    def init_ui(self):
        """Initialize the purchases UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Header section with title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(0)
        
        # Title
        title = QLabel("Purchases Management")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin: 0;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Controls section
        self.create_controls_section(layout)
        
        # Purchases table
        self.create_purchases_table(layout)
        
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
                background-color: #f8f9fa;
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
        show_all_btn.clicked.connect(self.show_all_purchases)
        date_layout.addWidget(show_all_btn)
        
        controls_layout.addLayout(date_layout)
        controls_layout.addStretch()
        
        # Action buttons
        self.new_purchase_button = QPushButton("New Purchase")
        self.new_purchase_button.setStyleSheet("""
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
        self.new_purchase_button.clicked.connect(self.new_purchase)
        controls_layout.addWidget(self.new_purchase_button)
        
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
        
    def create_purchases_table(self, parent_layout):
        """Create the purchases table."""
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
        
        self.purchases_table = QTableWidget()
        self.purchases_table.setColumnCount(6)
        self.purchases_table.setHorizontalHeaderLabels([
            "ID", "Date", "Supplier", "Items", "Total", "Action"
        ])
        
        # Configure table
        header = self.purchases_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Date
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # Supplier
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Items
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Total
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Action
        
        self.purchases_table.setAlternatingRowColors(True)
        self.purchases_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.purchases_table.setSelectionMode(QTableWidget.SingleSelection)
        
        # Professional table styling
        self.purchases_table.setStyleSheet("""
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
        
        table_layout.addWidget(self.purchases_table)
        parent_layout.addWidget(table_frame)
        
    def refresh_data(self):
        """Refresh purchases data from database."""
        try:
            # Get date range
            from_date = self.from_date.date().toString("yyyy-MM-dd")
            to_date = self.to_date.date().toString("yyyy-MM-dd")
            
            print(f"Refreshing purchases data from {from_date} to {to_date}")
            
            # Get purchases from database
            purchases = self.db_manager.get_purchases(from_date, to_date)
            
            print(f"Found {len(purchases)} purchases in date range")
            
            # Update table
            self.purchases_table.setRowCount(len(purchases))
            
            for row, purchase in enumerate(purchases):
                # Format date
                date_str = datetime.fromisoformat(purchase['date']).strftime("%Y-%m-%d %H:%M")
                
                # Get item count
                items = self.db_manager.get_purchase_items(purchase['id'])
                item_count = len(items)
                
                self.purchases_table.setItem(row, 0, QTableWidgetItem(str(purchase['id'])))
                self.purchases_table.setItem(row, 1, QTableWidgetItem(date_str))
                self.purchases_table.setItem(row, 2, QTableWidgetItem(purchase['supplier'] or "Unknown"))
                self.purchases_table.setItem(row, 3, QTableWidgetItem(str(item_count)))
                self.purchases_table.setItem(row, 4, QTableWidgetItem(f"₹{purchase['total']:.2f}"))
                
                # View details button
                view_button = QPushButton("View Details")
                view_button.clicked.connect(lambda checked, p=purchase: self.view_purchase_details(p))
                self.purchases_table.setCellWidget(row, 5, view_button)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to refresh purchases: {str(e)}")
            
    def on_date_filter_changed(self):
        """Handle date filter changes."""
        self.refresh_data()
        
    def show_all_purchases(self):
        """Show all purchases regardless of date range."""
        try:
            # Get all purchases from database
            purchases = self.db_manager.get_all_purchases()
            
            print(f"show_all_purchases: Found {len(purchases)} total purchases")
            
            # Update table
            self.purchases_table.setRowCount(len(purchases))
            
            for row, purchase in enumerate(purchases):
                # Format date
                date_str = datetime.fromisoformat(purchase['date']).strftime("%Y-%m-%d %H:%M")
                
                # Get item count
                items = self.db_manager.get_purchase_items(purchase['id'])
                item_count = len(items)
                
                self.purchases_table.setItem(row, 0, QTableWidgetItem(str(purchase['id'])))
                self.purchases_table.setItem(row, 1, QTableWidgetItem(date_str))
                self.purchases_table.setItem(row, 2, QTableWidgetItem(purchase['supplier'] or "Unknown"))
                self.purchases_table.setItem(row, 3, QTableWidgetItem(str(item_count)))
                self.purchases_table.setItem(row, 4, QTableWidgetItem(f"₹{purchase['total']:.2f}"))
                
                # View details button
                view_button = QPushButton("View Details")
                view_button.clicked.connect(lambda checked, p=purchase: self.view_purchase_details(p))
                self.purchases_table.setCellWidget(row, 5, view_button)
                
        except Exception as e:
            print(f"Error in show_all_purchases: {e}")
            QMessageBox.critical(self, "Error", f"Failed to load all purchases: {str(e)}")
        
    def new_purchase(self):
        """Create a new purchase."""
        dialog = NewPurchaseDialog(self, self.db_manager)
        if dialog.exec_() == QDialog.Accepted:
            self.refresh_data()
            # Emit signal to notify other widgets (affects stock)
            self.data_changed.emit('purchase')
            
    def view_purchase_details(self, purchase):
        """View details of a specific purchase."""
        try:
            items = self.db_manager.get_purchase_items(purchase['id'])
            
            # Create details dialog
            dialog = QDialog(self)
            dialog.setWindowTitle(f"Purchase Details - #{purchase['id']}")
            dialog.setModal(True)
            dialog.resize(500, 400)
            
            layout = QVBoxLayout(dialog)
            
            # Purchase info
            info_text = f"""
            <h3>Purchase #{purchase['id']}</h3>
            <p><b>Date:</b> {datetime.fromisoformat(purchase['date']).strftime('%Y-%m-%d %H:%M')}</p>
            <p><b>Supplier:</b> {purchase['supplier'] or 'Unknown'}</p>
                            <p><b>Total:</b> ₹{purchase['total']:.2f}</p>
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
            QMessageBox.critical(self, "Error", f"Failed to load purchase details: {str(e)}")
