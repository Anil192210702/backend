
def calculate_sqft(length, height, depth, unit_type, work_type):
    name_clean = work_type.strip().lower()
    
    if name_clean == 'ceiling':
        raw_val = length * height
    else:
        raw_val = length * height * depth
        
    if unit_type == 'in':
        divisor = 144.0 if name_clean == 'ceiling' else 1728.0
        total_sqft = raw_val / divisor
    elif unit_type == 'mm':
        divisor = 92903.04 if name_clean == 'ceiling' else 28316846.59
        total_sqft = raw_val / divisor
    else:
        total_sqft = raw_val
        
    return total_sqft

# Test cases for Volume (e.g., Wardrobe)
feet_vol = calculate_sqft(10, 10, 10, 'ft', 'wardrobe')
inches_vol = calculate_sqft(120, 120, 120, 'in', 'wardrobe')

print(f"Volume (Feet 10x10x10): {feet_vol}")
print(f"Volume (Inches 120x120x120): {inches_vol}")
print(f"Volume Difference: {abs(feet_vol - inches_vol)}")

# Test cases for Area (Ceiling)
feet_area = calculate_sqft(10, 10, 1.0, 'ft', 'ceiling')
inches_area = calculate_sqft(120, 120, 12.0, 'in', 'ceiling') # depth shouldn't matter here

print(f"\nArea (Feet 10x10): {feet_area}")
print(f"Area (Inches 120x120): {inches_area}")
print(f"Area Difference: {abs(feet_area - inches_area)}")

# Test case for common pitfall: Default Depth
feet_default = calculate_sqft(10, 10, 1.0, 'ft', 'wardrobe') # 1.0 is default depth
inches_default = calculate_sqft(120, 120, 1.0, 'in', 'wardrobe') # 1.0 is default depth but in inches!

print(f"\nDefault Depth (Feet 10x10x1): {feet_default}")
print(f"Default Depth (Inches 120x120x1): {inches_default}")
print(f"Ratio: {feet_default / inches_default if inches_default != 0 else 0}")
