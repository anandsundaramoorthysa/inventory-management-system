#!/usr/bin/env python3
"""
Build script for creating executable using PyInstaller.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def build_executable():
    """Build the executable using PyInstaller."""
    
    print("Building Inventory Management System executable...")
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",  # Create a single executable file
        "--windowed",  # Hide console window (for GUI apps)
        "--name=InventoryManagement",  # Name of the executable
        "--icon=icon.ico",  # Icon file (if exists)
        "--add-data=ui;ui",  # Include UI module
        "--add-data=reports;reports",  # Include reports module
        "--hidden-import=PyQt5.QtCore",
        "--hidden-import=PyQt5.QtGui", 
        "--hidden-import=PyQt5.QtWidgets",
        "--hidden-import=reportlab",
        "--hidden-import=openpyxl",
        "main.py"
    ]
    
    # Remove icon parameter if icon file doesn't exist
    if not os.path.exists("icon.ico"):
        cmd.remove("--icon=icon.ico")
    
    try:
        # Run PyInstaller
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build successful!")
        print(f"Executable created in: dist/InventoryManagement.exe")
        
        # Clean up build files
        if os.path.exists("build"):
            shutil.rmtree("build")
        if os.path.exists("InventoryManagement.spec"):
            os.remove("InventoryManagement.spec")
            
        print("Build files cleaned up.")
        
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        print(f"Error output: {e.stderr}")
        return False
        
    return True


def create_installer_script():
    """Create a simple installer script."""
    
    installer_content = '''@echo off
echo Installing Inventory Management System...

REM Create application directory
if not exist "%PROGRAMFILES%\\InventoryManagement" (
    mkdir "%PROGRAMFILES%\\InventoryManagement"
)

REM Copy executable
copy "InventoryManagement.exe" "%PROGRAMFILES%\\InventoryManagement\\"

REM Create desktop shortcut
echo Creating desktop shortcut...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\Inventory Management.lnk'); $Shortcut.TargetPath = '%PROGRAMFILES%\\InventoryManagement\\InventoryManagement.exe'; $Shortcut.Save()"

echo Installation complete!
echo You can now run the application from the desktop shortcut or Start menu.
pause
'''
    
    with open("install.bat", "w") as f:
        f.write(installer_content)
    
    print("Installer script created: install.bat")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "installer":
        create_installer_script()
    else:
        build_executable()
