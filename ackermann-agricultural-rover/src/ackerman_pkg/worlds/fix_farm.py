import re

with open('farm.sdf', 'r') as f:
    content = f.read()

count = 0
def repl(m):
    global count
    count += 1
    return f'visual name="v_{count}"'

# This replaces all visual name="visual" with unique IDs
new_content = re.sub(r'visual name=[\'"]visual[\'"]', repl, content)

# This also fixes collision names, which often cause the same crash
coll_count = 0
def repl_coll(m):
    global coll_count
    coll_count += 1
    return f'collision name="c_{coll_count}"'

new_content = re.sub(r'collision name=[\'"]collision[\'"]', repl_coll, new_content)

with open('farm_fixed.sdf', 'w') as f:
    f.write(new_content)

print(f"Success! Created farm_fixed.sdf with {count} unique visuals and {coll_count} collisions.")
