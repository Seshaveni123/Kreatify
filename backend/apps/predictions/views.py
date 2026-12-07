from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.predictions.models import PredictionRecord
from apps.social_media.models import SocialMediaPost
from common.permissions import IsWorkspaceWriteAllowed
from ml.predictor import predict_post_performance


class PerformancePredictionView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        records = PredictionRecord.objects.filter(workspace=request.active_workspace)[:15]
        return Response(
            {
                "results": [
                    {
                        "id": str(r.id),
                        "media_type": r.media_type,
                        "category": r.category,
                        "caption": r.caption,
                        "algorithm": r.algorithm,
                        "status": r.status,
                        "predicted_views": r.predicted_views,
                        "expected_engagement_rate": float(r.expected_engagement_rate),
                        "evaluation_metrics": r.evaluation_metrics,
                        "created_at": r.created_at,
                    }
                    for r in records
                ]
            }
        )

    def post(self, request):
        caption = (request.data.get("caption") or "").strip()
        if not caption:
            return Response({"detail": "Caption is required for prediction."}, status=status.HTTP_400_BAD_REQUEST)

        posts = SocialMediaPost.objects.filter(workspace=request.active_workspace).prefetch_related("metrics")
        posts_data = []
        for p in posts:
            m = p.metrics.order_by("-snapshot_date").first()
            if not m:
                continue
            posts_data.append(
                {
                    "caption": p.caption,
                    "category": p.category,
                    "media_type": p.media_type,
                    "duration_seconds": p.duration_seconds,
                    "hashtags": p.hashtags or [],
                    "hour_of_day": p.published_at.hour,
                    "trend_score": 78,
                    "views": m.views,
                    "engagement_rate": float(m.engagement_rate),
                    "published_at": p.published_at,
                }
            )

        algorithm = request.data.get("algorithm", "xgboost")
        candidate = {
            "caption": caption,
            "category": request.data.get("category", "Education"),
            "media_type": request.data.get("media_type", "REEL"),
            "duration_seconds": int(request.data.get("duration_seconds", 30)),
            "hashtags": request.data.get("hashtags", ["creator", "reels"]),
            "hour_of_day": int(request.data.get("hour_of_day", 18)),
            "trend_score": int(request.data.get("trend_score", 80)),
        }

        result = predict_post_performance(posts_data, candidate, algorithm=algorithm)
        rec = PredictionRecord.objects.create(
            workspace=request.active_workspace,
            media_type=candidate["media_type"],
            category=candidate["category"],
            caption=caption,
            duration_seconds=candidate["duration_seconds"],
            hashtags_count=len(candidate["hashtags"]),
            algorithm=result["evaluation"].get("algorithm", algorithm),
            status=result["status"],
            predicted_views=result["predicted_views"],
            expected_engagement_rate=result["expected_engagement_rate"],
            evaluation_metrics=result["evaluation"],
        )
        result["id"] = str(rec.id)
        return Response(result, status=status.HTTP_201_CREATED)
