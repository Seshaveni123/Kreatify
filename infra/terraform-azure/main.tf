resource "random_password" "django_secret" {
  length  = 48
  special = false
}

resource "random_bytes" "fernet_key" {
  length = 32
}

locals {
  django_secret_key    = var.django_secret_key != "" ? var.django_secret_key : random_password.django_secret.result
  field_encryption_key = var.field_encryption_key != "" ? var.field_encryption_key : random_bytes.fernet_key.base64
  frontend_fqdn        = "musepilot-frontend.${azurerm_container_app_environment.env.default_domain}"
  frontend_url         = "https://${local.frontend_fqdn}"
}

resource "azurerm_resource_group" "rg" {
  name     = var.resource_group_name
  location = var.location
}

resource "azurerm_log_analytics_workspace" "logs" {
  name                = "${var.environment_name}-logs"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
}

resource "azurerm_container_app_environment" "env" {
  name                       = var.environment_name
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id
}

resource "azurerm_container_app" "backend" {
  name                         = "musepilot-backend"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"

  secret {
    name  = "django-secret-key"
    value = local.django_secret_key
  }

  secret {
    name  = "field-encryption-key"
    value = local.field_encryption_key
  }

  secret {
    name  = "meta-app-secret"
    value = var.meta_app_secret != "" ? var.meta_app_secret : "unset"
  }

  ingress {
    external_enabled = true
    target_port      = 8080
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  template {
    min_replicas = 0
    max_replicas = 2

    container {
      name   = "musepilot-backend"
      image  = var.backend_image
      cpu    = 0.5
      memory = "1Gi"

      env {
        name  = "DJANGO_DEBUG"
        value = "False"
      }
      env {
        name        = "DJANGO_SECRET_KEY"
        secret_name = "django-secret-key"
      }
      env {
        name        = "FIELD_ENCRYPTION_KEY"
        secret_name = "field-encryption-key"
      }
      env {
        name  = "DJANGO_ALLOWED_HOSTS"
        value = "*"
      }
      env {
        name  = "CORS_ALLOWED_ORIGINS"
        value = local.frontend_url
      }
      env {
        name  = "CSRF_TRUSTED_ORIGINS"
        value = local.frontend_url
      }
      env {
        name  = "META_OAUTH_PROVIDER"
        value = var.meta_oauth_provider
      }
      env {
        name  = "META_APP_ID"
        value = var.meta_app_id
      }
      env {
        name        = "META_APP_SECRET"
        secret_name = "meta-app-secret"
      }
      env {
        name  = "META_LOGIN_CONFIG_ID"
        value = var.meta_login_config_id
      }
      env {
        name  = "META_REDIRECT_URI"
        value = "${local.frontend_url}/dashboard/analytics/callback"
      }
    }
  }
}

resource "azurerm_container_app" "frontend" {
  name                         = "musepilot-frontend"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"

  ingress {
    external_enabled = true
    target_port      = 8080
    traffic_weight {
      percentage      = 100
      latest_revision = true
    }
  }

  template {
    min_replicas = 0
    max_replicas = 2

    container {
      name   = "musepilot-frontend"
      image  = var.frontend_image
      cpu    = 0.25
      memory = "0.5Gi"

      env {
        name  = "BACKEND_ORIGIN"
        value = "https://${azurerm_container_app.backend.ingress[0].fqdn}"
      }
    }
  }
}
