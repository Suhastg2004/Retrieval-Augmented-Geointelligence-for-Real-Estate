Write-Host "Starting Real Estate Assistant..."

if (-not (Test-Path ".\.env")) {
  Write-Host "Error: .env file not found. Please copy .env.example to .env and fill in your API keys."
  exit 1
}

Write-Host "Starting FastAPI server..."
py -m uvicorn app.api.websocket:app --host 0.0.0.0 --port 8000 --reload