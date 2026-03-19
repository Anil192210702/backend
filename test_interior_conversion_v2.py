
def check(length, height, depth, unit, work):
    name = work.lower()
    raw = length * height
    if name != 'ceiling': raw *= depth
    
    if unit == 'in':
        div = 144.0 if name == 'ceiling' else 1728.0
        return raw / div
    return raw

v_ft = check(10, 10, 10, 'ft', 'wardrobe')
v_in = check(120, 120, 120, 'in', 'wardrobe')
print(f"Volume: ft={v_ft}, in={v_in}, match={v_ft == v_in}")

a_ft = check(10, 10, 1, 'ft', 'ceiling')
a_in = check(120, 120, 12, 'in', 'ceiling')
print(f"Area: ft={a_ft}, in={a_in}, match={a_ft == a_in}")

# The suspected bug: Default depth 1.0
d_ft = check(10, 10, 1.0, 'ft', 'wardrobe')
d_in = check(120, 120, 1.0, 'in', 'wardrobe')
print(f"Default Depth: ft={d_ft}, in={d_in}, match={d_ft == d_in}")
