@echo off
REM Beispiel für eine Batch-Datei
setlocal enabledelayedexpansion
set ZIEL=%USERPROFILE%\Desktop
:start
if exist "%ZIEL%" (echo Ordner gefunden) else goto :ende
for %%f in (*.txt) do echo %%f
:ende
endlocal
