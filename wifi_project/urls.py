from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from wifi_backend.views import WifiViewSet, VoteViewSet

router = routers.DefaultRouter()
router.register(r'wifis', WifiViewSet, basename="wifi")
router.register(r'votes', VoteViewSet, basename="vote")


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/wifis/<int:pk>/qr/', WifiViewSet.as_view({'get': 'qr'}), name='wifi-qr'),
    
]
