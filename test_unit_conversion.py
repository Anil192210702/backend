
def calculate_area(built_up_area, unit, floors):
    built_up_area_sqft = built_up_area
    if unit == 'sqm':
        built_up_area_sqft = built_up_area * 10.764262648
        
    area = built_up_area_sqft * (floors + 1)
    return area

# Test cases
test_sqft = calculate_area(1.0, 'sqft', 1)
test_sqm = calculate_area(0.0929, 'sqm', 1)

print(f"1.0 sq. feet (G+1) area: {test_sqft}")
print(f"0.0929 sq. meter (G+1) area: {test_sqm}")
print(f"Difference: {abs(test_sqft - test_sqm)}")

if abs(test_sqft - test_sqm) < 0.0001:
    print("Verification SUCCESS: Results are equivalent.")
else:
    print("Verification FAILED: Results differ significantly.")
