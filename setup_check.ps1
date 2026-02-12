# Command Assistant - Setup Checker
# PowerShell Script to verify all prerequisites
# Run as: powershell -ExecutionPolicy Bypass -File setup_check.ps1

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Command Assistant - Setup Prerequisites Checker" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

$checks_passed = 0
$checks_total = 0

# Function to check item
function Check-Item {
    param(
        [string]$Name,
        [scriptblock]$CheckCommand,
        [string]$FixSuggestion
    )
    
    $checks_total++
    Write-Host "Checking: $Name ... " -NoNewline
    
    try {
        $result = & $CheckCommand
        if ($result) {
            Write-Host "✓" -ForegroundColor Green
            $checks_passed++
            return $true
        } else {
            Write-Host "✗" -ForegroundColor Red
            if ($FixSuggestion) {
                Write-Host "  Fix: $FixSuggestion" -ForegroundColor Yellow
            }
            return $false
        }
    } catch {
        Write-Host "✗" -ForegroundColor Red
        Write-Host "  Error: $_" -ForegroundColor Yellow
        if ($FixSuggestion) {
            Write-Host "  Fix: $FixSuggestion" -ForegroundColor Yellow
        }
        return $false
    }
}

# 1. Python Check
Write-Host ""
Write-Host "1. Python Installation" -ForegroundColor Magenta
Check-Item "Python 3.8+" `
    { (python --version 2>&1) -match "3\.[8-9]|4\." } `
    "Download from https://python.org and add to PATH"

# 2. Ollama Check
Write-Host ""
Write-Host "2. Ollama Installation" -ForegroundColor Magenta
$ollama_check = {
    $response = $null
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 -ErrorAction SilentlyContinue
        $response.StatusCode -eq 200
    } catch {
        $false
    }
}
Check-Item "Ollama Running" `
    $ollama_check `
    "Install Ollama from https://ollama.ai or run 'ollama serve' in another terminal"

# 3. Qwen Model Check
Write-Host ""
Write-Host "3. Qwen 2.5 Model" -ForegroundColor Magenta
$model_check = {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            $models = (ConvertFrom-Json $response.Content).models
            $has_qwen = $false
            foreach ($model in $models) {
                if ($model.name -like "*qwen2.5*") {
                    $has_qwen = $true
                    Write-Host "  (Found: $($model.name))" -ForegroundColor Cyan
                    break
                }
            }
            $has_qwen
        } else {
            $false
        }
    } catch {
        $false
    }
}
Check-Item "Qwen 2.5 Model" `
    $model_check `
    "Run: ollama pull qwen2.5:14b (takes 5-10 minutes)"

# 4. Required Ports Check
Write-Host ""
Write-Host "4. Required Ports" -ForegroundColor Magenta
$port_8000_check = {
    try {
        $connection = New-Object System.Net.Sockets.TcpClient
        $connection.Connect("localhost", 8000)
        $connection.Close()
        $false  # Port is in use
    } catch {
        $true   # Port is available
    }
}

$port_11434_check = {
    try {
        Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 | Out-Null
        $true   # Port is available (Ollama)
    } catch {
        $false
    }
}

Check-Item "Port 8000 (Web Server)" `
    $port_8000_check `
    "Port 8000 is already in use. Change port in main.py"

Check-Item "Port 11434 (Ollama)" `
    $port_11434_check `
    "Ollama port not accessible. Make sure Ollama is running"

# 5. Required Libraries Check
Write-Host ""
Write-Host "5. Python Dependencies" -ForegroundColor Magenta
$required_packages = @("fastapi", "uvicorn", "pydantic", "requests", "psutil")
$pip_check = {
    $packages = python -m pip list --quiet 2>&1
    $all_present = $true
    foreach ($pkg in $required_packages) {
        if (-not ($packages -like "*$pkg*")) {
            $all_present = $false
        }
    }
    $all_present
}
Check-Item "Required Python Packages" `
    $pip_check `
    "Run: pip install -r requirements.txt"

# 6. File Check
Write-Host ""
Write-Host "6. Project Files" -ForegroundColor Magenta
$files = @("main.py", "frontend.html", "requirements.txt", "README.md")
foreach ($file in $files) {
    Check-Item "$file exists" `
        { Test-Path $file } `
        "File is missing in the project directory"
}

# 7. Windows Version Check
Write-Host ""
Write-Host "7. System Requirements" -ForegroundColor Magenta
$win_version = [System.Environment]::OSVersion.VersionString
$win_check = {
    $version = [System.Environment]::OSVersion.Version
    ($version.Major -eq 10 -and $version.Build -ge 19041) -or ($version.Major -gt 10)
}
Check-Item "Windows 10/11 (Build 19041+)" `
    $win_check `
    "You have: $win_version - Some features may not work on older versions"

# Summary
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "Summary: $checks_passed / $checks_total checks passed" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan

if ($checks_passed -eq $checks_total) {
    Write-Host ""
    Write-Host "✓ All checks passed! You're ready to go!" -ForegroundColor Green
    Write-Host ""
    Write-Host "To start the application, run:" -ForegroundColor Green
    Write-Host "  .\run.bat" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Then access at: http://localhost:8000" -ForegroundColor Green
    exit 0
} else {
    $failed = $checks_total - $checks_passed
    Write-Host ""
    Write-Host "✗ $failed check(s) failed. Please fix the issues above." -ForegroundColor Red
    Write-Host ""
    Write-Host "Quick fixes:" -ForegroundColor Yellow
    Write-Host "1. Python: https://python.org" -ForegroundColor Yellow
    Write-Host "2. Ollama: https://ollama.ai" -ForegroundColor Yellow
    Write-Host "3. Model:  Run 'ollama pull qwen2.5:14b'" -ForegroundColor Yellow
    Write-Host "4. Deps:   Run 'pip install -r requirements.txt'" -ForegroundColor Yellow
    exit 1
}
