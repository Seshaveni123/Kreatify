import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import * as ImagePicker from "expo-image-picker";
import { RosewoodTheme as T } from "../theme/tokens";
import { clearMobileTokens, mobileApi, saveMobileTokens } from "../services/api";

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: T.background, padding: 16 },
  card: {
    backgroundColor: T.card,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: "rgba(138,113,97,0.28)",
    padding: 16,
    marginBottom: 12,
  },
  title: { fontSize: 22, fontWeight: "700", color: T.text, marginBottom: 4 },
  subtitle: { fontSize: 13, color: T.textSecondary, marginBottom: 14 },
  kpi: { fontSize: 22, fontWeight: "700", color: T.primary, marginTop: 4 },
  input: {
    backgroundColor: T.background,
    borderWidth: 1,
    borderColor: "rgba(138,113,97,0.35)",
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 10,
    color: T.text,
    marginBottom: 10,
  },
  btn: {
    backgroundColor: T.primary,
    borderRadius: 12,
    paddingVertical: 12,
    alignItems: "center",
    marginTop: 4,
  },
  btnText: { color: T.background, fontWeight: "600", fontSize: 14 },
  btnOutline: {
    borderWidth: 1,
    borderColor: T.border,
    borderRadius: 12,
    paddingVertical: 10,
    alignItems: "center",
    marginTop: 8,
  },
  row: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", paddingVertical: 6 },
});

export function SplashScreen({ onReady }: { onReady: () => void }) {
  useEffect(() => {
    const t = setTimeout(onReady, 600);
    return () => clearTimeout(t);
  }, [onReady]);
  return (
    <View style={[styles.screen, { justifyContent: "center", alignItems: "center" }]}>
      <Text style={[styles.title, { fontSize: 30, color: T.primary }]}>MusePilot</Text>
      <Text style={styles.subtitle}>Create Smarter. Grow Faster. Earn Better.</Text>
      <ActivityIndicator color={T.primary} />
    </View>
  );
}

export function OnboardingScreen({ onDone }: { onDone: () => void }) {
  return (
    <View style={[styles.screen, { justifyContent: "center" }]}>
      <Text style={styles.title}>Your Creator Business OS</Text>
      <Text style={styles.subtitle}>
        Sync Instagram analytics, track brand deals, scan receipts with your camera, and estimate India taxes.
      </Text>
      <TouchableOpacity style={styles.btn} onPress={onDone}>
        <Text style={styles.btnText}>Continue to Sign In</Text>
      </TouchableOpacity>
    </View>
  );
}

export function AuthScreen({ onAuthenticated }: { onAuthenticated: () => void }) {
  const [isSignup, setIsSignup] = useState(false);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async () => {
    setBusy(true);
    try {
      const path = isSignup ? "/auth/register/" : "/auth/login/";
      const body = isSignup ? { full_name: fullName, email, password, role: "creator" } : { email, password, device_name: "MusePilot Mobile" };
      const res = await mobileApi(path, { method: "POST", body: JSON.stringify(body) });
      await saveMobileTokens(res.tokens.access, res.tokens.refresh, res.workspaces?.[0]?.id);
      onAuthenticated();
    } catch (e: any) {
      Alert.alert("Authentication Error", e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <ScrollView style={styles.screen} contentContainerStyle={{ paddingTop: 40 }}>
      <Text style={styles.title}>{isSignup ? "Create Account" : "Sign In to MusePilot"}</Text>
      <Text style={styles.subtitle}>Connects directly to your MusePilot Django workspace.</Text>
      {isSignup && (
        <TextInput style={styles.input} placeholder="Full Name" value={fullName} onChangeText={setFullName} />
      )}
      <TextInput style={styles.input} placeholder="Email" autoCapitalize="none" value={email} onChangeText={setEmail} />
      <TextInput style={styles.input} placeholder="Password" secureTextEntry value={password} onChangeText={setPassword} />
      <TouchableOpacity style={styles.btn} onPress={submit} disabled={busy}>
        <Text style={styles.btnText}>{busy ? "Please wait..." : isSignup ? "Get Started" : "Sign In"}</Text>
      </TouchableOpacity>
      <TouchableOpacity style={styles.btnOutline} onPress={() => setIsSignup(!isSignup)}>
        <Text style={{ color: T.text }}>{isSignup ? "Already have an account? Sign In" : "New creator? Create Account"}</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

export function DashboardHomeScreen({ navigation }: any) {
  const [pnl, setPnl] = useState<any>(null);
  const [analytics, setAnalytics] = useState<any>(null);

  useEffect(() => {
    mobileApi("/finance/profit-loss/").then(setPnl).catch(() => {});
    mobileApi("/analytics/overview/?days=30").then(setAnalytics).catch(() => {});
  }, []);

  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Creator Dashboard</Text>
      <Text style={styles.subtitle}>Live workspace overview</Text>
      <View style={styles.card}>
        <Text style={{ color: T.textSecondary }}>Accrued Revenue</Text>
        <Text style={styles.kpi}>₹{(pnl?.accrued_income || 0).toLocaleString("en-IN")}</Text>
      </View>
      <View style={styles.card}>
        <Text style={{ color: T.textSecondary }}>30d Views {analytics?.is_demo_mode ? "(Demo)" : ""}</Text>
        <Text style={styles.kpi}>{(analytics?.summary?.total_views || 0).toLocaleString("en-IN")}</Text>
      </View>
      <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
        {[
          ["SocialAnalytics", "Analytics"],
          ["Recommendations", "AI Ideas"],
          ["Calendar", "Calendar"],
          ["CampaignDetails", "Campaigns"],
          ["RevenueProfit", "Revenue & P&L"],
          ["Invoices", "Invoices"],
          ["TaxCenter", "Tax Center"],
          ["Notifications", "Alerts"],
        ].map(([route, label]) => (
          <TouchableOpacity
            key={route}
            style={[styles.btnOutline, { width: "48%" }]}
            onPress={() => navigation.navigate(route)}
          >
            <Text style={{ color: T.text, fontWeight: "600" }}>{label}</Text>
          </TouchableOpacity>
        ))}
      </View>
    </ScrollView>
  );
}

export function SocialAnalyticsScreen() {
  const [data, setData] = useState<any>(null);
  useEffect(() => { mobileApi("/analytics/overview/?days=30").then(setData).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Social Analytics</Text>
      <View style={styles.card}>
        <Text>Followers: {(data?.summary?.followers || 0).toLocaleString("en-IN")}</Text>
        <Text>Avg Engagement: {data?.summary?.avg_engagement_rate || 0}%</Text>
      </View>
    </ScrollView>
  );
}

export function RecommendationsScreen() {
  const [recs, setRecs] = useState<any[]>([]);
  useEffect(() => { mobileApi("/recommendations/").then((r) => setRecs(r.results || [])).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Content Recommendations</Text>
      {recs.map((r) => (
        <View key={r.id} style={styles.card}>
          <Text style={{ fontWeight: "700", color: T.text }}>{r.suggested_topic}</Text>
          <Text style={{ color: T.textSecondary, marginTop: 4 }}>{r.suggested_hook}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

export function CalendarScreen() {
  const [items, setItems] = useState<any[]>([]);
  useEffect(() => { mobileApi("/calendar/").then((r) => setItems(r.results || [])).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Content Calendar</Text>
      {items.map((i) => (
        <View key={i.id} style={styles.card}>
          <Text style={{ fontWeight: "700" }}>{i.title}</Text>
          <Text style={{ color: T.textSecondary }}>{i.scheduled_for} · {i.status}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

export function BrandCollaborationsScreen() {
  const [deals, setDeals] = useState<any[]>([]);
  useEffect(() => { mobileApi("/crm/deals/").then((r) => setDeals(r.results || [])).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Brand Collaborations</Text>
      {deals.map((d) => (
        <View key={d.id} style={styles.card}>
          <Text style={{ fontWeight: "700" }}>{d.brand_name} — {d.title}</Text>
          <Text style={{ color: T.primary }}>₹{Number(d.agreed_amount).toLocaleString("en-IN")} · {d.stage}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

export function CampaignDetailsScreen() {
  const [campaigns, setCampaigns] = useState<any[]>([]);
  useEffect(() => { mobileApi("/campaigns/").then((r) => setCampaigns(r.results || [])).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Campaigns</Text>
      {campaigns.map((c) => (
        <View key={c.id} style={styles.card}>
          <Text style={{ fontWeight: "700" }}>{c.name}</Text>
          <Text style={{ color: T.textSecondary }}>{c.brand_name} · Profit: ₹{c.campaign_profit}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

export function ExpenseTrackerScreen() {
  const [vendor, setVendor] = useState("");
  const [amount, setAmount] = useState("");
  const [expenses, setExpenses] = useState<any[]>([]);

  const load = () => mobileApi("/finance/expenses/").then((r) => setExpenses(r.results || [])).catch(() => {});
  useEffect(() => { load(); }, []);

  const pickReceipt = async () => {
    const res = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ["images"], quality: 0.8 });
    if (!res.canceled) {
      Alert.alert("Receipt Selected", "Ready to upload for OCR extraction.");
    }
  };

  const addExpense = async () => {
    if (!vendor || !amount) return;
    await mobileApi("/finance/expenses/", {
      method: "POST",
      body: JSON.stringify({ vendor, amount: Number(amount), category: "other" }),
    });
    setVendor("");
    setAmount("");
    load();
  };

  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Expense Tracker</Text>
      <View style={styles.card}>
        <TextInput style={styles.input} placeholder="Vendor" value={vendor} onChangeText={setVendor} />
        <TextInput style={styles.input} placeholder="Amount (INR)" keyboardType="numeric" value={amount} onChangeText={setAmount} />
        <TouchableOpacity style={styles.btn} onPress={addExpense}><Text style={styles.btnText}>Quick Save Expense</Text></TouchableOpacity>
        <TouchableOpacity style={styles.btnOutline} onPress={pickReceipt}><Text style={{ color: T.text }}>Upload Receipt Photo</Text></TouchableOpacity>
      </View>
      {expenses.map((e) => (
        <View key={e.id} style={styles.card}>
          <Text style={{ fontWeight: "600" }}>{e.vendor}</Text>
          <Text style={{ color: T.textSecondary }}>₹{e.amount} · {e.expense_date}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

export function RevenueProfitScreen() {
  const [pnl, setPnl] = useState<any>(null);
  useEffect(() => { mobileApi("/finance/profit-loss/").then(setPnl).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Revenue &amp; Profit</Text>
      <View style={styles.card}>
        <Text>Accrued Income: ₹{pnl?.accrued_income || 0}</Text>
        <Text>Cash Received: ₹{pnl?.cash_received || 0}</Text>
        <Text>Net Profit: ₹{pnl?.net_accrued_profit || 0}</Text>
      </View>
    </ScrollView>
  );
}

export function InvoicesScreen() {
  const [invoices, setInvoices] = useState<any[]>([]);
  useEffect(() => { mobileApi("/invoices/").then((r) => setInvoices(r.results || [])).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Invoices</Text>
      {invoices.map((i) => (
        <View key={i.id} style={styles.card}>
          <Text style={{ fontWeight: "700" }}>{i.invoice_number} — {i.client_name}</Text>
          <Text style={{ color: T.primary }}>₹{i.total_amount} · {i.status}</Text>
        </View>
      ))}
    </ScrollView>
  );
}

export function TaxCenterScreen() {
  const [tax, setTax] = useState<any>(null);
  useEffect(() => { mobileApi("/tax/estimate/").then(setTax).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>India Tax Center</Text>
      <View style={styles.card}>
        <Text>FY: {tax?.estimate?.financial_year || "2025-26"}</Text>
        <Text>Total Tax Liability: ₹{tax?.estimate?.total_tax_liability || 0}</Text>
        <Text style={{ color: T.textSecondary, marginTop: 6, fontSize: 12 }}>{tax?.estimate?.disclaimer}</Text>
      </View>
    </ScrollView>
  );
}

export function AIAssistantScreen() {
  const [msg, setMsg] = useState("");
  const [reply, setReply] = useState("");
  const ask = async () => {
    if (!msg.trim()) return;
    const res = await mobileApi("/assistant/chat/", { method: "POST", body: JSON.stringify({ message: msg }) });
    setReply(res.reply?.content || "");
    setMsg("");
  };
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>AI Business Assistant</Text>
      <TextInput style={styles.input} placeholder="Ask about earnings, tax, or reels..." value={msg} onChangeText={setMsg} />
      <TouchableOpacity style={styles.btn} onPress={ask}><Text style={styles.btnText}>Ask MusePilot</Text></TouchableOpacity>
      {!!reply && <View style={[styles.card, { marginTop: 12 }]}><Text>{reply}</Text></View>}
    </ScrollView>
  );
}

export function NotificationsScreen() {
  const [items, setItems] = useState<any[]>([]);
  useEffect(() => { mobileApi("/notifications/").then((r) => setItems(r.results || [])).catch(() => {}); }, []);
  return (
    <ScrollView style={styles.screen}>
      <Text style={styles.title}>Notifications</Text>
      {items.length === 0 ? <Text style={styles.subtitle}>No new alerts.</Text> : items.map((n) => (
        <View key={n.id} style={styles.card}><Text style={{ fontWeight: "600" }}>{n.title}</Text><Text>{n.message}</Text></View>
      ))}
    </ScrollView>
  );
}

export function SettingsScreen({ onLogout }: { onLogout: () => void }) {
  const logout = async () => {
    await clearMobileTokens();
    onLogout();
  };
  return (
    <View style={styles.screen}>
      <Text style={styles.title}>User Settings</Text>
      <TouchableOpacity style={[styles.btn, { backgroundColor: T.destructive }]} onPress={logout}>
        <Text style={styles.btnText}>Secure Logout</Text>
      </TouchableOpacity>
    </View>
  );
}
