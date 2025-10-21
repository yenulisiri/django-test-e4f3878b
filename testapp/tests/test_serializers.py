from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.valid_data = {
            'num1': 5.0,
            'num2': 2.5,
            'operation': 'add'
        }
        self.invalid_data = {
            'num1': 'abc',
            'num2': 2.5,
            'operation': 'add'
        }
            
    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 7.5)
        self.assertEqual(calculation.num1, 5.0)
        self.assertEqual(calculation.num2, 2.5)
        self.assertEqual(calculation.operation, 'add')
    
    def test_serializer_valid_data_subtract(self):
        valid_data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'subtract'
        }
        serializer = CalculationSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 5.3)
        
    def test_serializer_valid_data_negative_subtract(self):
        valid_data = {
            'num1': -10.5,
            'num2': -5.2,
            'operation': 'subtract'
        }
        serializer = CalculationSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, -5.3)
        
    def test_serializer_valid_data_multiply(self):
        valid_data = {
            'num1': 2.5,
            'num2': 4.0,
            'operation': 'multiply'
        }
        serializer = CalculationSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 10.0)
    
    def test_serializer_valid_data_negative_multiply(self):
        valid_data = {
            'num1': 2.5,
            'num2': -4.0,
            'operation': 'multiply'
        }
        serializer = CalculationSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, -10.0)

    def test_serializer_valid_data_divide(self):
        valid_data = {
            'num1': 10.0,
            'num2': 2.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 5.0)
    
    def test_serializer_valid_data_negative_divide(self):
        valid_data = {
            'num1': -10.0,
            'num2': 2.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, -5.0)

    def test_serializer_invalid_data(self):
        serializer = CalculationSerializer(data=self.invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_serializer_division_by_zero(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Cannot divide by zero.")

    def test_serializer_invalid_operation(self):
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'invalid'}
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)