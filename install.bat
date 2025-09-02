@echo off
echo ========================================
echo   Inventory Management System Installer
echo ========================================
echo.

REM Check if executable exists
if not exist "dist\InventoryManagement.exe" (
    echo ERROR: InventoryManagement.exe not found!
    echo Please run the build process first.
    pause
    exit /b 1
)

echo Installing Inventory Management System...
echo.

REM Create installation directory
set "INSTALL_DIR=%PROGRAMFILES%\InventoryManagement"
if not exist "%INSTALL_DIR%" (
    echo Creating installation directory...
    mkdir "%INSTALL_DIR%"
)

REM Copy executable
echo Copying application files...
copy "dist\InventoryManagement.exe" "%INSTALL_DIR%\"
if errorlevel 1 (
    echo ERROR: Failed to copy executable!
    pause
    exit /b 1
)

REM Create desktop shortcut
echo Creating desktop shortcut...
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\Inventory Management.lnk'); $Shortcut.TargetPath = '%INSTALL_DIR%\InventoryManagement.exe'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.Description = 'Inventory Management System'; $Shortcut.Save()"

REM Create start menu shortcut
echo Creating start menu shortcut...
if not exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Inventory Management" (
    mkdir "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Inventory Management"
)
powershell "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%APPDATA%\Microsoft\Windows\Start Menu\Programs\Inventory Management\Inventory Management.lnk'); $Shortcut.TargetPath = '%INSTALL_DIR%\InventoryManagement.exe'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.Description = 'Inventory Management System'; $Shortcut.Save()"

echo.
echo ========================================
echo   Installation Complete!
echo ========================================
echo.
echo The Inventory Management System has been installed to:
echo   %INSTALL_DIR%
echo.
echo You can now run it from:
echo   - Desktop shortcut
echo   - Start menu
echo   - Or directly from: %INSTALL_DIR%\InventoryManagement.exe
echo.
echo The application will create its database automatically on first run.
echo.
pause
