import sys, re, requests
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def parse_nuxt_args(html):
    marker = 'window.__NUXT__='
    pos = html.find(marker)
    after = html[pos+len(marker):]
    func_m = re.match(r'\(function\s*\(([^)]*)\)', after)
    if not func_m: return None, None
    params = [p.strip() for p in func_m.group(1).split(',') if p.strip()]

    rest = after[func_m.end():]
    # find return object
    brace_start = rest.find('{')
    depth = 0
    for i in range(brace_start, len(rest)):
        if rest[i] == '{': depth += 1
        elif rest[i] == '}':
            depth -= 1
            if depth == 0:
                obj_end = i
                break

    rest2 = rest[obj_end+1:].strip()
    while rest2 and rest2[0] in ')} ': rest2 = rest2[1:].strip()

    if not rest2.startswith('('): return params, None

    args_str = rest2[1:]
    dp = 0
    for i,ch in enumerate(args_str):
        if ch == '(': dp += 1
        elif ch == ')':
            if dp == 0:
                args_str = args_str[:i]
                break
            dp -= 1

    args = []
    current = ''
    dp = db = dbr = 0
    instr = False
    sc = None
    for ch in args_str:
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

    return params, args

for eid in [299052, 298980, 287992, 298067, 297167, 298463]:
    resp = requests.get(f'https://www.showstart.com/event/{eid}',
        headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.showstart.com/'}, timeout=15)
    html = resp.text
    params, args = parse_nuxt_args(html)
    if not params:
        print(f'Event {eid}: no NUXT')
        continue
    param_map = dict(zip(params, args)) if args else {}

    # Find ticket status params
    marker = 'window.__NUXT__='
    pos = html.find(marker)
    after = html[pos+len(marker):]
    tickets_section = re.search(r'tickets:\[(.*?)\]', after)
    if not tickets_section:
        print(f'Event {eid}: no tickets section')
        continue
    tstr = tickets_section.group(1)

    # extract per-ticket info
    ticket_blocks = re.findall(r'\{(.*?)\}', tstr)

    print(f'Event {eid}:')
    for tb in ticket_blocks:
        tn = re.search(r'ticketName:(\w+)', tb)
        st = re.search(r'status:(\w+)', tb)
        sp = re.search(r'sellPriceStr:(\w+)', tb)
        op = re.search(r'originalPriceStr:(\w+)', tb)
        n = param_map.get(tn.group(1), '?') if tn else '?'
        s = param_map.get(st.group(1), '?') if st else '?'
        spv = param_map.get(sp.group(1), '?') if sp else '?'
        opv = param_map.get(op.group(1), '?') if op else '?'
        print(f'  {n} | price={spv} | status={s}')
    print()
