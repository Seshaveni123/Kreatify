output "frontend_url" {
  description = "Live MusePilot Frontend URL"
  value       = "https://${azurerm_container_app.frontend.ingress[0].fqdn}"
}

output "backend_url" {
  description = "Live MusePilot Backend URL"
  value       = "https://${azurerm_container_app.backend.ingress[0].fqdn}"
}

output "meta_redirect_uri" {
  description = "Callback URL to register in Meta Developer Console"
  value       = "https://${azurerm_container_app.frontend.ingress[0].fqdn}/dashboard/analytics/callback"
}
