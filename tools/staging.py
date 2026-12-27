"""Run local compiler jobs in one isolated, synchronous DOSBox Staging process."""
import os
import re
import subprocess

from verify_control import compiler_slot


def run(work, dosbox, jobs):
    """Each job specifies the log stem and an internal, single-line DOS command."""
    work = work.resolve(strict=True)
    if not jobs or any(not re.fullmatch(r"[A-Z0-9_]{1,8}", name) for name, _ in jobs):
        raise ValueError("Invalid compiler job")
    commands = ["@echo off"]
    marker = work / "RESULT.TXT"
    marker.unlink(missing_ok=True)
    names = set()
    for name, cmd in jobs:
        if "\n" in cmd or "\r" in cmd or len(cmd) > 112:
            raise ValueError("Invalid DOS command")
        names.add(name)
        commands += [f"echo {name} > C:\\ACTIVE.TXT", f"{cmd} > C:\\{name}.LOG",
                     "if errorlevel 1 goto failed"]
    commands += ["echo PASS > C:\\RESULT.TXT", "goto done", ":failed", "echo FAIL > C:\\RESULT.TXT",
                 ":done"]
    (work / "COMPILE.BAT").write_text("\r\n".join(commands) + "\r\n", encoding="ascii", newline="")
    conf = work / "build.conf"
    conf.write_text("\n".join(("[sdl]", "fullscreen=false", "output=surface", "[dosbox]",
                               "memsize=48", "[cpu]", "core=dynamic", "cycles=max",
                               "[mixer]", "nosound=true", "[midi]", "mididevice=none",
                               "[autoexec]", f'mount c "{work}"', "c:", "call compile.bat",
                               "exit", "")), encoding="ascii")
    environment = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    # Slow hosts can require more time for a complete WMAKE and WLINK stage.
    timeout = max(240, int(environment.get("DEER_STAGE_TIMEOUT", "240")))
    with compiler_slot():
        result = subprocess.run([str(dosbox.resolve(strict=True)), "-conf", str(conf), "-noconsole"],
                                cwd=work, env=environment, capture_output=True, timeout=timeout,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode or not marker.is_file() or marker.read_text().strip() != "PASS":
        active = work / "ACTIVE.TXT"
        unit = active.read_text().strip() if active.exists() else ""
        log = work / f"{unit}.LOG" if unit in names else None
        detail = log.read_text(errors="replace") if log and log.is_file() else ""
        raise ValueError(f"Compiler job failed in {unit}: {detail[-900:]}")
