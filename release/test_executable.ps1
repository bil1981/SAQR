# Script de test rapide pour vérifier l'exécutable SIEM Dashboard
# Lance l'exécutable pendant 5 secondes pour voir s'il démarre sans erreur

Write-Host "=== Test de l'executable SIEM Dashboard ===" -ForegroundColor Cyan
Write-Host "Lancement de SIEM-Dashboard.exe pendant 5 secondes..." -ForegroundColor Yellow

$exePath = Join-Path $PSScriptRoot "SIEM-Dashboard.exe"

if (Test-Path $exePath) {
    Write-Host "Executable trouve: $exePath" -ForegroundColor Green

    # Lancer l'exécutable en arrière-plan
    $process = Start-Process -FilePath $exePath -PassThru

    # Attendre 5 secondes
    Start-Sleep -Seconds 5

    # Tuer le processus
    if (!$process.HasExited) {
        $process.Kill()
        Write-Host "Processus arrete apres 5 secondes" -ForegroundColor Yellow
    }

    Write-Host "Test termine - Si aucune erreur 'No module named main', c'est corrige!" -ForegroundColor Green
} else {
    Write-Host "ERREUR: Executable non trouve a $exePath" -ForegroundColor Red
}