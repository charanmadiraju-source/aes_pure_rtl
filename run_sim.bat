@echo off
echo ========================================================
echo     PicoRV32 AES SoC - Icarus Verilog Simulation
echo ========================================================

if not exist "sim\out" mkdir "sim\out"

echo [1/3] Compiling RTL with iverilog...
iverilog -D IVERILOG=1 ^
    -I rtl ^
    -s tb_soc_top ^
    -o sim\out\soc_sim.vvp ^
    sim\tb_soc_top.v rtl\*.v

if errorlevel 1 (
    echo ERROR: iverilog compilation failed!
    pause
    exit /b 1
)

echo [2/3] Executing simulation...
vvp sim\out\soc_sim.vvp

if not exist "sim\soc_sim.vcd" (
    echo ERROR: VCD file was not generated.
    pause
    exit /b 1
)

echo [3/3] Opening GTKWave...
start gtkwave sim\soc_sim.vcd

echo Done!
