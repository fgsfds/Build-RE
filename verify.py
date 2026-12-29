"""Run one project's Windows checks in a clean child process per command."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROJECTS = ("Deer", "EPB", "Fate", "Lot7P", "PowerSlave")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", choices=PROJECTS)
    parser.add_argument("--archive", type=Path, help="optional PowerSlave reference directory")
    args = parser.parse_args()
    game = args.game
    project = ROOT / (game + "-RE")
    if not project.is_dir():
        parser.error(f"Check out {project.name} first")
    if args.archive and game != "PowerSlave":
        parser.error("--archive applies to PowerSlave only")
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env["PATH"]
    scratch = project / "work" / "tmp"
    scratch.mkdir(parents=True, exist_ok=True)
    env.update(TMP=str(scratch), TEMP=str(scratch), PYTHONDONTWRITEBYTECODE="1")

    def run(*cmd):
        print("+", subprocess.list2cmdline(cmd), flush=True)
        subprocess.run([sys.executable, "-B", *cmd], cwd=project, env=env, check=True)

    def tests(folder):
        run("-m", "unittest", "discover", "-s", folder)

    if game == "Deer":
        tests("tools")
        run("tools/verify_ci_build.py")
        run("tools/restoration_coverage.py", "work/ci-build/RDH.EXE", "--check")
    elif game == "EPB":
        research = project / "work/research"
        if research.is_dir():
            env["PYTHONPATH"] = str(research)
        run("tools/restore.py", "validate", "--full")
        run("tools/restoration_coverage.py", "--check")
    elif game == "Fate":
        from time import time_ns
        options = []
        if (project / "work/ci-build").exists():
            options = ["--build", f"work/verify-{time_ns()}"]
        run("tools/verify_ci_build.py", "--jobs", "4", "--full", *options)
    elif game == "Lot7P":
        nasm = project / "tools/inputs/nasm/nasm.exe"
        env["LOT7P_TEST_NASM"] = str(nasm.resolve(strict=True))
        for key, tool in {
            "WCC386": "watcom105/binw/wcc386.exe",
            "WCC386_901": "watcom901/binw/wcc386.exe",
            "WCC386_95B": "watcom95b/binw/wcc386.exe",
            "DOSBOX": "dosbox-staging/dosbox.exe",
        }.items():
            env["LOT7P_TEST_" + key] = str((project / "work" / tool).resolve(strict=True))
        tests("tests")
        run("tools/build_game.py", "work/out", "--nasm", str(nasm),
            "--wcc386", "work/watcom105/binw/wcc386.exe",
            "--wcc386-901", "work/watcom901/binw/wcc386.exe",
            "--wcc386-95b", "work/watcom95b/binw/wcc386.exe",
            "--dosbox", "work/dosbox-staging/dosbox.exe")
    else:
        tests("tools/tests")
        run("tools/verify_source.py")
        run("tools/build_source_only.py", "--out", "work/source-only")
        run("tools/restoration_coverage.py")
        if args.archive:
            run("tools/build_powerslave.py", str(args.archive.resolve(strict=True)))
    print(game, "passed", flush=True)


if __name__ == "__main__":
    main()
