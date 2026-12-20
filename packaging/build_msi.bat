@echo off
rem ------------------------------------------------------------------
rem  build_msi.bat – baut dist\FederCode-3.6.0.msi mit dem WiX Toolset v5.
rem  Einmalig vorher installieren (Eingabeaufforderung):
rem      winget install Microsoft.DotNet.SDK.8
rem      dotnet tool install --global wix --version 5.0.2
rem      wix extension add -g WixToolset.UI.wixext/5.0.2
rem      wix extension add -g WixToolset.Util.wixext/5.0.2
rem  Vorher build_exe.bat ausführen (die EXE muss in dist\ liegen).
rem ------------------------------------------------------------------
chcp 65001 >nul
cd /d "%~dp0"

where wix >nul 2>nul || (
  echo WiX fehlt. Bitte ausfuehren:  dotnet tool install --global wix --version 5.0.2
  goto :fehler
)
if not exist "..\dist\FederCode-3.6.0.exe" (
  echo Die EXE fehlt. Bitte zuerst build_exe.bat ausfuehren.
  goto :fehler
)

wix build FederCode.wxs -arch x64 -ext WixToolset.UI.wixext -ext WixToolset.Util.wixext -o ..\dist\FederCode-3.6.0.msi || goto :fehler

echo.
echo Fertig: dist\FederCode-3.6.0.msi
pause
exit /b 0

:fehler
echo.
echo FEHLER - bitte die Meldungen oben lesen.
pause
exit /b 1
