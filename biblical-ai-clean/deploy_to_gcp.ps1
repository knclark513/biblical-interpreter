##############################################################################
# Biblical AI Agent - GCP Deployment Script
# Run this from: C:\Users\YOUR_USERNAME\biblical-interpreter\biblical-ai-clean\
#
# BEFORE RUNNING:
#   1. Verify the variables in the CONFIGURATION section below
#   2. Make sure gcloud is installed and authenticated:
#        gcloud auth login
#        gcloud config set project YOUR_PROJECT_ID
##############################################################################

# -----------------------------------------------------------------------------
# CONFIGURATION - Edit these values before running
# -----------------------------------------------------------------------------
$PROJECT_ID           = "biblical-interpreter"
$REGION               = "us-central1"
$SERVICE_NAME         = "biblical-ai-agent"
$DB_INSTANCE_NAME     = "biblical-ai-db"
$DB_NAME              = "biblical_agent"
$DB_USER              = "postgres"
$DB_PASSWORD = $env:DB_PASSWORD
$OPENAI_API_KEY = $env:OPENAI_API_KEY
$ANTHROPIC_API_KEY = $env:ANTHROPIC_API_KEY
# -----------------------------------------------------------------------------

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Biblical AI Agent - GCP Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Verify project is set correctly
$CURRENT_PROJECT = gcloud config get-value project 2>$null
if ($CURRENT_PROJECT -ne $PROJECT_ID) {
    Write-Host "Setting project to $PROJECT_ID ..." -ForegroundColor Yellow
    gcloud config set project $PROJECT_ID
}

# Get project number (needed for IAM bindings)
$PROJECT_NUMBER = gcloud projects describe $PROJECT_ID --format="value(projectNumber)"
Write-Host "Project: $PROJECT_ID  (Number: $PROJECT_NUMBER)" -ForegroundColor Green

# -----------------------------------------------------------------------------
# STEP 1 - Enable required APIs
# -----------------------------------------------------------------------------
Write-Host ""
Write-Host "[1/6] Enabling required GCP APIs..." -ForegroundColor Yellow

gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable sqladmin.googleapis.com
gcloud services enable artifactregistry.googleapis.com
gcloud services enable logging.googleapis.com
gcloud services enable secretmanager.googleapis.com

Write-Host "APIs enabled." -ForegroundColor Green

# -----------------------------------------------------------------------------
# STEP 2 - Grant service account permissions
# -----------------------------------------------------------------------------
Write-Host ""
Write-Host "[2/6] Granting service account permissions..." -ForegroundColor Yellow

$CLOUDBUILD_SA = "$PROJECT_NUMBER@cloudbuild.gserviceaccount.com"
$COMPUTE_SA    = "$PROJECT_NUMBER-compute@developer.gserviceaccount.com"

gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:$CLOUDBUILD_SA" --role="roles/storage.admin" --quiet
gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:$CLOUDBUILD_SA" --role="roles/cloudbuild.builds.editor" --quiet
gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:$CLOUDBUILD_SA" --role="roles/logging.logWriter" --quiet
gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:$COMPUTE_SA" --role="roles/storage.objectAdmin" --quiet
gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:$COMPUTE_SA" --role="roles/logging.logWriter" --quiet
gcloud projects add-iam-policy-binding $PROJECT_ID --member="serviceAccount:$COMPUTE_SA" --role="roles/cloudsql.client" --quiet

Write-Host "Permissions granted. Waiting 20 seconds for IAM propagation..." -ForegroundColor Green
Start-Sleep -Seconds 20

# -----------------------------------------------------------------------------
# STEP 3 - Create Cloud SQL instance (takes ~8-10 min)
# -----------------------------------------------------------------------------
Write-Host ""
Write-Host "[3/6] Creating Cloud SQL PostgreSQL 15 instance..." -ForegroundColor Yellow
Write-Host "      (This takes 8-10 minutes - please wait)" -ForegroundColor Gray

# Check if instance already exists - use a variable for the filter to avoid quoting issues
$FILTER_ARG = "name=$DB_INSTANCE_NAME"
$EXISTING = gcloud sql instances list "--filter=$FILTER_ARG" --format="value(name)" 2>$null

if ($EXISTING -eq $DB_INSTANCE_NAME) {
    Write-Host "Cloud SQL instance '$DB_INSTANCE_NAME' already exists - skipping creation." -ForegroundColor Green
} else {
    gcloud sql instances create $DB_INSTANCE_NAME `
        --database-version=POSTGRES_15 `
        --cpu=1 `
        --memory=3840MB `
        --region=$REGION `
        --root-password=$DB_PASSWORD `
        --storage-type=SSD `
        --storage-size=10GB
    Write-Host "Cloud SQL instance created." -ForegroundColor Green
}

# Get the connection name
$CLOUD_SQL_CONNECTION_NAME = gcloud sql instances describe $DB_INSTANCE_NAME --format="value(connectionName)"
Write-Host "Connection name: $CLOUD_SQL_CONNECTION_NAME" -ForegroundColor Green
$CLOUD_SQL_CONNECTION_NAME | Out-File -FilePath "CLOUD_SQL_CONNECTION_NAME.txt" -Encoding utf8

# -----------------------------------------------------------------------------
# STEP 4 - Create database, enable pgvector, apply schema
# -----------------------------------------------------------------------------
Write-Host ""
Write-Host "[4/6] Creating database and applying schema..." -ForegroundColor Yellow

# Create the database (ignore error if already exists)
gcloud sql databases create $DB_NAME --instance=$DB_INSTANCE_NAME 2>$null
Write-Host "Database '$DB_NAME' ready." -ForegroundColor Green

# Build schema file with pgvector extension prepended
$SCHEMA_CONTENT = Get-Content schema_complete.sql -Raw
$SCHEMA_WITH_VECTOR = "CREATE EXTENSION IF NOT EXISTS vector;`n$SCHEMA_CONTENT"
$SCHEMA_WITH_VECTOR | Out-File -FilePath "schema_with_vector.sql" -Encoding utf8

# Upload schema to Cloud Storage temporarily
$BUCKET_NAME = "biblical-ai-setup-$PROJECT_NUMBER"
gsutil mb -p $PROJECT_ID "gs://$BUCKET_NAME" 2>$null
gsutil cp schema_with_vector.sql "gs://$BUCKET_NAME/schema_with_vector.sql"

# Grant Cloud SQL service account read access to the bucket
$SQL_SA = gcloud sql instances describe $DB_INSTANCE_NAME --format="value(serviceAccountEmailAddress)"
gsutil iam ch "serviceAccount:${SQL_SA}:objectViewer" "gs://$BUCKET_NAME"

# Import schema into Cloud SQL
gcloud sql import sql $DB_INSTANCE_NAME "gs://$BUCKET_NAME/schema_with_vector.sql" --database=$DB_NAME --quiet

# Cleanup temporary files
gsutil rm "gs://$BUCKET_NAME/schema_with_vector.sql"
gsutil rb "gs://$BUCKET_NAME"
Remove-Item schema_with_vector.sql -ErrorAction SilentlyContinue

Write-Host "Schema applied (pgvector enabled, tables created)." -ForegroundColor Green

# -----------------------------------------------------------------------------
# STEP 5 - Store secrets in Secret Manager
# -----------------------------------------------------------------------------
Write-Host ""
Write-Host "[5/6] Storing API keys in Secret Manager..." -ForegroundColor Yellow

function Set-GcpSecret {
    param($SecretName, $SecretValue)
    $FILTER_SECRET = "name~$SecretName"
    $EXISTS = gcloud secrets list "--filter=$FILTER_SECRET" --format="value(name)" 2>$null
    if ($EXISTS) {
        $SecretValue | gcloud secrets versions add $SecretName --data-file=-
    } else {
        $SecretValue | gcloud secrets create $SecretName --data-file=-
    }
}

Set-GcpSecret "openai-api-key"    $OPENAI_API_KEY
Set-GcpSecret "anthropic-api-key" $ANTHROPIC_API_KEY
Set-GcpSecret "db-password"       $DB_PASSWORD

# Grant Cloud Run service account access to secrets
gcloud secrets add-iam-policy-binding openai-api-key --member="serviceAccount:$COMPUTE_SA" --role="roles/secretmanager.secretAccessor" --quiet
gcloud secrets add-iam-policy-binding anthropic-api-key --member="serviceAccount:$COMPUTE_SA" --role="roles/secretmanager.secretAccessor" --quiet
gcloud secrets add-iam-policy-binding db-password --member="serviceAccount:$COMPUTE_SA" --role="roles/secretmanager.secretAccessor" --quiet

Write-Host "Secrets stored." -ForegroundColor Green

# -----------------------------------------------------------------------------
# STEP 6 - Deploy to Cloud Run
# -----------------------------------------------------------------------------
Write-Host ""
Write-Host "[6/6] Deploying to Cloud Run..." -ForegroundColor Yellow
Write-Host "      (This takes 3-5 minutes)" -ForegroundColor Gray

$ENV_VARS = "CLOUD_SQL_CONNECTION_NAME=$CLOUD_SQL_CONNECTION_NAME,DB_NAME=$DB_NAME,DB_USER=$DB_USER"
$SECRETS  = "DB_PASSWORD=db-password:latest,OPENAI_API_KEY=openai-api-key:latest,ANTHROPIC_API_KEY=anthropic-api-key:latest"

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
    "--set-env-vars=$ENV_VARS" `
    "--set-secrets=$SECRETS" `
    "--add-cloudsql-instances=$CLOUD_SQL_CONNECTION_NAME"

# -----------------------------------------------------------------------------
# Done - show URL and next steps
# -----------------------------------------------------------------------------
$SERVICE_URL = gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)"
$SERVICE_URL | Out-File -FilePath "SERVICE_URL.txt" -Encoding utf8

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host " DEPLOYMENT COMPLETE!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host " API URL : $SERVICE_URL" -ForegroundColor Cyan
Write-Host " Health  : $SERVICE_URL/health" -ForegroundColor Cyan
Write-Host " API Docs: $SERVICE_URL/docs" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "NEXT STEP: Load your 12 patterns (run from this folder):" -ForegroundColor Yellow
Write-Host "  python pattern_importer.py patterns_full_library.json" -ForegroundColor White
Write-Host ""
