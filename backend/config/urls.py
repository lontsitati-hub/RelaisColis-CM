from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", include("core.urls")),
    path("api/auth/", include("accounts.urls")),
    path("api/relais/", include("relais.urls")),
    path("api/", include("colis.urls")),
    path("api/", include("depots.urls")),
    path("api/", include("suivi.urls")),
]
