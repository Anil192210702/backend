from django.urls import path
from .views import LocationAIView, CalculateAPI, ListEstimatesAPI, DeleteEstimateAPI

urlpatterns = [
    path('location/', LocationAIView.as_view(), name='api_location'),
    path('calculate/', CalculateAPI.as_view(), name='api_calculate'),
    path('list-estimates/', ListEstimatesAPI.as_view(), name='api_list_estimates'),
    path('delete-estimate/', DeleteEstimateAPI.as_view(), name='api_delete_estimate'),
]