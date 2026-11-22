from django.urls import path

from .views import LinkListCreateView, LinkStatsView

urlpatterns = [
    path("links/", LinkListCreateView.as_view(), name="link-list-create"),
    # Resulta em /api/links/<codigo>/stats/
    path("links/<str:code>/stats/", LinkStatsView.as_view(), name="link-stats"),
]