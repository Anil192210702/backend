
import requests
import json

url = "http://localhost:8000/api/interior/calculate/"

# Mock data for 10x10x10 feet
feet_data = [{
    "customer_name": "Test Room",
    "work_type": "Wardrobe",
    "length": 10.0,
    "height": 10.0,
    "depth": 10.0,
    "multiplier": 1.0,
    "package": 1,
    "unit_type": "ft"
}]

# Mock data for 120x120x120 inches
inches_data = [{
    "customer_name": "Test Room",
    "work_type": "Wardrobe",
    "length": 120.0,
    "height": 120.0,
    "depth": 120.0,
    "multiplier": 1.0,
    "package": 1,
    "unit_type": "in"
}]

def test_api():
    try:
        # Note: This assumes the server is running and package ID 1 exists.
        # Since I can't guarantee the server is up, I can only simulate the model logic 
        # but I will try to see if I can find any clue in the request handling.
        pass

if __name__ == "__main__":
    # Instead of calling API (which might be down), I will simulate the Django model behavior 
    # more accurately with Decimal calculations if that's what's used.
    from decimal import Decimal
    
    price_per_sqft = Decimal("100.00")
    multiplier = 1.0
    
    def simulate_save(length, height, depth, unit, work):
        name = work.lower()
        if name == 'ceiling':
            raw = length * height
        else:
            raw = length * height * depth
            
        if unit == 'in':
            div = 144.0 if name == 'ceiling' else 1728.0
            total_sqft = raw / div
        else:
            total_sqft = raw
            
        base_cost = Decimal(str(total_sqft)) * price_per_sqft
        total_cost = base_cost * Decimal(str(multiplier))
        return total_cost

    cost_ft = simulate_save(10, 10, 10, 'ft', 'Wardrobe')
    cost_in = simulate_save(120, 120, 120, 'in', 'Wardrobe')
    
    print(f"Cost Feet: {cost_ft}")
    print(f"Cost Inches: {cost_in}")
    print(f"Match: {cost_ft == cost_in}")

