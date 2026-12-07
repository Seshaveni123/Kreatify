import { useEffect, useState } from "react";
import { Sparkles, Trash2 } from "lucide-react";
import { Badge, Button, Card, Input, Select } from "@/components/ui";
import { apiRequest } from "@/lib/api";

export function CompetitorsPage() {
  const [items, setItems] = useState<any[]>([]);
  const [username, setUsername] = useState("");
  const [industry, setIndustry] = useState("Education");
  const [followers, setFollowers] = useState("85000");

  const load = () => apiRequest("/market/competitors/").then((r) => setItems(r.results || []));
  useEffect(() => { load(); }, []);

  const add = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/market/competitors/", {
      method: "POST",
      body: JSON.stringify({ username, industry, followers_count_observed: Number(followers) }),
    });
    setUsername("");
    load();
  };

  const remove = async (id: string) => {
    await apiRequest(`/market/competitors/${id}/`, { method: "DELETE" });
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Competitor Intelligence</h1>
        <p className="text-sm text-[#806B60]">Track public creator benchmarks. Observed public metrics are separated from estimates.</p>
      </div>
      <Card>
        <form onSubmit={add} className="grid gap-3 sm:grid-cols-4">
          <Input required value={username} onChange={(e) => setUsername(e.target.value)} placeholder="@competitor_handle" />
          <Select value={industry} onChange={(e) => setIndustry(e.target.value)}>
            <option>Education</option><option>Finance</option><option>Beauty</option><option>Tech</option><option>Fashion</option><option>Lifestyle</option>
          </Select>
          <Input type="number" value={followers} onChange={(e) => setFollowers(e.target.value)} placeholder="Observed followers" />
          <Button type="submit">Add Competitor</Button>
        </form>
      </Card>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {items.map((c) => (
          <Card key={c.id} className="space-y-2">
            <div className="flex items-center justify-between">
              <h3 className="font-semibold">@{c.username}</h3>
              <button type="button" onClick={() => remove(c.id)} className="text-[#806B60] hover:text-[#1E1C18]" aria-label="Remove competitor">
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
            <Badge>{c.industry}</Badge>
            <p className="text-sm">Observed Followers: <strong>{c.followers_count_observed.toLocaleString("en-IN")}</strong></p>
            <p className="text-xs text-[#806B60]">Est. Engagement: {c.avg_engagement_estimated}% · {c.posting_frequency_per_week} posts/wk</p>
            <p className="text-[11px] text-[#806B60]">{c.data_notice}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function MarketTrendsPage() {
  const [trends, setTrends] = useState<any[]>([]);
  const [industry, setIndustry] = useState("All");

  useEffect(() => {
    apiRequest(`/market/trends/?industry=${encodeURIComponent(industry)}`).then((r) => setTrends(r.results || []));
  }, [industry]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Market Trend Intelligence</h1>
          <p className="text-sm text-[#806B60]">Rising, seasonal, and declining creator topics across industries.</p>
        </div>
        <Select className="w-44" value={industry} onChange={(e) => setIndustry(e.target.value)}>
          <option>All</option><option>Education</option><option>Finance</option><option>Beauty</option><option>Tech</option><option>Fashion</option><option>Fitness</option><option>Food</option><option>Travel</option><option>Lifestyle</option>
        </Select>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {trends.map((t) => (
          <Card key={t.id} className="space-y-2">
            <div className="flex items-center justify-between">
              <Badge variant={t.direction === "rising" ? "rosewood" : t.direction === "declining" ? "dark" : "taupe"}>
                {t.direction}
              </Badge>
              <span className="text-xs font-medium text-[#806B60]">Relevance: {t.relevance_score}/100</span>
            </div>
            <h3 className="font-semibold">{t.topic}</h3>
            <p className="text-xs text-[#806B60]">{t.summary}</p>
            <p className="text-[11px] text-[#806B60]">Keyword: <code>{t.keyword}</code> · {t.industry}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function RecommendationsPage() {
  const [recs, setRecs] = useState<any[]>([]);
  const [busy, setBusy] = useState(false);

  const load = () => apiRequest("/recommendations/").then((r) => setRecs(r.results || []));
  useEffect(() => { load(); }, []);

  const generate = async () => {
    setBusy(true);
    try {
      await apiRequest("/recommendations/", { method: "POST" });
      await load();
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Explainable AI Recommendations</h1>
          <p className="text-sm text-[#806B60]">Every idea cites your historical performance, competitor signals, and market trends.</p>
        </div>
        <Button onClick={generate} disabled={busy}><Sparkles className="h-4 w-4" /> {busy ? "Generating..." : "Generate New Ideas"}</Button>
      </div>
      <div className="space-y-4">
        {recs.map((r) => (
          <Card key={r.id} className="space-y-2">
            <div className="flex items-center justify-between">
              <Badge variant="rosewood">{r.content_format} · Priority {r.priority_score}</Badge>
              <span className="text-xs text-[#806B60]">{r.target_audience}</span>
            </div>
            <h3 className="text-lg font-semibold">{r.suggested_topic}</h3>
            <p className="text-sm"><strong>Hook:</strong> {r.suggested_hook}</p>
            <p className="text-xs text-[#806B60]"><strong>Trend Evidence:</strong> {r.trend_evidence}</p>
            <p className="text-xs text-[#806B60]"><strong>Historical Evidence:</strong> {r.historical_evidence}</p>
            <p className="text-[11px] text-[#806B60]">{r.disclaimer}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function GeneratorAndPredictorPage() {
  const [topic, setTopic] = useState("");
  const [format, setFormat] = useState("REEL");
  const [tone, setTone] = useState("Conversational & Authoritative");
  const [drafts, setDrafts] = useState<any[]>([]);
  const [predResult, setPredResult] = useState<any>(null);
  const [algo, setAlgo] = useState("xgboost");

  const loadDrafts = () => apiRequest("/generator/").then((r) => setDrafts(r.results || []));
  useEffect(() => { loadDrafts(); }, []);

  const generate = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/generator/", {
      method: "POST",
      body: JSON.stringify({ topic, content_format: format, tone }),
    });
    setTopic("");
    loadDrafts();
  };

  const runPredict = async (captionText: string) => {
    const res = await apiRequest("/predictions/", {
      method: "POST",
      body: JSON.stringify({ caption: captionText, media_type: format, algorithm: algo, duration_seconds: 32 }),
    });
    setPredResult(res);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">AI Content Studio &amp; ML Predictor</h1>
        <p className="text-sm text-[#806B60]">Generate scripts, hooks &amp; captions, then run chronological ML performance prediction.</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="text-base font-semibold mb-3">Generate Script &amp; Caption</h2>
          <form onSubmit={generate} className="space-y-3">
            <Input required value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="Topic (e.g., How Indian creators save tax under 44ADA)" />
            <div className="grid grid-cols-2 gap-3">
              <Select value={format} onChange={(e) => setFormat(e.target.value)}>
                <option value="REEL">Reel Script</option>
                <option value="CAROUSEL">Carousel Outline</option>
                <option value="STORY">Story Sequence</option>
                <option value="CAPTION">Caption &amp; Hashtags</option>
              </Select>
              <Input value={tone} onChange={(e) => setTone(e.target.value)} placeholder="Tone" />
            </div>
            <Button type="submit">Generate Content</Button>
          </form>
        </Card>

        <Card>
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-base font-semibold">ML Performance Prediction</h2>
            <Select className="w-40 h-8 text-xs" value={algo} onChange={(e) => setAlgo(e.target.value)}>
              <option value="xgboost">XGBoost</option>
              <option value="random_forest">Random Forest</option>
            </Select>
          </div>
          {predResult ? (
            <div className="space-y-2 text-sm">
              <Badge variant={predResult.status === "trained" ? "rosewood" : "taupe"}>{predResult.status}</Badge>
              <p>Predicted Views: <strong>{predResult.predicted_views?.toLocaleString("en-IN")}</strong> (Interval: {predResult.prediction_interval?.[0]?.toLocaleString("en-IN")} – {predResult.prediction_interval?.[1]?.toLocaleString("en-IN")})</p>
              <p>Expected Engagement: <strong>{predResult.expected_engagement_rate}%</strong></p>
              {predResult.evaluation?.mae !== null && (
                <p className="text-xs text-[#806B60]">Validation (Time-Split): MAE {predResult.evaluation.mae} · RMSE {predResult.evaluation.rmse} · R² {predResult.evaluation.r2}</p>
              )}
              <p className="text-xs text-[#806B60]">{predResult.limitations}</p>
            </div>
          ) : (
            <p className="text-sm text-[#806B60]">Generate a draft and click "Predict Performance" on any draft below.</p>
          )}
        </Card>
      </div>

      <div className="space-y-4">
        {drafts.map((d) => (
          <Card key={d.id} className="space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Badge variant="rosewood">{d.content_format}</Badge>
                <span className="font-semibold">{d.topic}</span>
              </div>
              <Button variant="outline" size="sm" onClick={() => runPredict(d.caption)}>Predict Performance</Button>
            </div>
            <pre className="whitespace-pre-wrap rounded-xl bg-[#F6F6EA] p-3 text-xs text-[#352C29]">{d.script_body}</pre>
            <p className="text-sm text-[#806B60]">{d.caption}</p>
          </Card>
        ))}
      </div>
    </div>
  );
}

export function CalendarPage() {
  const [items, setItems] = useState<any[]>([]);
  const [title, setTitle] = useState("");
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10));
  const [format, setFormat] = useState("REEL");

  const load = () => apiRequest("/calendar/").then((r) => setItems(r.results || []));
  useEffect(() => { load(); }, []);

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest("/calendar/", {
      method: "POST",
      body: JSON.stringify({ title, scheduled_for: date, content_format: format, status: "idea" }),
    });
    setTitle("");
    load();
  };

  const updateStatus = async (id: string, statusVal: string) => {
    await apiRequest(`/calendar/${id}/`, { method: "PATCH", body: JSON.stringify({ status: statusVal }) });
    load();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Content Calendar</h1>
        <p className="text-sm text-[#806B60]">Plan from Idea → Draft → In Production → Ready → Scheduled → Published.</p>
      </div>
      <Card>
        <form onSubmit={create} className="grid gap-3 sm:grid-cols-4">
          <Input required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Content title..." />
          <Input type="date" required value={date} onChange={(e) => setDate(e.target.value)} />
          <Select value={format} onChange={(e) => setFormat(e.target.value)}>
            <option value="REEL">Reel</option><option value="CAROUSEL">Carousel</option><option value="POST">Post</option><option value="STORY">Story</option>
          </Select>
          <Button type="submit">Schedule Item</Button>
        </form>
      </Card>
      <div className="space-y-3">
        {items.map((item) => (
          <Card key={item.id} className="flex flex-wrap items-center justify-between gap-3 py-3.5">
            <div>
              <span className="text-xs font-medium text-[#806B60]">{item.scheduled_for} · {item.content_format}</span>
              <h3 className="font-semibold">{item.title}</h3>
            </div>
            <Select className="w-40" value={item.status} onChange={(e) => updateStatus(item.id, e.target.value)}>
              <option value="idea">Idea</option>
              <option value="draft">Draft</option>
              <option value="in_production">In Production</option>
              <option value="ready">Ready</option>
              <option value="scheduled">Scheduled</option>
              <option value="published">Published</option>
            </Select>
          </Card>
        ))}
      </div>
    </div>
  );
}
