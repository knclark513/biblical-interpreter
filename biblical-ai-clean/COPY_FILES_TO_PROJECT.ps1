# PowerShell script to copy deployment files to your project folder
# Run this in PowerShell from your biblical-ai-clean directory

Write-Host "Copying deployment files to current directory..." -ForegroundColor Green

# Get the current directory
$projectDir = Get-Location

Write-Host "Target directory: $projectDir" -ForegroundColor Cyan

# Note: The files below should be downloaded from Claude.ai outputs folder
# and placed in your biblical-ai-clean directory

Write-Host ""
Write-Host "INSTRUCTIONS:" -ForegroundColor Yellow
Write-Host "1. Download these 3 files from Claude.ai:" -ForegroundColor White
Write-Host "   - api.py" -ForegroundColor White
Write-Host "   - Dockerfile" -ForegroundColor White
Write-Host "   - requirements_production.txt" -ForegroundColor White
Write-Host ""
Write-Host "2. Save them to: $projectDir" -ForegroundColor White
Write-Host ""
Write-Host "3. Verify they exist:" -ForegroundColor White
Write-Host '   Get-ChildItem -Name | Select-String -Pattern "api.py|Dockerfile|requirements"' -ForegroundColor Cyan
Write-Host ""
Write-Host "4. Continue with Step 4.3 in the deployment guide" -ForegroundColor White
