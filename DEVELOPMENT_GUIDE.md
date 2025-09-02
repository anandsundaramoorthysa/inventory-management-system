# 🛠️ Development Guide - Inventory Management System

## 🎯 **Quick Start for Developers**

This guide explains how to modify the code and rebuild the executable after making changes.

## 📝 **Making Code Changes**

### **1. Edit Source Code**
- Modify any `.py` files in the project
- Add new features, fix bugs, or improve UI
- All changes are made to the Python source code

### **2. Test Your Changes**
```bash
# Test locally with Python
python main.py

# Fix any issues and test again
# Repeat until everything works correctly
```

### **3. Rebuild Executable**
```bash
# Option 1: Use build script
python build.py

# Option 2: Direct PyInstaller command
pyinstaller --onefile --windowed --name=InventoryManagement --add-data="ui;ui" --add-data="reports;reports" --hidden-import=PyQt5.QtCore --hidden-import=PyQt5.QtGui --hidden-import=PyQt5.QtWidgets --hidden-import=reportlab --hidden-import=openpyxl main.py
```

### **4. Test New Executable**
- Check `dist/InventoryManagement.exe` exists
- Launch and test all features
- Verify your changes are included

## 🔧 **Common Development Tasks**

### **Adding New UI Features**

1. **Create new UI module** in `ui/` folder:
```python
# ui/new_feature.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel

class NewFeatureWidget(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("New Feature"))
```

2. **Update main.py** to include new module:
```python
# Import new module
from ui.new_feature import NewFeatureWidget

# Create widget instance
self.new_feature_widget = NewFeatureWidget(self.db_manager)

# Add to tabs
self.tab_widget.addTab(self.new_feature_widget, "New Feature")
```

3. **Rebuild executable** to include changes

### **Modifying Database Structure**

1. **Update table schemas** in `db.py`:
```python
def initialize_database(self):
    # Add new table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS new_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
```

2. **Add migration logic** for existing data if needed
3. **Test with sample data**
4. **Rebuild executable**

### **Adding New Report Types**

1. **Create report generator** in `reports/` folder:
```python
# reports/new_report.py
class NewReportGenerator:
    def export_to_excel(self, db_manager, file_path):
        # Excel export logic
        
    def export_to_pdf(self, db_manager, file_path):
        # PDF export logic
```

2. **Update reports.py** UI to include new type
3. **Test report generation**
4. **Rebuild executable**

## 🚀 **Development Workflow**

### **Daily Development Cycle**

```
1. Make Code Changes
   ↓
2. Test with Python (python main.py)
   ↓
3. Fix Issues & Refine
   ↓
4. Rebuild Executable (python build.py)
   ↓
5. Test New .exe
   ↓
6. Deploy or Continue Development
```

### **Before Committing Code**

1. **Test thoroughly** with Python version
2. **Rebuild executable** to ensure it works
3. **Test executable** functionality
4. **Commit source code** changes
5. **Optionally commit** new executable

## 🐛 **Troubleshooting**

### **Build Issues**

- **Missing dependencies**: `pip install -r requirements.txt`
- **Path problems**: Ensure you're in project root directory
- **Permission errors**: Run as Administrator if needed
- **Large executable**: Normal size is 50-60MB

### **Runtime Issues**

- **Database errors**: Check `db.py` initialization
- **UI problems**: Verify PyQt5 imports and layouts
- **Import errors**: Check module paths and dependencies

### **Common Fixes**

```bash
# Clean build artifacts
rmdir /s build
del *.spec
del dist\*.exe

# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Rebuild from scratch
python build.py
```

## 📋 **Code Standards**

### **Python Style**
- Follow PEP 8 guidelines
- Use descriptive variable names
- Add docstrings to functions and classes
- Keep functions focused and small

### **UI Design**
- Consistent layout patterns
- Professional styling
- Responsive design
- Error handling and user feedback

### **Database Design**
- Proper table relationships
- Index optimization
- Data validation
- Migration planning

## 🔄 **Version Management**

### **Git Best Practices**

```bash
# Feature development
git checkout -b feature/new-feature
# Make changes and test
git add .
git commit -m "Add new feature: [description]"
git checkout main
git merge feature/new-feature

# Release tagging
git tag -a v1.1.0 -m "Version 1.1.0"
git push origin --tags
```

### **Release Process**

1. **Complete feature development**
2. **Test thoroughly** with Python and executable
3. **Update version numbers** in code
4. **Tag release** in Git
5. **Build final executable**
6. **Distribute** to users

## 📚 **Resources**

### **Key Technologies**
- **PyQt5**: GUI framework documentation
- **SQLite**: Database operations
- **ReportLab**: PDF generation
- **OpenPyXL**: Excel file handling
- **PyInstaller**: Executable creation

### **Development Tools**
- **VS Code** or **PyCharm** for Python development
- **Git** for version control
- **SQLite Browser** for database inspection
- **Windows** for testing and building

---

**🎯 Remember: Always test with Python first, then rebuild the executable!**
