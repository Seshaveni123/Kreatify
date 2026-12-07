import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider, useAuth } from "@/lib/auth";
import { LandingPage } from "@/pages/LandingPage";
import {
  ForgotPasswordPage,
  LoginPage,
  ResetPasswordPage,
  SignupPage,
  VerifyEmailPage,
} from "@/pages/auth/AuthPages";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import {
  ContentIntelligencePage,
  OverviewPage,
  SocialAnalyticsPage,
} from "@/pages/dashboard/OverviewAndSocial";
import {
  CalendarPage,
  CompetitorsPage,
  GeneratorAndPredictorPage,
  MarketTrendsPage,
  RecommendationsPage,
} from "@/pages/dashboard/GrowthAndAI";
import {
  BrandCRMPage,
  CampaignsPage,
  ExpensesPage,
  ProfitLossPage,
  RevenuePage,
} from "@/pages/dashboard/BrandsAndFinance";
import {
  AIAssistantPage,
  InvoicesPage,
  NotificationsPage,
  ReportsPage,
  SettingsPage,
  TaxCenterPage,
} from "@/pages/dashboard/InvoicesTaxAndAdmin";

const queryClient = new QueryClient();

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F6F6EA] text-sm text-[#806B60]">
        Loading MusePilot workspace...
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/signup" element={<SignupPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />
      <Route path="/verify-email" element={<VerifyEmailPage />} />

      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<OverviewPage />} />
        <Route path="analytics" element={<SocialAnalyticsPage />} />
        <Route path="analytics/callback" element={<SocialAnalyticsPage />} />
        <Route path="content-intelligence" element={<ContentIntelligencePage />} />
        <Route path="competitors" element={<CompetitorsPage />} />
        <Route path="trends" element={<MarketTrendsPage />} />
        <Route path="recommendations" element={<RecommendationsPage />} />
        <Route path="generator" element={<GeneratorAndPredictorPage />} />
        <Route path="calendar" element={<CalendarPage />} />
        <Route path="brands" element={<BrandCRMPage />} />
        <Route path="campaigns" element={<CampaignsPage />} />
        <Route path="expenses" element={<ExpensesPage />} />
        <Route path="revenue" element={<RevenuePage />} />
        <Route path="profit-loss" element={<ProfitLossPage />} />
        <Route path="invoices" element={<InvoicesPage />} />
        <Route path="tax" element={<TaxCenterPage />} />
        <Route path="reports" element={<ReportsPage />} />
        <Route path="assistant" element={<AIAssistantPage />} />
        <Route path="notifications" element={<NotificationsPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <AppRoutes />
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}
