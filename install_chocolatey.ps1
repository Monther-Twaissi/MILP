# Install Chocolatey Package Manager
# Run this script in PowerShell as Administrator

Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

Write-Host "Chocolatey installation complete!" -ForegroundColor Green
Write-Host "Close and reopen PowerShell, then run: choco install coinor-cbc -y" -ForegroundColor Yellow
