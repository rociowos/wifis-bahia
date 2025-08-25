from django.db import models
from django.contrib.auth.models import User

class Wifi(models.Model):
    nombre_local = models.CharField(max_length=255)
    direccion = models.CharField(max_length=255, blank=True, null=True)
    ssid = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    creado = models.DateTimeField(auto_now_add=True)
    creado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def votos_positivos(self):
        return self.votes.filter(valido=True).count()

    def votos_negativos(self):
        return self.votes.filter(valido=False).count()

    def __str__(self):
        return f"{self.nombre_local} - {self.ssid}"


class Vote(models.Model):
    wifi = models.ForeignKey(Wifi, related_name="votes", on_delete=models.CASCADE)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    valido = models.BooleanField()  # True = funciona, False = no funciona
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("wifi", "usuario")
