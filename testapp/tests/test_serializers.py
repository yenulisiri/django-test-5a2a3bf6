from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculator
from testapp.serializers import CalculatorSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator = Calculator.objects.create()
        self.calculator.result = 5.0
        self.calculator.save()
        self.serializer_data = {'result': 10.0}
        self.serializer = CalculatorSerializer(instance=self.calculator, data=self.serializer_data)

    def test_serializer_valid_data(self):
        self.assertTrue(self.serializer.is_valid())
        self.serializer.save()

        updated_calculator = Calculator.objects.get(pk=self.calculator.pk)
        self.assertEqual(updated_calculator.result, 10.0)
        
    def test_serializer_invalid_data(self):
        pass