import { useState } from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  BarChart3,
  Bell,
  Bot,
  Briefcase,
  Calculator,
  Calendar,
  ChevronLeft,
  ChevronRight,
  Compass,
  FileSpreadsheet,
  FileText,
  FolderKanban,
  Home,
  Lightbulb,
  LogOut,
  Menu,
  PenTool,
  Receipt,
  Search,
  Settings,
  Sparkles,
  TrendingUp,
  Users,
  Wallet,
  X,
} from "lucide-react";
import { Button, Select } from "@/components/ui";
import { useAuth } from "@/lib/auth";

const NAV_ITEMS = [
  { to: "/dashboard", label: "Overview", icon: Home, end: true },
  { to: "/dashboard/analytics", label: "Social Analytics", icon: BarChart3 },
  { to: "/dashboard/content-intelligence", label: "Content Intelligence", icon: Sparkles },
  { to: "/dashboard/competitors", label: "Competitor Analysis", icon: Users },
  { to: "/dashboard/trends", label: "Market Trends", icon: Compass },
  { to: "/dashboard/recommendations", label: "AI Recommendations", icon: Lightbulb },
  { to: "/dashboard/generator", label: "Content Generator", icon: PenTool },
  { to: "/dashboard/calendar", label: "Content Calendar", icon: Calendar },
  { to: "/dashboard/brands", label: "Brand Collaborations", icon: Briefcase },
  { to: "/dashboard/campaigns", label: "Campaign Manager", icon: FolderKanban },
  { to: "/dashboard/expenses", label: "Expense Tracker", icon: Receipt },
  { to: "/dashboard/revenue", label: "Revenue", icon: TrendingUp },
  { to: "/dashboard/profit-loss", label: "Profit & Loss", icon: Wallet },
  { to: "/dashboard/invoices", label: "Invoices", icon: FileText },
  { to: "/dashboard/tax", label: "Tax Center", icon: Calculator },
  { to: "/dashboard/reports", label: "Reports", icon: FileSpreadsheet },
  { to: "/dashboard/assistant", label: "AI Assistant", icon: Bot },
  { to: "/dashboard/notifications", label: "Notifications", icon: Bell },
  { to: "/dashboard/settings", label: "Settings", icon: Settings },
];

export function DashboardLayout() {
  const { user, workspaces, activeWorkspace, switchWorkspace, logout } = useAuth();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  const filteredNav = searchQuery.trim()
    ? NAV_ITEMS.filter((i) => i.label.toLowerCase().includes(searchQuery.toLowerCase()))
    : NAV_ITEMS;

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <div className="flex min-h-screen bg-[#F6F6EA] text-[#352C29]">
      {/* Desktop Sidebar */}
      <aside
        className={`hidden border-r border-[#8A7161]/20 bg-[#FAF9F2] transition-all duration-200 lg:flex lg:flex-col ${
          collapsed ? "w-20" : "w-64"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-[#8A7161]/15 px-4">
          <Link to="/dashboard" className="flex items-center gap-2.5 overflow-hidden">
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-[#9A6164] text-[#F6F6EA]">
              <Sparkles className="h-4 w-4" />
            </span>
            {!collapsed && <span className="font-bold tracking-tight">MusePilot</span>}
          </Link>
          <button
            type="button"
            onClick={() => setCollapsed(!collapsed)}
            className="rounded-lg p-1.5 text-[#806B60] hover:bg-[#E2CBC0]/40"
            aria-label="Toggle Sidebar"
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto p-3" aria-label="Dashboard Navigation">
          {filteredNav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition-colors ${
                  isActive
                    ? "bg-[#9A6164] text-[#F6F6EA]"
                    : "text-[#806B60] hover:bg-[#E2CBC0]/40 hover:text-[#352C29]"
                }`
              }
              title={collapsed ? item.label : undefined}
            >
              <item.icon className="h-4 w-4 shrink-0" />
              {!collapsed && <span className="truncate">{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-[#8A7161]/15 p-3">
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium text-[#806B60] hover:bg-[#E2CBC0]/40 hover:text-[#352C29]"
          >
            <LogOut className="h-4 w-4 shrink-0" />
            {!collapsed && <span>Logout</span>}
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-[#1E1C18]/40" onClick={() => setMobileOpen(false)} />
          <aside className="relative z-10 flex w-72 flex-col bg-[#FAF9F2] p-4">
            <div className="mb-4 flex items-center justify-between">
              <span className="font-bold text-[#352C29]">MusePilot</span>
              <button type="button" onClick={() => setMobileOpen(false)} aria-label="Close Menu">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="flex-1 space-y-1 overflow-y-auto">
              {NAV_ITEMS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium ${
                      isActive ? "bg-[#9A6164] text-[#F6F6EA]" : "text-[#806B60]"
                    }`
                  }
                >
                  <item.icon className="h-4 w-4" />
                  <span>{item.label}</span>
                </NavLink>
              ))}
            </div>
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex flex-1 flex-col min-w-0">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-4 border-b border-[#8A7161]/20 bg-[#F6F6EA]/95 px-4 backdrop-blur-sm sm:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              className="rounded-lg p-2 text-[#352C29] lg:hidden"
              onClick={() => setMobileOpen(true)}
              aria-label="Open Navigation"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="relative hidden sm:block">
              <Search className="absolute left-3 top-2.5 h-4 w-4 text-[#806B60]" />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Quick filter modules..."
                className="h-9 w-56 rounded-xl border border-[#8A7161]/30 bg-[#FAF9F2] pl-9 pr-3 text-xs text-[#352C29] focus:border-[#9A6164] focus:outline-none"
              />
            </div>
          </div>

          <div className="flex items-center gap-3">
            {workspaces.length > 0 && (
              <Select
                className="h-9 w-44 text-xs"
                value={activeWorkspace?.id || ""}
                onChange={(e) => switchWorkspace(e.target.value)}
                aria-label="Workspace Selector"
              >
                {workspaces.map((ws) => (
                  <option key={ws.id} value={ws.id}>
                    {ws.name} ({ws.role})
                  </option>
                ))}
              </Select>
            )}
            <Link to="/dashboard/assistant">
              <Button variant="secondary" size="sm">
                <Bot className="h-3.5 w-3.5" /> Ask AI
              </Button>
            </Link>
            <Link
              to="/dashboard/notifications"
              className="flex h-9 w-9 items-center justify-center rounded-xl border border-[#8A7161]/25 bg-[#FAF9F2] text-[#352C29] hover:bg-[#E2CBC0]/40"
              aria-label="Notifications"
            >
              <Bell className="h-4 w-4" />
            </Link>
            <Link
              to="/dashboard/settings"
              className="hidden items-center gap-2 rounded-xl border border-[#8A7161]/25 bg-[#FAF9F2] px-3 py-1.5 text-xs font-medium sm:flex"
            >
              <span className="h-2 w-2 rounded-full bg-[#9A6164]" />
              <span>{user?.full_name || "Creator"}</span>
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
