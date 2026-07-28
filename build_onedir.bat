@echo off
setlocal

cd /d "%~dp0"

echo.
echo ==========================================
echo Building TH_QAQC Analyzer - onedir EXE
echo ==========================================
echo.

if exist build (
    echo Removing old build folder...
    rmdir /s /q build
)

if exist dist (
    echo Removing old dist folder...
    rmdir /s /q dist
)

if exist TH_QAQC_Analyzer.spec (
    echo Removing old spec file...
    del TH_QAQC_Analyzer.spec
)

echo.
echo Running PyInstaller...
echo.

python -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onedir ^
    --windowed ^
    --name TH_QAQC_Analyzer ^
    --exclude-module scipy ^
    --exclude-module sklearn ^
    --exclude-module statsmodels ^
    --exclude-module seaborn ^
    --exclude-module IPython ^
    --exclude-module jupyter ^
    --exclude-module notebook ^
    --add-data "Sample_Data;Sample_Data" ^
    --add-data "Docs;Docs" ^
    --add-data "README.md;." ^
    --add-data "LICENSE;." ^
    --add-data "CHANGELOG.md;." ^
    main.py

if errorlevel 1 (
    echo.
    echo ==========================================
    echo Build failed.
    echo ==========================================
    pause
    exit /b 1
)

echo.
echo ==========================================
echo Build completed successfully.
echo ==========================================
echo.
echo EXE path:
echo dist\TH_QAQC_Analyzer\TH_QAQC_Analyzer.exe
echo.

pause
