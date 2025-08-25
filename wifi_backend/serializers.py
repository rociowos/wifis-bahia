from rest_framework import serializers
from .models import Wifi, Vote

class WifiSerializer(serializers.ModelSerializer):
    votos_positivos = serializers.IntegerField(read_only=True)
    votos_negativos = serializers.IntegerField(read_only=True)
    creado_por = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Wifi
        fields = '__all__'


class VoteSerializer(serializers.ModelSerializer):
    usuario = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Vote
        fields = '__all__'
