@echo off
setlocal EnableExtensions
rem ------------------------------------------------------------------
rem  run_tests.bat - fuehrt die Tests von FederCode aus (ohne zu bauen).
rem  Aufruf:
rem    run_tests.bat                       alle Tests
rem    run_tests.bat tests.test_gui_diff   nur ein Modul
rem    run_tests.bat tests.test_gui_diff.TestDiffWindow.test_ignore_options -v
rem  Die Tests oeffnen kurz Fenster und simulieren Tastendruecke: waehrenddessen
rem  bitte nicht in andere Fenster klicken.
rem  Fehlgeschlagene Tests werden am Ende namentlich aufgelistet;
rem  das ganze Protokoll steht in build\test_protokoll.txt.
rem ------------------------------------------------------------------
chcp 65001 >nul
cd /d "%~dp0"
if not exist build mkdir build
set "LOG=%CD%\build\test_protokoll.txt"
set "PY=py -3"
if "%~1"=="" (
  %PY% -m unittest discover -s tests -t . > "%LOG%" 2>&1
) else (
  %PY% -m unittest %* > "%LOG%" 2>&1
)
set "RC=%ERRORLEVEL%"
type "%LOG%"
echo.
if "%RC%"=="0" (
  echo ===== ALLE TESTS BESTANDEN =====
) else (
  echo ===== TESTS FEHLGESCHLAGEN =====
  findstr /b /c:"FAIL: " /c:"ERROR: " "%LOG%"
  echo Protokoll: %LOG%
)
pause
exit /b %RC%
