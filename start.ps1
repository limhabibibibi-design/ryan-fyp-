param (
    [switch]$qa
)

Write-Host "[INFO] Activating virtual environment..." -ForegroundColor Cyan
. .\.venv\Scripts\Activate.ps1

if ($qa) {
    Write-Host "[INFO] Running Alba QA test suite..." -ForegroundColor Yellow
    python -m app.qa_test
} else {
    Write-Host "[INFO] Starting Alba server at http://127.0.0.1:8000" -ForegroundColor Green
    uvicorn app.server:app --host 0.0.0.0 --port 8000 --reload
}
