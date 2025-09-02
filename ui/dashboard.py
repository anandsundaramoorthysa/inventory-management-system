"""
Dashboard widget for Inventory Management System.
Shows overview statistics and recent activities.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QLabel, QFrame, QTableWidget, QTableWidgetItem,
                             QHeaderView, QPushButton)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPalette, QColor
from datetime import datetime


class DashboardWidget(QWidget):
    """Dashboard widget showing system overview and statistics."""
    
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
        self.refresh_data()
        
        # Auto-refresh every 30 seconds
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_data)
        self.timer.start(30000)
        
    def init_ui(self):
        """Initialize the dashboard UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Header section with title and status
        header_layout = QHBoxLayout()
        header_layout.setSpacing(0)
        
        # Title
        title = QLabel("Dashboard")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin: 0;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Real-time update indicator
        self.update_indicator = QLabel("🔄 Live Updates")
        self.update_indicator.setStyleSheet("""
            QLabel {
                color: #27ae60;
                font-weight: bold;
                font-size: 11px;
                background-color: #d5f4e6;
                padding: 6px 12px;
                border-radius: 15px;
                border: 1px solid #27ae60;
            }
        """)
        header_layout.addWidget(self.update_indicator)
        
        layout.addLayout(header_layout)
        
        # Statistics cards
        self.create_stats_cards(layout)
        
        # Recent activities section
        self.create_recent_activities(layout)
        
    def create_stats_cards(self, parent_layout):
        """Create statistics cards layout."""
        stats_layout = QGridLayout()
        stats_layout.setSpacing(12)
        
        # Create stat cards
        self.total_products_card = self.create_stat_card("Total Products", "0")
        self.stock_value_card = self.create_stat_card("Stock Value", "₹0.00")
        self.today_sales_card = self.create_stat_card("Today's Sales", "0")
        self.today_revenue_card = self.create_stat_card("Today's Revenue", "₹0.00")
        
        # Add cards to grid - 2x2 layout for better desktop use
        stats_layout.addWidget(self.total_products_card, 0, 0)
        stats_layout.addWidget(self.stock_value_card, 0, 1)
        stats_layout.addWidget(self.today_sales_card, 1, 0)
        stats_layout.addWidget(self.today_revenue_card, 1, 1)
        
        parent_layout.addLayout(stats_layout)
        
    def create_stat_card(self, title, value):
        """Create a statistics card widget with enhanced styling."""
        card = QFrame()
        card.setFrameStyle(QFrame.Box)
        card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #f8f9fa);
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 16px;
            }
            QFrame:hover {
                border: 1px solid #007bff;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ffffff, stop:1 #e3f2fd);
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(6)
        layout.setContentsMargins(12, 12, 12, 12)
        
        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        title_label.setStyleSheet("color: #6c757d; margin: 0;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Value
        value_label = QLabel(value)
        value_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        value_label.setStyleSheet("color: #212529; margin: 0;")
        value_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_label)
        
        return card
        
    def create_recent_activities(self, parent_layout):
        """Create recent activities section."""
        # Section title with better styling
        activities_title = QLabel("Recent Activities")
        activities_title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        activities_title.setStyleSheet("color: #2c3e50; margin: 8px 0;")
        parent_layout.addWidget(activities_title)
        
        # Create horizontal layout for tables
        activities_layout = QHBoxLayout()
        activities_layout.setSpacing(16)
        
        # Recent sales table
        self.create_recent_sales_table(activities_layout)
        
        # Recent purchases table
        self.create_recent_purchases_table(activities_layout)
        
        parent_layout.addLayout(activities_layout)
        
    def create_recent_sales_table(self, parent_layout):
        """Create recent sales table."""
        sales_group = QFrame()
        sales_group.setFrameStyle(QFrame.Box)
        sales_group.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 6px;
            }
        """)
        
        layout = QVBoxLayout(sales_group)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        # Title
        title = QLabel("Recent Sales")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        title.setStyleSheet("color: #495057; margin: 0;")
        layout.addWidget(title)
        
        # Table
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(4)
        self.sales_table.setHorizontalHeaderLabels(["Date", "Customer", "Items", "Total"])
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.sales_table.setMaximumHeight(180)
        self.sales_table.setAlternatingRowColors(True)
        self.sales_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #dee2e6;
                background-color: white;
                alternate-background-color: #f8f9fa;
            }
            QHeaderView::section {
                background-color: #e9ecef;
                color: #495057;
                font-weight: bold;
                padding: 6px;
                border: none;
                border-bottom: 1px solid #dee2e6;
            }
        """)
        layout.addWidget(self.sales_table)
        
        parent_layout.addWidget(sales_group)
        
    def create_recent_purchases_table(self, parent_layout):
        """Create recent purchases table."""
        purchases_group = QFrame()
        purchases_group.setFrameStyle(QFrame.Box)
        purchases_group.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 6px;
            }
        """)
        
        layout = QVBoxLayout(purchases_group)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        # Title
        title = QLabel("Recent Purchases")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        title.setStyleSheet("color: #495057; margin: 0;")
        layout.addWidget(title)
        
        # Table
        self.purchases_table = QTableWidget()
        self.purchases_table.setColumnCount(4)
        self.purchases_table.setHorizontalHeaderLabels(["Date", "Supplier", "Items", "Total"])
        self.purchases_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.purchases_table.setMaximumHeight(180)
        self.purchases_table.setAlternatingRowColors(True)
        self.purchases_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #dee2e6;
                background-color: white;
                alternate-background-color: #f8f9fa;
            }
            QHeaderView::section {
                background-color: #e9ecef;
                color: #495057;
                font-weight: bold;
                padding: 6px;
                border: none;
                border-bottom: 1px solid #dee2e6;
            }
        """)
        layout.addWidget(self.purchases_table)
        
        parent_layout.addWidget(purchases_group)
        
    def refresh_data(self):
        """Refresh dashboard data from database."""
        try:
            stats = self.db_manager.get_dashboard_stats()
            
            # Update statistics cards
            self.update_stat_card(self.total_products_card, str(stats['total_products']))
            self.update_stat_card(self.stock_value_card, f"₹{stats['stock_value']:.2f}")
            self.update_stat_card(self.today_sales_card, str(stats['today_sales_count']))
            self.update_stat_card(self.today_revenue_card, f"₹{stats['today_sales_total']:.2f}")
            
            # Update recent sales table
            self.update_sales_table(stats['recent_sales'])
            
            # Update recent purchases table
            self.update_purchases_table(stats['recent_purchases'])
            
        except Exception as e:
            print(f"Error refreshing dashboard data: {e}")
            
    def update_stat_card(self, card, value):
        """Update the value in a statistics card."""
        value_label = card.findChild(QLabel)
        if value_label:
            value_label.setText(value)
            
    def update_sales_table(self, sales_data):
        """Update the recent sales table."""
        self.sales_table.setRowCount(len(sales_data))
        
        for row, sale in enumerate(sales_data):
            # Format date
            date_str = datetime.fromisoformat(sale['date']).strftime("%Y-%m-%d %H:%M")
            
            # Get item count
            items = self.db_manager.get_sale_items(sale['id'])
            item_count = len(items)
            
            self.sales_table.setItem(row, 0, QTableWidgetItem(date_str))
            self.sales_table.setItem(row, 1, QTableWidgetItem(sale['customer'] or "Walk-in"))
            self.sales_table.setItem(row, 2, QTableWidgetItem(str(item_count)))
            self.sales_table.setItem(row, 3, QTableWidgetItem(f"₹{sale['total']:.2f}"))
            
    def update_purchases_table(self, purchases_data):
        """Update the recent purchases table."""
        self.purchases_table.setRowCount(len(purchases_data))
        
        for row, purchase in enumerate(purchases_data):
            # Format date
            date_str = datetime.fromisoformat(purchase['date']).strftime("%Y-%m-%d %H:%M")
            
            # Get item count
            items = self.db_manager.get_purchase_items(purchase['id'])
            item_count = len(items)
            
            self.purchases_table.setItem(row, 0, QTableWidgetItem(date_str))
            self.purchases_table.setItem(row, 1, QTableWidgetItem(purchase['supplier'] or "Unknown"))
            self.purchases_table.setItem(row, 2, QTableWidgetItem(str(item_count)))
            self.purchases_table.setItem(row, 3, QTableWidgetItem(f"₹{purchase['total']:.2f}"))
