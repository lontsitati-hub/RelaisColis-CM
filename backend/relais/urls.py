from rest_framework.routers import DefaultRouter

from .views import PointRelaisViewSet

router = DefaultRouter()
router.register("", PointRelaisViewSet, basename="relais")

urlpatterns = router.urls
