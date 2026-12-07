import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { RefreshCw, Sparkles, Upload } from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Badge, Button, Card, EmptyState, Input, Select, Skeleton } from "@/components/ui";
import { apiRequest } from "@/lib/api";
import { formatINR } from "@/lib/utils";

export function OverviewPage() {
  const [loading, setLoading] = useState(true);
  const [analytics, setAnalytics] = useState<any>(null);
  const [pnl, setPnl] = useState<any>(null);
  const [tax, setTax] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      apiRequest("/analytics/overview/?days=30"),
      apiRequest("/finance/profit-loss/"),
      apiRequest("/tax/estimate/"),
    ])
      .then(([a, p, t]) => {
        setAnalytics(a);
        setPnl(p);
        setTax(t);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Skeleton className="h-28" /><Skeleton className="h-28" /><Skeleton className="h-28" /><Skeleton className="h-28" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-[#352C29]">Creator Business Overview</h1>
          <p className="text-sm text-[#806B60]">Live workspace metrics across growth, collaborations, and finance.</p>
        </div>
        <div className="flex gap-2">
          <Link to="/dashboard/analytics"><Button variant="outline" size="sm">Sync Social</Button></Link>
          <Link to="/dashboard/invoices"><Button size="sm">Create Invoice</Button></Link>
        </div>
      </div>

      {error && <Card className="bg-[#1E1C18] text-[#F6F6EA] text-sm">{error}</Card>}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <div className="flex items-center justify-between">
            <span className="text-xs text-[#806B60]">Followers</span>
            {analytics?.is_demo_mode && <Badge variant="taupe">Demo</Badge>}
          </div>
          <p className="mt-2 text-2xl font-bold">{(analytics?.summary?.followers || 0).toLocaleString("en-IN")}</p>
        </Card>
        <Card>
          <span className="text-xs text-[#806B60]">30d Total Views</span>
          <p className="mt-2 text-2xl font-bold">{(analytics?.summary?.total_views || 0).toLocaleString("en-IN")}</p>
        </Card>
        <Card>
          <span className="text-xs text-[#806B60]">Accrued Revenue</span>
          <p className="mt-2 text-2xl font-bold text-[#9A6164]">{formatINR(pnl?.accrued_income || 0)}</p>
        </Card>
        <Card>
          <span className="text-xs text-[#806B60]">Net Profit / Est. Tax</span>
          <p className="mt-2 text-2xl font-bold">{formatINR(pnl?.net_accrued_profit || 0)}</p>
          <p className="mt-0.5 text-xs text-[#806B60]">Est. Tax: {formatINR(tax?.estimate?.total_tax_liability || 0)}</p>
        </Card>
      </div>

      {!analytics?.has_account ? (
        <EmptyState
          title="No Instagram account connected yet"
          description="Connect your Instagram Professional account via Meta OAuth or enable the clearly labelled Demo Instagram Account to explore analytics."
          action={<Link to="/dashboard/analytics"><Button>Connect Instagram</Button></Link>}
        />
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <h2 className="text-base font-semibold">Audience Growth Trend</h2>
            <div className="mt-4 h-64">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={analytics.growth_series || []}>
                  <XAxis dataKey="date" hide />
                  <YAxis hide domain={["auto", "auto"]} />
                  <Tooltip />
                  <Area type="monotone" dataKey="followers" stroke="#9A6164" fill="#E2CBC0" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </Card>
          <Card>
            <h2 className="text-base font-semibold">Category Performance (Views)</h2>
            <div className="mt-4 h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics.category_performance || []}>
                  <XAxis dataKey="category" stroke="#806B60" fontSize={12} />
                  <YAxis hide />
                  <Tooltip />
                  <Bar dataKey="views" fill="#9A6164" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}

export function SocialAnalyticsPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [days, setDays] = useState("30");
  const [data, setData] = useState<any>(null);
  const [oauthInfo, setOauthInfo] = useState<any>(null);
  const [connectError, setConnectError] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const load = async (d = days) => {
    setLoading(true);
    try {
      const [ov, oa] = await Promise.all([
        apiRequest(`/analytics/overview/?days=${d}`),
        apiRequest("/social/instagram/oauth-start/"),
      ]);
      setData(ov);
      setOauthInfo(oa);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const code = searchParams.get("code");
    const state = searchParams.get("state");
    if (code && state) {
      setBusy(true);
      apiRequest("/social/accounts/", {
        method: "POST",
        body: JSON.stringify({ mode: "oauth", code, state }),
      })
        .then(() => navigate("/dashboard/analytics", { replace: true }))
        .catch((err: any) => setConnectError(err.message || "OAuth connection failed."))
        .finally(() => {
          setBusy(false);
          load(days);
        });
      return;
    }
    load(days);
  }, [days]);

  const syncNow = async () => {
    if (!data?.account?.id) return;
    setBusy(true);
    try {
      await apiRequest(`/social/accounts/${data.account.id}/sync/`, { method: "POST" });
      await load(days);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Social Media Analytics</h1>
          <p className="text-sm text-[#806B60]">Official Meta Graph API integration for Instagram Professional accounts.</p>
        </div>
        <div className="flex items-center gap-2">
          <Select className="w-36" value={days} onChange={(e) => setDays(e.target.value)} aria-label="Date Filter">
            <option value="7">Last 7 days</option>
            <option value="30">Last 30 days</option>
            <option value="90">Last 90 days</option>
            <option value="180">6 months</option>
            <option value="365">1 year</option>
          </Select>
          {data?.account && (
            <Button variant="outline" size="sm" onClick={syncNow} disabled={busy}>
              <RefreshCw className="h-4 w-4" /> Sync
            </Button>
          )}
        </div>
      </div>

      {!data?.has_account && !loading && (
        <Card className="space-y-5">
          <div>
            <h2 className="text-lg font-semibold">Connect Public Business / Creator Instagram Account</h2>
            <p className="mt-1 text-sm text-[#806B60]">
              Connect directly via Meta&apos;s official OAuth to sync your posts, reels, views, and engagement.
              For your security, MusePilot never asks for or stores your Instagram password.
            </p>
          </div>

          {connectError && (
            <div className="rounded-xl bg-[#1E1C18] px-3.5 py-2.5 text-xs text-[#F6F6EA]">{connectError}</div>
          )}

          {oauthInfo?.configured ? (
            <div className="flex flex-wrap items-center gap-3">
              <a href={oauthInfo.authorization_url}>
                <Button disabled={busy}>{busy ? "Connecting..." : "Connect Instagram via Meta OAuth"}</Button>
              </a>
            </div>
          ) : (
            <div className="rounded-xl border border-[#8A7161]/25 bg-[#F6F6EA] p-4 text-sm text-[#352C29]">
              <p className="font-semibold">Meta OAuth Setup Required in <code>.env</code>:</p>
              <ol className="mt-2 list-decimal space-y-1 pl-5 text-xs text-[#806B60]">
                <li>Create an app at <strong>developers.facebook.com</strong> with <strong>Instagram API with Facebook Login</strong>.</li>
                <li>Add <code>http://localhost:5173/dashboard/analytics/callback</code> as a Valid OAuth Redirect URI.</li>
                <li>Set <code>META_APP_ID</code>, <code>META_APP_SECRET</code>, and <code>META_REDIRECT_URI</code> in <code>.env</code> and restart the backend.</li>
                <li>Ensure your Instagram account is a <strong>Public Business or Creator</strong> account linked to a Facebook Page.</li>
              </ol>
            </div>
          )}
        </Card>
      )}

      {loading ? (
        <Skeleton className="h-72" />
      ) : data?.has_account ? (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            <Card><p className="text-xs text-[#806B60]">Followers</p><p className="mt-1 text-xl font-bold">{data.summary.followers.toLocaleString("en-IN")}</p></Card>
            <Card><p className="text-xs text-[#806B60]">Total Views</p><p className="mt-1 text-xl font-bold">{data.summary.total_views.toLocaleString("en-IN")}</p></Card>
            <Card><p className="text-xs text-[#806B60]">Total Reach</p><p className="mt-1 text-xl font-bold">{data.summary.total_reach.toLocaleString("en-IN")}</p></Card>
            <Card><p className="text-xs text-[#806B60]">Saves + Shares</p><p className="mt-1 text-xl font-bold">{(data.summary.total_saves + data.summary.total_shares).toLocaleString("en-IN")}</p></Card>
            <Card><p className="text-xs text-[#806B60]">Avg Engagement</p><p className="mt-1 text-xl font-bold text-[#9A6164]">{data.summary.avg_engagement_rate}%</p></Card>
          </div>

          <Card>
            <h2 className="text-base font-semibold">Top Performing Posts</h2>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-[#8A7161]/20 text-xs text-[#806B60]">
                  <tr>
                    <th className="py-2 pr-4">Format</th>
                    <th className="py-2 pr-4">Caption</th>
                    <th className="py-2 pr-4">Category</th>
                    <th className="py-2 pr-4">Views</th>
                    <th className="py-2 pr-4">Saves</th>
                    <th className="py-2">Eng. Rate</th>
                  </tr>
                </thead>
                <tbody>
                  {(data.top_posts || []).map((p: any) => (
                    <tr key={p.id} className="border-b border-[#8A7161]/10">
                      <td className="py-2.5 pr-4"><Badge>{p.media_type}</Badge></td>
                      <td className="py-2.5 pr-4 max-w-xs truncate">{p.caption}</td>
                      <td className="py-2.5 pr-4">{p.category}</td>
                      <td className="py-2.5 pr-4 font-medium">{p.views.toLocaleString("en-IN")}</td>
                      <td className="py-2.5 pr-4">{p.saves.toLocaleString("en-IN")}</td>
                      <td className="py-2.5 font-semibold text-[#9A6164]">{p.engagement_rate}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      ) : null}
    </div>
  );
}

export function ContentIntelligencePage() {
  const [data, setData] = useState<any>(null);
  const [caption, setCaption] = useState("");
  const [category, setCategory] = useState("Education");
  const [views, setViews] = useState("45000");
  const [duration, setDuration] = useState("30");

  const load = () => apiRequest("/content-intelligence/").then(setData);
  useEffect(() => {
    load();
  }, []);

  const addManual = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/content-intelligence/", {
      method: "POST",
      body: JSON.stringify({
        caption,
        category,
        views: Number(views),
        reach: Math.round(Number(views) * 0.85),
        likes: Math.round(Number(views) * 0.06),
        saves: Math.round(Number(views) * 0.015),
        duration_seconds: Number(duration),
      }),
    });
    setCaption("");
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Content Intelligence</h1>
        <p className="text-sm text-[#806B60]">High/low performer detection, reel duration sweet spots, hashtags &amp; content gaps.</p>
      </div>

      <Card>
        <h2 className="text-sm font-semibold mb-3 flex items-center gap-2"><Upload className="h-4 w-4 text-[#9A6164]" /> Log Custom Video / Content Export</h2>
        <form onSubmit={addManual} className="grid gap-3 sm:grid-cols-5">
          <Input className="sm:col-span-2" required value={caption} onChange={(e) => setCaption(e.target.value)} placeholder="Video title or caption..." />
          <Select value={category} onChange={(e) => setCategory(e.target.value)}>
            <option>Education</option><option>Finance</option><option>Beauty</option><option>Tech</option><option>Lifestyle</option>
          </Select>
          <Input type="number" value={views} onChange={(e) => setViews(e.target.value)} placeholder="Views" />
          <Button type="submit">Add &amp; Analyze</Button>
        </form>
      </Card>

      {data && (
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <h2 className="text-base font-semibold">Reel Duration Sweet Spot</h2>
            <div className="mt-4 space-y-2">
              {(data.duration_buckets || []).map((b: any) => (
                <div key={b.bucket} className="flex items-center justify-between rounded-xl bg-[#F6F6EA] px-4 py-2.5 text-sm">
                  <span>{b.bucket} ({b.count} reels)</span>
                  <strong>{b.avg_views.toLocaleString("en-IN")} avg views</strong>
                </div>
              ))}
            </div>
          </Card>

          <Card>
            <h2 className="text-base font-semibold">Detected Content Gaps</h2>
            <div className="mt-4 space-y-2">
              {(data.content_gaps || []).length === 0 ? (
                <p className="text-sm text-[#806B60]">Add or sync more posts across categories to surface content gaps.</p>
              ) : (
                data.content_gaps.map((g: any) => (
                  <div key={g.category} className="rounded-xl bg-[#F6F6EA] p-3 text-sm">
                    <div className="font-semibold text-[#9A6164]">{g.category}</div>
                    <p className="text-xs text-[#806B60] mt-0.5">{g.recommendation}</p>
                  </div>
                ))
              )}
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
