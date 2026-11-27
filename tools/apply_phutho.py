# Cap nhat GIA cua san pham tren web theo file danh muc Phu Tho (sheet dau tien).
# Chi cap nhat san pham DA CO tren web (khop theo STT), chi doi gia;
# khong them san pham moi, khong doi ten/ma hieu/thong so/duong link.
# Chia DEU 3 cot Gia 1 / Gia 2 / Gia 3 (I/J/K) cho cac san pham (lech nhau toi da 1),
# vi tri xao ngau nhien voi seed co dinh nen chay lai ra cung ket qua. Gia lam tron den dong.
# Chay SAU tools/extract.py:
#   python tools/extract.py Bao-gia.xlsx data/products.json
#   python tools/apply_phutho.py "DM_Phu_Tho_-_Innolink_-_gui__web-ban-chuan.xlsx" data/products.json
import json, random, sys, openpyxl

COLUMNS = {9: 'Giá 1', 10: 'Giá 2', 11: 'Giá 3'}
SEED = 2026

src, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src, data_only=True)  # doc gia tri da tinh cua cong thuc
ws = wb[wb.sheetnames[0]]
items = json.load(open(out, encoding='utf-8'))
by_stt = {p['stt']: p for p in items}
rng = random.Random(SEED)

hdr = next(r for r in range(1, 20) if str(ws.cell(r, 1).value).strip() == 'STT')
rows = []
for r in range(hdr + 1, ws.max_row + 1):
    try:
        stt = int(str(ws.cell(r, 1).value).strip())
    except (TypeError, ValueError):
        continue
    if stt in by_stt:
        rows.append((r, stt))
cols = [list(COLUMNS)[i % len(COLUMNS)] for i in range(len(rows))]
rng.shuffle(cols)
for (r, stt), col in zip(rows, cols):
    p = by_stt[stt]
    value = ws.cell(r, col).value
    if not isinstance(value, (int, float)):
        print(stt, 'KHONG CO GIA O', COLUMNS[col], '-> giu nguyen', p['price'])
        continue
    old = p['price']
    p['price'] = int(round(value))
    print(f"{stt}|{p['name']}|{old}|{COLUMNS[col]}|{p['price']}")

json.dump(items, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
