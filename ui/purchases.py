"""
Purchases widget for Inventory Management System.
Handles purchase transactions and stock management.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QLineEdit, QPushButton, QTableWidget,
                             QTableWidgetItem, QHeaderView, QMessageBox,
                             QDialog, QFormLayout, QDoubleSpinBox, QSpinBox,
                             QComboBox, QDialogButtonBox, QGroupBox, QDateEdit)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont
from datetime import datetime


class PurchaseItemDialog(QDialog):
    """Dialog for adding items to a purchase."""
    
    def __init__(self, parent=None, products=None):
        super().__init__(parent)
        self.products = products or []
        self.init_ui()
        
    def init_ui(self):
        """Initialize the dialog UI."""
        self.setWindowTitle("Add Item to Purchase")
        self.setModal(True)
        self.resize(400, 200)
        
        layout = QVBoxLayout(self)
        
        # Form group
        form_group = QGroupBox("Item Information")
        form_layout = QFormLayout(form_group)
        
        # Product selection
        self.product_combo = QComboBox()
        for product in self.products:
            self.product_combo.addItem(f"{product['name']} (Current Stock: {product['qty']})", product)
        form_layout.addRow("Product:", self.product_combo)
        
        # Quantity
        self.qty_spin = QSpinBox()
        self.qty_spin.setMinimum(1)
        self.qty_spin.setMaximum(9999)
        form_layout.addRow("Quantity:", self.qty_spin)
        
        # Purchase price
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setMinimum(0.0)
        self.price_spin.setMaximum(999999.99)
        self.price_spin.setDecimals(2)
        self.price_spin.setPrefix("₹")
        form_layout.addRow("Purchase Price:", self.price_spin)
        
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
            self.price_spin.setValue(product['purchase_price'])
            
    def get_item_data(self):
        """Get item data from the form."""
        product = self.product_combo.currentData()
        return {
            'product_id': product['id'],
            'product_name': product['name'],
            'qty': self.qty_spin.value(),
            'price': self.price_spin.value()
        }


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
            
    def add_item(self):
        """Add an item to the purchase."""
        if not self.products:
            QMessageBox.warning(self, "No Products", "No products available.")
            return
            
        dialog = PurchaseItemDialog(self, self.products)
        if dialog.exec_() == QDialog.Accepted:
            item_data = dialog.get_item_data()
            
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
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Purchases Management")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Controls section
        self.create_controls_section(layout)
        
        # Purchases table
        self.create_purchases_table(layout)
        
    def create_controls_section(self, parent_layout):
        """Create the controls section with filters and buttons."""
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(10)
        
        # Date filters
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("From:"))
        self.from_date = QDateEdit()
        self.from_date.setDate(QDate.currentDate().addDays(-30))
        self.from_date.dateChanged.connect(self.on_date_filter_changed)
        date_layout.addWidget(self.from_date)
        
        date_layout.addWidget(QLabel("To:"))
        self.to_date = QDateEdit()
        self.to_date.setDate(QDate.currentDate())
        self.to_date.dateChanged.connect(self.on_date_filter_changed)
        date_layout.addWidget(self.to_date)
        
        controls_layout.addLayout(date_layout)
        controls_layout.addStretch()
        
        # Action buttons
        self.new_purchase_button = QPushButton("New Purchase")
        self.new_purchase_button.setStyleSheet("""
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
        self.new_purchase_button.clicked.connect(self.new_purchase)
        controls_layout.addWidget(self.new_purchase_button)
        
        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.refresh_data)
        controls_layout.addWidget(self.refresh_button)
        
        parent_layout.addLayout(controls_layout)
        
    def create_purchases_table(self, parent_layout):
        """Create the purchases table."""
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
        
        parent_layout.addWidget(self.purchases_table)
        
    def refresh_data(self):
        """Refresh purchases data from database."""
        try:
            # Get date range
            from_date = self.from_date.date().toString("yyyy-MM-dd")
            to_date = self.to_date.date().toString("yyyy-MM-dd")
            
            # Get purchases from database
            purchases = self.db_manager.get_purchases(from_date, to_date)
            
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
