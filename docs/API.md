# MusePilot REST API Reference (`/api/v1`)

OpenAPI 3.0.3 schema is served dynamically at `GET /api/schema/` and health check at `GET /health/`.

- **Auth**: `/api/v1/auth/{register,login,refresh,logout,verify-email,forgot-password,reset-password,profile,mfa,sessions}/`
- **Workspaces & Plans**: `/api/v1/pricing-plans/`, `/api/v1/workspaces/`, `/api/v1/workspaces/members/`
- **Social & Growth**: `/api/v1/social/accounts/`, `/api/v1/analytics/overview/`, `/api/v1/content-intelligence/`, `/api/v1/market/competitors/`, `/api/v1/market/trends/`, `/api/v1/recommendations/`, `/api/v1/predictions/`, `/api/v1/generator/`, `/api/v1/calendar/`
- **CRM & Campaigns**: `/api/v1/crm/brands/`, `/api/v1/crm/deals/`, `/api/v1/campaigns/`
- **Finance, Invoices & Tax**: `/api/v1/finance/expenses/`, `/api/v1/finance/expenses/ocr-upload/`, `/api/v1/finance/revenue/`, `/api/v1/finance/profit-loss/`, `/api/v1/invoices/`, `/api/v1/invoices/<id>/pay/`, `/api/v1/invoices/<id>/pdf/`, `/api/v1/tax/estimate/`, `/api/v1/reports/export/?export_format=csv|xlsx|pdf`
- **AI & Alerts**: `/api/v1/assistant/chat/`, `/api/v1/notifications/`
