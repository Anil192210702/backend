from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status

from django.contrib.auth.models import User
from .models import Project, PackageMaterialRate
from .services import predict_cost_multiplier


# =========================================================
# 1️⃣ CALCULATE BASE COST (AI Integrated)
# =========================================================
# HELPER: GET BUDGET BREAKDOWN
# =========================================================
def get_budget_breakdown(area, package_rates, adjustment_factor=1.0):
    # CONSUMPTION MULTIPLIERS
    CONSUMPTION = {
        'cement': 0.4,
        'sand': 0.04,
        'bricks': 15,
        'steel': 4.0,
        'aggregate': 1.4,
        'tiles': 1.0,
        'paint': 3.0,
        'electrical': 1.0,
        'plumbing': 1.0,
        'windows': 0.1,
        'contractor': 1.0
    }

    # QUANTITY CALCULATIONS
    qty_cement = area * CONSUMPTION['cement']
    qty_sand = area * CONSUMPTION['sand']
    qty_bricks = area * CONSUMPTION['bricks']
    qty_steel = area * CONSUMPTION['steel']
    qty_aggregate = area * CONSUMPTION['aggregate']
    qty_windows = area * CONSUMPTION['windows']

    # COST CALCULATIONS (AI Multiplier Applied)
    cost_cement = qty_cement * package_rates.cement_rate * adjustment_factor
    cost_sand = qty_sand * package_rates.sand_rate * adjustment_factor
    cost_bricks = qty_bricks * package_rates.brick_rate * adjustment_factor
    cost_steel = qty_steel * package_rates.steel_rate * adjustment_factor
    cost_aggregate = qty_aggregate * package_rates.aggregate_rate * adjustment_factor

    cost_tiles = area * package_rates.tile_rate * adjustment_factor
    cost_paint = area * package_rates.paint_rate * adjustment_factor
    cost_electrical = area * package_rates.electrical_rate * adjustment_factor
    cost_plumbing = area * package_rates.plumbing_rate * adjustment_factor
    cost_windows = qty_windows * package_rates.window_rate * adjustment_factor
    cost_contractor = area * package_rates.contractor_rate * adjustment_factor

    total_cost = sum([
        cost_cement, cost_sand, cost_bricks, cost_steel, cost_aggregate,
        cost_tiles, cost_paint, cost_electrical, cost_plumbing,
        cost_windows, cost_contractor
    ])

    breakdown = {
        "cement": {"quantity": round(qty_cement, 1), "unit": "bags", "cost": round(cost_cement, 2)},
        "sand": {"quantity": round(qty_sand, 3), "unit": "tons", "cost": round(cost_sand, 2)},
        "bricks": {"quantity": round(qty_bricks), "unit": "pcs", "cost": round(cost_bricks, 2)},
        "steel": {"quantity": round(qty_steel, 1), "unit": "kg", "cost": round(cost_steel, 2)},
        "aggregate": {"quantity": round(qty_aggregate, 1), "unit": "cu.ft", "cost": round(cost_aggregate, 2)},
        "tiles": {"quantity": area, "unit": "sqft", "cost": round(cost_tiles, 2)},
        "paint": {"quantity": area, "unit": "sqft", "cost": round(cost_paint, 2)},
        "electrical": {"quantity": area, "unit": "sqft", "cost": round(cost_electrical, 2)},
        "plumbing": {"quantity": area, "unit": "sqft", "cost": round(cost_plumbing, 2)},
        "windows_doors": {"quantity": round(qty_windows, 1), "unit": "units", "cost": round(cost_windows, 2)},
        "contractor": {"quantity": area, "unit": "sqft", "cost": round(cost_contractor, 2)},
    }

    return total_cost, breakdown


# =========================================================
# 1️⃣ CALCULATE BASE COST (AI Integrated)
# =========================================================
@api_view(['POST'])
def calculate_base_budget(request):
    project_id = request.data.get("project_id")

    try:
        project = Project.objects.get(id=project_id)
    except Project.DoesNotExist:
        return Response({"error": "Project not found"}, status=status.HTTP_404_NOT_FOUND)

    # Get package rates
    try:
        package_rates = PackageMaterialRate.objects.get(package=project.package)
    except PackageMaterialRate.DoesNotExist:
        return Response(
            {"error": f"Rates for '{project.package}' package not configured in Admin."},
            status=status.HTTP_404_NOT_FOUND
        )

    # Calculate total area
    built_up_area_sqft = project.built_up_area
    if project.unit == 'sqm':
        built_up_area_sqft = project.built_up_area * 10.764262648
        
    area = built_up_area_sqft * (project.floors + 1)

    # =========================================================
    # BASE COST (NO AI MULTIPLIER)
    # =========================================================
    # Always use 1.0 for base budget calculation
    total_cost, breakdown = get_budget_breakdown(area, package_rates, adjustment_factor=1.0)

    # Save base cost to DB
    project.base_total_cost = round(total_cost, 2)
    project.save()

    return Response({
        "message": "Base budget calculated successfully",
        "base_total_cost": project.base_total_cost,
        "breakdown": breakdown
    }, status=status.HTTP_200_OK)


# =========================================================
# 3️⃣ CALCULATE TOTAL AI COST (New Flow)
# =========================================================
@api_view(['POST'])
def calculate_total_ai_cost(request):
    """
    Calculates final cost with AI multiplier applied.
    """
    project_id = request.data.get("project_id")
    try:
        project = Project.objects.get(id=project_id)
    except Project.DoesNotExist:
        return Response({"error": "Project not found"}, status=status.HTTP_404_NOT_FOUND)

    if not project.base_total_cost:
        return Response({"error": "Base budget not calculated. Run calculate-base/ first."}, status=status.HTTP_400_BAD_REQUEST)

    # =========================================================
    # 🧠 AI COST MULTIPLIER LOGIC
    # =========================================================
    try:
        # Defaults for now (can be made dynamic if needed)
        labor_index = 1.2
        transport_index = 1.1
        demand_index = 1.3
        inflation = 0.06
        urbanization = 48
        city_type = "metro"

        multiplier = predict_cost_multiplier(
            project.state,
            city_type,
            labor_index,
            transport_index,
            demand_index,
            inflation,
            urbanization
        )
    except Exception:
        multiplier = 1.0

    # Final Total Cost
    total_ai_cost = project.base_total_cost * multiplier
    
    # Repurpose optimized_total_cost for Final AI Cost
    project.optimized_total_cost = round(total_ai_cost, 2)
    project.save()

    # Recalculate breakdown with multiplier for display
    try:
        package_rates = PackageMaterialRate.objects.get(package=project.package)
        built_up_area_sqft = project.built_up_area
        if project.unit == 'sqm':
             built_up_area_sqft = project.built_up_area * 10.764262648
        area = built_up_area_sqft * (project.floors + 1)
        _, breakdown = get_budget_breakdown(area, package_rates, adjustment_factor=multiplier)
    except Exception:
        breakdown = {}

    return Response({
        "message": "Total AI cost calculated successfully!",
        "base_cost": project.base_total_cost,
        "ai_multiplier": round(multiplier, 3),
        "total_ai_cost": project.optimized_total_cost,
        "breakdown": breakdown
    }, status=status.HTTP_200_OK)

# =========================================================
# 3️⃣ CREATE PROJECT
# =========================================================
@api_view(['POST'])
def create_project(request):
    land_area = float(request.data.get("land_area", 0))
    built_up_area = float(request.data.get("built_up_area", 0))

    if built_up_area > land_area:
        return Response(
            {"error": "Built-up area cannot exceed land area"}, 
            status=status.HTTP_400_BAD_REQUEST
        )

    project = Project.objects.create(
        user_id=request.data.get("user"),
        state=request.data.get("state"),
        city=request.data.get("city"),
        land_area=land_area,
        built_up_area=built_up_area,
        unit=request.data.get("unit"),
        floors=request.data.get("floors"),
        package=request.data.get("package")
    )

    return Response({
        "message": "Project Created Successfully!",
        "project_id": project.id
    }, status=status.HTTP_201_CREATED)

# =========================================================
# 5️⃣ SEED DEFAULT RATES
# =========================================================
@api_view(['POST'])
def seed_rates(request):
    """Utility to seed default rates for testing if missing."""
    DEFAULT_RATES = [
        {
            "package": "basic",
            "cement_rate": 380.0,
            "sand_rate": 2200.0,
            "brick_rate": 7.5,
            "steel_rate": 65.0,
            "aggregate_rate": 50.0,
            "tile_rate": 60.0,
            "paint_rate": 35.0,
            "electrical_rate": 80.0,
            "plumbing_rate": 70.0,
            "window_rate": 600.0,
            "contractor_rate": 300.0
        },
        {
            "package": "premium",
            "cement_rate": 480.0,
            "sand_rate": 2800.0,
            "brick_rate": 10.0,
            "steel_rate": 75.0,
            "aggregate_rate": 65.0,
            "tile_rate": 150.0,
            "paint_rate": 60.0,
            "electrical_rate": 120.0,
            "plumbing_rate": 110.0,
            "window_rate": 1200.0,
            "contractor_rate": 400.0
        },
        {
            "package": "luxury",
            "cement_rate": 580.0,
            "sand_rate": 4000.0,
            "brick_rate": 14.0,
            "steel_rate": 95.0,
            "aggregate_rate": 85.0,
            "tile_rate": 800.0,
            "paint_rate": 150.0,
            "electrical_rate": 300.0,
            "plumbing_rate": 250.0,
            "window_rate": 3500.0,
            "contractor_rate": 650.0
        }
    ]

    # 1. Create Default User if not exists
    User.objects.get_or_create(
        id=1,
        defaults={
            'username': 'admin',
            'is_staff': True,
            'is_superuser': True,
            'email': 'admin@example.com'
        }
    )

    created_count = 0
    for rate_data in DEFAULT_RATES:
        obj, created = PackageMaterialRate.objects.update_or_create(
            package=rate_data["package"],
            defaults=rate_data
        )
        if created:
            created_count += 1
            
    return Response({
        "message": f"Seeding complete. Created {created_count} packages. Default user (ID:1) ensured."
    }, status=status.HTTP_200_OK)

# =========================================================
# 6️⃣ LIST PROJECTS
# =========================================================
@api_view(['POST'])
def list_projects(request):
    user_id = request.data.get("user_id")
    if not user_id:
        return Response({"error": "User ID required"}, status=status.HTTP_400_BAD_REQUEST)
    
    projects = Project.objects.filter(user_id=user_id).order_by('-created_at')
    
    project_list = []
    for p in projects:
        # Calculate breakdown for this project if possible
        breakdown = {}
        try:
            package_rates = PackageMaterialRate.objects.get(package=p.package)
            built_up_area_sqft = p.built_up_area
            if p.unit == 'sqm':
                built_up_area_sqft = p.built_up_area * 10.764262648
            area = built_up_area_sqft * (p.floors + 1)
            
            # Re-predict multiplier or use a default
            multiplier = p.optimized_total_cost / p.base_total_cost if p.base_total_cost and p.optimized_total_cost else 1.0
            _, breakdown = get_budget_breakdown(area, package_rates, adjustment_factor=multiplier)
        except Exception:
            pass

        project_list.append({
            "id": p.id,
            "state": p.state,
            "city": p.city,
            "land_area": p.land_area,
            "built_up_area": p.built_up_area,
            "unit": p.unit,
            "floors": p.floors,
            "package": p.package,
            "base_total_cost": p.base_total_cost,
            "optimized_total_cost": p.optimized_total_cost,
            "breakdown": breakdown,
            "created_at": p.created_at
        })
        
    return Response(project_list, status=status.HTTP_200_OK)
@api_view(['POST'])
def delete_project(request):
    project_id = request.data.get("project_id")
    if not project_id:
        return Response({"error": "Project ID required"}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        project = Project.objects.get(id=project_id)
        project.delete()
        return Response({"message": "Project deleted successfully"}, status=status.HTTP_200_OK)
    except Project.DoesNotExist:
        return Response({"error": "Project not found"}, status=status.HTTP_404_NOT_FOUND)
