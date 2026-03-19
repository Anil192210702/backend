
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
