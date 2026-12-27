"""Refresh the README from the per-release instruction counts in the progress notes."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTS = ROOT / "docs/C-RESTORATION-PROGRESS.md"
README = ROOT / "README.md"
START = "<!-- code-attribution:start -->"
END = "<!-- code-attribution:end -->"
HEADER = "| Measure | PowerSlave US | Exhumed EU | PowerSlave Sep 24 |"
MEASURES = ("Restored C", "ASM to reconstruct", "ASM to keep", "WMAKE / WLINK", "Precompiled code")


def cell(count, total):
    ticks = round(192 * count / total)
    if 0 < count < total:
        ticks = min(191, max(1, ticks))
    whole, eighths = divmod(ticks, 8)
    bar = "█" * whole + " ▏▎▍▌▋▊▉"[eighths].strip()
    return f"**{100 * count / total:.3f}%** `{bar:░<24}`"


def table(notes):
    lines = notes.splitlines()
    first = lines.index(HEADER) + 2
    rows = {}
    for index, label in enumerate(("Instruction bytes", *MEASURES), first):
        name, *values = (s.strip() for s in lines[index].strip("|").split("|"))
        if name != label or len(values) != 3:
            raise ValueError(f"Expected three release counts for {label}")
        rows[label] = [int(v.replace(",", "")) for v in values]

    totals = rows.pop("Instruction bytes")
    for i, total in enumerate(totals):
        if total <= 0 or any(not 0 <= row[i] <= total for row in rows.values()):
            raise ValueError(f"Invalid instruction count in column {i + 1}")
        # Native linking overlaps the source categories.
        if sum(row[i] for key, row in rows.items() if key != "WMAKE / WLINK") != total:
            raise ValueError(f"Source counts do not balance in column {i + 1}")

    result = [HEADER, "| --- | ---: | ---: | ---: |"]
    for label, values in rows.items():
        cells = [cell(v, n) for v, n in zip(values, totals)]
        result.append("| " + " | ".join([label, *cells]) + " |")
    return "\n".join(result)


def refresh(readme, notes):
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) > readme.index(END):
        raise ValueError("Expected one marked README progress table")
    return readme.partition(START)[0] + START + "\n\n" + table(notes) + "\n\n" + END + readme.partition(END)[2]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace only the marked README table")
    args = parser.parse_args()
    original = README.read_text(encoding="utf-8")
    updated = refresh(original, COUNTS.read_text(encoding="utf-8"))
    if updated != original:
        if not args.write:
            parser.error("README progress is stale. Run python -B tools/restoration_progress.py --write")
        README.write_text(updated, encoding="utf-8")
