@echo off
setlocal
echo ========================================================
echo Automatic xPack RISC-V GCC Toolchain Downloader
echo ========================================================
echo.

:: Create tools directory next to aes_pure_rtl
set "TOOLS_DIR=%~dp0..\tools"
if not exist "%TOOLS_DIR%" (
    mkdir "%TOOLS_DIR%"
)
cd /d "%TOOLS_DIR%"

set "FILENAME=xpack-riscv-none-elf-gcc-15.2.0-1-win32-x64.zip"
set "URL=https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases/download/v15.2.0-1/%FILENAME%"

echo [1/3] Downloading RISC-V GCC 15.2.0-1 (This may take a few minutes...)
curl -L -O -k "%URL%"

if not exist "%FILENAME%" (
    echo.
    echo ERROR: Download failed.
    pause
    exit /b 1
)

echo.
echo [2/3] Extracting toolchain (Please wait...)
tar -xf "%FILENAME%"

if errorlevel 1 (
    echo.
    echo ERROR: Extraction failed. 
    pause
    exit /b 1
)

echo.
echo [3/3] Cleaning up...
del "%FILENAME%"

echo.
echo ========================================================
echo SUCCESS! The RISC-V toolchain is now installed in:
echo %TOOLS_DIR%\xpack-riscv-none-elf-gcc-15.2.0-1
echo.
echo You can now run sw\build.bat to compile firmware.
echo ========================================================
pause
