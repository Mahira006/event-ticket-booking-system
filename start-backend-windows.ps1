Set-Location "$PSScriptRoot\backend"
if (!(Test-Path ".venv")) { py -3.11 -m venv .venv }
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
if (!(Test-Path ".env")) { Copy-Item .env.example .env }
Write-Host "Starting Event Ticket Booking API at http://127.0.0.1:8000"
uvicorn app.main:app --reload
