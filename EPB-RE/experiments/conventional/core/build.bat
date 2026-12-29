@echo off
set WATCOM=C:
set PATH=C:\BINW
wmake -l err.log all > build.log
if errorlevel 1 goto failed
wmake -l repeat.err all > repeat.log
if errorlevel 1 goto failed
echo PASS > result.txt
goto done
:failed
echo FAIL > result.txt
:done
