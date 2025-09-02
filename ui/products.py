"""
Products widget for Inventory Management System.
Handles product management including add, edit, delete operations.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QLineEdit, QPushButton, QTableWidget,
                             QTableWidgetItem, QHeaderView, QMessageBox,
                             QDialog, QFormLayout, QDoubleSpinBox, QSpinBox,
                             QComboBox, QDialogButtonBox, QGroupBox, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont


class ProductDialog(QDialog):
    """Dialog for adding/editing products."""
    
    def __init__(self, parent=None, product_data=None):
        super().__init__(parent)
        self.product_data = product_data
        self.init_ui()
        
    def init_ui(self):
        """Initialize the dialog UI."""
        self.setWindowTitle("Edit Product" if self.product_data else "Add Product")
        self.setModal(True)
        self.resize(400, 300)
        
        layout = QVBoxLayout(self)
        
        # Form group
        form_group = QGroupBox("Product Information")
        form_layout = QFormLayout(form_group)
        
        # Product name
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter product name")
        form_layout.addRow("Name:", self.name_edit)
        
        # Category
        self.category_edit = QLineEdit()
        self.category_edit.setPlaceholderText("Enter category")
        form_layout.addRow("Category:", self.category_edit)
        
        # Stock quantity
        self.qty_spin = QSpinBox()
        self.qty_spin.setMinimum(0)
        self.qty_spin.setMaximum(999999)
        form_layout.addRow("Stock Quantity:", self.qty_spin)
        
        # Purchase price
        self.purchase_price_spin = QDoubleSpinBox()
        self.purchase_price_spin.setMinimum(0.0)
        self.purchase_price_spin.setMaximum(999999.99)
        self.purchase_price_spin.setDecimals(2)
        self.purchase_price_spin.setPrefix("₹")
        form_layout.addRow("Purchase Price:", self.purchase_price_spin)
        
        # Selling price
        self.sell_price_spin = QDoubleSpinBox()
        self.sell_price_spin.setMinimum(0.0)
        self.sell_price_spin.setMaximum(999999.99)
        self.sell_price_spin.setDecimals(2)
        self.sell_price_spin.setPrefix("₹")
        form_layout.addRow("Selling Price:", self.sell_price_spin)
        
        layout.addWidget(form_group)
        
        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        # Load existing data if editing
        if self.product_data:
            self.load_product_data()
            
    def load_product_data(self):
        """Load existing product data into the form."""
        self.name_edit.setText(self.product_data['name'])
        self.category_edit.setText(self.product_data['category'])
        self.qty_spin.setValue(self.product_data['qty'])
        self.purchase_price_spin.setValue(self.product_data['purchase_price'])
        self.sell_price_spin.setValue(self.product_data['sell_price'])
        
    def get_product_data(self):
        """Get product data from the form."""
        return {
            'name': self.name_edit.text().strip(),
            'category': self.category_edit.text().strip(),
            'qty': self.qty_spin.value(),
            'purchase_price': self.purchase_price_spin.value(),
            'sell_price': self.sell_price_spin.value()
        }
        
    def accept(self):
        """Validate and accept the dialog."""
        data = self.get_product_data()
        
        if not data['name']:
            QMessageBox.warning(self, "Validation Error", "Product name is required!")
            return
            
        if not data['category']:
            QMessageBox.warning(self, "Validation Error", "Category is required!")
            return
            
        super().accept()


class ProductsWidget(QWidget):
    """Products management widget."""
    
    # Signal emitted when data changes
    data_changed = pyqtSignal(str)
    
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
        self.refresh_data()
        
    def init_ui(self):
        """Initialize the products UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Header section with title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(0)
        
        # Title
        title = QLabel("Products Management")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin: 0;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Controls section
        self.create_controls_section(layout)
        
        # Products table
        self.create_products_table(layout)
        
    def create_controls_section(self, parent_layout):
        """Create the controls section with search and buttons."""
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
        
        # Search section
        search_layout = QHBoxLayout()
        search_layout.setSpacing(8)
        
        search_label = QLabel("Search:")
        search_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        search_label.setStyleSheet("color: #495057;")
        search_layout.addWidget(search_label)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Search by name or category...")
        self.search_edit.setStyleSheet("""
            QLineEdit {
                padding: 6px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: white;
                font-size: 9px;
            }
            QLineEdit:focus {
                border-color: #007bff;
                outline: none;
            }
        """)
        self.search_edit.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(self.search_edit)
        
        # Category filter
        category_label = QLabel("Category:")
        category_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        category_label.setStyleSheet("color: #495057;")
        search_layout.addWidget(category_label)
        
        self.category_combo = QComboBox()
        self.category_combo.addItem("All Categories", "")
        self.category_combo.setStyleSheet("""
            QComboBox {
                padding: 6px 10px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: white;
                font-size: 9px;
                min-width: 120px;
            }
            QComboBox:focus {
                border-color: #007bff;
            }
        """)
        self.category_combo.currentTextChanged.connect(self.on_category_changed)
        search_layout.addWidget(self.category_combo)
        
        controls_layout.addLayout(search_layout)
        controls_layout.addStretch()
        
        # Action buttons
        self.add_button = QPushButton("Add Product")
        self.add_button.setStyleSheet("""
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
        self.add_button.clicked.connect(self.add_product)
        controls_layout.addWidget(self.add_button)
        
        self.edit_button = QPushButton("Edit Product")
        self.edit_button.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 9px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        self.edit_button.clicked.connect(self.edit_product)
        controls_layout.addWidget(self.edit_button)
        
        self.delete_button = QPushButton("Delete Product")
        self.delete_button.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 9px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        self.delete_button.clicked.connect(self.delete_product)
        controls_layout.addWidget(self.delete_button)
        
        parent_layout.addWidget(controls_frame)
        
    def create_products_table(self, parent_layout):
        """Create the products table."""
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
        
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(6)
        self.products_table.setHorizontalHeaderLabels([
            "ID", "Name", "Category", "Stock", "Purchase Price", "Selling Price"
        ])
        
        # Configure table
        header = self.products_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.Stretch)  # Name
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Category
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Stock
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Purchase Price
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Selling Price
        
        self.products_table.setAlternatingRowColors(True)
        self.products_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.products_table.setSelectionMode(QTableWidget.SingleSelection)
        
        # Professional table styling
        self.products_table.setStyleSheet("""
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
        
        table_layout.addWidget(self.products_table)
        parent_layout.addWidget(table_frame)
        
    def refresh_data(self):
        """Refresh products data from database."""
        try:
            # Get search and filter parameters
            search_term = self.search_edit.text()
            category = self.category_combo.currentData()
            
            # Get products from database
            products = self.db_manager.get_products(search_term, category)
            
                        # Update table
            self.products_table.setRowCount(len(products))
            
            for row, product in enumerate(products):
                self.products_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
                self.products_table.setItem(row, 1, QTableWidgetItem(product['name']))
                self.products_table.setItem(row, 2, QTableWidgetItem(product['category']))
                self.products_table.setItem(row, 3, QTableWidgetItem(str(product['qty'])))
                self.products_table.setItem(row, 4, QTableWidgetItem(f"₹{product['purchase_price']:.2f}"))
                self.products_table.setItem(row, 5, QTableWidgetItem(f"₹{product['sell_price']:.2f}"))
                
            # Update category combo (block signals to prevent recursion)
            self.update_category_combo()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to refresh products: {str(e)}")
            
    def update_category_combo(self):
        """Update the category combo box with available categories."""
        try:
            categories = self.db_manager.get_categories()
            current_category = self.category_combo.currentData()
            
            # Block signals to prevent recursion
            self.category_combo.blockSignals(True)
            
            self.category_combo.clear()
            self.category_combo.addItem("All Categories", "")
            
            for category in categories:
                self.category_combo.addItem(category, category)
                
            # Restore selection
            if current_category:
                index = self.category_combo.findData(current_category)
                if index >= 0:
                    self.category_combo.setCurrentIndex(index)
            
            # Unblock signals
            self.category_combo.blockSignals(False)
                    
        except Exception as e:
            print(f"Error updating categories: {e}")
            # Make sure to unblock signals even if there's an error
            self.category_combo.blockSignals(False)
            
    def on_search_changed(self):
        """Handle search text change."""
        self.refresh_data()
        
    def on_category_changed(self):
        """Handle category filter change."""
        self.refresh_data()
        
    def add_product(self):
        """Add a new product."""
        dialog = ProductDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            try:
                data = dialog.get_product_data()
                self.db_manager.add_product(
                    data['name'], data['category'], data['qty'],
                    data['purchase_price'], data['sell_price']
                )
                self.refresh_data()
                QMessageBox.information(self, "Success", "Product added successfully!")
                
                # Emit signal to notify other widgets
                self.data_changed.emit('product')
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add product: {str(e)}")
                
    def edit_product(self):
        """Edit selected product."""
        current_row = self.products_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a product to edit.")
            return
            
        product_id = int(self.products_table.item(current_row, 0).text())
        product_data = self.db_manager.get_product(product_id)
        
        if not product_data:
            QMessageBox.critical(self, "Error", "Product not found!")
            return
            
        dialog = ProductDialog(self, product_data)
        if dialog.exec_() == QDialog.Accepted:
            try:
                data = dialog.get_product_data()
                self.db_manager.update_product(
                    product_id, data['name'], data['category'], data['qty'],
                    data['purchase_price'], data['sell_price']
                )
                self.refresh_data()
                QMessageBox.information(self, "Success", "Product updated successfully!")
                
                # Emit signal to notify other widgets
                self.data_changed.emit('product')
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update product: {str(e)}")
                
    def delete_product(self):
        """Delete selected product."""
        current_row = self.products_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a product to delete.")
            return
            
        product_id = int(self.products_table.item(current_row, 0).text())
        product_name = self.products_table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete '{product_name}'?\n\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.db_manager.delete_product(product_id)
                self.refresh_data()
                QMessageBox.information(self, "Success", "Product deleted successfully!")
                
                # Emit signal to notify other widgets
                self.data_changed.emit('product')
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete product: {str(e)}")
