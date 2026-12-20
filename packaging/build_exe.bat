@echo off
setlocal EnableExtensions
rem ------------------------------------------------------------------
rem  build_exe.bat - baut dist\FederCode-3.6.0.exe mit PyInstaller.
rem  Doppelklick genuegt. Voraussetzung: Python 3.10+ fuer Windows
rem  (mit "py"-Starter, Standard beim Installer von python.org).
rem
rem  Aufruf:
rem    build_exe.bat                 Tests ausfuehren, dann EXE bauen
rem    build_exe.bat --ohne-tests    Tests UEBERSPRINGEN (siehe Warnung unten)
rem    build_exe.bat --hilfe         diese Hilfe
rem
rem  Schlagen Tests fehl, wird keine EXE gebaut; das Skript nennt die
rem  fehlgeschlagenen Tests und das Protokoll build\test_protokoll.txt.
rem ------------------------------------------------------------------
chcp 65001 >nul
set "OHNE_TESTS="
if /i "%~1"=="--ohne-tests" set "OHNE_TESTS=1"
if /i "%~1"=="/ohne-tests" set "OHNE_TESTS=1"
if /i "%~1"=="--hilfe" goto :hilfe
if /i "%~1"=="/?" goto :hilfe
cd /d "%~dp0\.."
if not exist build mkdir build
set "LOG=%CD%\build\test_protokoll.txt"

echo [1/3] PyInstaller installieren/aktualisieren ...
py -3 -m pip install --upgrade pyinstaller || goto :fehler

if defined OHNE_TESTS goto :ohne_tests
echo [2/3] Tests ausfuehren (Fenster blinken kurz auf - bitte nicht dazwischenklicken) ...
py -3 -m unittest discover -s tests -t . > "%LOG%" 2>&1
if errorlevel 1 goto :tests_fehlgeschlagen
findstr /b /c:"Ran " /c:"OK" "%LOG%"
goto :bauen

:ohne_tests
echo [2/3] Tests UEBERSPRUNGEN (--ohne-tests).
echo.
echo   *** WARNUNG: Die EXE wird ungeprueft gebaut. Fehler im Programm
echo   *** koennen unentdeckt bleiben. Nur fuer Notfaelle verwenden und die
echo   *** Tests spaeter mit run_tests.bat nachholen.
echo.

:bauen
echo [3/3] EXE bauen ...
py -3 -m PyInstaller --noconfirm --clean packaging\FederCode.spec || goto :fehler

echo.
echo Fertig: dist\FederCode-3.6.0.exe
if defined OHNE_TESTS echo (Achtung: ohne Tests gebaut.)
pause
exit /b 0

:tests_fehlgeschlagen
echo.
echo ================= TESTS FEHLGESCHLAGEN =================
findstr /b /c:"FAIL: " /c:"ERROR: " "%LOG%"
echo ---------------------------------------------------------
findstr /b /c:"Ran " /c:"FAILED" "%LOG%"
echo.
echo Es wurde KEINE EXE gebaut.
echo Vollstaendiges Protokoll mit Fehlerdetails:
echo   %LOG%
echo Einzelnen Test genauer ansehen:  run_tests.bat tests.test_gui_diff -v
echo Trotzdem bauen (ungeprueft!):    build_exe.bat --ohne-tests
goto :ende_fehler

:hilfe
echo build_exe.bat           Tests ausfuehren, danach die EXE bauen
echo build_exe.bat --ohne-tests   Tests ueberspringen (EXE ist dann ungeprueft!)
echo Schlagen Tests fehl, werden sie namentlich aufgelistet; Protokoll: build\test_protokoll.txt
pause
exit /b 0

:fehler
echo.
echo FEHLER - bitte die Meldungen oben lesen.
:ende_fehler
pause
exit /b 1
