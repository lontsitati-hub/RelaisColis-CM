from django.conf import settings
from django.db import connection
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """Endpoint public permettant de vérifier que l'API répond correctement."""

    permission_classes = [AllowAny]

    def get(self, request):
        database_status = "ok"
        try:
            connection.ensure_connection()
        except Exception:
            database_status = "error"

        return Response({
            "status": "ok" if database_status == "ok" else "degraded",
            "service": "RelaisColis CM API",
            "database": database_status,
            "debug": settings.DEBUG,
        })
