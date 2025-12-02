<#
.SYNOPSIS
  Download GitHub CLI (gh) MSI via a trusted proxy (ghproxy) and verify SHA256 before installing.

.DESCRIPTION
  This script attempts to download the specified gh release (Windows x64 MSI) via ghproxy,
  computes a SHA256 hash and prints it out for manual verification. Optionally you can pass
  an expected SHA256 value to automatically verify the file. After successful verification the
  script optionally runs the MSI installer silently.

USAGE
  # Download, show hash and prompt to install
  .\scripts\install_gh_via_proxy.ps1 -Version 2.83.1

  # Download and verify against a known hash then install automatically
  .\scripts\install_gh_via_proxy.ps1 -Version 2.83.1 -ExpectedHash "<SHA256_HEX>" -AutoInstall

NOTES
  - If your network blocks GitHub but allows ghproxy (or another proxy), this will use ghproxy.com.
  - Prefer downloading on a machine that can access GitHub directly and copy the MSI to this host
    when possible (most secure). Always compare SHA256 with an official source before running.
#>

param(
    [string]$Version = "2.83.1",
    [string]$ProxyPrefix = 'https://ghproxy.com/https://github.com/cli/cli/releases/download',
    [string]$ExpectedHash = '',
    [switch]$AutoInstall
)

Set-StrictMode -Version Latest

try {
    $asset = "gh_$($Version)_windows_amd64.msi"
    $url = "$($ProxyPrefix)/v$Version/$asset"
    $msi = Join-Path -Path $env:TEMP -ChildPath $asset

    Write-Host "Downloading gh $Version via proxy: $url" -ForegroundColor Cyan
    Invoke-WebRequest -Uri $url -OutFile $msi -UseBasicParsing -ErrorAction Stop

    Write-Host "Downloaded to: $msi" -ForegroundColor Green

    $hashObj = Get-FileHash -Path $msi -Algorithm SHA256
    $hash = $hashObj.Hash
    Write-Host "SHA256: $hash" -ForegroundColor Yellow

    if ($ExpectedHash -ne '') {
        if ($hash.ToLower() -ne $ExpectedHash.ToLower()) {
            Write-Host "ERROR: computed hash does NOT match expected value." -ForegroundColor Red
            Write-Host "Expected: $ExpectedHash" -ForegroundColor Red
            Write-Host "Got     : $hash" -ForegroundColor Red
            exit 2
        } else {
            Write-Host "Hash verification OK." -ForegroundColor Green
        }
    } else {
        Write-Host "No expected hash provided — please compare the SHA256 with the official release page before installing." -ForegroundColor Yellow
    }

    if (-not $AutoInstall) {
        $ans = Read-Host "Install MSI now? (Y/N)"
        if ($ans -notmatch '^[Yy]') {
            Write-Host "Skipping installation. You can run: msiexec /i $msi" -ForegroundColor Yellow
            exit 0
        }
    }

    Write-Host "Installing (silent)..." -ForegroundColor Cyan
    Start-Process -FilePath msiexec -ArgumentList "/i", $msi, "/qn" -Wait -NoNewWindow

    # Print version to confirm
    Write-Host "Installation finished. Checking gh version..." -ForegroundColor Cyan
    $gh = & gh --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host $gh -ForegroundColor Green
    } else {
        Write-Host "gh command not found after install. You may need to reopen PowerShell or add gh to PATH." -ForegroundColor Yellow
    }
}
catch {
    Write-Host "Failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
