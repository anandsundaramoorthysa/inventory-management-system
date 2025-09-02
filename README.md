# Inventory Management System

A comprehensive desktop inventory management application built with Python and PyQt5. This application works fully offline and can be packaged as a standalone Windows executable.

## Features

### 📊 Dashboard
- Total products overview
- Stock value summary
- Today's sales statistics
- Recent sales and purchases
- Real-time data updates

### 📦 Products Management
- Add, edit, and delete products
- Product categories and stock tracking
- Search and filter functionality
- Purchase and selling price management

### 💰 Sales Management
- Create new sales transactions
- Apply discounts and taxes
- Automatic stock reduction
- PDF invoice generation
- Sales history with detailed views

### 📥 Purchases Management
- Record supplier purchases
- Automatic stock increase
- Purchase history tracking
- Detailed purchase item views

### 📈 Reports & Analytics
- Stock reports (current inventory levels)
- Sales reports (daily, monthly, yearly)
- Purchase reports
- Export to Excel and PDF formats
- Custom date range filtering

## Technical Specifications

- **Language**: Python 3.7+
- **UI Framework**: PyQt5
- **Database**: SQLite (local file-based)
- **Reports**: PDF (reportlab) and Excel (openpyxl)
- **Packaging**: PyInstaller for standalone executable

## Installation

### Option 1: Run from Source

1. **Install Python 3.7 or higher**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the application**:
   ```bash
   python main.py
   ```

### Option 2: Build Executable

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Build executable**:
   ```bash
   python build.py
   ```

3. **Find the executable**:
   - The standalone executable will be created in `dist/InventoryManagement.exe`
   - This executable can run on any Windows system without Python installed

## 🔧 **Development & Code Modification**

### **Making Code Changes**

The system is designed to be easily modifiable. Here's how to make changes and rebuild:

#### **1. Modify the Code**
- Edit any Python files in the project (`.py` files)
- Make changes to UI, database logic, or add new features
- Test your changes by running `python main.py`

#### **2. Rebuild the Executable**
After making code changes, rebuild the executable:

```bash
# Method 1: Using the build script
python build.py

# Method 2: Direct PyInstaller command
pyinstaller --onefile --windowed --name=InventoryManagement --add-data="ui;ui" --add-data="reports;reports" --hidden-import=PyQt5.QtCore --hidden-import=PyQt5.QtGui --hidden-import=PyQt5.QtWidgets --hidden-import=reportlab --hidden-import=openpyxl main.py
```

#### **3. What Gets Rebuilt**
- **New executable** created in `dist/` folder
- **All your changes** are included in the new .exe
- **Database structure** remains compatible
- **Existing data** is preserved

### **Common Modification Scenarios**

#### **Adding New Features**
1. **Create new UI module** in `ui/` folder
2. **Add database functions** in `db.py`
3. **Update main.py** to include new module
4. **Rebuild executable** to include changes

#### **Modifying Database Structure**
1. **Update table schemas** in `db.py` (initialize_database method)
2. **Add migration logic** for existing data
3. **Test with sample data**
4. **Rebuild executable**

#### **Changing UI Design**
1. **Modify PyQt5 layouts** in UI files
2. **Update styling** and colors
3. **Test appearance** with `python main.py`
4. **Rebuild executable**

#### **Adding New Report Types**
1. **Create new report generator** in `reports/` folder
2. **Update reports.py** UI to include new type
3. **Test report generation**
4. **Rebuild executable**

### **Development Workflow**

```
1. Make Code Changes → 2. Test with Python → 3. Rebuild Executable → 4. Test .exe
```

#### **Step-by-Step Development Process**

1. **Edit Code**: Modify Python files as needed
2. **Test Locally**: Run `python main.py` to test changes
3. **Fix Issues**: Debug and refine until working correctly
4. **Rebuild**: Run build process to create new executable
5. **Test Executable**: Verify new .exe works as expected
6. **Deploy**: Distribute new executable to users

### **Build Configuration**

The build process uses these PyInstaller options:

- **`--onefile`**: Creates single executable file
- **`--windowed`**: Hides console window (GUI only)
- **`--add-data`**: Includes UI and reports modules
- **`--hidden-import`**: Ensures all dependencies are included

### **Troubleshooting Build Issues**

#### **Common Build Problems**

1. **Missing Dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install pyinstaller
   ```

2. **Path Issues**: Ensure you're in the project root directory

3. **Permission Errors**: Run as Administrator if needed

4. **Large Executable**: Normal size is 50-60MB (includes all libraries)

#### **Build Verification**

After building, verify:
- Executable exists in `dist/` folder
- File size is reasonable (50-60MB)
- Application launches without errors
- All features work correctly

### **Version Control Best Practices**

- **Commit code changes** before rebuilding
- **Tag releases** with version numbers
- **Keep build artifacts** out of version control (see `.gitignore`)
- **Document changes** in commit messages

## Database

The application automatically creates a SQLite database (`inventory.db`) on first run with the following tables:

- **products**: Product information and stock levels
- **sales**: Sales transactions
- **sale_items**: Individual items in each sale
- **purchases**: Purchase transactions
- **purchase_items**: Individual items in each purchase

## Usage

### First Run
1. Launch the application
2. The database will be automatically created
3. Start adding products to your inventory

### Adding Products
1. Go to the "Products" tab
2. Click "Add Product"
3. Fill in product details (name, category, stock, prices)
4. Save the product

### Making Sales
1. Go to the "Sales" tab
2. Click "New Sale"
3. Add items to the sale
4. Apply discounts/taxes if needed
5. Save the sale (PDF invoice will be generated)

### Recording Purchases
1. Go to the "Purchases" tab
2. Click "New Purchase"
3. Add items to the purchase
4. Enter supplier information
5. Save the purchase

### Generating Reports
1. Go to the "Reports" tab
2. Select report type (Stock, Sales, or Purchase)
3. Set date range if needed
4. Click "Generate Report" to preview
5. Export to Excel or PDF as needed

## File Structure

```
Inventory_Management/
├── main.py                 # Main application entry point
├── db.py                   # Database operations
├── requirements.txt        # Python dependencies
├── build.py               # Build script for executable
├── README.md              # This file
├── .gitignore             # Git ignore rules for clean version control
├── ui/                    # UI modules
│   ├── __init__.py
│   ├── dashboard.py       # Dashboard widget
│   ├── products.py        # Products management
│   ├── sales.py          # Sales management
│   ├── purchases.py      # Purchases management
│   └── reports.py        # Reports interface
└── reports/              # Report generation modules
    ├── __init__.py
    ├── invoice_generator.py    # PDF invoice generation
    ├── stock_report.py         # Stock reports
    ├── sales_report.py         # Sales reports
    └── purchase_report.py      # Purchase reports
```

## 📁 **Version Control & Development**

### **Git Repository Setup**

The project includes a comprehensive `.gitignore` file that:

- **Excludes build artifacts** (`dist/`, `build/`, `*.exe`, `*.spec`)
- **Ignores database files** (`*.db`, `*.sqlite`) to keep data local
- **Filters Python cache** (`__pycache__/`, `*.pyc`)
- **Excludes temporary files** and OS-specific files
- **Keeps repository clean** for collaborative development

### **Recommended Git Workflow**

```bash
# Initial setup
git init
git add .
git commit -m "Initial commit: Inventory Management System"

# Development cycle
git add .
git commit -m "Add new feature: [description]"
python build.py  # Rebuild executable
git add dist/InventoryManagement.exe
git commit -m "Update executable with new features"

# Tagging releases
git tag -a v1.1.0 -m "Version 1.1.0 - Added new reporting features"
git push origin --tags
```

## Key Features

### Offline Operation
- No internet connection required
- All data stored locally in SQLite database
- Self-contained executable option

### Data Safety
- Automatic database creation
- Data validation and error handling
- Backup-friendly file-based storage

### User-Friendly Interface
- Modern PyQt5 interface
- Intuitive tabbed navigation
- Real-time data updates
- Professional report generation

### Export Capabilities
- PDF invoices with company branding
- Excel reports for further analysis
- Customizable date ranges
- Professional formatting

## System Requirements

- **Windows 7/8/10/11** (for executable)
- **Python 3.7+** (for source code)
- **50MB free disk space**
- **No internet connection required**

## Troubleshooting

### Common Issues

1. **Database not created**: Ensure the application has write permissions in the installation directory
2. **PDF generation fails**: Check that the selected save location is writable
3. **Excel export issues**: Ensure the target file is not open in Excel

### Support

For issues or questions:
1. Check the error messages in the application
2. Ensure all dependencies are properly installed
3. Verify file permissions in the application directory

## License

This project is provided as-is for educational and commercial use. Feel free to modify and distribute according to your needs.

## Version History

- **v1.0**: Initial release with core inventory management features
  - Product management
  - Sales and purchase tracking
  - Report generation
  - PDF invoice creation
  - Excel export functionality
