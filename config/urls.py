from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from links.views import redirect_to_original

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),  # o arquivo OpenAPI
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),  # a página interativa
    path("api/auth/", include("accounts.urls")),
    path("api/", include("links.urls")),
    path("<str:code>/", redirect_to_original, name="redirect"),
]