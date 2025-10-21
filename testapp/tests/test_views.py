from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client
    
    def test_get_calculation_list(self):
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_calculation_detail(self):
        calculation = Calculation.objects.create(num1=5.0, num2=2.0, operation='add', result=7.0)
        url = reverse('calculation-detail', args=[calculation.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 5.0)
        self.assertEqual(response.data['num2'], 2.0)
        self.assertEqual(response.data['operation'], 'add')

    def test_get_calculation_detail_not_found(self):
        url = reverse('calculation-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_post_calculation(self):
        url = reverse('calculation-list')
        data = {'num1': 1.5, 'num2': 2.5, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['num1'], 1.5)
        self.assertEqual(response.data['num2'], 2.5)
        self.assertEqual(response.data['operation'], 'add')
        self.assertEqual(response.data['result'], 4.0)
        self.assertEqual(Calculation.objects.count(), 1)

    def test_post_calculation_subtract(self):
        url = reverse('calculation-list')
        data = {'num1': 5.0, 'num2': -2.5, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 2.5)
        self.assertEqual(Calculation.objects.count(), 1)
    
    def test_post_calculation_invalid_input(self):
        url = reverse('calculation-list')
        data = {'num1': 3.14, 'num2': 'abc', 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_post_calculation_exceeding_precision(self):
        url = reverse('calculation-list')
        data = {'num1': 1.1234567890123456789, 'num2': 2.2, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(Calculation.objects.count(), 0)
        
    def test_put_calculation(self):
        calculation = Calculation.objects.create(num1=1.0, num2=2.0, operation='add', result=3.0)
        url = reverse('calculation-detail', args=[calculation.id])
        data = {'num1': 5.0, 'num2': 2.0, 'operation': 'subtract'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 5.0)
        self.assertEqual(response.data['num2'], 2.0)
        self.assertEqual(response.data['operation'], 'subtract')
        self.assertEqual(response.data['result'], 3.0)

    def test_put_calculation_not_found(self):
       url = reverse('calculation-detail', args=[999])
       data = {'num1': 5.0, 'num2': 2.0, 'operation': 'subtract'}
       response = self.client.put(url, data, format='json')
       self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_delete_calculation(self):
        calculation = Calculation.objects.create(num1=1.0, num2=2.0, operation='add', result=3.0)
        url = reverse('calculation-detail', args=[calculation.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_calculation_not_found(self):
        url = reverse('calculation-detail', args=[999])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_post_calculation_multiplication(self):
        url = reverse('calculation-list')
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)

    def test_post_calculation_division(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)
    
    def test_post_calculation_division_by_zero(self):
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)