# Cap nhat data/products.json theo file danh muc Phu Tho (sheet THCS).
# Chi cap nhat san pham DA CO tren web (khop theo STT); khong them san pham moi.
# Giu nguyen slug (duong link) va anh. Chay SAU tools/extract.py:
#   python tools/extract.py Bao-gia.xlsx data/products.json
#   python tools/apply_phutho.py "DM Phu Tho - Innolink - gui _web.xlsx" data/products.json
import json, re, sys, openpyxl

PRICE_COL = 8  # cot H: Don gia truoc thue
ORIGIN = {'VN': 'Việt Nam', 'TQ': 'Trung Quốc'}

src, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
ws = wb[wb.sheetnames[0]]
items = json.load(open(out, encoding='utf-8'))
by_stt = {p['stt']: p for p in items}

hdr = next(r for r in range(1, 20) if str(ws.cell(r, 1).value).strip() == 'STT')
for r in range(hdr + 1, ws.max_row + 1):
    a = ws.cell(r, 1).value
    try:
        stt = int(str(a).strip())
    except (TypeError, ValueError):
        continue
    p = by_stt.get(stt)
    if not p:
        continue  # san pham chua co tren web: bo qua
    old_parts = [s.strip() for s in p['code_origin'].split('/')]
    d = re.sub(r'\s+', ' ', str(ws.cell(r, 4).value or '')).strip()
    model, _, brand = d.rpartition('/') if '/' in d else (d, '', '')
    if not brand:
        brand = old_parts[1] if len(old_parts) >= 3 else ''
    origin_code = str(ws.cell(r, 5).value or '').split('/')[0].strip().upper()
    origin = ORIGIN.get(origin_code, p['origin'])
    price = ws.cell(r, PRICE_COL).value
    before = (p['name'], p['code_origin'], p['price'])
    p['name'] = re.sub(r'\s+', ' ', str(ws.cell(r, 2).value)).strip()
    p['code_origin'] = '/'.join(x for x in (model.strip(), brand.strip(), origin) if x)
    p['origin'] = origin
    p['unit'] = str(ws.cell(r, 6).value or p['unit']).strip()
    if ws.cell(r, 3).value:
        p['spec'] = str(ws.cell(r, 3).value).strip()
    if isinstance(price, (int, float)) or str(price).strip().isdigit():
        p['price'] = int(round(float(price)))
    print(stt, '|', before[2], '->', p['price'], '|', before[1], '->', p['code_origin'],
          '|', '' if before[0] == p['name'] else f"{before[0]} -> {p['name']}")

json.dump(items, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
