
from decimal import Decimal

def simulate_save(length, height, depth, unit, work):
    name = work.lower()
    if name == 'ceiling':
        raw = length * height
    else:
        raw = length * height * depth
        
    if unit == 'in':
        div = 144.0 if name == 'ceiling' else 1728.0
        total_sqft = raw / div
    elif unit == 'mm':
        div = 92903.04 if name == 'ceiling' else 28316846.59
        total_sqft = raw / div
    else:
        total_sqft = raw
        
    return total_sqft

# Test 10x10x10 Feet
ft_val = simulate_save(10, 10, 10, 'ft', 'Wardrobe')

# Test Inches (120x120x120)
in_val = simulate_save(120, 120, 120, 'in', 'Wardrobe')

# Test MM (3048 x 3048 x 3048)
mm_val = simulate_save(3048, 3048, 3048, 'mm', 'Wardrobe')

print(f"Feet Result: {ft_val}")
print(f"Inches Result: {in_val}")
print(f"MM Result: {mm_val}")

print(f"Match FT/IN: {abs(ft_val - in_val) < 0.0001}")
print(f"Match FT/MM: {abs(ft_val - mm_val) < 0.0001}")
