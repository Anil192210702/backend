from django.db import models
from django.contrib.auth.models import User


# ===============================
# 1️⃣ PROJECT
# ===============================
class Project(models.Model):
    PACKAGE_CHOICES = [
        ('basic', 'Basic'),
        ('premium', 'Premium'),
        ('luxury', 'Luxury'),
    ]

    UNIT_CHOICES = [
        ('sqft', 'Sq Feet'),
        ('sqm', 'Sq Meter'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    state = models.CharField(max_length=100)
    city = models.CharField(max_length=100)

    land_area = models.FloatField()
    built_up_area = models.FloatField()
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES)
    floors = models.IntegerField()

    package = models.CharField(max_length=20, choices=PACKAGE_CHOICES)

    # Calculated values (auto-filled by API)
    base_total_cost = models.FloatField(null=True, blank=True)
    optimized_total_cost = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.city} ({self.package})"


# ===============================
# 2️⃣ PACKAGE MATERIAL RATES
# ===============================
class PackageMaterialRate(models.Model):
    PACKAGE_CHOICES = [
        ('basic', 'Basic'),
        ('premium', 'Premium'),
        ('luxury', 'Luxury'),
    ]

    package = models.CharField(
        max_length=20,
        choices=PACKAGE_CHOICES,
        unique=True
    )

    # 11 Core Materials
    cement_rate = models.FloatField()
    sand_rate = models.FloatField()
    brick_rate = models.FloatField()
    steel_rate = models.FloatField()
    aggregate_rate = models.FloatField()
    tile_rate = models.FloatField()
    paint_rate = models.FloatField()
    electrical_rate = models.FloatField()
    plumbing_rate = models.FloatField()
    window_rate = models.FloatField()
    contractor_rate = models.FloatField()

    def __str__(self):
        return f"{self.package.title()} Package"


# ===============================
# 3️⃣ LOCATION ADJUSTMENT
# ===============================
class LocationAdjustment(models.Model):
    state = models.CharField(max_length=100)
    city = models.CharField(max_length=100, null=True, blank=True)

    # Example:
    # Tamil Nadu → 0%
    # Karnataka → 5%
    # Mumbai → 12%
    percentage = models.FloatField()

    class Meta:
        unique_together = ('state', 'city')

    def __str__(self):
        if self.city:
            return f"{self.city}, {self.state} (+{self.percentage}%)"
        return f"{self.state} State (+{self.percentage}%)"

