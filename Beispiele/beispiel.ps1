# Beispiel-Skript für PowerShell
param([string]$Ordner = "C:\Temp")
<# Mehrzeiliger
   Kommentar #>
$dateien = Get-ChildItem -Path $Ordner -Filter "*.log"
foreach ($d in $dateien) {
    if ($d.Length -gt 1MB) { Write-Host "Groß: $($d.Name)" }
}
