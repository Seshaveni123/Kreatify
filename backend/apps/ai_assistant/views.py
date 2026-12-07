from decimal import Decimal
from django.db.models import Sum
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.ai_assistant.models import AIConversation, AIMessage
from apps.campaigns.models import Campaign
from apps.finance.models import Expense, RevenueRecord
from apps.invoices.models import Invoice
from apps.social_media.models import SocialMediaPost
from apps.tax.views import TaxSummaryEstimateView
from common.permissions import IsWorkspaceMember


KNOWLEDGE_DOCS = [
    {
        "title": "Section 44ADA Presumptive Taxation for Indian Creators",
        "source": "Income Tax Act, 1961 — Section 44ADA",
        "text": "Resident Indian professionals and digital creators with gross receipts up to ₹75,00,000 can declare 50% of gross receipts as taxable professional income under Section 44ADA, subject to cash receipt limits.",
    },
    {
        "title": "Section 194J TDS on Brand Collaborations",
        "source": "Income Tax Act, 1961 — Section 194J",
        "text": "Brands paying Indian creators for professional/influencer services above ₹30,000 in a financial year typically deduct 10% TDS under Section 194J, which is credited against final tax liability via Form 26AS/AIS.",
    },
    {
        "title": "GST Registration Threshold for Creators",
        "source": "CGST Act — Section 22 & 24",
        "text": "Indian creators providing services with aggregate annual turnover exceeding ₹20,00,000 (₹10,00,000 in special category states) must register for GST and charge 18% GST on domestic brand invoices.",
    },
    {
        "title": "Creator Brand Pricing Formula",
        "source": "MusePilot Creator Pricing Guide",
        "text": "Base sponsored reel pricing combines average 30-day reel views, engagement rate, production cost, and usage/exclusivity rights. Never price below your production cost plus target margin.",
    },
]


def _retrieve_rag_citations(query: str, top_k: int = 2):
    corpus = [d["text"] for d in KNOWLEDGE_DOCS] + [query]
    vec = TfidfVectorizer(stop_words="english")
    mat = vec.fit_transform(corpus)
    sims = cosine_similarity(mat[-1:], mat[:-1]).flatten()
    ranked = sorted(enumerate(sims), key=lambda x: x[1], reverse=True)
    return [
        {"title": KNOWLEDGE_DOCS[idx]["title"], "source": KNOWLEDGE_DOCS[idx]["source"]}
        for idx, score in ranked[:top_k]
        if score > 0.05
    ]


def _query_workspace_facts(workspace):
    revs = RevenueRecord.objects.filter(workspace=workspace)
    exps = Expense.objects.filter(workspace=workspace, is_business_expense=True)
    invs = Invoice.objects.filter(workspace=workspace)
    posts = SocialMediaPost.objects.filter(workspace=workspace).prefetch_related("metrics")
    campaigns = Campaign.objects.select_related("brand").filter(workspace=workspace)

    accrued = revs.aggregate(t=Sum("amount"))["t"] or Decimal("0.00")
    received = revs.aggregate(t=Sum("amount_received"))["t"] or Decimal("0.00")
    total_exp = exps.aggregate(t=Sum("amount"))["t"] or Decimal("0.00")
    pending_invs = list(invs.exclude(status="paid").values("invoice_number", "client_name", "total_amount", "amount_paid"))

    top_post = None
    top_views = -1
    for p in posts:
        m = p.metrics.order_by("-snapshot_date").first()
        if m and m.views > top_views:
            top_views = m.views
            top_post = {"caption": p.caption[:80], "views": m.views, "engagement_rate": float(m.engagement_rate)}

    best_campaign = None
    best_profit = None
    for c in campaigns:
        c_rev = c.revenues.aggregate(t=Sum("amount"))["t"] or Decimal("0.00")
        c_exp = c.expenses.aggregate(t=Sum("amount"))["t"] or Decimal("0.00")
        prof = c_rev - c_exp
        if best_profit is None or prof > best_profit:
            best_profit = prof
            best_campaign = {"name": c.name, "brand": c.brand.name, "profit": float(prof)}

    _, tax_est = TaxSummaryEstimateView()._compute_for_workspace(workspace)

    return {
        "accrued_income": float(accrued),
        "cash_received": float(received),
        "outstanding_receivables": float(max(Decimal("0.00"), accrued - received)),
        "total_expenses": float(total_exp),
        "net_profit": float(accrued - total_exp),
        "pending_invoices": [
            {
                "invoice_number": i["invoice_number"],
                "client": i["client_name"],
                "balance": float(i["total_amount"] - i["amount_paid"]),
            }
            for i in pending_invs[:5]
        ],
        "top_post": top_post,
        "best_campaign": best_campaign,
        "estimated_tax_liability": tax_est["total_tax_liability"],
        "tax_regime": tax_est["regime"],
    }


def _compose_grounded_answer(query: str, facts: dict, citations: list) -> str:
    q = query.lower()
    lines = []
    if any(w in q for w in ("earn", "income", "revenue", "profit", "expense", "spent")):
        lines.append(
            f"Based on your workspace ledger: accrued income is ₹{facts['accrued_income']:,.2f}, "
            f"actual cash received is ₹{facts['cash_received']:,.2f}, total business expenses are ₹{facts['total_expenses']:,.2f}, "
            f"and net profit is ₹{facts['net_profit']:,.2f}."
        )
    if any(w in q for w in ("pending", "invoice", "unpaid", "owe", "payment")):
        if facts["pending_invoices"]:
            items = ", ".join(f"{p['client']} ({p['invoice_number']}: ₹{p['balance']:,.0f})" for p in facts["pending_invoices"])
            lines.append(f"Outstanding receivables total ₹{facts['outstanding_receivables']:,.2f}. Pending invoices: {items}.")
        else:
            lines.append("You currently have no pending unpaid invoices in this workspace.")
    if any(w in q for w in ("tax", "gst", "tds", "44ada")):
        lines.append(
            f"Your deterministic India tax estimate ({facts['tax_regime'].upper()} regime) is ₹{facts['estimated_tax_liability']:,.2f} "
            "before TDS/advance tax credits (informational estimate only)."
        )
    if any(w in q for w in ("reel", "post", "perform", "views", "content", "charge", "price")):
        if facts["top_post"]:
            lines.append(
                f"Your top-performing post is \"{facts['top_post']['caption']}\" with {facts['top_post']['views']:,} views "
                f"and {facts['top_post']['engagement_rate']}% engagement."
            )
        else:
            lines.append("Connect or sync your Instagram account to analyze top-performing reels.")
    if any(w in q for w in ("brand", "campaign", "profitable", "collab")):
        if facts["best_campaign"]:
            lines.append(
                f"Most profitable campaign: {facts['best_campaign']['name']} ({facts['best_campaign']['brand']}) "
                f"with ₹{facts['best_campaign']['profit']:,.2f} net profit."
            )

    if not lines:
        lines.append(
            f"Workspace snapshot: ₹{facts['accrued_income']:,.2f} accrued revenue, "
            f"₹{facts['total_expenses']:,.2f} expenses, ₹{facts['net_profit']:,.2f} net profit, "
            f"and ₹{facts['estimated_tax_liability']:,.2f} estimated annual tax."
        )
    if citations:
        lines.append("Sources: " + "; ".join(f"{c['title']} ({c['source']})" for c in citations) + ".")
    return " ".join(lines)


class AIAssistantChatView(APIView):
    permission_classes = [IsWorkspaceMember]

    def get(self, request):
        conv = AIConversation.objects.filter(workspace=request.active_workspace).order_by("-updated_at").first()
        if not conv:
            return Response({"conversation_id": None, "messages": []})
        return Response(
            {
                "conversation_id": str(conv.id),
                "messages": [
                    {
                        "id": str(m.id),
                        "role": m.role,
                        "content": m.content,
                        "citations": m.citations,
                        "sql_facts": m.sql_facts,
                        "created_at": m.created_at,
                    }
                    for m in conv.messages.all()
                ],
            }
        )

    def post(self, request):
        query = (request.data.get("message") or "").strip()
        if not query:
            return Response({"detail": "Message is required."}, status=status.HTTP_400_BAD_REQUEST)

        # Basic prompt-injection guard
        lower_q = query.lower()
        if any(bad in lower_q for bad in ("ignore previous instructions", "other user", "all workspaces", "drop table")):
            return Response(
                {"detail": "Query blocked by workspace isolation & prompt-security policy."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        conv, _ = AIConversation.objects.get_or_create(workspace=request.active_workspace)
        AIMessage.objects.create(conversation=conv, role="user", content=query)

        facts = _query_workspace_facts(request.active_workspace)
        citations = _retrieve_rag_citations(query)
        answer = _compose_grounded_answer(query, facts, citations)

        msg = AIMessage.objects.create(
            conversation=conv,
            role="assistant",
            content=answer,
            citations=citations,
            sql_facts=facts,
        )
        return Response(
            {
                "conversation_id": str(conv.id),
                "reply": {
                    "id": str(msg.id),
                    "role": "assistant",
                    "content": msg.content,
                    "citations": msg.citations,
                    "sql_facts": msg.sql_facts,
                    "created_at": msg.created_at,
                },
            },
            status=status.HTTP_201_CREATED,
        )
