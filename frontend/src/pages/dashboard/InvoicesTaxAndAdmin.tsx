import { useEffect, useState } from "react";
import { Bot, Download, Send } from "lucide-react";
import { Badge, Button, Card, Input, Select } from "@/components/ui";
import { apiRequest, downloadProtectedFile } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { formatINR } from "@/lib/utils";

export function InvoicesPage() {
  const [invoices, setInvoices] = useState<any[]>([]);
  const [clientName, setClientName] = useState("");
  const [desc, setDesc] = useState("Sponsored Instagram Reel + Usage Rights");
  const [unitPrice, setUnitPrice] = useState("50000");
  const [gstRate, setGstRate] = useState("18");

  const load = () => apiRequest("/invoices/").then((r) => setInvoices(r.results || []));
  useEffect(() => { load(); }, []);

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/invoices/", {
      method: "POST",
      body: JSON.stringify({
        client_name: clientName,
        gst_rate: Number(gstRate),
        tds_rate: 10,
        items: [{ description: desc, quantity: 1, unit_price: Number(unitPrice) }],
      }),
    });
    setClientName("");
    load();
  };

  const markPaid = async (inv: any) => {
    await apiRequest(`/invoices/${inv.id}/pay/`, {
      method: "POST",
      body: JSON.stringify({ amount: inv.balance_due, tds_withheld: inv.tds_expected }),
    });
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Invoice Management</h1>
        <p className="text-sm text-[#806B60]">Generate GST-ready PDF invoices and reconcile payments without double-counting revenue.</p>
      </div>

      <Card>
        <form onSubmit={create} className="grid gap-3 sm:grid-cols-5">
          <Input required value={clientName} onChange={(e) => setClientName(e.target.value)} placeholder="Brand / Client Name" />
          <Input className="sm:col-span-2" required value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Service description" />
          <Input type="number" required value={unitPrice} onChange={(e) => setUnitPrice(e.target.value)} placeholder="Amount ₹" />
          <Button type="submit">Create Invoice</Button>
        </form>
      </Card>

      <div className="space-y-3">
        {invoices.map((inv) => (
          <Card key={inv.id} className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold">{inv.invoice_number}</span>
                <Badge variant={inv.status === "paid" ? "rosewood" : "taupe"}>{inv.status}</Badge>
              </div>
              <p className="text-sm text-[#806B60]">{inv.client_name} · Total: {formatINR(inv.total_amount)} (GST {inv.gst_rate}%)</p>
            </div>
            <div className="flex gap-2">
              {inv.status !== "paid" && (
                <Button size="sm" variant="secondary" onClick={() => markPaid(inv)}>Record Payment</Button>
              )}
              <Button size="sm" variant="outline" onClick={() => downloadProtectedFile(`/invoices/${inv.id}/pdf/`, `${inv.invoice_number}.pdf`)}>
                <Download className="h-3.5 w-3.5" /> PDF
              </Button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function TaxCenterPage() {
  const [data, setData] = useState<any>(null);
  const [fy, setFy] = useState("2025-26");
  const [regime, setRegime] = useState("new");
  const [use44ada, setUse44ada] = useState(true);

  const load = () =>
    apiRequest("/tax/estimate/").then((res) => {
      setData(res);
      setFy(res.profile.financial_year);
      setRegime(res.profile.preferred_regime);
      setUse44ada(res.profile.use_presumptive_44ada);
    });

  useEffect(() => { load(); }, []);

  const recalculate = async () => {
    const res = await apiRequest("/tax/estimate/", {
      method: "POST",
      body: JSON.stringify({ financial_year: fy, preferred_regime: regime, use_presumptive_44ada: use44ada }),
    });
    setData((prev: any) => ({ ...prev, estimate: res.estimate }));
  };

  const est = data?.estimate;
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">India Tax Center</h1>
          <p className="text-sm text-[#806B60]">Deterministic versioned tax estimation (FY 2024-25 &amp; FY 2025-26) + separate GST tracking.</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Select className="w-32" value={fy} onChange={(e) => setFy(e.target.value)}>
            <option value="2025-26">FY 2025-26</option>
            <option value="2024-25">FY 2024-25</option>
          </Select>
          <Select className="w-40" value={regime} onChange={(e) => setRegime(e.target.value)}>
            <option value="new">New Regime (115BAC)</option>
            <option value="old">Old Regime</option>
          </Select>
          <Button onClick={recalculate}>Recalculate</Button>
        </div>
      </div>

      {est && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <Card><p className="text-xs text-[#806B60]">Gross Business Receipts</p><p className="mt-1 text-xl font-bold">{formatINR(est.gross_business_receipts)}</p></Card>
            <Card><p className="text-xs text-[#806B60]">Taxable Income ({est.applied_section_44ada ? "44ADA 50%" : "Actuals"})</p><p className="mt-1 text-xl font-bold">{formatINR(est.taxable_income)}</p></Card>
            <Card><p className="text-xs text-[#806B60]">Total Tax Liability (incl. 4% Cess)</p><p className="mt-1 text-xl font-bold text-[#9A6164]">{formatINR(est.total_tax_liability)}</p></Card>
            <Card><p className="text-xs text-[#806B60]">Remaining Payable / Refund</p><p className="mt-1 text-xl font-bold">{est.estimated_refund > 0 ? `Refund ${formatINR(est.estimated_refund)}` : formatINR(est.remaining_payable)}</p></Card>
          </div>
          <Card className="space-y-2">
            <div className="flex items-center justify-between">
              <h2 className="font-semibold">GST Summary (Tracked Separately)</h2>
              <Badge>{est.rule_version}</Badge>
            </div>
            <p className="text-sm">GST Collected: <strong>{formatINR(est.gst_summary.gst_collected)}</strong> · Eligible ITC: <strong>{formatINR(est.gst_summary.eligible_itc)}</strong> · Net GST Payable: <strong>{formatINR(est.gst_summary.net_gst_payable)}</strong></p>
            <p className="text-xs text-[#806B60]">{est.disclaimer}</p>
          </Card>
        </>
      )}
    </div>
  );
}

export function ReportsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Reports &amp; Exports</h1>
        <p className="text-sm text-[#806B60]">Download your workspace financial &amp; ledger reports in CSV, Excel, or PDF.</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-3">
        <Card className="space-y-3">
          <h3 className="font-semibold">CSV Ledger Export</h3>
          <p className="text-xs text-[#806B60]">All revenue and expense records formatted for spreadsheet import.</p>
          <Button variant="outline" onClick={() => downloadProtectedFile("/reports/export/?export_format=csv", "musepilot-report.csv")}>Download CSV</Button>
        </Card>
        <Card className="space-y-3">
          <h3 className="font-semibold">Excel Workbook (.xlsx)</h3>
          <p className="text-xs text-[#806B60]">Formatted ledger workbook for your Chartered Accountant.</p>
          <Button variant="outline" onClick={() => downloadProtectedFile("/reports/export/?export_format=xlsx", "musepilot-report.xlsx")}>Download Excel</Button>
        </Card>
        <Card className="space-y-3">
          <h3 className="font-semibold">PDF Financial Summary</h3>
          <p className="text-xs text-[#806B60]">Clean printable statement of workspace transactions.</p>
          <Button onClick={() => downloadProtectedFile("/reports/export/?export_format=pdf", "musepilot-report.pdf")}>Download PDF</Button>
        </Card>
      </div>
    </div>
  );
}

export function AIAssistantPage() {
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);

  useEffect(() => {
    apiRequest("/assistant/chat/").then((r) => setMessages(r.messages || []));
  }, []);

  const send = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    const text = input;
    setInput("");
    setMessages((prev) => [...prev, { id: Date.now(), role: "user", content: text }]);
    setSending(true);
    try {
      const res = await apiRequest("/assistant/chat/", {
        method: "POST",
        body: JSON.stringify({ message: text }),
      });
      setMessages((prev) => [...prev, res.reply]);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2"><Bot className="h-6 w-6 text-[#9A6164]" /> AI Creator Business Assistant</h1>
        <p className="text-sm text-[#806B60]">Grounded in your workspace SQL records and cited Indian creator tax/pricing knowledge.</p>
      </div>
      <Card className="flex h-[460px] flex-col justify-between p-4">
        <div className="flex-1 space-y-3 overflow-y-auto pr-2">
          {messages.length === 0 && (
            <p className="text-sm text-[#806B60]">
              Try asking: "How much did I earn?", "Which invoices are pending?", or "What is my estimated annual tax?"
            </p>
          )}
          {messages.map((m) => (
            <div key={m.id} className={`rounded-2xl p-3.5 text-sm ${m.role === "user" ? "ml-auto max-w-xl bg-[#9A6164] text-[#F6F6EA]" : "mr-auto max-w-2xl bg-[#F6F6EA] border border-[#8A7161]/20"}`}>
              <p>{m.content}</p>
              {m.citations?.length > 0 && (
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {m.citations.map((c: any) => <Badge key={c.title} variant="taupe">{c.source}</Badge>)}
                </div>
              )}
            </div>
          ))}
        </div>
        <form onSubmit={send} className="mt-3 flex gap-2">
          <Input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask about earnings, profitability, reels, or taxes..." />
          <Button type="submit" disabled={sending}><Send className="h-4 w-4" /></Button>
        </form>
      </Card>
    </div>
  );
}

export function NotificationsPage() {
  const [items, setItems] = useState<any[]>([]);
  useEffect(() => { apiRequest("/notifications/").then((r) => setItems(r.results || [])); }, []);
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Notifications</h1>
      {items.length === 0 ? (
        <Card><p className="text-sm text-[#806B60]">All caught up! Campaign deadlines, invoice reminders, and sync alerts appear here.</p></Card>
      ) : (
        items.map((n) => (
          <Card key={n.id}>
            <h3 className="font-semibold">{n.title}</h3>
            <p className="text-sm text-[#806B60]">{n.message}</p>
          </Card>
        ))
      )}
    </div>
  );
}

export function SettingsPage() {
  const { user, refreshProfile } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [sessions, setSessions] = useState<any[]>([]);
  const [mfaSecret, setMfaSecret] = useState("");
  const [otp, setOtp] = useState("");
  const [msg, setMsg] = useState("");

  useEffect(() => {
    apiRequest("/auth/sessions/").then((r) => setSessions(r.results || []));
  }, []);

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/auth/profile/", { method: "PATCH", body: JSON.stringify({ full_name: fullName }) });
    await refreshProfile();
    setMsg("Profile updated.");
  };

  const setupMfa = async () => {
    const res = await apiRequest("/auth/mfa/", { method: "POST", body: JSON.stringify({ action: "setup" }) });
    setMfaSecret(res.secret);
  };

  const enableMfa = async () => {
    await apiRequest("/auth/mfa/", { method: "POST", body: JSON.stringify({ action: "enable", code: otp }) });
    await refreshProfile();
    setMsg("2FA enabled.");
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Account &amp; Security Settings</h1>
      {msg && <Card className="bg-[#E2CBC0] text-sm">{msg}</Card>}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="space-y-4">
          <h2 className="font-semibold">Profile</h2>
          <form onSubmit={saveProfile} className="space-y-3">
            <Input value={fullName} onChange={(e) => setFullName(e.target.value)} />
            <Button type="submit">Save Changes</Button>
          </form>
        </Card>
        <Card className="space-y-4">
          <h2 className="font-semibold">Two-Factor Authentication (TOTP)</h2>
          <p className="text-xs text-[#806B60]">Status: <strong>{user?.mfa_enabled ? "Enabled" : "Disabled"}</strong></p>
          {!user?.mfa_enabled && !mfaSecret && <Button variant="outline" onClick={setupMfa}>Configure 2FA</Button>}
          {mfaSecret && (
            <div className="space-y-2">
              <p className="text-xs">Secret key: <code className="font-mono font-bold">{mfaSecret}</code></p>
              <div className="flex gap-2">
                <Input value={otp} onChange={(e) => setOtp(e.target.value)} placeholder="6-digit code" />
                <Button onClick={enableMfa}>Verify &amp; Enable</Button>
              </div>
            </div>
          )}
        </Card>
      </div>
      <Card>
        <h2 className="font-semibold mb-3">Active Sessions</h2>
        <div className="space-y-2 text-sm">
          {sessions.map((s) => (
            <div key={s.id} className="flex items-center justify-between border-b border-[#8A7161]/15 pb-2">
              <span>{s.device_name} · {s.ip_address || "Local"} {s.is_revoked ? "(Revoked)" : ""}</span>
              {!s.is_revoked && (
                <Button size="sm" variant="ghost" onClick={() => apiRequest(`/auth/sessions/${s.id}/revoke/`, { method: "POST" }).then(() => apiRequest("/auth/sessions/").then((r) => setSessions(r.results || [])))}>
                  Revoke
                </Button>
              )}
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
