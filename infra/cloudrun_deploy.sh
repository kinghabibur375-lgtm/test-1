#!/usr/bin/env bash
# infra/cloudrun_deploy.sh
# Usage: ./infra/cloudrun_deploy.sh <gcp-project-id> <service-name> <region>
set -euo pipefail
PROJECT=${1:?project-id}
SERVICE=${2:-infinity}
REGION=${3:-us-central1}
IMG="gcr.io/$PROJECT/$SERVICE:$(date +%Y%m%d%H%M%S)"

gcloud config set project "$PROJECT"
gcloud builds submit --tag "$IMG"
gcloud run deploy "$SERVICE" --image "$IMG" --region "$REGION" --platform managed --allow-unauthenticated --port 8000   --update-env-vars AUTO_LEARN_ENABLED=true   --set-secrets ADMIN_APPROVAL_TOKEN=ADMIN_APPROVAL_TOKEN:latest
echo "Open the service URL shown above, then visit /dashboard"
