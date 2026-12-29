"""Refresh the Build-RE index using each game's own measured tables."""
import argparse
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
RELEASES = {
    "Deer": ["Redneck Deer Huntin’ 1.06"],
    "EPB": ["Extreme Paintbrawl 1.0", "Extreme Paintbrawl update"],
    "Fate": ["Fate demo · 1996-10-18"],
    "Lot7P": ["Seven Paladins 1.00", "Seven Paladins · 1994-11-04"],
    "PowerSlave": ["PowerSlave US", "Exhumed EU", "PowerSlave · 1996-09-24"],
}
START = "<!-- progress:start -->"
END = "<!-- progress:end -->"


def table():
    yield "| Project | Release | Restored C | Share | WMAKE / WLINK |"
    yield "| --- | --- | --- | ---: | ---: |"
    for game, labels in RELEASES.items():
        path = game + "-RE/README.md"
        if (ROOT / path).is_file():
            text = (ROOT / path).read_text(encoding="utf-8")
        else:
            # Sparse checkouts still have the other games in their Git index.
            text = subprocess.check_output(["git", "show", ":" + path], cwd=ROOT).decode()
        block = text.split("<!-- code-attribution:start -->")[1].split("<!-- code-attribution:end -->")[0]
        c_row = next(s for s in block.splitlines() if s.startswith(("| C |", "| Restored C |")))
        link_row = next(s for s in block.splitlines() if s.startswith("| WMAKE / WLINK |"))
        shares = re.findall(r"\d+(?:\.\d+)?%", c_row)
        bars = re.findall(r"\x60([█░▏▎▍▌▋▊▉]+)\x60", c_row)
        links = re.findall(r"\d+(?:\.\d+)?%", link_row)
        for label, bar, share, link in zip(labels, bars, shares, links, strict=True):
            yield f"| [{game}]({path}) | {label} | " + chr(96) + bar + chr(96) + f" | {share} | {link} |"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    index = ROOT / "README.md"
    original = index.read_text(encoding="utf-8")
    before, rest = original.split(START)
    _, after = rest.split(END)
    current = before + START + "\n\n" + "\n".join(table()) + "\n\n" + END + after
    if current != original:
        if args.check:
            raise SystemExit("Progress differs. Run python progress.py")
        index.write_text(current, encoding="utf-8", newline="\n")
