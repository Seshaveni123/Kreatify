import { useEffect, useState } from "react";
import { Upload } from "lucide-react";
import { Badge, Button, Card, Input, Select } from "@/components/ui";
import { apiRequest, getStoredTokens } from "@/lib/api";
import { formatINR } from "@/lib/utils";

export function BrandCRMPage() {
  const [deals, setDeals] = useState<any[]>([]);
  const [q, setQ] = useState("");
  const [brandName, setBrandName] = useState("");
  const [title, setTitle] = useState("");
  const [agreed, setAgreed] = useState("75000");

  const load = (search = q) =>
    apiRequest(`/crm/deals/?q=${encodeURIComponent(search)}`).then((r) => setDeals(r.results || []));

  useEffect(() => { load(); }, []);

  const createDeal = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/crm/deals/", {
      method: "POST",
      body: JSON.stringify({ brand_name: brandName, title, agreed_amount: Number(agreed), expected_amount: Number(agreed) }),
    });
    setBrandName("");
    setTitle("");
    load();
  };

  const updateStage = async (id: string, stage: string) => {
    await apiRequest(`/crm/deals/${id}/`, { method: "PATCH", body: JSON.stringify({ stage }) });
    load();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Brand Collaboration CRM</h1>
          <p className="text-sm text-[#806B60]">Manage leads, negotiations, contracts, and payment stages.</p>
        </div>
        <Input className="w-56" value={q} onChange={(e) => { setQ(e.target.value); load(e.target.value); }} placeholder="Search brands or deals..." />
      </div>

      <Card>
        <form onSubmit={createDeal} className="grid gap-3 sm:grid-cols-4">
          <Input required value={brandName} onChange={(e) => setBrandName(e.target.value)} placeholder="Brand name (e.g., Minimalist)" />
          <Input required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Deal title (e.g., Q4 Reel Package)" />
          <Input type="number" required value={agreed} onChange={(e) => setAgreed(e.target.value)} placeholder="Agreed ₹" />
          <Button type="submit">Add Brand Deal</Button>
        </form>
      </Card>

      <Card className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-[#8A7161]/20 text-xs text-[#806B60]">
            <tr>
              <th className="py-2 pr-4">Brand</th>
              <th className="py-2 pr-4">Collaboration</th>
              <th className="py-2 pr-4">Agreed Value</th>
              <th className="py-2 pr-4">Payment</th>
              <th className="py-2">Stage</th>
            </tr>
          </thead>
          <tbody>
            {deals.map((d) => (
              <tr key={d.id} className="border-b border-[#8A7161]/10">
                <td className="py-2.5 pr-4 font-medium">{d.brand_name}</td>
                <td className="py-2.5 pr-4">{d.title}</td>
                <td className="py-2.5 pr-4 font-semibold">{formatINR(d.agreed_amount)}</td>
                <td className="py-2.5 pr-4"><Badge>{d.payment_status}</Badge></td>
                <td className="py-2.5">
                  <Select className="h-8 w-40 text-xs" value={d.stage} onChange={(e) => updateStage(d.id, e.target.value)}>
                    <option value="new_lead">New Lead</option>
                    <option value="contacted">Contacted</option>
                    <option value="negotiating">Negotiating</option>
                    <option value="proposal_sent">Proposal Sent</option>
                    <option value="confirmed">Confirmed</option>
                    <option value="in_progress">In Progress</option>
                    <option value="completed">Completed</option>
                    <option value="payment_pending">Payment Pending</option>
                    <option value="paid">Paid</option>
                    <option value="cancelled">Cancelled</option>
                  </Select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
}

export function CampaignsPage() {
  const [campaigns, setCampaigns] = useState<any[]>([]);
  const [name, setName] = useState("");
  const [brandName, setBrandName] = useState("");
  const [budget, setBudget] = useState("90000");

  const load = () => apiRequest("/campaigns/").then((r) => setCampaigns(r.results || []));
  useEffect(() => { load(); }, []);

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/campaigns/", {
      method: "POST",
      body: JSON.stringify({ name, brand_name: brandName, budget: Number(budget) }),
    });
    setName("");
    setBrandName("");
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Campaign Manager &amp; Profitability</h1>
        <p className="text-sm text-[#806B60]">Track deliverables, campaign revenue, expenses, and exact net profit margin.</p>
      </div>
      <Card>
        <form onSubmit={create} className="grid gap-3 sm:grid-cols-4">
          <Input required value={name} onChange={(e) => setName(e.target.value)} placeholder="Campaign name" />
          <Input required value={brandName} onChange={(e) => setBrandName(e.target.value)} placeholder="Brand name" />
          <Input type="number" required value={budget} onChange={(e) => setBudget(e.target.value)} placeholder="Budget ₹" />
          <Button type="submit">Create Campaign</Button>
        </form>
      </Card>
      <div className="grid gap-4 lg:grid-cols-2">
        {campaigns.map((c) => (
          <Card key={c.id} className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold">{c.name}</h3>
                <p className="text-xs text-[#806B60]">{c.brand_name}</p>
              </div>
              <Badge variant="rosewood">{c.status}</Badge>
            </div>
            <div className="grid grid-cols-3 gap-2 rounded-xl bg-[#F6F6EA] p-3 text-xs">
              <div><span className="text-[#806B60]">Revenue</span><p className="font-bold">{formatINR(c.campaign_revenue)}</p></div>
              <div><span className="text-[#806B60]">Expenses</span><p className="font-bold">{formatINR(c.campaign_expenses)}</p></div>
              <div><span className="text-[#806B60]">Profit ({c.profit_margin_pct}%)</span><p className="font-bold text-[#9A6164]">{formatINR(c.campaign_profit)}</p></div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function ExpensesPage() {
  const [items, setItems] = useState<any[]>([]);
  const [vendor, setVendor] = useState("");
  const [category, setCategory] = useState("video_editor");
  const [amount, setAmount] = useState("");
  const [receiptHash, setReceiptHash] = useState("");
  const [ocrNotice, setOcrNotice] = useState("");

  const load = () => apiRequest("/finance/expenses/").then((r) => setItems(r.results || []));
  useEffect(() => { load(); }, []);

  const handleOcrUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    const { access, workspaceId } = getStoredTokens();
    const res = await fetch(`${import.meta.env.VITE_API_BASE_URL || "/api/v1"}/finance/expenses/ocr-upload/`, {
      method: "POST",
      headers: { Authorization: `Bearer ${access}`, "X-Workspace-ID": workspaceId },
      body: fd,
    });
    const data = await res.json();
    if (res.ok && data.extracted) {
      setVendor(data.extracted.vendor || "");
      setAmount(data.extracted.amount || "");
      setCategory(data.extracted.suggested_category || "other");
      setReceiptHash(data.file_hash || "");
      setOcrNotice(
        data.duplicate_warning
          ? "Warning: Duplicate receipt hash detected! Please verify before saving."
          : "OCR fields pre-filled. Please confirm details and click Save Expense."
      );
    }
  };

  const saveExpense = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/finance/expenses/", {
      method: "POST",
      body: JSON.stringify({ vendor, category, amount: Number(amount), receipt_hash: receiptHash }),
    });
    setVendor("");
    setAmount("");
    setReceiptHash("");
    setOcrNotice("");
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Expense Tracker &amp; Receipt OCR</h1>
        <p className="text-sm text-[#806B60]">Upload receipts for OCR extraction (requires confirmation) or log production costs.</p>
      </div>

      <Card className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-[#8A7161]/40 bg-[#F6F6EA] px-3.5 py-2 text-xs font-medium hover:bg-[#E2CBC0]/40">
            <Upload className="h-4 w-4 text-[#9A6164]" />
            <span>Upload Receipt (JPG/PNG/PDF)</span>
            <input type="file" accept=".jpg,.jpeg,.png,.webp,.pdf" className="hidden" onChange={handleOcrUpload} />
          </label>
          {ocrNotice && <span className="text-xs font-medium text-[#9A6164]">{ocrNotice}</span>}
        </div>
        <form onSubmit={saveExpense} className="grid gap-3 sm:grid-cols-4">
          <Input required value={vendor} onChange={(e) => setVendor(e.target.value)} placeholder="Vendor (e.g., FrameCut Studio)" />
          <Select value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="videographer">Videographer</option>
            <option value="video_editor">Video Editor</option>
            <option value="camera">Camera</option>
            <option value="equipment">Equipment</option>
            <option value="lighting">Lighting</option>
            <option value="travel">Travel</option>
            <option value="software_subscriptions">Software Subscriptions</option>
            <option value="other">Other Business Expenses</option>
          </Select>
          <Input type="number" step="0.01" required value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="Amount ₹" />
          <Button type="submit">Save Expense</Button>
        </form>
      </Card>

      <Card className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-[#8A7161]/20 text-xs text-[#806B60]">
            <tr><th className="py-2 pr-4">Date</th><th className="py-2 pr-4">Vendor</th><th className="py-2 pr-4">Category</th><th className="py-2">Amount</th></tr>
          </thead>
          <tbody>
            {items.map((x) => (
              <tr key={x.id} className="border-b border-[#8A7161]/10">
                <td className="py-2.5 pr-4">{x.expense_date}</td>
                <td className="py-2.5 pr-4 font-medium">{x.vendor}</td>
                <td className="py-2.5 pr-4"><Badge>{x.category}</Badge></td>
                <td className="py-2.5 font-semibold">{formatINR(x.amount)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
}

export function RevenuePage() {
  const [items, setItems] = useState<any[]>([]);
  const [desc, setDesc] = useState("");
  const [source, setSource] = useState("brand_deal");
  const [amount, setAmount] = useState("");
  const [tds, setTds] = useState("0");

  const load = () => apiRequest("/finance/revenue/").then((r) => setItems(r.results || []));
  useEffect(() => { load(); }, []);

  const add = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/finance/revenue/", {
      method: "POST",
      body: JSON.stringify({ description: desc, source, amount: Number(amount), amount_received: Number(amount), tds_deducted: Number(tds) }),
    });
    setDesc("");
    setAmount("");
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Revenue Ledger</h1>
        <p className="text-sm text-[#806B60]">Track brand deals, affiliate payouts, platform monetization, and TDS credits.</p>
      </div>
      <Card>
        <form onSubmit={add} className="grid gap-3 sm:grid-cols-5">
          <Input className="sm:col-span-2" required value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Income description" />
          <Select value={source} onChange={(e) => setSource(e.target.value)}>
            <option value="brand_deal">Brand Deal</option>
            <option value="sponsored_post">Sponsored Post</option>
            <option value="affiliate">Affiliate</option>
            <option value="platform_monetization">Platform Monetization</option>
            <option value="product_sales">Product Sales</option>
          </Select>
          <Input type="number" required value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="Amount ₹" />
          <Button type="submit">Add Revenue</Button>
        </form>
      </Card>
      <Card className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-[#8A7161]/20 text-xs text-[#806B60]">
            <tr><th className="py-2 pr-4">Date</th><th className="py-2 pr-4">Description</th><th className="py-2 pr-4">Accrued</th><th className="py-2 pr-4">Received</th><th className="py-2">Status</th></tr>
          </thead>
          <tbody>
            {items.map((r) => (
              <tr key={r.id} className="border-b border-[#8A7161]/10">
                <td className="py-2.5 pr-4">{r.accrued_date}</td>
                <td className="py-2.5 pr-4 font-medium">{r.description}</td>
                <td className="py-2.5 pr-4">{formatINR(r.amount)}</td>
                <td className="py-2.5 pr-4 font-semibold">{formatINR(r.amount_received)}</td>
                <td className="py-2.5"><Badge>{r.status}</Badge></td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
}

export function ProfitLossPage() {
  const [pnl, setPnl] = useState<any>(null);
  useEffect(() => { apiRequest("/finance/profit-loss/").then(setPnl); }, []);

  if (!pnl) return null;
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Profit &amp; Loss + Cash Flow</h1>
        <p className="text-sm text-[#806B60]">Accrued accounting profit separated from actual cash received and receivables.</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card><p className="text-xs text-[#806B60]">Accrued Income</p><p className="mt-1 text-xl font-bold">{formatINR(pnl.accrued_income)}</p></Card>
        <Card><p className="text-xs text-[#806B60]">Actual Cash Received</p><p className="mt-1 text-xl font-bold text-[#9A6164]">{formatINR(pnl.cash_received)}</p></Card>
        <Card><p className="text-xs text-[#806B60]">Outstanding Receivables</p><p className="mt-1 text-xl font-bold">{formatINR(pnl.outstanding_receivables)}</p></Card>
        <Card><p className="text-xs text-[#806B60]">TDS Credits</p><p className="mt-1 text-xl font-bold">{formatINR(pnl.tds_credits)}</p></Card>
        <Card><p className="text-xs text-[#806B60]">Total Business Expenses</p><p className="mt-1 text-xl font-bold">{formatINR(pnl.total_business_expenses)}</p></Card>
        <Card><p className="text-xs text-[#806B60]">Actual Expenses Paid</p><p className="mt-1 text-xl font-bold">{formatINR(pnl.actual_expenses_paid)}</p></Card>
        <Card><p className="text-xs text-[#806B60]">Net Accrued Profit ({pnl.profit_margin_pct}%)</p><p className="mt-1 text-xl font-bold text-[#9A6164]">{formatINR(pnl.net_accrued_profit)}</p></Card>
        <Card><p className="text-xs text-[#806B60]">Net Cash Flow</p><p className="mt-1 text-xl font-bold">{formatINR(pnl.net_cash_flow)}</p></Card>
      </div>
    </div>
  );
}
