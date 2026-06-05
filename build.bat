@echo off
setlocal

echo Building UnrealTemplateManager.exe...
echo.

where pyinstaller >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller --quiet
    if %ERRORLEVEL% neq 0 (
        echo Error: Failed to install PyInstaller.
        exit /b 1
    )
)

pyinstaller ^
    --onefile ^
    --name UnrealTemplateManager ^
    --distpath dist ^
    --workpath build\pyinstaller ^
    --specpath build ^
    --add-data "%~dp0templates;templates" ^
    --add-data "%~dp0package.json;." ^
    --noconfirm ^
    --clean ^
    src\main.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo Build failed.
    exit /b 1
)

echo.
echo Build complete: dist\UnrealTemplateManager.exe
endlocal
