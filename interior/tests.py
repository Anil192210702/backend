from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import CeilingPackage

class InteriorAPITests(APITestCase):
    def setUp(self):
        self.package = CeilingPackage.objects.create(name="Basic", price_per_sqft=100.0)

    def test_location_ai_response_has_message(self):
        url = reverse('api_location')
        data = {"state": "Tamil Nadu", "city": "Chennai"}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('message', response.data)
        self.assertEqual(response.data['message'], "Location data processed successfully")

    def test_calculate_with_height_alias(self):
        url = reverse('api_calculate')
        # Android sends 'height', backend expects 'width'
        data = [{
            "customer_name": "Test User",
            "work_type": "Ceiling",
            "length": 10.0,
            "height": 12.0, # This should be aliased to 'width'
            "package": self.package.id
        }]
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(float(response.data['overall_grand_total']), 12000.0) # 10 * 12 * 100 (multiplier 1.0)
