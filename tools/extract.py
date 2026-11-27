# Trich xuat san pham co cot B = "Nam" tu sheet BG -> data/products.json
# Gia ban: o so nam o cot B, ngay ben duoi chu "Nam" (truoc dong san pham ke tiep)
import openpyxl, json, re, sys, unicodedata
src, out = sys.argv[1], sys.argv[2]
ws = openpyxl.load_workbook(src)['BG']
def slug(s):
    s = unicodedata.normalize('NFD', s.replace('đ','d').replace('Đ','D'))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')
rows = [r for r in range(10, 419) if ws.cell(r,1).value is not None]
rows.append(419)
def sale_price(r, nxt):
    for k in range(r+1, nxt):
        v = ws.cell(k,2).value
        if v is None: continue
        if isinstance(v, str) and v.strip().lower().startswith('http'): continue  # bo qua link san pham
        if isinstance(v,(int,float)): return int(round(v))
        d = re.sub(r'[^0-9]', '', str(v))
        if d: return int(d)
    return None
# Dong chua co gia o cot B: lay don gia chua VAT (cot J) cong them khoan nay
FALLBACK_MARKUP = 300_000
items = []
for i, r in enumerate(rows[:-1]):
    if (ws.cell(r,2).value or '').strip() != 'Nam': continue
    spec = '\n'.join(str(ws.cell(k,4).value).rstrip() for k in range(r, rows[i+1]) if ws.cell(k,4).value)
    parts = [p.strip() for p in str(ws.cell(r,5).value).split('/')]
    name = str(ws.cell(r,3).value).strip().strip('*:').strip()
    link = ws.cell(r,16)
    items.append({
        'stt': int(ws.cell(r,1).value), 'slug': slug(name), 'name': name,
        'code_origin': str(ws.cell(r,5).value).strip(), 'origin': parts[-1],
        'unit': ws.cell(r,7).value, 'vat': ws.cell(r,8).value,
        'price': sale_price(r, rows[i+1]) or (int(round(ws.cell(r,10).value)) + FALLBACK_MARKUP if ws.cell(r,10).value else None), 'cost_price': ws.cell(r,10).value, 'ref_price': ws.cell(r,15).value,
        'ref_link': link.hyperlink.target if link.hyperlink else None,
        'spec': spec, 'excel_row': r,
    })
for it in items: print(it['stt'], '|', it['price'], '|', round(it['price']/it['cost_price'],2) if it['price'] else '-', '|', it['name'])
print(len(items), 'san pham')
# Khong ghi gia von / gia tham khao ra file du lieu cua web
for it in items:
    for k in ('cost_price','ref_price','ref_link','vat'): it.pop(k, None)
json.dump(items, open(out,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
