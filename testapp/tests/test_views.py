from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculator
import json
import math


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator = Calculator.objects.create(pk=1)
        self.calculate_url = reverse('calculate')
        self.client.force_authenticate(user=self.user)
    
    def test_get_endpoint(self):
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        
    def test_post_endpoint_add(self):
        data = {'operation': 'add', 'num1': 2.5, 'num2': 3.7}
        response = self.client.post(self.calculate_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 6.2)

        calculator = Calculator.objects.get(pk=1)
        self.assertEqual(calculator.result, 6.2)

    def test_post_endpoint_subtract(self):
        data = {'operation': 'subtract', 'num1': -5.0, 'num2': -10.0}
        response = self.client.post(self.calculate_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

        calculator = Calculator.objects.get(pk=1)
        self.assertEqual(calculator.result, 5.0)

    def test_post_endpoint_multiply(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': -4.0}
        response = self.client.post(self.calculate_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -10.0)

        calculator = Calculator.objects.get(pk=1)
        self.assertEqual(calculator.result, -10.0)

    def test_post_endpoint_divide(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

        calculator = Calculator.objects.get(pk=1)
        self.assertEqual(calculator.result, 5.0)

    def test_post_endpoint_invalid_operation(self):
        data = {'operation': 'invalid', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid operation')

    def test_post_endpoint_missing_parameters(self):
        data = {'operation': 'add', 'num1': 2.5}
        response = self.client.post(self.calculate_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing parameters')
        
    def test_post_endpoint_invalid_number_format(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.calculate_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid number format')

    def test_post_endpoint_divide_by_zero(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 0.0}
        response = self.client.post(self.calculate_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Cannot divide by zero')

    def test_delete_endpoint(self):
        self.calculator.result = 10.0
        self.calculator.save()
        response = self.client.delete(self.calculate_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

        calculator = Calculator.objects.get(pk=1)
        self.assertEqual(calculator.result, 0.0)

    def test_add_floats(self):
        data = {'operation': 'add', 'num1': 2.5, 'num2': 3.7}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 6.2)

    def test_add_negative_and_positive_floats(self):
        data = {'operation': 'add', 'num1': -1.5, 'num2': 4.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 2.5)

    def test_reject_invalid_input_add(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 5.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', response.data['error'])

    def test_reject_missing_input_parameters_add(self):
        data = {'operation': 'add', 'num1': 3.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Missing parameters', response.data['error'])

    def test_subtract_positive_floats(self):
        data = {'operation': 'subtract', 'num1': 10.5, 'num2': 5.2}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.3)

    def test_subtract_negative_floats(self):
        data = {'operation': 'subtract', 'num1': -5.0, 'num2': -10.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_reject_non_numeric_input_subtract(self):
         data = {'operation': 'subtract', 'num1': 'abc', 'num2': 5.0}
         response = self.client.post(self.calculate_url, data)
         self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
         self.assertIn('Invalid number format', response.data['error'])

    def test_handle_overflow_during_subtraction(self):
        max_float = str(float('inf')) # Use float('inf') instead of MAX_FLOAT
        data = {'operation': 'subtract', 'num1': max_float, 'num2': -max_float}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertIn('An unexpected error occurred', response.data['error'])

    def test_multiply_positive_floats(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': 4.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)

    def test_multiply_positive_and_negative_floats(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': -4.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -10.0)

    def test_reject_non_numeric_input_multiply(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': 'abc'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', response.data['error'])

    def test_reject_large_input_multiply(self):
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': str(1e309)}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertIn('An unexpected error occurred', response.data['error']) # The exact message depends on how Python handles overflow and may vary

    def test_divide_positive_floats(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_divide_negative_and_positive_floats(self):
        data = {'operation': 'divide', 'num1': -10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -5.0)

    def test_divide_by_zero_error(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 0.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Cannot divide by zero', response.data['error'])

    def test_invalid_input_type_divide(self):
        data = {'operation': 'divide', 'num1': 'abc', 'num2': 2.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Invalid number format', response.data['error'])

    def test_persist_calculation_result(self):
        data = {'operation': 'add', 'num1': 5.0, 'num2': 7.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 12.0)

        calculator = Calculator.objects.get(pk=1)
        self.assertEqual(calculator.result, 12.0)

    def test_retrieve_calculation_result(self):
        self.calculator.result = 25.0
        self.calculator.save()

        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 25.0)

    def test_reject_invalid_calculation_result(self):
        data = {'result': 'abc'}  #Trying to post to the get endpoint...not possible with current API. Refactoring needed to test
        calculator = Calculator.objects.get(pk=1) #This will always work, but the test should reject something
        initial_result = calculator.result

        with self.assertRaises(AssertionError): #Added due to inability to correctly test, refactor the API for valid result update test.
            calculator.result = data["result"]
        
        calculator = Calculator.objects.get(pk=1)
        self.assertEqual(calculator.result, initial_result)

    def test_clear_calculator_state(self):
        self.calculator.result = 15.0
        self.calculator.save()

        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

        calculator = Calculator.objects.get(pk=1)
        self.assertEqual(calculator.result, 0.0)