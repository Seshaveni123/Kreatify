import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { AnimatePresence, motion, useMotionValueEvent, useReducedMotion, useScroll } from "framer-motion";
import {
  ArrowRight,
  BarChart3,
  Bot,
  Briefcase,
  Calculator,
  FileSpreadsheet,
  LineChart as LineChartIcon,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Users,
} from "lucide-react";
import { LandingNavbar } from "@/components/landing/LandingNavbar";
import { Card } from "@/components/ui";
import { MotionButton } from "@/components/ui/MotionButton";

const CAPABILITIES = [
  {
    icon: BarChart3,
    title: "Creator Intelligence",
    desc: "Sync your official Instagram Professional account via Meta OAuth to monitor every reel, post, and carousel in one clean dashboard. Understand exactly why certain posts take off while others stall, and turn audience signals into a repeatable weekly growth system.",
    outcome: "Turn raw Instagram metrics into repeatable content wins every week.",
    bullets: [
      "Track views, reach, saves, shares, comments, and engagement rate across 7d to 1y filters",
      "Automatically detect high-performing formats and your optimal reel duration sweet spot",
      "Spot content gaps where audience engagement outpaces your current posting frequency",
      "Compare monthly growth velocity and category performance side by side",
      "Analyze caption hooks and hashtag performance across your top-performing reels",
      "Upload custom video exports to benchmark offline drafts against historical winners",
    ],
    to: "/dashboard/analytics",
  },
  {
    icon: Sparkles,
    title: "AI Content Prediction",
    desc: "Test your reel scripts, captions, hashtags, and video duration before you hit publish using chronological machine learning models trained on your own workspace history. Get grounded performance ranges without inflated promises.",
    outcome: "Publish with realistic expectations instead of guessing what will perform.",
    bullets: [
      "XGBoost & Random Forest models with strict chronological train/test splits (no data leakage)",
      "Honest MAE, RMSE, and R² accuracy metrics alongside expected view intervals",
      "Clear experimental flagging whenever historical post count is below 6",
      "Predict expected engagement rate and relative performance vs. your baseline",
      "Evaluate TF-IDF caption signals, posting hour, and video length before filming",
      "Log every prediction run to track model accuracy over time",
    ],
    to: "/dashboard/generator",
  },
  {
    icon: TrendingUp,
    title: "Market Trend Discovery",
    desc: "Stay ahead of fast-moving creator niches with curated industry trend signals, seasonal momentum, and search-interest tracking tailored to your audience. Spot emerging conversations early so your content lands while interest is climbing.",
    outcome: "Catch rising topics early and turn them into timely, high-save content.",
    bullets: [
      "Filter rising, seasonal, and declining topics across 9+ creator industries",
      "Relevance scoring tailored to your active workspace niche",
      "Turn trending keywords directly into AI-recommended reel concepts and hooks",
      "Avoid declining formats before your reach drops",
      "Compare search-interest velocity across Education, Finance, Beauty, Tech, and Lifestyle",
      "Switch or plug in external trend adapters without changing your workflow",
    ],
    to: "/dashboard/trends",
  },
  {
    icon: Users,
    title: "Competitor Intelligence",
    desc: "Benchmark your posting cadence, content categories, and public brand partnerships against peer creators in your industry without relying on guesswork. Spot whitespace opportunities where your voice can stand out.",
    outcome: "See where competitors are active and uncover untapped topic opportunities.",
    bullets: [
      "Compare weekly posting frequency and observed follower scale across peer accounts",
      "Track public brand collaborations and overlapping content categories",
      "Clear separation between observed public profile data and estimated metrics",
      "Feed competitor topic signals directly into your AI content recommendations",
      "Identify underserved content angles with high audience demand",
      "Maintain a clean, policy-compliant watchlist of benchmark creators",
    ],
    to: "/dashboard/competitors",
  },
  {
    icon: Briefcase,
    title: "Brand Collaboration CRM",
    desc: "Replace scattered DMs, email threads, and messy spreadsheets with a structured deal pipeline built specifically for creators and talent agencies. Manage every brand relationship from first outreach to final payout.",
    outcome: "Never lose track of a brand lead, deliverable deadline, or pending payout.",
    bullets: [
      "Move deals smoothly from New Lead and Proposal Sent to Confirmed and Paid",
      "Store brand contacts, GSTIN details, agreed fees, and contract summaries",
      "Manage deliverables, revision counts, and due dates per campaign",
      "Search and filter active collaborations by stage or payment status",
      "Track expected vs. agreed deal values across multiple currencies",
      "Keep agency managers, talent, and finance aligned in one shared workspace",
    ],
    to: "/dashboard/brands",
  },
  {
    icon: LineChartIcon,
    title: "Campaign Profitability",
    desc: "Know which brand partnerships actually make money after accounting for video editors, shoots, travel, props, and gear—not just top-line deal size. Measure true campaign ROI across both creative reach and net margin.",
    outcome: "Price future brand sponsorships based on true net margin, not vanity revenue.",
    bullets: [
      "Automatic Campaign Profit = Campaign Revenue − Linked Production Expenses",
      "Live profit margin percentage per campaign and per brand partner",
      "Separate accounting profit from actual cash received in your bank",
      "Spot your highest-margin brands and lowest-margin campaigns instantly",
      "Compare sponsored reel views and reach against campaign goals",
      "Track average production cost per deliverable to negotiate smarter retainers",
    ],
    to: "/dashboard/campaigns",
  },
  {
    icon: FileSpreadsheet,
    title: "Financial Management",
    desc: "Run a complete creator accounting ledger with receipt OCR scanning, single-source invoice reconciliation, and multi-format exports for your accountant. Keep every rupee organized across brand deals, affiliates, and platform payouts.",
    outcome: "Close every month with clean books and zero double-counted income.",
    bullets: [
      "Upload JPG/PNG/PDF receipts for OCR extraction and SHA-256 duplicate detection",
      "Generate Rosewood-themed GST PDF invoices and record partial or full payments",
      "Separate accrued income, cash received, receivables, and unpaid liabilities",
      "Export clean CSV, Excel (.xlsx), and PDF financial reports in one click",
      "Track recurring software, studio, and equipment expenses by category",
      "Maintain an immutable audit trail for every financial entry and payment",
    ],
    to: "/dashboard/profit-loss",
  },
  {
    icon: Calculator,
    title: "India Tax Intelligence",
    desc: "Plan ahead with a deterministic, versioned Indian tax estimation engine built specifically for Indian creators, freelancers, and agencies. Eliminate year-end tax surprises with transparent slab and deduction breakdowns.",
    outcome: "Know your estimated annual tax, TDS credits, and net GST payable year-round.",
    bullets: [
      "Compare FY 2024-25 & 2025-26 Old vs. New (115BAC) tax regimes with 87A rebates",
      "Section 44ADA 50% presumptive taxation vs. actual deductible business expenses",
      "Track Section 194J TDS credits separately from tax expenses",
      "Calculate GST collected minus eligible Input Tax Credit with clear review flags",
      "Account for 4% Health & Education Cess, surcharges, and advance tax paid",
      "Flag turnover thresholds requiring Chartered Accountant or GST audit review",
    ],
    to: "/dashboard/tax",
  },
  {
    icon: Bot,
    title: "AI Creator Assistant",
    desc: "Ask plain-English questions about your business and get answers grounded strictly in your workspace database and cited creator tax & pricing guides. Every number comes from deterministic backend queries, never guesses.",
    outcome: "Get instant, trustworthy financial and content answers in seconds.",
    bullets: [
      "Deterministic SQL queries for earnings, pending invoices, expenses, and best reels",
      "Cited RAG knowledge for Section 44ADA, 194J TDS, GST thresholds, and pricing",
      "Strict workspace isolation—never accesses another creator's private records",
      "Built-in prompt-injection protection and zero hallucinated financial figures",
      "Identify your most profitable brand campaign and pending receivables instantly",
      "Persist full conversation history inside your secure creator workspace",
    ],
    to: "/dashboard/assistant",
  },
];

const FAQS = [
  {
    num: "01",
    tag: "INSTAGRAM & API",
    q: "INSTAGRAM INTEGRATION",
    summary: "Official Meta Graph API OAuth with a clearly labelled Demo Mode for evaluation.",
    points: [
      { label: "Meta Official OAuth", detail: "Connects Instagram Professional accounts securely using authorized permissions." },
      { label: "Reel & Post Metrics", detail: "Syncs views, reach, saves, shares, comments, and engagement rate." },
      { label: "Demo Mode Fallback", detail: "Clearly labelled demo account lets you test every chart without live API keys." },
    ],
  },
  {
    num: "02",
    tag: "SECURITY & PRIVACY",
    q: "DATA & WORKSPACE SECURITY",
    summary: "Strict multi-tenant isolation, encrypted tokens, and role-based access control.",
    points: [
      { label: "Workspace Isolation", detail: "Every query and mutation is strictly scoped to your authenticated workspace." },
      { label: "Auth & 2FA Protection", detail: "Argon2 hashing, rotating JWT refresh tokens, brute-force lockout, and TOTP 2FA." },
      { label: "Encrypted Credentials", detail: "OAuth and MFA secrets are encrypted at rest using Fernet field encryption." },
    ],
  },
  {
    num: "03",
    tag: "AI & ML ENGINE",
    q: "CONTENT PREDICTION",
    summary: "Honest chronological machine learning without fabricated virality guarantees.",
    points: [
      { label: "Time-Split Validation", detail: "XGBoost and Random Forest models split history chronologically to prevent leakage." },
      { label: "Transparent Accuracy", detail: "Reports real MAE, RMSE, and R² metrics alongside expected view intervals." },
      { label: "Experimental Guardrail", detail: "Marks predictions experimental whenever workspace history has fewer than 6 posts." },
    ],
  },
  {
    num: "04",
    tag: "FINANCE & TAX",
    q: "INDIA TAX & INVOICING",
    summary: "Deterministic FY 2024-25 & 2025-26 tax engine with GST and TDS reconciliation.",
    points: [
      { label: "Deterministic Math", detail: "All tax slabs, 87A rebates, and 4% cess use versioned Python rules—never an LLM." },
      { label: "Section 44ADA & 194J", detail: "Supports 50% presumptive deduction, Old vs. New regime, and TDS credits." },
      { label: "Zero Double-Counting", detail: "Invoice payments update existing accrued revenue records transactionally." },
    ],
  },
  {
    num: "05",
    tag: "WEB & MOBILE",
    q: "MOBILE AVAILABILITY",
    summary: "Native React Native (Expo) mobile app connected to the same Django REST API.",
    points: [
      { label: "Shared API Contracts", detail: "Uses the same /api/v1 endpoints and JWT authentication as the web app." },
      { label: "Receipt Camera Upload", detail: "Snap or upload receipts on the go for OCR extraction and expense logging." },
      { label: "Secure Token Storage", detail: "Stores auth tokens in expo-secure-store with quick AI assistant access." },
    ],
  },
];

export function LandingPage() {
  const shouldReduceMotion = useReducedMotion();
  const [openFaq, setOpenFaq] = useState<number | null>(0);
  const [showAllFeatures, setShowAllFeatures] = useState(false);
  const [activeFeatureIdx, setActiveFeatureIdx] = useState(0);
  const [featureDir, setFeatureDir] = useState(1);
  const prevIdxRef = useRef(0);
  const featuresRef = useRef<HTMLElement | null>(null);
  const { scrollYProgress } = useScroll({
    target: featuresRef,
    offset: ["start start", "end end"],
  });
  useMotionValueEvent(scrollYProgress, "change", (latest) => {
    const idx = Math.min(CAPABILITIES.length - 1, Math.max(0, Math.floor(latest * CAPABILITIES.length)));
    if (idx !== prevIdxRef.current) {
      setFeatureDir(idx > prevIdxRef.current ? 1 : -1);
      prevIdxRef.current = idx;
      setActiveFeatureIdx(idx);
    }
  });

  const fadeProps = shouldReduceMotion
    ? {}
    : {
        initial: { opacity: 0, y: 18 },
        whileInView: { opacity: 1, y: 0 },
        viewport: { once: true, amount: 0.2 },
        transition: { duration: 0.45 },
      };

  return (
    <div className="relative min-h-screen bg-white text-[#352C29]">
      <LandingNavbar />

      {/* Section 2: Full-Viewport Hero with Ambient Creator Platform Video Background */}
      <section className="relative flex min-h-screen w-full items-stretch overflow-hidden pt-20 pb-10">
        <video
          autoPlay
          loop
          muted
          playsInline
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 h-full w-full object-cover"
          src="/hero-creator.mp4"
        />
        <div className="pointer-events-none absolute inset-0 bg-[#F6F6EA]/50" />

        <div className="relative z-10 grid w-full items-stretch gap-10 px-[5%] py-6 lg:grid-cols-12">
          <motion.div
            className="flex flex-col justify-between py-4 lg:col-span-6"
            {...fadeProps}
          >
            <h1 className="pt-2 text-4xl font-bold tracking-tight text-[#352C29] sm:text-5xl lg:text-[3.75rem] lg:leading-[1.08]">
              Your Entire Creator Business. One Intelligent Platform.
            </h1>
            <div className="mt-12 flex flex-wrap items-center gap-4 pb-2">
              <Link to="/signup">
                <MotionButton label="Get Started" variant="primary" />
              </Link>
              <a href="#features">
                <MotionButton label="Explore Platform" variant="secondary" />
              </a>
            </div>
          </motion.div>

          <motion.div
            className="flex items-center justify-end lg:col-span-6"
            {...fadeProps}
          >
            <div className="relative flex h-[440px] w-full max-w-2xl items-center justify-center sm:h-[500px]">
              <div className="pointer-events-none absolute inset-6 rounded-full bg-[#F6F6EA]/75 blur-2xl" />
              <img
                src="/hero-creator-3d-v2.jpg"
                alt="3D illustration of creator facing left with connected social media accounts on MusePilot"
                style={{
                  maskImage: "radial-gradient(closest-side, black 35%, transparent 92%)",
                  WebkitMaskImage: "radial-gradient(closest-side, black 35%, transparent 92%)",
                }}
                className="relative z-10 h-full w-full scale-125 object-contain mix-blend-multiply"
              />
            </div>
          </motion.div>
        </div>
      </section>

      {/* Section 3: Full-Page Standing 3D Content Creator + Concise Value Copy on Pure White */}
      <section id="product" className="flex min-h-screen w-full items-center border-y border-[#8A7161]/15 bg-white py-20">
        <div className="w-full px-[5%]">
          <div className="grid items-stretch gap-10 lg:grid-cols-12">
            <motion.div className="flex items-center justify-start lg:col-span-5" {...fadeProps}>
              <img
                src="/product-creator-reels-v2.jpg"
                alt="3D creator standing and scrolling trending reels on a sleek smartphone"
                className="h-[500px] w-full max-w-lg object-contain mix-blend-multiply sm:h-[600px]"
              />
            </motion.div>

            <motion.div className="flex flex-col justify-between py-6 lg:col-span-7" {...fadeProps}>
              <div className="space-y-6">
                <h2 className="font-cavolini text-4xl font-normal tracking-tight text-[#9A6164] sm:text-5xl lg:text-[3.75rem] lg:leading-[1.12]">
                  Turn Trending Content Into a Connected Creator Business
                </h2>
                <p className="max-w-2xl text-lg font-semibold leading-relaxed text-[#352C29]/80 sm:text-xl lg:text-[1.3rem]">
                  Discover rising trends before they peak and see which content drives real audience growth.
                  MusePilot connects your social analytics, brand collaborations, and earnings in one calm workspace.
                  Built for Instagram creators, independent freelancers, and talent agencies ready to scale smarter.
                </p>
              </div>

              <div className="mt-12 flex flex-wrap items-center gap-4">
                <Link to="/signup">
                  <MotionButton label="Start Workspace" variant="primary" />
                </Link>
                <a href="#features">
                  <MotionButton label="Explore Features" variant="secondary" />
                </a>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Section 3.5: Full-Page Brand Collaboration Section */}
      <section
        id="brand-collaboration"
        className="relative flex min-h-screen w-full items-center overflow-hidden border-b border-[#8A7161]/15 bg-white py-20"
      >
        <video
          autoPlay
          loop
          muted
          playsInline
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 h-full w-full object-cover"
          src="/brand-collab-bg.mp4"
        />
        <div className="pointer-events-none absolute inset-0 bg-white/45" />

        <div className="relative z-10 w-full px-[5%]">
          <div className="grid items-stretch gap-10 lg:grid-cols-12">
            <motion.div className="flex flex-col justify-between py-6 lg:col-span-6" {...fadeProps}>
              <div className="space-y-6">
                <h2 className="font-cavolini text-4xl font-normal tracking-tight text-[#9A6164] sm:text-5xl lg:text-[3.75rem] lg:leading-[1.12]">
                  Collaborate With Brands. Celebrate Every Milestone.
                </h2>
                <p className="max-w-2xl text-lg font-semibold leading-relaxed text-[#352C29]/80 sm:text-xl lg:text-[1.3rem]">
                  Organize every brand pitch, signed contract, deliverable deadline, and payout in one structured CRM.
                  Connect sponsored campaigns directly to your expenses and real-time performance to see exact profit margins.
                  Built for creators and talent agencies turning brand partnerships into predictable growth.
                </p>
              </div>

              <div className="mt-12 flex flex-wrap items-center gap-4">
                <Link to="/signup">
                  <MotionButton label="Manage Brand Deals" variant="primary" />
                </Link>
                <a href="#creator-finance">
                  <MotionButton label="See Campaign Demo" variant="secondary" />
                </a>
              </div>
            </motion.div>

            <motion.div className="flex items-center justify-end lg:col-span-6" {...fadeProps}>
              <div className="relative flex h-[480px] w-full max-w-2xl items-center justify-center sm:h-[560px]">
                <img
                  src="/brand-collab-woman-3d.jpg"
                  alt="3D illustration of woman creator collaborating with multiple brands"
                  style={{
                    maskImage: "radial-gradient(closest-side, black 48%, transparent 96%)",
                    WebkitMaskImage: "radial-gradient(closest-side, black 48%, transparent 96%)",
                  }}
                  className="h-full w-full scale-115 object-contain mix-blend-multiply"
                />
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Section 3.8: Full-Page Campaign Profitability, Financial Management & India Tax Intelligence */}
      <section
        id="creator-finance"
        className="flex min-h-screen w-full items-center border-b border-[#8A7161]/15 bg-white py-20"
      >
        <div className="w-full px-[5%]">
          <div className="grid items-stretch gap-10 lg:grid-cols-12">
            <motion.div className="flex items-center justify-start lg:col-span-6" {...fadeProps}>
              <div className="relative flex h-[480px] w-full max-w-2xl items-center justify-center sm:h-[560px]">
                <img
                  src="/finance-manager-creator-3d.jpg"
                  alt="3D illustration of a finance manager explaining campaign profit and India tax insights to a creator"
                  style={{
                    maskImage: "radial-gradient(closest-side, black 50%, transparent 98%)",
                    WebkitMaskImage: "radial-gradient(closest-side, black 50%, transparent 98%)",
                  }}
                  className="h-full w-full scale-110 object-contain mix-blend-multiply"
                />
              </div>
            </motion.div>

            <motion.div className="flex flex-col justify-between py-6 lg:col-span-6" {...fadeProps}>
              <div className="space-y-6">
                <h2 className="font-cavolini text-4xl font-normal tracking-tight text-[#9A6164] sm:text-5xl lg:text-[3.75rem] lg:leading-[1.12]">
                  Campaign Profit, Creator Finance &amp; India Tax — Powered by AI
                </h2>
                <p className="max-w-2xl text-lg font-semibold leading-relaxed text-[#352C29]/80 sm:text-xl lg:text-[1.3rem]">
                  Let MusePilot&apos;s AI business assistant and deterministic financial engine track every rupee from brand deal to bank payout.
                  Automatically link production expenses, generate GST invoices, reconcile TDS credits, and estimate Section 44ADA or Old vs. New regime taxes.
                  Built so creators and agencies always know their true campaign profitability without spreadsheet guesswork.
                </p>
              </div>

              <div className="mt-12 flex flex-wrap items-center gap-4">
                <Link to="/signup">
                  <MotionButton label="Explore Finance & Tax" variant="primary" />
                </Link>
                <a href="#features">
                  <MotionButton label="Try AI Assistant" variant="secondary" />
                </a>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Section 4: Sticky Pinned Feature Showcase (Single Card with Bidirectional Slide) */}
      <section
        id="features"
        ref={featuresRef}
        className="font-jakarta relative w-full bg-white lg:h-[900vh]"
      >
        <div className="sticky top-0 flex h-screen w-full flex-col justify-between overflow-hidden px-[5%] pt-16 pb-7">
          {/* Ambient Social Media Logos Background Video */}
          <video
            autoPlay
            loop
            muted
            playsInline
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 z-0 h-full w-full object-cover opacity-35"
            src="/hero-creator.mp4"
          />

          {/* Background Watermark Heading */}
          <div className="pointer-events-none absolute inset-0 z-0 flex items-center justify-center px-[5%] text-center select-none">
            <h2 className="font-syne text-5xl font-extrabold leading-[1.02] tracking-tight text-[#9A6164]/12 sm:text-7xl lg:text-[6.25rem]">
              Everything Your Creator Business Needs
            </h2>
          </div>

          <div className="relative z-10 my-2 flex w-full flex-1 items-center justify-center">
            {/* Previous Card Peek (Far Left Corner with Wider Gap) */}
            {activeFeatureIdx > 0 && (
              <motion.div
                key={`prev-${CAPABILITIES[activeFeatureIdx - 1].title}`}
                initial={{ opacity: 0, x: -50 }}
                animate={{ opacity: 0.65, x: 0 }}
                transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
                onClick={() => setActiveFeatureIdx((i) => Math.max(0, i - 1))}
                className="absolute -left-[11%] top-1/2 z-10 hidden w-[220px] -translate-x-10 -translate-y-1/2 cursor-pointer select-none xl:block"
              >
                <Card className="h-[320px] overflow-hidden rounded-3xl border border-[#8A7161]/25 bg-[#FAF9F2]/90 p-5 shadow-sm">
                  <h3 className="font-editorial text-lg font-bold text-[#9A6164]">
                    {CAPABILITIES[activeFeatureIdx - 1].title}
                  </h3>
                  <p className="mt-2 line-clamp-5 text-xs leading-relaxed text-[#806B60]">
                    {CAPABILITIES[activeFeatureIdx - 1].desc}
                  </p>
                </Card>
              </motion.div>
            )}

            {/* Active Center Card (Always Dead-Center with Clear Gap from Side Cards) */}
            <div className="relative z-20 flex w-full max-w-4xl justify-center">
              <AnimatePresence mode="popLayout" custom={featureDir}>
                {(() => {
                  const cap = CAPABILITIES[activeFeatureIdx];
                  return (
                    <motion.div
                      key={cap.title}
                      custom={featureDir}
                      variants={{
                        enter: (dir: number) => (shouldReduceMotion ? {} : { opacity: 0, x: dir > 0 ? 100 : -100 }),
                        center: { opacity: 1, x: 0 },
                        exit: (dir: number) => (shouldReduceMotion ? {} : { opacity: 0, x: dir > 0 ? -100 : 100 }),
                      }}
                      initial="enter"
                      animate="center"
                      exit="exit"
                      transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
                      className="w-full"
                    >
                      <Link to={cap.to} className="block">
                        <Card className="flex min-h-[450px] w-full flex-col justify-between rounded-3xl border border-[#8A7161]/25 bg-[#FAF9F2]/95 p-8 shadow-md backdrop-blur-xs transition-transform duration-500 hover:-translate-y-1 sm:min-h-[480px] sm:p-12">
                          <div>
                            <h3 className="font-editorial text-3xl font-bold tracking-tight text-[#9A6164] sm:text-5xl">
                              {cap.title}
                            </h3>
                            <p className="mt-4 max-w-4xl text-base font-medium leading-relaxed text-[#352C29]/90 sm:text-lg">
                              {cap.desc}
                            </p>
                            <ul className="mt-6 grid gap-3.5 border-t border-[#8A7161]/15 pt-5 text-sm leading-relaxed text-[#806B60] sm:grid-cols-2">
                              {cap.bullets.map((b) => (
                                <li key={b} className="flex items-start gap-2.5">
                                  <span className="mt-2 h-2 w-2 shrink-0 rounded-full bg-[#9A6164]" />
                                  <span>{b}</span>
                                </li>
                              ))}
                            </ul>
                          </div>
                          <div className="mt-6 rounded-2xl border border-[#8A7161]/20 bg-[#F6F6EA] px-5 py-3.5 text-sm font-semibold text-[#352C29]">
                            <span className="text-[#9A6164]">Creator Impact: </span>
                            {cap.outcome}
                          </div>
                        </Card>
                      </Link>
                    </motion.div>
                  );
                })()}
              </AnimatePresence>
            </div>

            {/* Next Card Peek (Far Right Corner with Wider Gap) */}
            {activeFeatureIdx < CAPABILITIES.length - 1 && (
              <motion.div
                key={`next-${CAPABILITIES[activeFeatureIdx + 1].title}`}
                initial={{ opacity: 0, x: 50 }}
                animate={{ opacity: 0.65, x: 0 }}
                transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
                onClick={() => setActiveFeatureIdx((i) => Math.min(CAPABILITIES.length - 1, i + 1))}
                className="absolute -right-[11%] top-1/2 z-10 hidden w-[220px] translate-x-10 -translate-y-1/2 cursor-pointer select-none xl:block"
              >
                <Card className="h-[320px] overflow-hidden rounded-3xl border border-[#8A7161]/25 bg-[#FAF9F2]/90 p-5 shadow-sm">
                  <h3 className="font-editorial text-lg font-bold text-[#9A6164]">
                    {CAPABILITIES[activeFeatureIdx + 1].title}
                  </h3>
                  <p className="mt-2 line-clamp-5 text-xs leading-relaxed text-[#806B60]">
                    {CAPABILITIES[activeFeatureIdx + 1].desc}
                  </p>
                </Card>
              </motion.div>
            )}
          </div>

          <div className="relative z-10 flex justify-center pt-1">
            <button
              type="button"
              onClick={() => setShowAllFeatures((prev) => !prev)}
              className="border-0 bg-transparent p-0"
            >
              <MotionButton
                label={showAllFeatures ? "Hide Full Grid" : "More Features"}
                variant="primary"
              />
            </button>
          </div>
        </div>

        {showAllFeatures && (
          <div className="relative z-20 grid gap-6 bg-white px-[5%] pb-16 sm:grid-cols-2 lg:grid-cols-3">
            {CAPABILITIES.map((cap) => (
              <Link key={cap.title} to={cap.to} className="block">
                <Card className="h-full bg-[#FAF9F2] p-7 transition-transform hover:-translate-y-0.5">
                  <h3 className="font-editorial text-xl font-bold text-[#9A6164]">{cap.title}</h3>
                  <p className="mt-2 text-sm font-medium leading-relaxed text-[#806B60]">{cap.desc}</p>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </section>

      {/* Section 5: Editorial Numbered FAQ Accordion Inside Rounded Box */}
      <section id="faq" className="w-full border-t border-[#8A7161]/20 bg-[#F6F6EA] py-16">
        <div className="px-[5%]">
          <h2 className="font-syne mb-8 text-3xl font-extrabold tracking-tight text-[#9A6164] sm:text-4xl">
            Frequently Asked Questions
          </h2>

          <div className="overflow-hidden rounded-3xl border border-[#8A7161]/25 bg-[#FAF9F2] shadow-sm divide-y divide-[#8A7161]/20">
            {FAQS.map((item, idx) => {
              const isOpen = openFaq === idx;
              return (
                <div
                  key={item.q}
                  onMouseEnter={() => setOpenFaq(idx)}
                  className={`relative transition-colors duration-300 ${
                    isOpen ? "bg-[#F6F6EA]/70 border-l-4 border-l-[#9A6164]" : "bg-[#FAF9F2] hover:bg-[#F6F6EA]/40"
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => setOpenFaq(isOpen ? null : idx)}
                    className="flex w-full cursor-pointer items-center justify-between px-6 py-5 text-left sm:px-8"
                  >
                    <div className="flex items-baseline gap-5">
                      <span className="font-mono text-xs font-medium text-[#806B60]">{item.num}</span>
                      <span
                        className={`font-jakarta text-base font-bold tracking-wide transition-colors sm:text-lg ${
                          isOpen ? "text-[#352C29]" : "text-[#806B60] hover:text-[#352C29]"
                        }`}
                      >
                        {item.q}
                      </span>
                    </div>
                    <span className="hidden text-[11px] font-semibold tracking-widest text-[#806B60] sm:inline-block">
                      {item.tag}
                    </span>
                  </button>

                  <AnimatePresence initial={false}>
                    {isOpen && (
                      <motion.div
                        initial={shouldReduceMotion ? false : { height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={shouldReduceMotion ? undefined : { height: 0, opacity: 0 }}
                        transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
                        className="overflow-hidden"
                      >
                        <div className="grid gap-6 px-6 pb-7 pt-1 sm:px-8 lg:grid-cols-12">
                          <div className="space-y-3 lg:col-span-4 lg:pl-10">
                            <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-[#8A7161]/25 bg-[#E2CBC0]/45 text-[#9A6164]">
                              <ShieldCheck className="h-4 w-4" />
                            </span>
                            <p className="max-w-xs text-xs italic leading-relaxed text-[#806B60] sm:text-sm">
                              {item.summary}
                            </p>
                          </div>
                          <div className="divide-y divide-[#8A7161]/15 lg:col-span-8">
                            {item.points.map((pt) => (
                              <div
                                key={pt.label}
                                className="flex flex-col justify-between gap-2 py-3 sm:flex-row sm:items-center"
                              >
                                <div>
                                  <p className="text-sm font-bold text-[#352C29]">{pt.label}</p>
                                  <p className="mt-0.5 text-xs text-[#806B60]">{pt.detail}</p>
                                </div>
                                <span className="hidden h-[2px] w-10 shrink-0 bg-[#9A6164]/70 sm:block" />
                              </div>
                            ))}
                          </div>
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Section 6: Mountain Climb Finale CTA */}
      <section className="relative flex min-h-screen w-full items-start overflow-hidden border-t border-[#8A7161]/20 bg-[#F6F6EA] pt-20 pb-16">
        {/* Layered Realistic Mountain Ridges & Anatomical Climber Silhouettes */}
        <svg
          viewBox="0 0 1440 760"
          preserveAspectRatio="xMidYMid slice"
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 h-full w-full"
        >
          <defs>
            <linearGradient id="skyMist" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#F6F6EA" />
              <stop offset="65%" stopColor="#F6F6EA" />
              <stop offset="100%" stopColor="#E2CBC0" stopOpacity="0.55" />
            </linearGradient>
            <linearGradient id="farRidge" x1="0%" y1="100%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#E2CBC0" stopOpacity="0.45" />
              <stop offset="100%" stopColor="#BCA89A" stopOpacity="0.65" />
            </linearGradient>
            <linearGradient id="midRidge" x1="0%" y1="100%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#BCA89A" />
              <stop offset="60%" stopColor="#9A6164" stopOpacity="0.82" />
              <stop offset="100%" stopColor="#806B60" />
            </linearGradient>
            <linearGradient id="foreRidge" x1="0%" y1="100%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#8A7161" />
              <stop offset="55%" stopColor="#9A6164" />
              <stop offset="100%" stopColor="#352C29" />
            </linearGradient>
            <linearGradient id="mistBand" x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor="#F6F6EA" stopOpacity="0" />
              <stop offset="50%" stopColor="#F6F6EA" stopOpacity="0.55" />
              <stop offset="100%" stopColor="#F6F6EA" stopOpacity="0" />
            </linearGradient>
          </defs>

          <rect width="1440" height="760" fill="url(#skyMist)" />

          {/* Far atmospheric mountain range */}
          <path
            d="M 160 760 L 320 650 L 410 615 L 490 640 L 620 515 L 705 470 L 790 520 L 940 375 L 1030 330 L 1140 390 L 1280 230 L 1380 185 L 1440 230 L 1440 760 Z"
            fill="url(#farRidge)"
          />

          {/* Atmospheric valley mist */}
          <rect x="0" y="380" width="1440" height="220" fill="url(#mistBand)" />

          {/* Mid-ground craggy ridge rising bottom-left -> top-right */}
          <path
            d="M -20 760 L 95 705 L 195 660 L 280 675 L 405 585 L 495 540 L 585 555 L 725 435 L 835 375 L 915 395 L 1075 245 L 1190 150 L 1295 82 L 1365 135 L 1440 190 L 1440 760 Z"
            fill="url(#midRidge)"
          />

          {/* Sunlit snow/highlight facets on left-facing crags */}
          <path
            d="M 1295 82 L 1190 150 L 1075 245 L 1145 280 L 1225 210 L 1295 165 Z"
            fill="#F6F6EA"
            opacity="0.52"
          />
          <path
            d="M 835 375 L 725 435 L 645 510 L 735 495 L 820 430 Z"
            fill="#F6F6EA"
            opacity="0.38"
          />
          <path
            d="M 495 540 L 405 585 L 330 645 L 420 635 L 490 580 Z"
            fill="#F6F6EA"
            opacity="0.32"
          />

          {/* Deep rock shadow faces on right-facing slopes */}
          <path
            d="M 1295 82 L 1295 165 L 1345 310 L 1440 390 L 1440 190 L 1365 135 Z"
            fill="#352C29"
            opacity="0.38"
          />
          <path
            d="M 835 375 L 820 430 L 895 540 L 965 560 L 915 395 Z"
            fill="#352C29"
            opacity="0.26"
          />

          {/* Foreground dark rocky ridge */}
          <path
            d="M 0 760 L 140 725 L 290 675 L 440 695 L 620 595 L 780 620 L 990 480 L 1180 510 L 1380 390 L 1440 430 L 1440 760 Z"
            fill="url(#foreRidge)"
            opacity="0.85"
          />

          {/* Realistic Human Climbers (with backpacks, trekking poles & summit celebration) */}
          {/* Climber 1 - Lower slope */}
          <g transform="translate(260, 668) scale(1.05)">
            <path d="M -8 -34 C -13 -34 -16 -25 -15 -14 L -6 -14 L -6 -32 Z" fill="#806B60" />
            <circle cx="0" cy="-42" r="5.5" fill="#352C29" />
            <path d="M -5 -35 L 6 -33 L 8 -13 L -5 -13 Z" fill="#9A6164" />
            <path d="M -4 -13 L -10 8 L -5 9 L 1 -10 L 7 8 L 12 7 L 6 -13 Z" fill="#352C29" />
            <path d="M 5 -31 L 14 -21" stroke="#352C29" strokeWidth="3" strokeLinecap="round" />
            <line x1="14" y1="-21" x2="18" y2="9" stroke="#352C29" strokeWidth="1.8" />
          </g>

          {/* Climber 2 - Mid-low ridge */}
          <g transform="translate(465, 558) scale(1.02)">
            <path d="M -8 -34 C -13 -34 -15 -24 -14 -14 L -5 -14 L -5 -32 Z" fill="#352C29" />
            <circle cx="1" cy="-42" r="5.5" fill="#352C29" />
            <path d="M -4 -35 L 6 -33 L 7 -13 L -4 -13 Z" fill="#E2CBC0" />
            <path d="M -3 -13 L -9 8 L -4 9 L 2 -10 L 8 7 L 12 6 L 6 -13 Z" fill="#352C29" />
            <path d="M 5 -31 L 15 -23" stroke="#352C29" strokeWidth="3" strokeLinecap="round" />
            <line x1="15" y1="-23" x2="18" y2="8" stroke="#352C29" strokeWidth="1.8" />
          </g>

          {/* Climber 3 - Mid ridge */}
          <g transform="translate(760, 412) scale(0.95)">
            <path d="M -8 -34 C -13 -34 -15 -24 -14 -14 L -5 -14 L -5 -32 Z" fill="#806B60" />
            <circle cx="0" cy="-42" r="5.5" fill="#352C29" />
            <path d="M -5 -35 L 6 -33 L 7 -13 L -5 -13 Z" fill="#9A6164" />
            <path d="M -4 -13 L -10 8 L -5 9 L 1 -10 L 7 8 L 11 7 L 6 -13 Z" fill="#352C29" />
            <path d="M 5 -31 L 14 -20" stroke="#352C29" strokeWidth="3" strokeLinecap="round" />
            <line x1="14" y1="-20" x2="17" y2="9" stroke="#352C29" strokeWidth="1.8" />
          </g>

          {/* Climber 4 - Upper ridge */}
          <g transform="translate(1080, 240) scale(0.9)">
            <path d="M -8 -34 C -13 -34 -15 -24 -14 -14 L -5 -14 L -5 -32 Z" fill="#352C29" />
            <circle cx="0" cy="-42" r="5.5" fill="#352C29" />
            <path d="M -5 -35 L 6 -33 L 7 -13 L -5 -13 Z" fill="#F6F6EA" />
            <path d="M -4 -13 L -9 8 L -4 9 L 1 -10 L 7 7 L 11 6 L 6 -13 Z" fill="#352C29" />
            <path d="M 5 -31 L 14 -22" stroke="#352C29" strokeWidth="3" strokeLinecap="round" />
            <line x1="14" y1="-22" x2="16" y2="8" stroke="#352C29" strokeWidth="1.8" />
          </g>

          {/* Climber 5 - Reaching Summit with raised arm */}
          <g transform="translate(1285, 84) scale(0.88)">
            <circle cx="0" cy="-42" r="5.5" fill="#352C29" />
            <path d="M -5 -35 L 5 -35 L 6 -13 L -5 -13 Z" fill="#9A6164" />
            <path d="M -4 -13 L -8 8 L -3 8 L 0 -8 L 4 8 L 9 8 L 5 -13 Z" fill="#352C29" />
            <path d="M 4 -32 L 15 -48" stroke="#352C29" strokeWidth="3" strokeLinecap="round" />
            <path d="M -4 -32 L -13 -45" stroke="#352C29" strokeWidth="3" strokeLinecap="round" />
          </g>
        </svg>

        <div className="relative z-10 w-full px-[5%] pt-4">
          <motion.div className="max-w-2xl space-y-6" {...fadeProps}>
            <h2 className="font-syne text-4xl font-extrabold leading-[1.08] tracking-tight text-[#352C29] sm:text-5xl lg:text-[3.5rem]">
              Start Your Journey With Us. Climb the Mountain &amp; Reach the Top.
            </h2>
            <p className="max-w-xl text-base font-medium leading-relaxed text-[#806B60] sm:text-lg">
              Every milestone counts when your content, brand partnerships, and finances move forward together.
            </p>
            <div className="pt-2">
              <Link to="/signup">
                <MotionButton label="Start Your Journey" variant="primary" />
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Section 7: Editorial Off-White Footer */}
      <footer className="border-t border-[#8A7161]/20 bg-[#FAF9F2] pt-16 pb-10 text-[#352C29]">
        <div className="w-full px-[5%]">
          <div className="grid gap-10 pb-12 lg:grid-cols-12">
            <div className="space-y-4 lg:col-span-4">
              <Link to="/" className="inline-flex items-center gap-2.5">
                <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#9A6164] text-[#F6F6EA]">
                  <Sparkles className="h-4 w-4" />
                </span>
                <span className="text-lg font-bold tracking-tight">MusePilot</span>
              </Link>
              <p className="text-sm font-medium text-[#9A6164]">
                Create Smarter. Grow Faster. Earn Better.
              </p>
              <p className="max-w-xs text-xs leading-relaxed text-[#806B60]">
                The AI-powered Creator Growth, Brand Collaboration, and Financial Intelligence operating system.
              </p>
            </div>

            <div className="grid grid-cols-2 gap-8 sm:grid-cols-3 lg:col-span-8">
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-[#352C29]">Product</h3>
                <ul className="mt-4 space-y-2.5 text-sm text-[#806B60]">
                  <li><a href="#product" className="hover:text-[#9A6164]">Trending Content</a></li>
                  <li><a href="#brand-collaboration" className="hover:text-[#9A6164]">Brand Collaborations</a></li>
                  <li><a href="#creator-finance" className="hover:text-[#9A6164]">Finance &amp; India Tax</a></li>
                  <li><a href="#features" className="hover:text-[#9A6164]">All Features</a></li>
                </ul>
              </div>

              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-[#352C29]">Platform</h3>
                <ul className="mt-4 space-y-2.5 text-sm text-[#806B60]">
                  <li><Link to="/dashboard" className="hover:text-[#9A6164]">Creator Dashboard</Link></li>
                  <li><Link to="/login" className="hover:text-[#9A6164]">Sign In</Link></li>
                  <li><Link to="/signup" className="hover:text-[#9A6164]">Get Started</Link></li>
                </ul>
              </div>

              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-[#352C29]">Resources</h3>
                <ul className="mt-4 space-y-2.5 text-sm text-[#806B60]">
                  <li><a href="#faq" className="hover:text-[#9A6164]">FAQ</a></li>
                  <li><a href="#faq" className="hover:text-[#9A6164]">Security &amp; Privacy</a></li>
                  <li><a href="mailto:hello@musepilot.io" className="hover:text-[#9A6164]">hello@musepilot.io</a></li>
                </ul>
              </div>
            </div>
          </div>

          <div className="flex flex-col justify-between gap-4 border-t border-[#8A7161]/20 pt-6 text-xs text-[#806B60] sm:flex-row sm:items-center">
            <p>© {new Date().getFullYear()} MusePilot. All rights reserved.</p>
            <div className="flex flex-wrap gap-6">
              <a href="#faq" className="hover:text-[#352C29]">Privacy Policy</a>
              <a href="#faq" className="hover:text-[#352C29]">Terms of Service</a>
              <a href="#faq" className="hover:text-[#352C29]">Data Security</a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
