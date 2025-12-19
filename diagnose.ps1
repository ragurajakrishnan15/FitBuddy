# Quick Troubleshooting Script
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "  Fitness App Diagnostic Check" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "1. Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = py --version 2>&1
    Write-Host "   ✓ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "   ✗ Python not found" -ForegroundColor Red
}

# Check MySQL
Write-Host "`n2. Checking MySQL..." -ForegroundColor Yellow
$mysqlRunning = Get-Service -Name "MySQL*" -ErrorAction SilentlyContinue | Where-Object {$_.Status -eq "Running"}
if ($mysqlRunning) {
    Write-Host "   ✓ MySQL is running" -ForegroundColor Green
} else {
    Write-Host "   ⚠ MySQL not detected" -ForegroundColor Yellow
}

# Check .env file
Write-Host "`n3. Checking .env file..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "   ✓ .env file exists" -ForegroundColor Green
    $envContent = Get-Content ".env" -Raw
    if ($envContent -match "GEMINI_API_KEY") {
        Write-Host "   ✓ GEMINI_API_KEY is set" -ForegroundColor Green
    } else {
        Write-Host "   ⚠ GEMINI_API_KEY not found in .env" -ForegroundColor Yellow
    }
} else {
    Write-Host "   ✗ .env file missing" -ForegroundColor Red
}

# Check key dependencies
Write-Host "`n4. Checking Python packages..." -ForegroundColor Yellow
$packages = @("flask", "streamlit", "mysql-connector-python", "google-generativeai")
foreach ($pkg in $packages) {
    try {
        $result = py -m pip show $pkg 2>$null
        if ($result) {
            Write-Host "   ✓ $pkg installed" -ForegroundColor Green
        } else {
            Write-Host "   ✗ $pkg NOT installed" -ForegroundColor Red
        }
    } catch {
        Write-Host "   ✗ $pkg NOT installed" -ForegroundColor Red
    }
}

# Check if ports are in use
Write-Host "`n5. Checking ports..." -ForegroundColor Yellow
$ports = @(5000, 8501, 8502, 8503, 8504, 8505)
foreach ($port in $ports) {
    $connection = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    if ($connection) {
        Write-Host "   ✓ Port $port is in use (app may be running)" -ForegroundColor Green
    } else {
        Write-Host "   ○ Port $port is free" -ForegroundColor Gray
    }
}

# Check database connection
Write-Host "`n6. Testing database connection..." -ForegroundColor Yellow
try {
    $result = py check_db.py 2>&1
    if ($result -match "fullname column exists") {
        Write-Host "   ✓ Database connection successful" -ForegroundColor Green
    } else {
        Write-Host "   ⚠ Database connection issue" -ForegroundColor Yellow
    }
} catch {
    Write-Host "   ⚠ Could not test database" -ForegroundColor Yellow
}

Write-Host "`n====================================" -ForegroundColor Cyan
Write-Host "  Diagnostic Complete!" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Summary
Write-Host "Quick Fixes:" -ForegroundColor Yellow
Write-Host "- Missing packages? Run: py -m pip install -r requirements.txt" -ForegroundColor White
Write-Host "- Database issue? Run: py database_setup.py" -ForegroundColor White  
Write-Host "- Flask not running? Run: py app.py" -ForegroundColor White
Write-Host "- Pop-ups blocked? Allow pop-ups for localhost:5000" -ForegroundColor White
Write-Host ""
Write-Host "Main app: http://localhost:5000" -ForegroundColor Cyan
Write-Host ""
