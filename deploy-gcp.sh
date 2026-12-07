#!/usr/bin/env bash
set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:-noble-might-517016-i7}"
REGION="${GCP_REGION:-asia-south1}"

echo "Deploying MusePilot (Kreatify) to Google Cloud Run in project: $PROJECT_ID ($REGION)"
gcloud config set project "$PROJECT_ID"
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com

SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
FERNET_KEY="$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')"

echo "1/2 Deploying Django Backend..."
gcloud run deploy musepilot-backend \
  --source ./backend \
  --region "$REGION" \
  --allow-unauthenticated \
  --memory 1Gi \
  --set-env-vars "DJANGO_DEBUG=False,DJANGO_SECRET_KEY=${SECRET_KEY},FIELD_ENCRYPTION_KEY=${FERNET_KEY},DJANGO_ALLOWED_HOSTS=*"

BACKEND_URL="$(gcloud run services describe musepilot-backend --region "$REGION" --format='value(status.url)')"
echo "Backend live at: $BACKEND_URL"

echo "2/2 Building & Deploying Frontend..."
gcloud builds submit ./frontend \
  --tag "gcr.io/${PROJECT_ID}/musepilot-frontend:latest" \
  --substitutions="_VITE_API_BASE_URL=${BACKEND_URL}/api/v1" \
  --config=- <<EOF
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '--build-arg', 'VITE_API_BASE_URL=${BACKEND_URL}/api/v1', '-t', 'gcr.io/${PROJECT_ID}/musepilot-frontend:latest', '.']
images:
  - 'gcr.io/${PROJECT_ID}/musepilot-frontend:latest'
EOF

gcloud run deploy musepilot-frontend \
  --image "gcr.io/${PROJECT_ID}/musepilot-frontend:latest" \
  --region "$REGION" \
  --allow-unauthenticated \
  --port 8080

FRONTEND_URL="$(gcloud run services describe musepilot-frontend --region "$REGION" --format='value(status.url)')"

echo "Updating Backend CORS/CSRF for $FRONTEND_URL..."
gcloud run services update musepilot-backend \
  --region "$REGION" \
  --update-env-vars "CORS_ALLOWED_ORIGINS=${FRONTEND_URL},CSRF_TRUSTED_ORIGINS=${FRONTEND_URL}"

echo "=================================================="
echo "MusePilot Deployed!"
echo "Frontend: $FRONTEND_URL"
echo "Backend:  $BACKEND_URL"
echo "=================================================="
