from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculator

class CalculatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculator
        fields = ['id', 'result']

    def update(self, instance, validated_data):
        instance.result = validated_data.get('result', instance.result)
        instance.save()
        return instance