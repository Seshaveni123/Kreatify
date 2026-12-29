variable "resource_group_name" {
  description = "Azure Resource Group name"
  type        = string
  default     = "kreatify-tf-rg"
}

variable "location" {
  description = "Azure region (e.g., eastasia for Azure for Students)"
  type        = string
  default     = "eastasia"
}

variable "environment_name" {
  description = "Azure Container Apps Environment name"
  type        = string
  default     = "kreatify-tf-env"
}

variable "backend_image" {
  description = "Backend container image"
  type        = string
  default     = "ghcr.io/seshaveni123/kreatify-backend:v4"
}

variable "frontend_image" {
  description = "Frontend container image"
  type        = string
  default     = "ghcr.io/seshaveni123/kreatify-frontend:v2"
}

variable "meta_oauth_provider" {
  description = "OAuth provider mode: instagram or facebook"
  type        = string
  default     = "instagram"
}

variable "meta_app_id" {
  description = "Meta / Instagram App ID"
  type        = string
  default     = ""
}

variable "meta_app_secret" {
  description = "Meta / Instagram App Secret"
  type        = string
  sensitive   = true
  default     = ""
}

variable "meta_login_config_id" {
  description = "Meta Unified Login Configuration ID (optional)"
  type        = string
  default     = ""
}

variable "django_secret_key" {
  description = "Optional Django SECRET_KEY (auto-generated if empty)"
  type        = string
  sensitive   = true
  default     = ""
}

variable "field_encryption_key" {
  description = "Optional Fernet encryption key (auto-generated if empty)"
  type        = string
  sensitive   = true
  default     = ""
}
