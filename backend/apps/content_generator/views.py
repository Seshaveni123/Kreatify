import json
from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.content_generator.models import ContentDraft
from common.permissions import IsWorkspaceWriteAllowed


def _generate_with_llm_or_template(topic: str, content_format: str, tone: str, brand_voice: str):
    if settings.LLM_PROVIDER == "gemini" and settings.GEMINI_API_KEY:
        try:
            from google import genai
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            prompt = (
                f"Create an Instagram {content_format} for topic '{topic}'. "
                f"Tone: {tone}. Brand context: {brand_voice or 'Personal creator brand'}. "
                "Return strict JSON with keys: hooks (array of 3 strings), script_body (string with scene breakdown), "
                "caption (string), hashtags (array of 6 strings without #), cta (string)."
            )
            resp = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
            text = (resp.text or "").strip().strip("`")
            if text.startswith("json"):
                text = text[4:].strip()
            parsed = json.loads(text)
            parsed["provider_used"] = "gemini"
            return parsed
        except Exception:
            pass

    # Deterministic structured studio fallback when LLM API key is not configured
    hooks = [
        f"Stop scrolling if you're struggling with {topic}.",
        f"Here is the exact {topic} system I wish I knew 6 months ago.",
        f"3 mistakes costing creators reach on {topic}.",
    ]
    script_body = (
        f"[0:00-0:03] HOOK: {hooks[0]}\n"
        f"[0:03-0:12] CONTEXT: Briefly frame why {topic} matters right now in a {tone.lower()} voice.\n"
        f"[0:12-0:28] VALUE BREAKDOWN: Step 1 — Audit your baseline. Step 2 — Apply one repeatable template. Step 3 — Track saves vs reach.\n"
        f"[0:28-0:35] CTA: Save this reel and check the caption for the full breakdown."
    )
    caption = (
        f"Most creators overcomplicate {topic}.\n\n"
        f"Here is a clean, repeatable framework you can test this week"
        + (f" (tailored for {brand_voice})" if brand_voice else "")
        + ".\n\nWhich step are you trying first? Let me know below."
    )
    hashtags = ["creatorbusiness", "instagramgrowth", "contentstrategy", "reelsworkflow", "musepilot", "digitalcreator"]
    return {
        "hooks": hooks,
        "script_body": script_body,
        "caption": caption,
        "hashtags": hashtags,
        "cta": "Save this for your next batch filming day.",
        "provider_used": "structured_studio_fallback",
    }


class ContentDraftListGenerateView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        drafts = ContentDraft.objects.filter(workspace=request.active_workspace)[:30]
        return Response(
            {
                "results": [
                    {
                        "id": str(d.id),
                        "topic": d.topic,
                        "content_format": d.content_format,
                        "tone": d.tone,
                        "brand_voice": d.brand_voice,
                        "hooks": d.hooks,
                        "script_body": d.script_body,
                        "caption": d.caption,
                        "hashtags": d.hashtags,
                        "cta": d.cta,
                        "provider_used": d.provider_used,
                        "is_approved": d.is_approved,
                        "created_at": d.created_at,
                    }
                    for d in drafts
                ]
            }
        )

    def post(self, request):
        topic = (request.data.get("topic") or "").strip()
        if not topic:
            return Response({"detail": "Topic is required."}, status=status.HTTP_400_BAD_REQUEST)
        content_format = request.data.get("content_format", "REEL")
        tone = request.data.get("tone", "Conversational & Authoritative")
        brand_voice = request.data.get("brand_voice", "")

        generated = _generate_with_llm_or_template(topic, content_format, tone, brand_voice)
        draft = ContentDraft.objects.create(
            workspace=request.active_workspace,
            topic=topic,
            content_format=content_format,
            tone=tone,
            brand_voice=brand_voice,
            hooks=generated.get("hooks", []),
            script_body=generated.get("script_body", ""),
            caption=generated.get("caption", ""),
            hashtags=generated.get("hashtags", []),
            cta=generated.get("cta", ""),
            provider_used=generated.get("provider_used", "structured_studio_fallback"),
        )
        return Response(
            {
                "id": str(draft.id),
                "topic": draft.topic,
                "content_format": draft.content_format,
                "hooks": draft.hooks,
                "script_body": draft.script_body,
                "caption": draft.caption,
                "hashtags": draft.hashtags,
                "cta": draft.cta,
                "provider_used": draft.provider_used,
                "is_approved": draft.is_approved,
            },
            status=status.HTTP_201_CREATED,
        )


class ContentDraftDetailView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def patch(self, request, draft_id):
        draft = ContentDraft.objects.filter(id=draft_id, workspace=request.active_workspace).first()
        if not draft:
            return Response({"detail": "Draft not found."}, status=status.HTTP_404_NOT_FOUND)
        for field in ("topic", "script_body", "caption", "cta", "is_approved", "hashtags", "hooks"):
            if field in request.data:
                setattr(draft, field, request.data[field])
        draft.save()
        return Response({"id": str(draft.id), "is_approved": draft.is_approved, "topic": draft.topic})

    def delete(self, request, draft_id):
        deleted, _ = ContentDraft.objects.filter(id=draft_id, workspace=request.active_workspace).delete()
        if not deleted:
            return Response({"detail": "Draft not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
