import re

path = r"tire-data\gen_dynamic.py"
lines = open(path, encoding="utf-8").read().splitlines(keepends=False)

# locate PRESETS block
start = next(i for i, l in enumerate(lines) if l.startswith("PRESETS = ["))
end = next(i for i in range(start + 1, len(lines)) if lines[i].rstrip() == "]")

body = lines[start + 1 : end]  # includes comments and tuple lines
tuples = [l for l in body if l.lstrip().startswith('("')]
others = [l for l in body if not l.lstrip().startswith('("')]  # keep as header comments

# desired brand order; preserve first-appearance order for any unseen brand
order = ["Honda", "Yamaha", "Kawasaki", "Suzuki", "KTM", "Ducati", "BMW", "Triumph", "Aprilia", "CFMoto"]
seen = []
for l in tuples:
    b = re.match(r'\s*\(\s*"([^"]+)"', l).group(1)
    if b not in seen:
        seen.append(b)
for b in seen:
    if b not in order:
        order.append(b)

rank = {b: i for i, b in enumerate(order)}
groups = {}
for l in tuples:
    b = re.match(r'\s*\(\s*"([^"]+)"', l).group(1)
    groups.setdefault(b, []).append(l)

new_body = others + []  # header comments stay on top
for b in order:
    new_body.extend(groups[b])

lines[start + 1 : end] = new_body
open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")

from collections import Counter
c = Counter(re.match(r'\s*\(\s*"([^"]+)"', l).group(1) for l in tuples)
print("total presets:", len(tuples))
for b in order:
    print(f"{b}: {c[b]}")