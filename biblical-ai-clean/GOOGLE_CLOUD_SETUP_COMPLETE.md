# Biblical AI Agent \- Google Cloud Setup & Deployment Guide

**Complete Setup for New Google Account**

Date: December 29, 2025  
Status: Fresh Start with New Google Account

---

## 📋 Prerequisites Checklist

Before starting, verify you have:

- [x] New Google account created  
- [x] Credit card for Google Cloud (gets $300 free credit)  
- [x] Python 3.11+ installed locally  
- [x] Docker Desktop installed (optional but recommended)  
- [x] PostgreSQL database running locally with biblical\_ai\_db  
- [x] Project files in: `C:\Users\YOUR_USERNAME\biblical-interpreter\biblical-ai-clean\`

---

## 🚀 Part 1: Google Cloud Account Setup (15 minutes)

### Step 1.1: Sign Up for Google Cloud

1. **Go to:** [Google Cloud Console](https://console.cloud.google.com)  
2. **Sign in** with your new Google account  
3. **Click:** "Get started for free" or "Activate"  
4. **Enter billing information** (credit card required)  
   - You get **$300 free credit** for 90 days  
   - Won't be charged unless you manually upgrade  
5. **Complete setup**

### Step 1.2: Create Your First Project

1. In Google Cloud Console, click **"Select a project"** at top  
2. Click **"NEW PROJECT"**  
3. **Project name:** `biblical-ai-agent` (or your choice)  
4. **Organization:** Leave as "No organization"  
5. Click **"CREATE"**  
6. Wait \~30 seconds for project creation  
7. **Select this project** from the dropdown

✅ **You now have:** A Google Cloud project ready for deployment\!

---

## 🔧 Part 2: Install Google Cloud SDK (10 minutes)

### Step 2.1: Download and Install

**Windows:**

1. Download: [https://cloud.google.com/sdk/docs/install](https://cloud.google.com/sdk/docs/install)  
2. Run the installer: `GoogleCloudSDKInstaller.exe`  
3. Follow the installation wizard  
4. ✅ Check: "Run 'gcloud init'" at the end  
5. ✅ Check: "Start Cloud SDK Shell"

**The installer should:**

- Install `gcloud` CLI  
- Add to system PATH  
- Open Cloud SDK Shell automatically

### Step 2.2: Initialize gcloud

A terminal should open automatically. If not, search for **"Google Cloud SDK Shell"** in Start Menu.

Run these commands:

\# Initialize gcloud

gcloud init

\# You'll be prompted:

\# 1\. "Pick configuration to use:" → Choose \[1\] Re-initialize

\# 2\. "Choose the account you would like to use:" → Choose \[1\] Login with new account

\# 3\. Browser opens → Login with your new Google account

\# 4\. "Pick cloud project to use:" → Choose your biblical-ai-agent project

\# 5\. "Do you want to configure a default region?" → Choose \[Y\]

\# 6\. Select region: Choose \[14\] us-central1 (Iowa) \- good balance of cost/performance

### Step 2.3: Verify Installation

\# Check version

gcloud \--version

\# Should show: Google Cloud SDK 400+ and components

\# Check authentication

gcloud auth list

\# Should show your new Google account with ACTIVE status

\# Check project

gcloud config get-value project

\# Should show your project ID

✅ **You now have:** Google Cloud SDK installed and authenticated\!

---

## ⚙️ Part 3: Enable Required APIs (5 minutes)

### Step 3.1: Enable APIs via Console

**Option A: Via Web Console (Easier)**

1. Go to: [https://console.cloud.google.com/apis/library](https://console.cloud.google.com/apis/library)  
2. Search and enable each of these:  
   - **Cloud Run API** (for hosting your app)  
   - **Cloud Build API** (for building containers)  
   - **Cloud SQL Admin API** (for database \- future)  
   - **Artifact Registry API** (for container storage)  
   - **Cloud Logging API** (for logs)

For each API:

- Click on the API name  
- Click **"ENABLE"**  
- Wait for confirmation (\~10 seconds each)

**Option B: Via Command Line (Faster)**

Open PowerShell in your `biblical-ai-clean` folder:

\# Enable all required APIs at once

gcloud services enable run.googleapis.com

gcloud services enable cloudbuild.googleapis.com

gcloud services enable sqladmin.googleapis.com

gcloud services enable artifactregistry.googleapis.com

gcloud services enable logging.googleapis.com

\# Wait for confirmation (takes \~30 seconds)

### Step 3.2: Verify APIs Enabled

\# List enabled services

gcloud services list \--enabled | Select-String \-Pattern "run|build|sql|artifact|logging"

You should see:

artifactregistry.googleapis.com

cloudbuild.googleapis.com

logging.googleapis.com

run.googleapis.com

sqladmin.googleapis.com

✅ **You now have:** All required APIs enabled\!

---

## 🐳 Part 4: Prepare Your Application (10 minutes)

### Step 4.1: Navigate to Your Project

\# Open PowerShell

cd C:\\Users\\kclar\\biblical-interpreter\\biblical-ai-clean

### Step 4.2: Verify Essential Files Exist

\# Check for required files

Get-ChildItem \-Name | Select-String \-Pattern "api.py|Dockerfile|requirements"

**You should see:**

- `api.py` ✅  
- `Dockerfile` ✅  
- `requirements_production.txt` ✅

**If ANY are missing**, I'll help you create them. Let me know\!

### Step 4.3: Review Your Dockerfile

\# Display Dockerfile contents

Get-Content Dockerfile

**Should contain:**

FROM python:3.11-slim

WORKDIR /app

COPY requirements\_production.txt .

RUN pip install \--no-cache-dir \-r requirements\_production.txt

COPY api.py .

EXPOSE 8080

CMD \["python", "api.py"\]

### Step 4.4: Review Requirements

\# Display requirements

Get-Content requirements\_production.txt

**Should contain:**

Flask==3.0.0

psycopg\[binary\]==3.2.1

openai==1.54.0

anthropic==0.39.0

python-dotenv==1.0.0

### Step 4.5: Update api.py Database Connection (IMPORTANT\!)

Your `api.py` currently connects to `localhost:5432`. This won't work from Cloud Run.

**Temporary Fix (for testing deployment):**

Create a file called `api_test.py`:

from flask import Flask, jsonify, request

import os

from datetime import datetime

app \= Flask(\_\_name\_\_)

@app.route('/health', methods=\['GET'\])

def health():

    return jsonify({

        "status": "healthy",

        "database": "not\_connected\_yet",  \# Temporary

        "timestamp": datetime.utcnow().isoformat() \+ "Z"

    })

@app.route('/ask', methods=\['POST'\])

def ask():

    data \= request.get\_json()

    

    if not data or 'question' not in data:

        return jsonify({"error": "Missing required field: question"}), 400

    

    \# Temporary response (no database yet)

    return jsonify({

        "interpretation": "Test response: Your Biblical AI Agent is deployed\! Database connection coming next.",

        "quality\_grade": "A",

        "confidence\_level": "HIGH",

        "love\_score": 10,

        "patterns\_used": \["Test Pattern"\],

        "scripture\_references": \["John 3:16"\],

        "session\_id": "test-session",

        "timestamp": datetime.utcnow().isoformat() \+ "Z"

    })

if \_\_name\_\_ \== '\_\_main\_\_':

    port \= int(os.environ.get('PORT', 8080))

    app.run(host='0.0.0.0', port=port)

**Update Dockerfile to use test API:**

FROM python:3.11-slim

WORKDIR /app

COPY requirements\_production.txt .

RUN pip install \--no-cache-dir \-r requirements\_production.txt

COPY api\_test.py .

EXPOSE 8080

CMD \["python", "api\_test.py"\]

✅ **You now have:** Application ready for test deployment\!

---

## 🚢 Part 5: Deploy to Cloud Run (10 minutes)

### Step 5.1: Set Up Service Account Permissions (CRITICAL\!)

This prevents permission errors during deployment:

\# Get your project number

$PROJECT\_ID \= gcloud config get-value project

$PROJECT\_NUMBER \= gcloud projects describe $PROJECT\_ID \--format="value(projectNumber)"

Write-Host "Project ID: $PROJECT\_ID"

Write-Host "Project Number: $PROJECT\_NUMBER"

\# Grant necessary permissions to Cloud Build service account

gcloud projects add-iam-policy-binding $PROJECT\_ID \`

  \--member="serviceAccount:$PROJECT\_NUMBER@cloudbuild.gserviceaccount.com" \`

  \--role="roles/storage.admin"

gcloud projects add-iam-policy-binding $PROJECT\_ID \`

  \--member="serviceAccount:$PROJECT\_NUMBER@cloudbuild.gserviceaccount.com" \`

  \--role="roles/cloudbuild.builds.editor"

gcloud projects add-iam-policy-binding $PROJECT\_ID \`

  \--member="serviceAccount:$PROJECT\_NUMBER@cloudbuild.gserviceaccount.com" \`

  \--role="roles/logging.logWriter"

\# Grant permissions to Compute service account

gcloud projects add-iam-policy-binding $PROJECT\_ID \`

  \--member="serviceAccount:$PROJECT\_NUMBER-compute@developer.gserviceaccount.com" \`

  \--role="roles/storage.objectAdmin"

gcloud projects add-iam-policy-binding $PROJECT\_ID \`

  \--member="serviceAccount:$PROJECT\_NUMBER-compute@developer.gserviceaccount.com" \`

  \--role="roles/logging.logWriter"

Write-Host "Permissions granted\! Waiting 30 seconds for propagation..."

Start-Sleep \-Seconds 30

### Step 5.2: Deploy to Cloud Run

\# Deploy using source code (Cloud Build will containerize automatically)

gcloud run deploy biblical-ai-agent \`

  \--source . \`

  \--region=us-central1 \`

  \--allow-unauthenticated \`

  \--platform=managed \`

  \--memory=512Mi \`

  \--cpu=1 \`

  \--timeout=300s \`

  \--min-instances=0 \`

  \--max-instances=10

**What happens:**

1. Cloud Build uploads your source code  
2. Builds Docker container from Dockerfile  
3. Pushes container to Artifact Registry  
4. Deploys container to Cloud Run  
5. Assigns a public URL

**This takes 3-5 minutes.** You'll see progress:

Building using Dockerfile and deploying container to Cloud Run...

✓ Building Container...

✓ Creating Revision...

✓ Routing traffic...

Deployment successful\!

Service URL: https://biblical-ai-agent-xxxxx.us-central1.run.app

### Step 5.3: Save Your Service URL

\# Get your service URL

$SERVICE\_URL \= gcloud run services describe biblical-ai-agent \--region=us-central1 \--format="value(status.url)"

Write-Host "Your API is live at: $SERVICE\_URL"

\# Save to file for reference

$SERVICE\_URL | Out-File \-FilePath "SERVICE\_URL.txt"

✅ **You now have:** A deployed Biblical AI Agent (test version)\!

---

## ✅ Part 6: Test Your Deployment (5 minutes)

### Step 6.1: Test Health Endpoint

\# Get your service URL

$SERVICE\_URL \= Get-Content SERVICE\_URL.txt

\# Test health

curl "$SERVICE\_URL/health"

**Expected Response:**

{

  "status": "healthy",

  "database": "not\_connected\_yet",

  "timestamp": "2025-12-29T20:30:00Z"

}

### Step 6.2: Test Ask Endpoint

\# Test interpretation endpoint

$BODY \= @{

    question \= "What does the flood teach about baptism?"

} | ConvertTo-Json

curl "$SERVICE\_URL/ask" \`

  \-Method POST \`

  \-ContentType "application/json" \`

  \-Body $BODY

**Expected Response:**

{

  "interpretation": "Test response: Your Biblical AI Agent is deployed\!...",

  "quality\_grade": "A",

  "confidence\_level": "HIGH",

  "love\_score": 10,

  "patterns\_used": \["Test Pattern"\],

  "scripture\_references": \["John 3:16"\],

  "session\_id": "test-session",

  "timestamp": "2025-12-29T20:30:00Z"

}

### Step 6.3: View Logs (Optional)

\# View recent logs

gcloud run services logs read biblical-ai-agent \--region=us-central1 \--limit=50

✅ **Success\!** Your Biblical AI Agent is deployed and responding\!

---

## 🗄️ Part 7: Connect Database (Cloud SQL Setup)

Now that your API is deployed, let's connect it to a real database.

### Step 7.1: Create Cloud SQL Instance

\# Create PostgreSQL instance (takes \~10 minutes)

gcloud sql instances create biblical-ai-db \`

  \--database-version=POSTGRES\_15 \`

  \--cpu=1 \`

  \--memory=3840MB \`

  \--region=us-central1 \`

  \--root-password=YOUR\_SECURE\_PASSWORD\_HERE \`

  \--storage-type=SSD \`

  \--storage-size=10GB

**Replace `YOUR_SECURE_PASSWORD_HERE`** with a strong password. Save it somewhere safe\!

**Cost:** \~$25-30/month (but you have $300 credit)

### Step 7.2: Create Database

\# Create the database

gcloud sql databases create biblical\_ai\_db \--instance=biblical-ai-db

### Step 7.3: Install pgvector Extension

\# Connect to Cloud SQL

gcloud sql connect biblical-ai-db \--user=postgres

\# Enter the password you set above

\# Then run these SQL commands:

\-- Enable pgvector extension

CREATE EXTENSION IF NOT EXISTS vector;

\-- Verify

\\dx

\-- Exit

\\q

### Step 7.4: Export Local Database

On your local machine:

\# Export your local database

pg\_dump \-U postgres \-h localhost \-d biblical\_ai\_db \-f biblical\_ai\_db\_backup.sql

\# This creates: biblical\_ai\_db\_backup.sql with all your data

### Step 7.5: Import to Cloud SQL

\# Upload backup to Cloud Storage (temporary)

gsutil mb gs://biblical-ai-backups  \# Create bucket

gsutil cp biblical\_ai\_db\_backup.sql gs://biblical-ai-backups/

\# Import to Cloud SQL

gcloud sql import sql biblical-ai-db gs://biblical-ai-backups/biblical\_ai\_db\_backup.sql \--database=biblical\_ai\_db

\# Clean up (delete backup from cloud)

gsutil rm gs://biblical-ai-backups/biblical\_ai\_db\_backup.sql

gsutil rb gs://biblical-ai-backups

### Step 7.6: Get Cloud SQL Connection Name

\# Get connection name

gcloud sql instances describe biblical-ai-db \--format="value(connectionName)"

\# Example output: biblical-ai-agent:us-central1:biblical-ai-db

Save this\! You'll need it next.

---

## 🔗 Part 8: Connect Cloud Run to Cloud SQL (Final Step\!)

### Step 8.1: Update api.py for Cloud SQL

Replace the database connection in your `api.py`:

import os

import psycopg

from psycopg.rows import dict\_row

\# Cloud SQL connection

def get\_db\_connection():

    """Connect to Cloud SQL using Unix socket"""

    

    \# In Cloud Run, use Unix socket

    unix\_socket \= f"/cloudsql/{os.environ.get('CLOUD\_SQL\_CONNECTION\_NAME')}"

    

    conn \= psycopg.connect(

        dbname=os.environ.get('DB\_NAME', 'biblical\_ai\_db'),

        user=os.environ.get('DB\_USER', 'postgres'),

        password=os.environ.get('DB\_PASSWORD'),

        host=unix\_socket

    )

    

    return conn

### Step 8.2: Update Dockerfile

FROM python:3.11-slim

WORKDIR /app

COPY requirements\_production.txt .

RUN pip install \--no-cache-dir \-r requirements\_production.txt

COPY api.py .

COPY rag\_agent\_v3\_clean.py .  \# Include full agent now

EXPOSE 8080

CMD \["python", "api.py"\]

### Step 8.3: Deploy with Environment Variables and Cloud SQL

\# Set your variables

$CLOUD\_SQL\_CONNECTION\_NAME \= "biblical-ai-agent:us-central1:biblical-ai-db"  \# From Step 7.6

$DB\_PASSWORD \= "YOUR\_SECURE\_PASSWORD\_HERE"  \# From Step 7.1

$OPENAI\_API\_KEY \= "sk-proj-YOUR\_KEY"

$ANTHROPIC\_API\_KEY \= "sk-ant-YOUR\_KEY"

\# Deploy with Cloud SQL connection

gcloud run deploy biblical-ai-agent \`

  \--source . \`

  \--region=us-central1 \`

  \--allow-unauthenticated \`

  \--platform=managed \`

  \--memory=512Mi \`

  \--cpu=1 \`

  \--timeout=300s \`

  \--min-instances=0 \`

  \--max-instances=10 \`

  \--set-env-vars="CLOUD\_SQL\_CONNECTION\_NAME=$CLOUD\_SQL\_CONNECTION\_NAME" \`

  \--set-env-vars="DB\_NAME=biblical\_ai\_db" \`

  \--set-env-vars="DB\_USER=postgres" \`

  \--set-env-vars="DB\_PASSWORD=$DB\_PASSWORD" \`

  \--set-env-vars="OPENAI\_API\_KEY=$OPENAI\_API\_KEY" \`

  \--set-env-vars="ANTHROPIC\_API\_KEY=$ANTHROPIC\_API\_KEY" \`

  \--add-cloudsql-instances=$CLOUD\_SQL\_CONNECTION\_NAME

**The `--add-cloudsql-instances` flag** automatically mounts Cloud SQL via Unix socket\!

---

## 🎉 Part 9: Final Testing

### Step 9.1: Test Full System

\# Get URL

$SERVICE\_URL \= gcloud run services describe biblical-ai-agent \--region=us-central1 \--format="value(status.url)"

\# Test health (should show database connected)

curl "$SERVICE\_URL/health"

**Expected:**

{

  "status": "healthy",

  "database": "connected",

  "timestamp": "2025-12-29T21:00:00Z"

}

### Step 9.2: Test Real Interpretation

\# Ask a real question

$BODY \= @{

    question \= "What does the flood teach about baptism?"

    session\_id \= "karl-session-001"

} | ConvertTo-Json

curl "$SERVICE\_URL/ask" \`

  \-Method POST \`

  \-ContentType "application/json" \`

  \-Body $BODY

**Expected:**

{

  "interpretation": "The flood narrative in Genesis 6-9 is a prophetic metaphor...",

  "quality\_grade": "A",

  "confidence\_level": "HIGH",

  "love\_score": 9,

  "patterns\_used": \["Noah's Flood as Baptism", "Marriage Foundation"\],

  "scripture\_references": \["Genesis 6-9", "Romans 6:3-4", "1 Peter 3:20-21"\],

  "session\_id": "a1b2c3d4-...",

  "aligned\_articles": \["Article I", "Article III", "Article V"\],

  "timestamp": "2025-12-29T21:00:00Z"

}

✅ **COMPLETE\!** Your Biblical AI Agent is fully deployed with database\!

---

## 📊 Part 10: Monitoring & Management

### View Logs

\# Real-time logs

gcloud run services logs tail biblical-ai-agent \--region=us-central1

\# Recent logs

gcloud run services logs read biblical-ai-agent \--region=us-central1 \--limit=100

### View Metrics

1. Go to: [https://console.cloud.google.com/run](https://console.cloud.google.com/run)  
2. Click on **biblical-ai-agent**  
3. Click **"METRICS"** tab  
4. See: Request count, latency, error rate

### Update Environment Variables

\# Update just one variable

gcloud run services update biblical-ai-agent \`

  \--region=us-central1 \`

  \--set-env-vars="NEW\_VAR=new\_value"

### View Cost

1. Go to: [https://console.cloud.google.com/billing](https://console.cloud.google.com/billing)  
2. See current spending  
3. Set budget alerts (recommended: $50/month)

---

## 🔒 Part 11: Security Best Practices

### 11.1: Use Secret Manager (Recommended)

Instead of environment variables, use Google Secret Manager for API keys:

\# Create secrets

echo $OPENAI\_API\_KEY | gcloud secrets create openai-api-key \--data-file=-

echo $ANTHROPIC\_API\_KEY | gcloud secrets create anthropic-api-key \--data-file=-

echo $DB\_PASSWORD | gcloud secrets create db-password \--data-file=-

\# Grant Cloud Run access

gcloud secrets add-iam-policy-binding openai-api-key \`

  \--member="serviceAccount:$PROJECT\_NUMBER-compute@developer.gserviceaccount.com" \`

  \--role="roles/secretmanager.secretAccessor"

\# Deploy with secrets

gcloud run deploy biblical-ai-agent \`

  \--source . \`

  \--region=us-central1 \`

OPENAI_API_KEY=<SET IN SECRET MANAGER>

ANTHROPIC_API_KEY=<SET IN SECRET MANAGER>

DB_PASSWORD=<SET IN SECRET MANAGER>

### 11.2: Enable Authentication (Future)

\# Require authentication

gcloud run services update biblical-ai-agent \`

  \--region=us-central1 \`

  \--no-allow-unauthenticated

### 11.3: Set Up Billing Alerts

1. Go to: [https://console.cloud.google.com/billing/budgets](https://console.cloud.google.com/billing/budgets)  
2. Click **"CREATE BUDGET"**  
3. Set budget: $50/month  
4. Set alert at 50%, 90%, 100%  
5. Add your email for notifications

---

## 🆘 Troubleshooting

### Problem: "Permission Denied" during deployment

**Solution:**

\# Re-run permission grants from Step 5.1

\# Wait 60 seconds instead of 30

### Problem: "Database connection failed"

**Solution:**

\# Verify Cloud SQL is running

gcloud sql instances describe biblical-ai-db

\# Check connection name matches

gcloud sql instances describe biblical-ai-db \--format="value(connectionName)"

\# Verify environment variable is set

gcloud run services describe biblical-ai-agent \--region=us-central1 \--format="value(spec.template.spec.containers\[0\].env)"

### Problem: "Out of memory" errors

**Solution:**

\# Increase memory

gcloud run services update biblical-ai-agent \`

  \--region=us-central1 \`

  \--memory=1Gi

### Problem: "Request timeout"

**Solution:**

\# Increase timeout

gcloud run services update biblical-ai-agent \`

  \--region=us-central1 \`

  \--timeout=600s

---

## ✅ Deployment Checklist

### Account Setup

- [ ] Google Cloud account created  
- [ ] $300 free credit activated  
- [ ] Project created  
- [ ] Billing enabled

### SDK Installation

- [ ] Google Cloud SDK installed  
- [ ] gcloud authenticated  
- [ ] Default project set  
- [ ] Default region set (us-central1)

### APIs Enabled

- [ ] Cloud Run API  
- [ ] Cloud Build API  
- [ ] Cloud SQL Admin API  
- [ ] Artifact Registry API  
- [ ] Cloud Logging API

### Application Prepared

- [ ] api.py updated for Cloud SQL  
- [ ] Dockerfile created  
- [ ] requirements\_production.txt created  
- [ ] Service account permissions granted

### Cloud SQL Database

- [ ] Cloud SQL instance created  
- [ ] Database created  
- [ ] pgvector extension installed  
- [ ] Local data exported  
- [ ] Data imported to Cloud SQL  
- [ ] Connection name saved

### Deployment Complete

- [ ] Deployed to Cloud Run  
- [ ] Environment variables set  
- [ ] Cloud SQL connected  
- [ ] Health endpoint working  
- [ ] Ask endpoint working  
- [ ] Logs viewable

### Security

- [ ] Secrets stored in Secret Manager  
- [ ] Billing alerts configured  
- [ ] Monitoring enabled

---

## 🎯 Next Steps After Deployment

1. **Beta Testing**  
     
   - Invite 5-10 users  
   - Collect feedback  
   - Monitor performance

   

2. **Add More Patterns**  
     
   - Expand from 15 to 50+ patterns  
   - Improve retrieval accuracy  
   - Cover more biblical topics

   

3. **Build Web UI**  
     
   - React frontend  
   - User authentication  
   - Session management

   

4. **Mobile Apps**  
     
   - React Native  
   - iOS and Android

   

5. **Automotive AI Agent** (Ultimate Goal\!)  
     
   - Apply same architecture  
   - Engineering use cases  
   - Ford Motor Company integration

---

## 💰 Cost Summary

**Monthly Costs (with $300 credit):**

- Cloud Run: $5-10/month  
- Cloud SQL: $25-30/month  
- OpenAI API: \~$1/month  
- Anthropic API: \~$10/month  
- Cloud Storage: \<$1/month  
- **Total: \~$40-50/month**

**Credit Runway:** $300 / $50 \= 6 months free\!

---

## 📞 Support Resources

**Google Cloud Documentation:**

- Cloud Run: [https://cloud.google.com/run/docs](https://cloud.google.com/run/docs)  
- Cloud SQL: [https://cloud.google.com/sql/docs](https://cloud.google.com/sql/docs)  
- gcloud CLI: [https://cloud.google.com/sdk/gcloud](https://cloud.google.com/sdk/gcloud)

**Project Documentation:**

- `ARCHITECTURE.md` \- System architecture  
- `PROJECT_STATUS.md` \- Current status  
- `DEPLOYMENT_INSTRUCTIONS.md` \- Old deployment guide

**Need Help?**

- Google Cloud Support: [https://cloud.google.com/support](https://cloud.google.com/support)  
- Community: [https://stackoverflow.com/questions/tagged/google-cloud-platform](https://stackoverflow.com/questions/tagged/google-cloud-platform)

---

## 🎉 You're Ready to Deploy\!

**Start with Part 1** and work through each section. The entire process takes about **90 minutes** from start to finish.

**You'll end up with:** ✅ A deployed Biblical AI Agent  
✅ Connected to Cloud SQL database  
✅ 15 trained patterns working  
✅ Full RAG retrieval system  
✅ Constitutional validation  
✅ Public API endpoint  
✅ Monitoring and logs

**Let's do this\!** 🚀

Start with Part 1 (Google Cloud Account Setup) and let me know when you complete each section\!  
