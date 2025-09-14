from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculator
from .serializers import CalculatorSerializer

class CalculatorAPIView(APIView):
    def get(self, request):
        """Retrieve the current calculator state."""
        calculator, created = Calculator.objects.get_or_create(pk=1)
        serializer = CalculatorSerializer(calculator)
        return Response(serializer.data)

    def post(self, request):
        """Perform a calculation."""
        operation = request.data.get('operation')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([operation, num1, num2]):
            return Response({"error": "Missing parameters"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({"error": "Invalid number format"}, status=status.HTTP_400_BAD_REQUEST)

        calculator, created = Calculator.objects.get_or_create(pk=1)

        try:
            if operation == 'add':
                result = calculator.add(num1, num2)
            elif operation == 'subtract':
                result = calculator.subtract(num1, num2)
            elif operation == 'multiply':
                result = calculator.multiply(num1, num2)
            elif operation == 'divide':
                result = calculator.divide(num1, num2)
            else:
                return Response({"error": "Invalid operation"}, status=status.HTTP_400_BAD_REQUEST)

            calculator.result = result
            calculator.save()
            serializer = CalculatorSerializer(calculator)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
             return Response({"error": "An unexpected error occurred"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request):
        """Clear the calculator state."""
        try:
            calculator = Calculator.objects.get(pk=1)
            calculator.clear()
            calculator.save()
            serializer = CalculatorSerializer(calculator)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Calculator.DoesNotExist:
            return Response({"error": "Calculator not found"}, status=status.HTTP_404_NOT_FOUND)