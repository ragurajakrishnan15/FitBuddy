# Fitness App Setup Script
# Run this script to set up your fitness app

Write-Host "==================================" -ForegroundColor Cyan
Write-Host "  Fitness App Setup" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found! Please install Python 3.8 or higher." -ForegroundColor Red
    exit 1
}

# Check MySQL installation
Write-Host "`nChecking MySQL installation..." -ForegroundColor Yellow
$mysqlRunning = Get-Service -Name "MySQL*" -ErrorAction SilentlyContinue | Where-Object {$_.Status -eq "Running"}
if ($mysqlRunning) {
    Write-Host "✓ MySQL service is running" -ForegroundColor Green
} else {
    Write-Host "⚠ MySQL service not detected. Please ensure MySQL is installed and running." -ForegroundColor Yellow
}

# Create .env file if it doesn't exist
Write-Host "`nSetting up environment variables..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
} else {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "✓ Created .env file from template" -ForegroundColor Green
        Write-Host "⚠ Please edit .env file and add your configuration!" -ForegroundColor Yellow
    } else {
        Write-Host "✗ .env.example not found!" -ForegroundColor Red
    }
}

# Install dependencies
Write-Host "`nInstalling Python dependencies..." -ForegroundColor Yellow
try {
    pip install -r requirements.txt
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Setup database
Write-Host "`nSetting up database..." -ForegroundColor Yellow
$setupDb = Read-Host "Do you want to set up the database now? (y/n)"
if ($setupDb -eq "y" -or $setupDb -eq "Y") {
    try {
        python database_setup.py
        Write-Host "✓ Database setup completed" -ForegroundColor Green
    } catch {
        Write-Host "✗ Database setup failed. Please check your MySQL credentials in .env" -ForegroundColor Red
    }
}

Write-Host "`n==================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Cyan
Write-Host "==================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file with your configuration (especially GEMINI_API_KEY)" -ForegroundColor White
Write-Host "2. Ensure MySQL is running" -ForegroundColor White
Write-Host "3. Run: python app.py" -ForegroundColor White
Write-Host "4. Open browser: http://localhost:5000" -ForegroundColor White
Write-Host ""
Write-Host "Test account:" -ForegroundColor Yellow
Write-Host "  Username: testuser" -ForegroundColor White
Write-Host "  Password: password" -ForegroundColor White
Write-Host ""
