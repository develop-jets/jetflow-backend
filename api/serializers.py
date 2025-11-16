from rest_framework import serializers

class ApplicationCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    description = serializers.CharField(max_length=1024, required=False, allow_blank=True)
    category = serializers.CharField(max_length=255, required=False, allow_blank=True)