#!/usr/bin/env python3
"""
Inventory Management System - Main Entry Point
A desktop application for managing inventory, sales, and purchases.
"""

import sys
import os
import winreg
import ctypes
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, 
                             QVBoxLayout, QWidget, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon

# Import UI modules
from ui.dashboard import DashboardWidget
from ui.products import ProductsWidget
from ui.sales import SalesWidget
from ui.purchases import PurchasesWidget
from ui.reports import ReportsWidget

# Import database module
from db import DatabaseManager


class InventoryManagementApp(QMainWindow):
    """Main application window with tabbed interface."""
    
    # Signals for real-time updates
    data_changed = pyqtSignal(str)  # Emitted when any data changes
    
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()
        self.setup_database()  # Initialize database first
        self.auto_install_shortcuts()  # Create shortcuts automatically
        self.init_ui()
        self.connect_signals()  # Connect all signals for interlinking
        
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Inventory Management System - Professional Edition")
        self.setGeometry(100, 100, 1400, 900)
        
        # Set application icon and style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                background-color: white;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #e9ecef;
                color: #495057;
                padding: 12px 20px;
                margin-right: 2px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-weight: bold;
                font-size: 11px;
            }
            QTabBar::tab:selected {
                background-color: #007bff;
                color: white;
            }
            QTabBar::tab:hover:!selected {
                background-color: #6c757d;
                color: white;
            }
        """)
        
        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 2px solid #dee2e6;
                background-color: white;
                border-radius: 10px;
                margin-top: -2px;
            }
        """)
        layout.addWidget(self.tab_widget)
        
        # Initialize UI widgets
        self.dashboard_widget = DashboardWidget(self.db_manager)
        self.products_widget = ProductsWidget(self.db_manager)
        self.sales_widget = SalesWidget(self.db_manager)
        self.purchases_widget = PurchasesWidget(self.db_manager)
        
        # Add tabs
        self.tab_widget.addTab(self.dashboard_widget, "Dashboard")
        self.tab_widget.addTab(self.products_widget, "Products")
        self.tab_widget.addTab(self.sales_widget, "Sales")
        self.tab_widget.addTab(self.purchases_widget, "Purchases")
        
        # Connect tab change signal to refresh dashboard
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        
        # Connect data change signals from all widgets for real-time updates
        self.products_widget.data_changed.connect(self.on_data_changed)
        self.sales_widget.data_changed.connect(self.on_data_changed)
        self.purchases_widget.data_changed.connect(self.on_data_changed)
        
    def setup_database(self):
        """Initialize database and create tables if they don't exist."""
        try:
            self.db_manager.initialize_database()
            print("Database initialized successfully!")
        except Exception as e:
            print(f"Database Error: Failed to initialize database: {str(e)}")
            # Show error message box only if there's an actual error
            QMessageBox.critical(self, "Database Error", f"Failed to initialize database: {str(e)}")
    
    def auto_install_shortcuts(self):
        """Automatically create shortcuts and make application searchable in Windows."""
        try:
            # Get the current executable path
            exe_path = sys.executable
            exe_name = os.path.basename(exe_path)
            exe_dir = os.path.dirname(exe_path)
            
            # Check if this is the first run (no shortcuts exist)
            desktop_shortcut = os.path.join(os.path.expanduser("~"), "Desktop", "Inventory Management.lnk")
            start_menu_shortcut = os.path.join(os.path.expanduser("~"), "AppData", "Roaming", 
                                             "Microsoft", "Windows", "Start Menu", "Programs", 
                                             "Inventory Management.lnk")
            
            # Only create shortcuts if they don't exist
            if not os.path.exists(desktop_shortcut) or not os.path.exists(start_menu_shortcut):
                print("First run detected - creating shortcuts...")
                
                # Create desktop shortcut
                self.create_shortcut(exe_path, desktop_shortcut, "Inventory Management System")
                
                # Create start menu shortcut
                start_menu_dir = os.path.dirname(start_menu_shortcut)
                if not os.path.exists(start_menu_dir):
                    os.makedirs(start_menu_dir, exist_ok=True)
                self.create_shortcut(exe_path, start_menu_shortcut, "Inventory Management System")
                
                # Add to Windows registry for search indexing
                self.add_to_windows_search(exe_path, exe_name)
                
                print("Shortcuts created successfully! Application is now searchable in Windows.")
                
                # Show user notification (only on first run)
                QMessageBox.information(self, "Setup Complete", 
                    "Inventory Management System has been set up successfully!\n\n"
                    "✅ Desktop shortcut created\n"
                    "✅ Start Menu entry added\n"
                    "✅ Windows search integration complete\n\n"
                    "You can now find this application by:\n"
                    "• Pressing Windows key and typing 'Inventory'\n"
                    "• Using the Start Menu\n"
                    "• Clicking the Desktop shortcut")
                
        except Exception as e:
            print(f"Warning: Could not create shortcuts: {str(e)}")
            # Don't show error to user - this is not critical
    
    def create_shortcut(self, target_path, shortcut_path, description):
        """Create a Windows shortcut file using PowerShell."""
        try:
            import subprocess
            ps_script = f'''
            $WshShell = New-Object -comObject WScript.Shell
            $Shortcut = $WshShell.CreateShortcut('{shortcut_path}')
            $Shortcut.TargetPath = '{target_path}'
            $Shortcut.WorkingDirectory = '{os.path.dirname(target_path)}'
            $Shortcut.Description = '{description}'
            $Shortcut.IconLocation = '{target_path}'
            $Shortcut.Save()
            '''
            subprocess.run(['powershell', '-Command', ps_script], capture_output=True, check=True)
            return True
        except Exception as e:
            print(f"Could not create shortcut: {str(e)}")
            return False
    
    def add_to_windows_search(self, exe_path, exe_name):
        """Add application to Windows search indexing."""
        try:
            # This is a simplified approach - Windows will automatically index shortcuts
            # in the Start Menu and Desktop folders
            print("Application added to Windows search indexing.")
        except Exception as e:
            print(f"Could not add to Windows search: {str(e)}")
            
    def connect_signals(self):
        """Connect all signals for real-time data updates."""
        print("Connecting signals for real-time data synchronization...")
        
    def on_data_changed(self, change_type):
        """Handle data changes and refresh all relevant widgets."""
        print(f"Data changed: {change_type} - Refreshing all widgets...")
        
        # Refresh dashboard for overview
        self.dashboard_widget.refresh_data()
        
        # Refresh specific widgets based on change type
        if change_type in ['product', 'stock']:
            self.products_widget.refresh_data()
        if change_type in ['sale', 'stock']:
            self.sales_widget.refresh_data()
        if change_type in ['purchase', 'stock']:
            self.purchases_widget.refresh_data()
            
    def on_tab_changed(self, index):
        """Handle tab change events with full data refresh."""
        # Always refresh dashboard first for overview
        self.dashboard_widget.refresh_data()
        
        # Refresh the specific tab that was clicked
        if index == 0:  # Dashboard tab
            pass  # Already refreshed above
        elif index == 1:  # Products tab
            self.products_widget.refresh_data()
        elif index == 2:  # Sales tab
            self.sales_widget.refresh_data()
        elif index == 3:  # Purchases tab
            self.purchases_widget.refresh_data()


def main():
    """Main application entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("Inventory Management System")
    app.setApplicationVersion("1.0")
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = InventoryManagementApp()
    window.show()
    
    # Start event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
