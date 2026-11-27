# Cap nhat GIA san pham tren web (chi doi gia; ten, ma hieu, thong so, duong link giu nguyen).
#  1) File "22 sp.xlsx": dong STT 1..22 tuong ung STT 22..43 cua bao gia; web chi co den STT 35.
#     Moi san pham lay dung cot Gia 1/2/3 da chot truoc day (xem CHOICE, khop nhan trong sheet check-hang).
#  2) MANUAL: gia nhap tay cho cac san pham khong co trong file.
# Chay SAU tools/extract.py:
#   python tools/extract.py Bao-gia.xlsx data/products.json
#   python tools/apply_prices.py "22 sp.xlsx" data/products.json
import difflib, json, sys, unicodedata, openpyxl

CHOICE = {22: 'Giá 1', 23: 'Giá 1', 24: 'Giá 3', 25: 'Giá 2', 26: 'Giá 1', 27: 'Giá 2', 28: 'Giá 2',
          29: 'Giá 1', 30: 'Giá 1', 31: 'Giá 2', 32: 'Giá 3', 33: 'Giá 3', 34: 'Giá 3', 35: 'Giá 2'}
MANUAL = {13: 21_750_000, 14: 21_340_000, 17: 77_100_000, 18: 15_005_000}
STT_OFFSET = 21  # dong STT 1 trong file = STT 22 cua bao gia

def fold(s):
    s = unicodedata.normalize('NFD', str(s)).replace('đ', 'd').replace('Đ', 'D')
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()

src, out = sys.argv[1], sys.argv[2]
ws = openpyxl.load_workbook(src, data_only=True).worksheets[0]
cols = {str(ws.cell(1, c).value).strip(): c for c in range(1, ws.max_column + 1)}
items = json.load(open(out, encoding='utf-8'))
by_stt = {p['stt']: p for p in items}

for r in range(2, ws.max_row + 1):
    try:
        stt = int(ws.cell(r, 1).value) + STT_OFFSET
    except (TypeError, ValueError):
        continue
    p = by_stt.get(stt)
    if not p:
        continue
    name = ws.cell(r, cols['Hạng mục']).value
    sim = difflib.SequenceMatcher(None, fold(name), fold(p['name'])).ratio()
    if sim < 0.6:
        sys.exit(f'Dong {r}: "{name}" khong khop san pham STT {stt} "{p["name"]}" -> dung lai')
    col = CHOICE[stt]
    old, p['price'] = p['price'], int(round(float(ws.cell(r, cols[col]).value)))
    print(f"{stt}|{p['name']}|{old}|{col}|{p['price']}")

for stt, price in MANUAL.items():
    p = by_stt[stt]
    old, p['price'] = p['price'], price
    print(f"{stt}|{p['name']}|{old}|nhập tay|{price}")

json.dump(items, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
