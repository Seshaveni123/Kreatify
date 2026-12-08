#!/usr/bin/env bash
set -euo pipefail

RESOURCE_GROUP="${AZURE_RESOURCE_GROUP:-kreatify-rg}"
LOCATION="${AZURE_LOCATION:-eastus}"
ENV_NAME="${AZURE_CONTAINER_ENV:-kreatify-env}"

SUB_ID="$(az account show --query id -o tsv)"
SUFFIX="$(printf '%s' "$SUB_ID" | tr -d '-' | cut -c1-8)"
ACR_NAME="${AZURE_ACR_NAME:-kreatifyacr${SUFFIX}}"

echo "Deploying MusePilot (Kreatify) to Azure Container Apps"
echo "Subscription: $SUB_ID | Resource Group: $RESOURCE_GROUP | Location: $LOCATION"

az provider register --namespace Microsoft.App --wait
az provider register --namespace Microsoft.OperationalInsights --wait
az provider register --namespace Microsoft.ContainerRegistry --wait

az extension add --name containerapp --upgrade -y

az group create --name "$RESOURCE_GROUP" --location "$LOCATION" -o none

az acr create \
  --resource-group "$RESOURCE_GROUP" \
  --name "$ACR_NAME" \
  --sku Basic \
  --admin-enabled true \
  -o none

ACR_SERVER="$(az acr show --name "$ACR_NAME" --query loginServer -o tsv)"
ACR_USER="$(az acr credential show --name "$ACR_NAME" --query username -o tsv)"
ACR_PASS="$(az acr credential show --name "$ACR_NAME" --query 'passwords[0].value' -o tsv)"

SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
FERNET_KEY="$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')"

echo "1/3 Creating Container Apps environment..."
az containerapp env create \
  --name "$ENV_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --location "$LOCATION" \
  -o none

echo "2/3 Building & deploying Django Backend..."
az acr build \
  --registry "$ACR_NAME" \
  --image musepilot-backend:latest \
  ./backend

az containerapp create \
  --name musepilot-backend \
  --resource-group "$RESOURCE_GROUP" \
  --environment "$ENV_NAME" \
  --image "${ACR_SERVER}/musepilot-backend:latest" \
  --registry-server "$ACR_SERVER" \
  --registry-username "$ACR_USER" \
  --registry-password "$ACR_PASS" \
  --target-port 8080 \
  --ingress external \
  --min-replicas 0 \
  --max-replicas 2 \
  --cpu 0.5 \
  --memory 1.0Gi \
  --env-vars \
    "DJANGO_DEBUG=False" \
    "DJANGO_SECRET_KEY=${SECRET_KEY}" \
    "FIELD_ENCRYPTION_KEY=${FERNET_KEY}" \
    "DJANGO_ALLOWED_HOSTS=*" \
  -o none

BACKEND_FQDN="$(az containerapp show --name musepilot-backend --resource-group "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv)"
BACKEND_URL="https://${BACKEND_FQDN}"
echo "Backend live at: $BACKEND_URL"

echo "3/3 Building & deploying Frontend..."
az acr build \
  --registry "$ACR_NAME" \
  --image musepilot-frontend:latest \
  --build-arg "VITE_API_BASE_URL=${BACKEND_URL}/api/v1" \
  ./frontend

az containerapp create \
  --name musepilot-frontend \
  --resource-group "$RESOURCE_GROUP" \
  --environment "$ENV_NAME" \
  --image "${ACR_SERVER}/musepilot-frontend:latest" \
  --registry-server "$ACR_SERVER" \
  --registry-username "$ACR_USER" \
  --registry-password "$ACR_PASS" \
  --target-port 8080 \
  --ingress external \
  --min-replicas 0 \
  --max-replicas 2 \
  --cpu 0.25 \
  --memory 0.5Gi \
  -o none

FRONTEND_FQDN="$(az containerapp show --name musepilot-frontend --resource-group "$RESOURCE_GROUP" --query properties.configuration.ingress.fqdn -o tsv)"
FRONTEND_URL="https://${FRONTEND_FQDN}"

echo "Updating Backend CORS/CSRF for $FRONTEND_URL..."
az containerapp update \
  --name musepilot-backend \
  --resource-group "$RESOURCE_GROUP" \
  --set-env-vars \
    "CORS_ALLOWED_ORIGINS=${FRONTEND_URL}" \
    "CSRF_TRUSTED_ORIGINS=${FRONTEND_URL}" \
  -o none

echo "=================================================="
echo "MusePilot Deployed on Azure!"
echo "Frontend: $FRONTEND_URL"
echo "Backend:  $BACKEND_URL"
echo "=================================================="
