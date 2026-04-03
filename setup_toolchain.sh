#!/bin/bash
echo "========================================================"
echo "Automatic xPack RISC-V GCC Toolchain Downloader (WSL/Linux)"
echo "========================================================"
echo

TOOLS_DIR="$(dirname "$0")/tools"
mkdir -p "$TOOLS_DIR"
cd "$TOOLS_DIR" || exit 1

FILENAME="xpack-riscv-none-elf-gcc-15.2.0-1-linux-x64.tar.gz"
URL="https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases/download/v15.2.0-1/$FILENAME"

echo "[1/3] Downloading RISC-V GCC 15.2.0-1 (Linux x64)..."
curl -L -O -k "$URL"

if [ ! -f "$FILENAME" ]; then
    echo "ERROR: Download failed."
    exit 1
fi

echo "[2/3] Extracting toolchain..."
tar -xzf "$FILENAME"

if [ $? -ne 0 ]; then
    echo "ERROR: Extraction failed."
    exit 1
fi

echo "[3/3] Cleaning up..."
rm "$FILENAME"

echo
echo "========================================================"
echo "SUCCESS! The RISC-V toolchain is now installed in:"
echo "$PWD/xpack-riscv-none-elf-gcc-15.2.0-1"
echo "You can now run sw/build.sh to compile firmware."
echo "========================================================"
