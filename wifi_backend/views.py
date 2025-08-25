from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Wifi, Vote
from .serializers import WifiSerializer, VoteSerializer

class WifiViewSet(viewsets.ModelViewSet):
    queryset = Wifi.objects.all().order_by('-creado')
    serializer_class = WifiSerializer
    permission_classes = [permissions.AllowAny]  # ✅ abierto a todos

    def get_queryset(self):
        queryset = Wifi.objects.all().order_by('-creado')
        search = self.request.query_params.get('search', None)
        if search:
            # Filtra por nombre del local que contenga la palabra buscada
            queryset = queryset.filter(nombre_local__icontains=search)
        return queryset

    @action(detail=True, methods=["get"])
    def votos(self, request, pk=None):
        wifi = self.get_object()
        return Response({
            "positivos": wifi.votos_positivos(),
            "negativos": wifi.votos_negativos(),
        })


class VoteViewSet(viewsets.ModelViewSet):
    queryset = Vote.objects.all()
    serializer_class = VoteSerializer
    permission_classes = [permissions.AllowAny]  # abierto a todos

    def perform_create(self, serializer):
        # Asigna el usuario si está autenticado, sino None
        serializer.save(usuario=self.request.user if self.request.user.is_authenticated else None)
