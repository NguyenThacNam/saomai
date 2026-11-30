# Cap nhat GIA san pham tren web (chi doi gia; ten, ma hieu, thong so, duong link giu nguyen).
#  1) File gia moi: khong co tieu de; dong 1..14 tuong ung STT 22..35 cua bao gia
#     (dong 15..22 la san pham chua co tren web, bo qua). Cot A = ten, cot C va D = 2 muc gia.
#     Moi san pham chon ngau nhien 1 trong 2 cot, chia DEU (7/7), seed co dinh nen chay lai ra cung ket qua.
#  2) MANUAL: gia nhap tay cho 4 san pham khong co trong file.
# Chay SAU tools/extract.py:
#   python tools/extract.py Bao-gia.xlsx data/products.json
#   python tools/apply_prices.py "giá mới sp.xlsx" data/products.json
import difflib, json, random, re, sys, unicodedata, openpyxl

PRICE_COLS = {3: 'cột C', 4: 'cột D'}
SEED = 20261130
FIRST_ROW, LAST_ROW = 1, 14
STT_OFFSET = 21  # dong 1 trong file = STT 22 cua bao gia
# Theo gia tren link tham khao cot P (sheet BG): inno.com.vn, qatmc.com (kiem tra 28/11/2026)
MANUAL = {13: 20_900_000, 14: 29_900_000, 17: 119_000_000, 18: 19_900_000}

def fold(s):
    s = unicodedata.normalize('NFD', str(s)).replace('đ', 'd').replace('Đ', 'D')
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()

def to_int(v):
    if isinstance(v, (int, float)):
        return int(round(v))
    digits = re.sub(r'[^0-9]', '', str(v))  # "13.168.197" -> 13168197
    if not digits:
        raise ValueError(f'khong doc duoc gia: {v!r}')
    return int(digits)

src, out = sys.argv[1], sys.argv[2]
ws = openpyxl.load_workbook(src, data_only=True).worksheets[0]
items = json.load(open(out, encoding='utf-8'))
by_stt = {p['stt']: p for p in items}

rows = list(range(FIRST_ROW, LAST_ROW + 1))
cols = [list(PRICE_COLS)[i % len(PRICE_COLS)] for i in range(len(rows))]
random.Random(SEED).shuffle(cols)

for r, col in zip(rows, cols):
    stt = r + STT_OFFSET
    p = by_stt[stt]
    name = ws.cell(r, 1).value
    sim = difflib.SequenceMatcher(None, fold(name), fold(p['name'])).ratio()
    if sim < 0.6:
        sys.exit(f'Dong {r}: "{name}" khong khop san pham STT {stt} "{p["name"]}" -> dung lai')
    old, p['price'] = p['price'], to_int(ws.cell(r, col).value)
    print(f"{stt}|{p['name']}|{old}|{PRICE_COLS[col]}|{p['price']}")

for stt, price in MANUAL.items():
    p = by_stt[stt]
    old, p['price'] = p['price'], price
    print(f"{stt}|{p['name']}|{old}|nhập tay|{price}")

json.dump(items, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
