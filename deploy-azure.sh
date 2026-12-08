#!/usr/bin/env bash
set -euo pipefail

RESOURCE_GROUP="${AZURE_RESOURCE_GROUP:-kreatify-live-rg}"
LOCATION="${AZURE_LOCATION:-eastasia}"
ENV_NAME="${AZURE_CONTAINER_ENV:-kreatify-env}"
BACKEND_IMAGE="${BACKEND_IMAGE:-ghcr.io/seshaveni123/kreatify-backend:latest}"
FRONTEND_IMAGE="${FRONTEND_IMAGE:-ghcr.io/seshaveni123/kreatify-frontend:latest}"

SUB_ID="$(az account show --query id -o tsv)"

echo "Deploying MusePilot (Kreatify) to Azure Container Apps"
echo "Subscription: $SUB_ID | Resource Group: $RESOURCE_GROUP | Location: $LOCATION"

az provider register --namespace Microsoft.App --wait
az provider register --namespace Microsoft.OperationalInsights --wait

az extension add --name containerapp --upgrade -y

az group create --name "$RESOURCE_GROUP" --location "$LOCATION" -o none

SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
FERNET_KEY="$(python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())')"

echo "1/3 Ensuring Container Apps environment..."
if ! az containerapp env show --name "$ENV_NAME" --resource-group "$RESOURCE_GROUP" -o none 2>/dev/null; then
  az containerapp env create \
    --name "$ENV_NAME" \
    --resource-group "$RESOURCE_GROUP" \
    --location "$LOCATION" \
    -o none
fi

echo "2/3 Deploying Django Backend from $BACKEND_IMAGE..."
az containerapp create \
  --name musepilot-backend \
  --resource-group "$RESOURCE_GROUP" \
  --environment "$ENV_NAME" \
  --image "$BACKEND_IMAGE" \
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

echo "3/3 Deploying Frontend from $FRONTEND_IMAGE..."
az containerapp create \
  --name musepilot-frontend \
  --resource-group "$RESOURCE_GROUP" \
  --environment "$ENV_NAME" \
  --image "$FRONTEND_IMAGE" \
  --target-port 8080 \
  --ingress external \
  --min-replicas 0 \
  --max-replicas 2 \
  --cpu 0.25 \
  --memory 0.5Gi \
  --env-vars \
    "BACKEND_ORIGIN=${BACKEND_URL}" \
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
