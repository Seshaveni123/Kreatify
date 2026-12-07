variable "aws_region" {
  default = "ap-south-1"
}

variable "project_name" {
  default = "musepilot"
}

variable "environment" {
  default = "production"
}

variable "db_password" {
  type      = string
  sensitive = true
}
