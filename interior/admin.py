# interior/admin.py
from django.contrib import admin
from .models import CeilingPackage, CeilingEstimate

@admin.register(CeilingPackage)
class CeilingPackageAdmin(admin.ModelAdmin):
    # Admin can see and edit the sqft rates here
    list_display = ('name', 'price_per_sqft')
    search_fields = ('name',)

@admin.register(CeilingEstimate)
class CeilingEstimateAdmin(admin.ModelAdmin):
    # Added 'multiplier' so you can see the 0.81 value in the table
    list_display = ('customer_name', 'work_type', 'multiplier', 'total_sqft', 'package', 'total_cost')
    
    # Keep these as readonly so nobody can manually fake the calculations
    readonly_fields = ('total_sqft', 'total_cost')