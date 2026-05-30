import sys, re, requests
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def parse_nuxt(html):
    marker = 'window.__NUXT__='
    pos = html.find(marker)
    after = html[pos+len(marker):]
    func_m = re.match(r'\(function\s*\(([^)]*)\)', after)
    if not func_m:
        return None, None, None
    params = [p.strip() for p in func_m.group(1).split(',') if p.strip()]

    rest = after[func_m.end():]
    brace_start = rest.find('{')
    depth = 0
    for i in range(brace_start, len(rest)):
        if rest[i] == '{': depth += 1
        elif rest[i] == '}':
            depth -= 1
            if depth == 0:
                obj_end = i
                break
    obj_str = rest[brace_start:obj_end+1]

    rest2 = rest[obj_end+1:].strip()
    while rest2 and rest2[0] in ')} ':
        rest2 = rest2[1:].strip()

    if not rest2.startswith('('):
        return params, None, obj_str

    rest2 = rest2[1:]  # remove opening (
    dp = 0
    for i,ch in enumerate(rest2):
        if ch == '(': dp += 1
        elif ch == ')':
            if dp == 0:
                rest2 = rest2[:i]
                break
            dp -= 1

    args = []
    current = ''
    dp = db = dbr = 0
    instr = False
    sc = None
    for ch in rest2:
        if instr:
            if ch == '\\': current += ch
            elif ch == sc: instr = False; current += ch
            else: current += ch
        elif ch in ("'", '"'):
            instr = True; sc = ch; current += ch
        elif ch == '(': dp += 1; current += ch
        elif ch == ')': dp -= 1; current += ch
        elif ch == '[': db += 1; current += ch
        elif ch == ']': db -= 1; current += ch
        elif ch == '{': dbr += 1; current += ch
        elif ch == '}': dbr -= 1; current += ch
        elif ch == ',' and dp==0 and db==0 and dbr==0:
            args.append(current.strip()); current = ''
        else: current += ch
    if current: args.append(current.strip())

    return params, args, obj_str

for eid, label in [(298067, 'ON SALE'), (299052, 'SOLD OUT at artist level'), (297167, 'ON SALE'), (298980, 'SOLD OUT')]:
    resp = requests.get(f'https://www.showstart.com/event/{eid}',
        headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.showstart.com/'}, timeout=15)
    params, args, obj_str = parse_nuxt(resp.text)
    if not params:
        print(f'Event {eid}: no NUXT'); continue
    pm = dict(zip(params, args)) if args else {}
    print(f'\n=== Event {eid} ({label}) ===')

    idx = obj_str.find('tickets:')
    if idx < 0: print('No tickets'); continue
    tkt_block = obj_str[idx:obj_str.find(']', idx)+1]

    tickets = re.findall(r'\{(.*?)\}', tkt_block)
    for t in tickets:
        name = ''
        m = re.search(r'ticketName["\x27]?:\s*["\x27]?(.+?)(?:["\x27]|\s*[,}])', t)
        if m: name = pm.get(m.group(1), m.group(1)) if m.group(1) in params else m.group(1)
        name = name.strip('"\'\\\'')

        status = ''
        m = re.search(r'status["\x27]?:\s*["\x27]?(.+?)(?:["\x27]|\s*[,}])', t)
        if m: status = pm.get(m.group(1), m.group(1)) if m.group(1) in params else m.group(1)

        price = ''
        m = re.search(r'sellPriceStr["\x27]?:\s*["\x27]?(.+?)(?:["\x27]|\s*[,}])', t)
        if m: price = pm.get(m.group(1), m.group(1)) if m.group(1) in params else m.group(1)

        end = ''
        m = re.search(r'endTime["\x27]?:\s*["\x27]?(.+?)(?:["\x27]|\s*[,}])', t)
        if m: end = pm.get(m.group(1), m.group(1)) if m.group(1) in params else m.group(1)
        end = end.strip('"\'\\\'')

        print(f'  {name:25s} | price={str(price):6s} | status={str(status):5s} | saleEnd={end}')
