# Run Streamlit Fitness App
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Starting Streamlit Fitness App" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Starting Streamlit on port 8000..." -ForegroundColor Yellow
Write-Host ""
Write-Host "App will open in your browser at:" -ForegroundColor Green
Write-Host "http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "To stop the app, press Ctrl+C" -ForegroundColor Yellow
Write-Host ""

py -m streamlit run streamlit_main.py --server.port 8000
