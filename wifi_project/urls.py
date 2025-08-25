from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from wifi_backend.views import WifiViewSet, VoteViewSet

router = routers.DefaultRouter()
router.register(r'wifis', WifiViewSet, basename="wifi")
router.register(r'votes', VoteViewSet, basename="vote")

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
