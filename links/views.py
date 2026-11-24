import logging
import time
from drf_spectacular.utils import extend_schema

from .serializers import LinkSerializer, LinkStatsSerializer
from django.core.cache import cache
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Link
from .serializers import LinkSerializer
from .tasks import register_click

logger = logging.getLogger(__name__)

CACHE_TTL = 300  # segundos que um link fica no cache


class LinkListCreateView(generics.ListCreateAPIView):
    serializer_class = LinkSerializer

    def get_queryset(self): # Cada usuário enxerga apenas os próprios links
        return Link.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


def redirect_to_original(request, code):
    link = get_object_or_404(Link, code=code, is_active=True)
    if link.is_expired:
        raise Http404("Link expirado")
    return redirect(link.original_url)

def redirect_to_original(request, code):
    key = f"link:{code}"
    data = cache.get(key)

    if data is None:
        link = get_object_or_404(Link, code=code, is_active=True)
        data = {
            "id": link.id,
            "url": link.original_url,
            "expires_at": link.expires_at.timestamp() if link.expires_at else None,
        }
        cache.set(key, data, CACHE_TTL)

    # A expiração é conferida a cada acesso, mesmo com o link vindo do cache
    if data["expires_at"] is not None and data["expires_at"] <= time.time():
        raise Http404("Link expirado")

    # Enfileira o registro do clique. Se a fila estiver fora do ar,
    try:
        register_click.delay(
            data["id"],
            request.META.get("REMOTE_ADDR"),
            request.META.get("HTTP_USER_AGENT", ""),
            request.META.get("HTTP_REFERER", ""),
        )
    except Exception:
        logger.exception("Falha ao enfileirar o clique do link %s", code)

    return redirect(data["url"])


class LinkStatsView(APIView):
    @extend_schema(responses=LinkStatsSerializer)  # só para a documentação do Swagger
    def get(self, request, code):
        # Filtrar por owner garante que só o dono vê as estatísticas.
        # Link de outra pessoa dá 404, e não 403, para não revelar que ele existe.
        link = get_object_or_404(Link, code=code, owner=request.user)
        clicks = link.clicks.all()

        per_day = (
            clicks.annotate(day=TruncDate("clicked_at"))
            .values("day")
            .annotate(total=Count("id"))
            .order_by("day")
        )

        # Cliques por navegador, do mais usado para o menos usado
        per_browser = (
            clicks.values("browser")
            .annotate(total=Count("id"))
            .order_by("-total", "browser")
        )

        return Response(
            {
                "code": link.code,
                "original_url": link.original_url,
                "total_clicks": clicks.count(),
                "clicks_per_day": [{"day": r["day"], "total": r["total"]} for r in per_day],
                "browsers": [
                    {"browser": r["browser"] or "Desconhecido", "total": r["total"]}
                    for r in per_browser
                ],
            }
        )