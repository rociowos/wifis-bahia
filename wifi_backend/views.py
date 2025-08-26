import io
import re                      
import qrcode
from django.http import HttpResponse
from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Wifi, Vote
from .serializers import WifiSerializer, VoteSerializer
from qrcode.constants import ERROR_CORRECT_M 



def _esc(text: str) -> str:
    # Escapa \ ; , :
    return re.sub(r'([\\;,:])', r'\\\1', str(text or ""))

def _wifi_payload(ssid: str, password: str, auth_type: str = "WPA", hidden: bool = False) -> str:
    # WIFI:T:<AUTH>;S:<SSID>;P:<PASSWORD>;H:<true|false>;;
    t = "nopass" if not password else ("WEP" if auth_type == "WEP" else "WPA")
    s = f"WIFI:T:{t};S:{_esc(ssid)};"
    if t != "nopass":
        s += f"P:{_esc(password)};"
    if hidden:
        s += "H:true;"
    s += ";"
    return s


class WifiViewSet(viewsets.ModelViewSet):
    queryset = Wifi.objects.all().order_by('-creado')
    serializer_class = WifiSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Wifi.objects.all().order_by('-creado')
        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(nombre_local__icontains=search)
        return qs

    @action(detail=True, methods=["get"])
    def votos(self, request, pk=None):
        wifi = self.get_object()
        return Response({
            "positivos": wifi.votos_positivos(),
            "negativos": wifi.votos_negativos(),
        })

    # ⬇⬇ ESTA ES LA ACCIÓN DEL QR (quedate con este nombre y sin url_path custom)
    @action(detail=True, methods=["get"])   # genera /api/wifis/<id>/qr/
    def qr(self, request, pk=None):
        wifi = self.get_object()

        auth = request.query_params.get("auth", "WPA").upper()
        hidden = request.query_params.get("hidden", "false").lower() == "true"
        payload = _wifi_payload(wifi.ssid, wifi.password, auth_type=auth, hidden=hidden)

        fmt = request.query_params.get("fmt", "png").lower()
        border = int(request.query_params.get("border", 2))
        scale  = int(request.query_params.get("scale", 8))

        if fmt == "svg":
            import qrcode.image.svg as svg
            img = qrcode.make(payload, image_factory=svg.SvgImage, box_size=scale, border=border)
            buf = io.BytesIO(); img.save(buf); buf.seek(0)
            resp = HttpResponse(buf.getvalue(), content_type="image/svg+xml")
            resp["Cache-Control"] = "no-store"
            return resp

        qr = qrcode.QRCode(
            version=None,  # auto
            error_correction=ERROR_CORRECT_M,
            box_size=scale,
            border=border,
        )
        qr.add_data(payload)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        buf.seek(0)

        print("QR PAYLOAD:", payload)
        print("PNG SIZE BYTES:", buf.getbuffer().nbytes)

        resp = HttpResponse(buf.getvalue(), content_type="image/png")
        resp["Content-Disposition"] = 'inline; filename="wifi_qr.png"'
        resp["Cache-Control"] = "no-store"
        return resp

class VoteViewSet(viewsets.ModelViewSet):
    queryset = Vote.objects.all()
    serializer_class = VoteSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user if self.request.user.is_authenticated else None)
