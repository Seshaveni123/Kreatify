# MusePilot Database Schema Overview

All monetary columns use `DecimalField(max_digits=12..14, decimal_places=2)` with explicit currency codes.

- **Accounts & Workspaces**: `User`, `RefreshTokenSession`, `EmailVerificationToken`, `PasswordResetToken`, `Workspace`, `WorkspaceMembership`, `PricingPlan`, `AuditLog`.
- **Social & AI**: `ConnectedSocialAccount`, `SocialMediaPost`, `PostMetric`, `AudienceSnapshot`, `CompetitorAccount`, `MarketTrend`, `ContentRecommendation`, `PredictionRecord`, `ContentDraft`, `ContentCalendarItem`, `AIConversation`, `AIMessage`.
- **CRM & Campaigns**: `Brand`, `CollaborationDeal`, `Campaign`, `Deliverable`.
- **Finance & India Tax**: `Expense`, `ExpenseReceipt`, `RevenueRecord`, `Invoice`, `InvoiceItem`, `Payment`, `TaxProfile`, `TaxCalculationRecord`, `Notification`.
