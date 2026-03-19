from django.urls import path
from . import views

urlpatterns = [
    path('create-project/', views.create_project),
    path('calculate-base/', views.calculate_base_budget),
    path('calculate-total/', views.calculate_total_ai_cost, name='calculate-total'),
    path('seed-rates/', views.seed_rates, name='seed-rates'),

    path('list-projects/', views.list_projects, name='list-projects'),
    path('delete-project/', views.delete_project, name='delete-project'),
]
