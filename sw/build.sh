#!/bin/bash
# build.sh — Compile firmware for PicoRV32 SoC (Linux/WSL)

SW_DIR="$(dirname "$0")"
MEM_DIR="$SW_DIR/../mem"
CC="$SW_DIR/../../tools/xpack-riscv-none-elf-gcc-15.2.0-1/bin/riscv-none-elf-gcc"
OBJCOPY="$SW_DIR/../../tools/xpack-riscv-none-elf-gcc-15.2.0-1/bin/riscv-none-elf-objcopy"

echo "Compiling firmware..."

"$CC" -save-temps -march=rv32imc -mabi=ilp32 -O2 -nostdlib -ffreestanding \
    -I"$SW_DIR" \
    -T "$SW_DIR/linker.ld" \
    "$SW_DIR/crt0.S" "$SW_DIR/main.c" \
    -o "$SW_DIR/firmware.elf"

if [ $? -ne 0 ]; then
    echo "ERROR: Compilation failed!"
    exit 1
fi

echo "Converting to byte hex (objcopy)..."
"$OBJCOPY" -O verilog "$SW_DIR/firmware.elf" "$MEM_DIR/firmware_bytes.hex"

if [ $? -ne 0 ]; then
    echo "ERROR: objcopy failed!"
    exit 1
fi

echo "Converting bytes to 32-bit words (using Python under WSL)..."
python3 -c '
import sys
try:
    with open(sys.argv[1], "r") as f:
        lines = [l.strip() for l in f if not l.startswith("@")]
    words, buf = [], []
    for line in lines:
        for byte_str in line.split():
            buf.append(byte_str)
            if len(buf) == 4:
                words.append("".join(reversed(buf)))
                buf = []
    if buf:
        words.append("".join(reversed(buf + ["00"]*(4-len(buf)))))
    with open(sys.argv[2], "w") as f:
        for w in words:
            f.write(w + "\n")
except Exception as e:
    print(e)
    sys.exit(1)
' "$MEM_DIR/firmware_bytes.hex" "$MEM_DIR/firmware.hex"

if [ $? -ne 0 ]; then
    echo "ERROR: hex conversion failed!"
    exit 1
fi

# Also place a copy in the hardcoded D:\fw\ firmware path used by Vivado if accessible
# In WSL, physical drives are mapped under /mnt/
if [ -d "/mnt/d/fw/" ]; then
    cp "$MEM_DIR/firmware.hex" "/mnt/d/fw/firmware.hex"
    echo "  HEX (Vivado Base): /mnt/d/fw/firmware.hex"
fi

echo
echo "Firmware built successfully:"
echo "  ELF:      $SW_DIR/firmware.elf"
echo "  HEX (Local): $MEM_DIR/firmware.hex"
