# Polyglot Platform - One-click start script
# Run this from the repo root

$env:SUPABASE_URL="https://ekztwksmfmryyzpwrupa.supabase.co"
$env:SUPABASE_SERVICE_ROLE_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImVrenR3a3NtZm1yeXl6cHdydXBhIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc4NDU0MjI3MSwiZXhwIjoyMTAwMTE4MjcxfQ.elgmf-5Loj5yQ0x0sa2hI9jrXTi9wI6uUVso8TTJgOc"
$env:REDIS_URL="rediss://default:Aak7AAIgcDExZTQzZTExOTU1ZjQ0YmNkODJkMjhhODBmYTZlMmM1Ng@keen-anemone-43323.upstash.io:6379"
$env:ENV="dev_local"
$env:JWT_SECRET_KEY="dev-secret-key-change-in-production"
$env:CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173"
$env:MAX_CONCURRENT_TASKS="2"
$env:LOCAL_ENGINE_PORT="8081"

Write-Host "=== Starting Gateway on port 8080 ==="
$gateway = Start-Process -NoNewWindow -PassThru -FilePath "python" -ArgumentList "-m uvicorn main:app --app-dir src/api-gateway/src --host 127.0.0.1 --port 8080"

Write-Host "=== Starting Orchestrator Worker ==="
$orchestrator = Start-Process -NoNewWindow -PassThru -FilePath "python" -ArgumentList "src/environment-orchestrator/src/worker.py"

Write-Host ""
Write-Host "=== Services starting ==="
Write-Host "  Gateway:      http://localhost:8080"
Write-Host "  API Docs:     http://localhost:8080/docs"
Write-Host "  Health:       http://localhost:8080/api/health"
Write-Host ""
Write-Host "Cloudflared tunnel should already be running:"
Write-Host "  https://added-surely-underground-lemon.trycloudflare.com"
Write-Host ""
Write-Host "Press Ctrl+C to stop all services."

$gateway.WaitForExit()
$orchestrator.Kill()
