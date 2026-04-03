@echo off
REM compile_fw.bat — Compile firmware for PicoRV32 SoC

set CC="%~dp0..\..\tools\xpack-riscv-none-elf-gcc-15.2.0-1\bin\riscv-none-elf-gcc.exe"
set OBJCOPY="%~dp0..\..\tools\xpack-riscv-none-elf-gcc-15.2.0-1\bin\riscv-none-elf-objcopy.exe"
set SW_DIR=%~dp0
set MEM_DIR=%~dp0..\mem

echo Compiling firmware...

%CC% -save-temps -march=rv32imc -mabi=ilp32 -O2 -nostdlib -ffreestanding ^
    -I"%SW_DIR:~0,-1%" ^
    -T "%SW_DIR%linker.ld" ^
    "%SW_DIR%crt0.S" "%SW_DIR%main.c" ^
    -o "%SW_DIR%firmware.elf"

if errorlevel 1 (
    echo ERROR: Compilation failed!
    pause
    exit /b 1
)

echo Converting to byte hex ^(objcopy^)...
%OBJCOPY% -O verilog "%SW_DIR%firmware.elf" "%MEM_DIR%\firmware_bytes.hex"

if errorlevel 1 (
    echo ERROR: objcopy failed!
    pause
    exit /b 1
)

echo Converting bytes to 32-bit words for readmemh...
powershell -ExecutionPolicy Bypass -File "%SW_DIR%mkfirmware.ps1" ^
    -In "%MEM_DIR%\firmware_bytes.hex" ^
    -Out "D:\fw\firmware.hex"

if errorlevel 1 (
    echo ERROR: hex conversion failed!
    pause
    exit /b 1
)

copy /Y "D:\fw\firmware.hex" "%MEM_DIR%\firmware.hex" >nul

echo.
echo Firmware built successfully:
echo   ELF:      %SW_DIR%firmware.elf
echo   HEX ^(words^): D:\fw\firmware.hex
pause
