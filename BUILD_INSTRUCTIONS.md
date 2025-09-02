# Build Instructions for Inventory Management System

This document provides step-by-step instructions for building and deploying the Inventory Management System.

## Prerequisites

- **Python 3.7 or higher** installed on your system
- **Windows 7/8/10/11** (for executable builds)
- **Internet connection** (for downloading dependencies)

## Quick Start

### Option 1: Run from Source (Recommended for Development)

1. **Clone or download** the project files
2. **Open Command Prompt** in the project directory
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the application**:
   ```bash
   python main.py
   ```
   Or double-click `run.bat` for automatic setup

### Option 2: Build Standalone Executable

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Build executable**:
   ```bash
   python build.py
   ```

3. **Find your executable**:
   - Location: `dist/InventoryManagement.exe`
   - Size: Approximately 50-80 MB
   - Can run on any Windows system without Python installed

## Detailed Build Process

### Step 1: Environment Setup

```bash
# Verify Python installation
python --version

# Install required packages
pip install PyQt5==5.15.9
pip install reportlab==4.0.4
pip install openpyxl==3.1.2
pip install pyinstaller==5.13.2
```

### Step 2: Test the Application

```bash
# Run test suite
python test_app.py

# Run the application
python main.py
```

### Step 3: Build Executable

```bash
# Build using PyInstaller
python build.py

# Or manually with PyInstaller
pyinstaller --onefile --windowed --name=InventoryManagement main.py
```

### Step 4: Distribution

The built executable (`dist/InventoryManagement.exe`) can be:
- Copied to any Windows system
- Run without Python installation
- Distributed to end users

## File Structure After Build

```
Inventory_Management/
├── dist/
│   └── InventoryManagement.exe    # Standalone executable
├── main.py                        # Source code
├── db.py                          # Database module
├── ui/                            # UI modules
├── reports/                       # Report generators
├── requirements.txt               # Dependencies
├── build.py                       # Build script
├── test_app.py                    # Test suite
└── README.md                      # Documentation
```

## Troubleshooting

### Common Build Issues

1. **PyInstaller not found**:
   ```bash
   pip install pyinstaller
   ```

2. **Missing dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Build fails with import errors**:
   - Ensure all modules are in the correct directories
   - Check that `__init__.py` files exist in `ui/` and `reports/` folders

4. **Executable is too large**:
   - This is normal for PyQt5 applications
   - The executable includes all necessary libraries

### Runtime Issues

1. **Database not created**:
   - Ensure the application has write permissions
   - Check that the directory is not read-only

2. **PDF generation fails**:
   - Verify the save location is writable
   - Check that the file is not already open

3. **Excel export issues**:
   - Ensure the target file is not open in Excel
   - Check file permissions

## Performance Optimization

### For Development
- Use source code execution for faster startup
- Keep database file in the same directory as the application

### For Production
- Use the standalone executable
- Place the executable in a dedicated folder
- Consider using a dedicated database location

## Security Considerations

- The application stores data locally in SQLite
- No network communication required
- Database file can be backed up by copying `inventory.db`
- Consider regular backups of the database file

## Deployment Options

### Single User Deployment
1. Copy `InventoryManagement.exe` to target system
2. Create desktop shortcut
3. Run the application

### Multi-User Deployment
1. Install executable in shared location
2. Each user will have their own database file
3. Consider using different database paths per user

### Network Deployment
- Place executable on network share
- Each user runs from their own copy
- Database files remain local to each user

## Version Management

### Updating the Application
1. Build new executable
2. Replace old executable
3. Database files are compatible across versions

### Backup Strategy
- Regular backup of `inventory.db` file
- Export important reports to PDF/Excel
- Keep multiple versions of the executable

## Support and Maintenance

### Log Files
- Application errors are displayed in message boxes
- No separate log files are created
- Use test script for debugging

### Database Maintenance
- SQLite database is self-contained
- No maintenance required
- Can be opened with SQLite browser tools

### Updates
- Rebuild executable when updating
- Database schema is versioned
- Backward compatibility maintained

## Advanced Configuration

### Custom Database Location
Modify `db.py` to change database path:
```python
def __init__(self, db_path: str = "custom_path/inventory.db"):
```

### Custom Company Information
Modify `reports/invoice_generator.py` for custom branding:
```python
story.append(Paragraph("Your Company Name", self.styles['CompanyName']))
```

### Custom Styling
Modify UI files in `ui/` directory for custom appearance.

## Build Verification

After building, verify the executable works by:
1. Running on a clean Windows system
2. Testing all major features
3. Verifying database creation
4. Testing report generation
5. Confirming PDF/Excel export

The application should work identically to the source version.
