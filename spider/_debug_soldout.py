import sys, re, json, requests
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

url = 'https://www.showstart.com/artist/14051395'
resp = requests.get(url, headers={'User-Agent':'Mozilla/5.0'}, timeout=15)
html = resp.text

marker = 'window.__NUXT__='
pos = html.find(marker)
after = html[pos+len(marker):]

func_m = re.match(r'\(function\s*\(([^)]*)\)\s*\{', after)
params = [p.strip() for p in func_m.group(1).split(',') if p.strip()]

rest = after[func_m.end():]
ret_pos = rest.find('return ')
obj_start = rest.find('{', ret_pos)
depth = 0
for i in range(obj_start, len(rest)):
    if rest[i] == '{': depth += 1
    elif rest[i] == '}':
        depth -= 1
        if depth == 0:
            obj_end = i+1; break
obj_str = rest[obj_start:obj_end]

rest2 = rest[obj_end:].strip()
while rest2 and rest2[0] in ')} ':
    rest2 = rest2[1:].strip()
rest2 = rest2[1:]  # remove (
dp = 0
for i,ch in enumerate(rest2):
    if ch == '(': dp += 1
    elif ch == ')':
        if dp == 0:
            rest2 = rest2[:i]; break
        dp -= 1

args = []
cur = ''
dp = db = dbr = 0
instr = False
sc = None
for ch in rest2:
    if instr:
        if ch == '\\': cur += ch
        elif ch == sc: instr = False; cur += ch
        else: cur += ch
    elif ch in ("'", '"'):
        instr = True; sc = ch; cur += ch
    elif ch == '(': dp += 1; cur += ch
    elif ch == ')': dp -= 1; cur += ch
    elif ch == '[': db += 1; cur += ch
    elif ch == ']': db -= 1; cur += ch
    elif ch == '{': dbr += 1; cur += ch
    elif ch == '}': dbr -= 1; cur += ch
    elif ch == ',' and dp==0 and db==0 and dbr==0:
        args.append(cur.strip()); cur = ''
    else: cur += ch
if cur: args.append(cur.strip())

args_pairs = list(zip(params[:20], args[:20]))
print('Args (first 20):')
for p, a in args_pairs:
    print(f'  {p}: {str(a)[:60]}')

# Check activities for soldOut and price
idx = obj_str.find('activities:')
act_start = obj_str.find('[', idx)
act_end = obj_str.find(']', act_start)
act_str = obj_str[act_start:act_end+1]

# Find each activity object
acts = re.findall(r'\{.*?\}', act_str)
print(f'\nAll activities ({len(acts)}):')
for i, a in enumerate(acts):
    sold = ''
    m = re.search(r'soldOut["\x27]?\s*:\s*(\w+)', a)
    if m: sold = pm.get(m.group(1), m.group(1))
    price = ''
    m = re.search(r'price["\x27]?\s*:\s*["\x27]?(\w+?)["\x27]?[\s,]', a)
    if m: price = pm.get(m.group(1), m.group(1))
    title = ''
    m = re.search(r'title["\x27]?\s*:\s*["\x27]?(\w+?)["\x27]?[\s,]', a)
    if m: title = pm.get(m.group(1), m.group(1))
    showTime = ''
    m = re.search(r'showTime["\x27]?\s*:\s*["\x27]?(\w+?)["\x27]?[\s,]', a)
    if m: showTime = pm.get(m.group(1), m.group(1))
    print(f'  [{i}] soldOut={sold:5s} | price={str(price)[:20]:20s} | title={str(title)[:30]}')
