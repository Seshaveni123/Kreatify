# MusePilot (Kreatify) — Azure Terraform Deployment

Deploys the MusePilot Django backend and React/Nginx frontend to **Azure Container Apps** with scale-to-zero (`min_replicas = 0`) and automatic CORS/CSRF/Meta OAuth wiring.

## Quick Deploy (Azure Cloud Shell)

`terraform` is pre-installed in Azure Cloud Shell:

```bash
cd ~/Kreatify/infra/terraform-azure
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your meta_app_id and meta_app_secret (or pass via -var)
terraform init
terraform apply -auto-approve
```

After `terraform apply` finishes, it outputs `frontend_url`, `backend_url`, and `meta_redirect_uri`.
