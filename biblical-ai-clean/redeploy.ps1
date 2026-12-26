# Quick redeploy - uses Supabase for database (no Cloud SQL needed).
# Run from: C:\Users\YOUR_USERNAME\biblical-interpreter\biblical-ai-clean\

$PROJECT_ID   = "biblical-interpreter"
$REGION       = "us-central1"
$SERVICE_NAME = "biblical-ai-agent"

Write-Host ""
Write-Host "Redeploying Biblical AI Agent (Supabase)..." -ForegroundColor Cyan

$SECRETS  = "DATABASE_URL=database-url:latest,OPENAI_API_KEY=openai-api-key:latest,ANTHROPIC_API_KEY=anthropic-api-key:latest"

gcloud run deploy $SERVICE_NAME `
    --source . `
    --region=$REGION `
    --allow-unauthenticated `
    --platform=managed `
    --memory=512Mi `
    --cpu=1 `
    --timeout=300s `
    --min-instances=0 `
    --max-instances=10 `
    "--set-secrets=$SECRETS"

$SERVICE_URL = gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)"
$SERVICE_URL | Out-File -FilePath "SERVICE_URL.txt" -Encoding utf8

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host " REDEPLOYED!" -ForegroundColor Green
Write-Host " URL: $SERVICE_URL" -ForegroundColor Cyan
Write-Host " Health: $SERVICE_URL/health" -ForegroundColor Cyan
Write-Host " Docs:   $SERVICE_URL/docs" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Green
