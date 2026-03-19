from django.db import models
from django.contrib.auth.models import User

class CeilingPackage(models.Model):
    name = models.CharField(max_length=100) # Basic, Premium, Luxury
    price_per_sqft = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name

class CeilingEstimate(models.Model):
    UNIT_CHOICES = [('ft', 'Feet'), ('in', 'Inches'), ('mm', 'MM')]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    customer_name = models.CharField(max_length=300)

    work_type = models.CharField(max_length=300) 
    unit_type = models.CharField(max_length=5, choices=UNIT_CHOICES, default='ft')
    
    length = models.FloatField()
    height = models.FloatField()
    depth = models.FloatField(default=1.0)
    
    # This field will store the 0.81 or other values from your API
    multiplier = models.FloatField(default=1.0)   
    
    package = models.ForeignKey(CeilingPackage, on_delete=models.CASCADE)
    total_sqft = models.FloatField(editable=False, null=True)
    total_cost = models.DecimalField(max_digits=15, decimal_places=2, editable=False, null=True)

    def save(self, *args, **kwargs):
        name_clean = self.work_type.strip().lower()

        # Handle unit-aware default depth (assuming 1.0 means 'not provided')
        if name_clean != 'ceiling' and self.depth == 1.0:
            if self.unit_type == 'in':
                self.depth = 12.0
            elif self.unit_type == 'mm':
                self.depth = 304.8

        # 1. Base Calculation (Area vs Volume)
        if name_clean == 'ceiling':
            raw_val = self.length * self.height
        else:
            raw_val = self.length * self.height * self.depth

        # 2. Unit Conversion to Square Feet / Cubic Feet
        if self.unit_type == 'in':
            divisor = 144.0 if name_clean == 'ceiling' else 1728.0
            self.total_sqft = raw_val / divisor
        elif self.unit_type == 'mm':
            divisor = 92903.04 if name_clean == 'ceiling' else 28316846.59
            self.total_sqft = raw_val / divisor
        else:
            self.total_sqft = raw_val

        # 3. Final Costing with Multiplier
        # Formula: (Quantity * Price) * Multiplier
        base_cost = float(self.total_sqft) * float(self.package.price_per_sqft)
        self.total_cost = base_cost * self.multiplier

        super().save(*args, **kwargs)