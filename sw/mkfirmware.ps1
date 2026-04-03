# mkfirmware.ps1
# Converts objcopy -O verilog byte-wide hex to 32-bit word hex for $readmemh
# Usage: powershell -File mkfirmware.ps1 <input.hex> <output.hex>

param(
    [string]$In  = "$PSScriptRoot\..\mem\firmware_bytes.hex",
    [string]$Out = "D:\fw\firmware.hex"
)

$bytes = [System.Collections.Generic.List[byte]]::new()
$base_addr = 0

foreach ($line in Get-Content $In) {
    $line = $line.Trim()
    if ($line -eq "") { continue }
    if ($line.StartsWith("@")) {
        # byte address (ignored — we assume contiguous from 0)
        continue
    }
    # Each token is a hex byte
    foreach ($tok in $line -split '\s+') {
        if ($tok -ne "") {
            $bytes.Add([Convert]::ToByte($tok, 16))
        }
    }
}

# Pad to 4-byte boundary
while ($bytes.Count % 4 -ne 0) { $bytes.Add(0) }

$words = [System.Collections.Generic.List[uint32]]::new()
for ($i = 0; $i -lt $bytes.Count; $i += 4) {
    $w = [uint32]$bytes[$i] `
       -bor ([uint32]$bytes[$i+1] -shl 8) `
       -bor ([uint32]$bytes[$i+2] -shl 16) `
       -bor ([uint32]$bytes[$i+3] -shl 24)
    $words.Add($w)
}

$lines = [System.Collections.Generic.List[string]]::new()
$lines.Add("@00000000")
foreach ($w in $words) {
    $lines.Add($w.ToString("X8"))
}

[System.IO.File]::WriteAllLines($Out, $lines)
Write-Host "Written $($words.Count) words to $Out"
