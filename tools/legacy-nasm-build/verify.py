from pathlib import Path
import subprocess


root = Path(__file__).resolve().parent
cases = (
    ("32-bit GS word store", "6566c7003412", "6665c7003412"),
    ("32-bit GS word store with displacement", "6566c740120500", "6665c740120500"),
    ("REPNE STOSB", "f2aa", "f2aa"),
    ("REPNE STOSW", "66f2ab", "66f2ab"),
    ("REPNE STOSD", "f2ab", "f2ab"),
    ("Standalone REPNE followed by STOSW", "f266ab", "f266ab"),
    ("32-bit word store with no segment override", "66c7003412", "66c7003412"),
    ("32-bit GS dword store", "65c70034120000", "65c70034120000"),
    ("32-bit FS word store with 16-bit addressing", "646766c7073412", "666467c7073412"),
    ("16-bit GS dword store", "6566c70734120000", "6566c70734120000"),
    ("64-bit GS word store", "6566c7003412", "6566c7003412"),
)
assembler_paths = (
    root.parents[1] / "tools" / "inputs" / "nasm" / "nasm.exe",
    root / "nasm.exe",
)
for index, assembler in enumerate(assembler_paths):
    output = root / ("prefixes-patched.bin" if index else "prefixes-stock.bin")
    subprocess.run(
        [str(assembler), "-f", "bin", "-o", str(output), str(root / "prefixes.asm")],
        check=True,
    )
    expected = bytes.fromhex("".join(case[index + 1] for case in cases))
    result = output.read_bytes()
    if result != expected:
        raise SystemExit(
            f"{assembler} encoding mismatch\nexpected {expected.hex()}\nactual   {result.hex()}"
        )

print(f"{'Symbolic instruction':50} {'Stock NASM':18} Patched NASM")
for name, stock, patched in cases:
    print(f"{name:50} {stock:18} {patched}")
