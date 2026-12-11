from rest_framework import serializers
from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = ["id", "nome", "descricao", "criado_em"]
        read_only_fields = ["id", "criado_em"]
        