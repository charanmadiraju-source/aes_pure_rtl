#!/bin/bash
# run_sim.sh - Simulates the SoC using Icarus Verilog and opens GTKWave

echo "========================================================"
echo "    PicoRV32 AES SoC - Icarus Verilog Simulation"
echo "========================================================"

mkdir -p sim/out

echo "[1/3] Compiling RTL with iverilog..."
# The -D IVERILOG flag safely bypasses the Xilinx physical MMCM clock blocks
iverilog -D IVERILOG=1 \
    -I rtl \
    -s tb_soc_top \
    -o sim/out/soc_sim.vvp \
    sim/tb_soc_top.v rtl/*.v

if [ $? -ne 0 ]; then
    echo "ERROR: iverilog compilation failed!"
    exit 1
fi

echo "[2/3] Executing simulation..."
# Go into the sim folder so the $dumpfile("sim/soc_sim.vcd") path works correctly
# Actually, since $dumpfile points to "sim/soc_sim.vcd", we should run from the project root!
vvp sim/out/soc_sim.vvp

if [ ! -f "sim/soc_sim.vcd" ]; then
    echo "ERROR: VCD file was not generated."
    exit 1
fi

echo "[3/3] Opening GTKWave..."
# Check if running under WSL
if grep -qE "(Microsoft|WSL)" /proc/version &> /dev/null; then
    # We are in WSL. Try to open native GTKWave first, if not use Windows gtkwave.exe
    if command -v gtkwave &> /dev/null; then
        gtkwave sim/soc_sim.vcd &
    elif command -v gtkwave.exe &> /dev/null; then
        gtkwave.exe sim/soc_sim.vcd &
    else
        echo "Please open 'sim/soc_sim.vcd' manually in GTKWave on Windows."
    fi
else
    gtkwave sim/soc_sim.vcd &
fi
