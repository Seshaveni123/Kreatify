from decimal import Decimal
from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.brands.models import Brand, CollaborationDeal
from common.permissions import IsWorkspaceWriteAllowed


class BrandListCreateView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        q = (request.query_params.get("q") or "").strip()
        qs = Brand.objects.filter(workspace=request.active_workspace)
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(industry__icontains=q) | Q(contact_name__icontains=q))
        return Response(
            {
                "results": [
                    {
                        "id": str(b.id),
                        "name": b.name,
                        "industry": b.industry,
                        "website": b.website,
                        "contact_name": b.contact_name,
                        "contact_email": b.contact_email,
                        "contact_phone": b.contact_phone,
                        "gstin": b.gstin,
                        "notes": b.notes,
                    }
                    for b in qs
                ]
            }
        )

    def post(self, request):
        name = (request.data.get("name") or "").strip()
        if not name:
            return Response({"detail": "Brand name is required."}, status=status.HTTP_400_BAD_REQUEST)
        brand, created = Brand.objects.update_or_create(
            workspace=request.active_workspace,
            name=name,
            defaults={
                "industry": request.data.get("industry", "Consumer"),
                "website": request.data.get("website", ""),
                "contact_name": request.data.get("contact_name", ""),
                "contact_email": request.data.get("contact_email", ""),
                "contact_phone": request.data.get("contact_phone", ""),
                "gstin": request.data.get("gstin", ""),
                "notes": request.data.get("notes", ""),
            },
        )
        return Response({"id": str(brand.id), "name": brand.name}, status=status.HTTP_201_CREATED if created else 200)


class CollaborationListCreateView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        qs = CollaborationDeal.objects.select_related("brand").filter(workspace=request.active_workspace)
        stage = request.query_params.get("stage")
        q = (request.query_params.get("q") or "").strip()
        if stage:
            qs = qs.filter(stage=stage)
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(brand__name__icontains=q))
        return Response(
            {
                "results": [
                    {
                        "id": str(d.id),
                        "brand_id": str(d.brand_id),
                        "brand_name": d.brand.name,
                        "title": d.title,
                        "stage": d.stage,
                        "expected_amount": float(d.expected_amount),
                        "agreed_amount": float(d.agreed_amount),
                        "currency": d.currency,
                        "payment_status": d.payment_status,
                        "contract_summary": d.contract_summary,
                        "notes": d.notes,
                        "updated_at": d.updated_at,
                    }
                    for d in qs
                ]
            }
        )

    def post(self, request):
        brand_id = request.data.get("brand_id")
        brand_name = (request.data.get("brand_name") or "").strip()
        if brand_id:
            brand = Brand.objects.filter(id=brand_id, workspace=request.active_workspace).first()
        elif brand_name:
            brand, _ = Brand.objects.get_or_create(workspace=request.active_workspace, name=brand_name)
        else:
            brand = None

        if not brand:
            return Response({"detail": "Valid brand_id or brand_name is required."}, status=status.HTTP_400_BAD_REQUEST)

        title = (request.data.get("title") or "").strip()
        if not title:
            return Response({"detail": "Collaboration title is required."}, status=status.HTTP_400_BAD_REQUEST)

        deal = CollaborationDeal.objects.create(
            workspace=request.active_workspace,
            brand=brand,
            title=title,
            stage=request.data.get("stage", "new_lead"),
            expected_amount=Decimal(str(request.data.get("expected_amount", 0))),
            agreed_amount=Decimal(str(request.data.get("agreed_amount", 0))),
            currency=request.data.get("currency", request.active_workspace.currency),
            payment_status=request.data.get("payment_status", "unpaid"),
            contract_summary=request.data.get("contract_summary", ""),
            notes=request.data.get("notes", ""),
        )
        return Response(
            {
                "id": str(deal.id),
                "brand_name": brand.name,
                "title": deal.title,
                "stage": deal.stage,
                "agreed_amount": float(deal.agreed_amount),
            },
            status=status.HTTP_201_CREATED,
        )


class CollaborationDetailView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def patch(self, request, deal_id):
        deal = CollaborationDeal.objects.filter(id=deal_id, workspace=request.active_workspace).first()
        if not deal:
            return Response({"detail": "Collaboration not found."}, status=status.HTTP_404_NOT_FOUND)
        for field in ("title", "stage", "payment_status", "contract_summary", "notes"):
            if field in request.data:
                setattr(deal, field, request.data[field])
        for dec_field in ("expected_amount", "agreed_amount"):
            if dec_field in request.data:
                setattr(deal, dec_field, Decimal(str(request.data[dec_field])))
        deal.save()
        return Response({"id": str(deal.id), "stage": deal.stage, "payment_status": deal.payment_status})

    def delete(self, request, deal_id):
        deleted, _ = CollaborationDeal.objects.filter(id=deal_id, workspace=request.active_workspace).delete()
        if not deleted:
            return Response({"detail": "Collaboration not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)
