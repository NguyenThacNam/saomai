# Tai anh san pham -> public/images/products/<slug>/<n>.jpg + data/image_sources.json
# Chay: python tools/fetch_images.py   (tu thu muc goc du an)
import io, json, os, time, urllib.request
from PIL import Image
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# kind: exact = dung model trong bao gia ; similar = cung dong san pham, khac bien the
SOURCES = {
 "tu-sac-di-dong": ("exact", "https://inno.com.vn/tu-sac-di-dong-innosmart-16-khay-tsscc-16sl/", [
    "https://inno.com.vn/wp-content/uploads/2025/10/Tu-sac-di-dong-INNOSMART.webp",
    "https://inno.com.vn/wp-content/uploads/2025/10/Tu-sac-di-dong-INNOSMART-1.webp"]),
 "camera-truyen-hinh-qa-uh4010x": ("exact", "https://qatmc.com/camera-tri-tue-nhan-tao-ai-tracking-qa-uh4010x.html", [
    "https://qatmc.com/wp-content/uploads/2025/02/1774949002-1.jpg",
    "https://qatmc.com/wp-content/uploads/2025/02/1774949096.jpg"]),
 "man-hinh-tuong-tac-86inch": ("exact", "https://qatmc.com/man-hinh-tuong-tac-86%e2%80%b3-qa-smarttouch.html", [
    "https://qatmc.com/wp-content/uploads/2025/04/z3846013616701_d427fd18c9d77726322fb7d50ed9fd81.jpg"]),
 "camera-vat-the-da-nang-qa13500-4k": ("exact", "https://qatmc.com/may-camera-vat-the-qa13500-4k.html", [
    "https://qatmc.com/wp-content/uploads/2025/02/12.png",
    "https://qatmc.com/wp-content/uploads/2025/02/13.png",
    "https://qatmc.com/wp-content/uploads/2025/02/114.jpg",
    "https://qatmc.com/wp-content/uploads/2025/02/12345_1.png"]),
 "kinh-hien-vi-quang-hoc-va-bo-lam-tieu-ban": ("similar", "https://www.cnoec.com/quality-12388889-a11-1303-led-lamp-15w-biological-microscope-quadruple-revolving-nosepiece", [
    "https://www.cnoec.com/photo/pl25581629-a11_1303_led_lamp_15w_biological_microscope_quadruple_revolving_nosepiece.jpg"]),
 "bo-cam-bien-do-luong-so-da-thong-so": ("exact", "https://einsteinworld.com/product/einsteintablet3/", [
    "https://einsteinworld.com/ew/wp-content/uploads/Screenshot-2024-11-18-at-12.44.41.png"]),
 "may-in-3d-giao-duc-kem-nhua-in": ("exact", "https://top3dshop.com/product/flashforge-adventurer-5m-3d-printer", [
    "https://top3dshop.com/image/cache/catalog/products/image/flashforge-adventurer-5m-gallery-3-800x600.webp",
    "https://top3dshop.com/image/cache/catalog/products/image/flashforge-adventurer-5m-gallery-2-800x600.webp"]),
 "may-cat-laser-de-ban-an-toan-lop-hoc": ("exact", "https://www.matterhackers.com/store/l/two-trees-ttc450-pro-cnc-machine", [
    "https://ib-eec.com/uploads/images/TTC450%20PRO%20M%C3%A1y%20c%E1%BA%AFt%2C%20kh%E1%BA%AFc%20laser%20(%C4%91%E1%BB%83%20b%C3%A0n%2C%20an%20to%C3%A0n%20l%E1%BB%9Bp%20h%E1%BB%8Dc).jpg",
    "https://img.matterhackers.com/g/Z3M6Ly9taC1wcm9kdWN0LWltYWdlcy9wcm9kL2EwYzViNTdlLWRiMGYtNGJmZC05NzU1LTY4NDQ4OWJlZjAzNw=e365-w1200-h630-c0xffffff-rj-pd"]),
 "bo-mo-hinh-co-hoc-va-truyen-dong-ky-thuat": ("exact", "https://ib-eec.com/product/stem-cong-nghe/bo-mo-hinh-co-cau-chuyen-dong-co-hoc-va-truyen-dong-3173", [
    "https://ib-eec.com/uploads/images/B%E1%BB%99%20m%C3%B4%20h%C3%ACnh%20c%C6%A1%20h%E1%BB%8Dc%20v%C3%A0%20truy%E1%BB%81n%20%C4%91%E1%BB%99ng%20k%E1%BB%B9%20thu%E1%BA%ADt%20(l%E1%BA%AFp%20r%C3%A1p%2C%20tr%E1%BB%B1c%20quan%20h%C3%B3a%20nguy%C3%AAn%20l%C3%BD).jpg"]),
 "bo-thi-nghiem-nang-luong-tai-tao": ("similar", "https://www.kelsun-cn.com/product-hydroelectric-power-demonstration-hydropower-water-turbine-generation-model", [
    "https://sc04.alicdn.com/kf/H4efd630cac8448e7afac22d6e266a5aag.jpg",
    "https://sc04.alicdn.com/kf/H828990e0f17e40aa8ff7a60d450fba88c.jpg"]),
 "bo-co-cau-va-truyen-dong-co-khi-che-tao": ("similar", "https://www.keyestudio.com/products/free-shipping-keyestudio-4wd-smart-robot-car-chassis-kits-for-arduino-robot-car", [
    "https://www.keyestudio.com/u_file/1811/products/16/31703a674d.jpg"]),
 "bo-hoc-lieu-lap-trinh-va-tu-duy-thuat-toan": ("exact", "https://www.keyestudio.com/products/keyestudio-kidsbits-maker-educational-esp32-coding-box-v20-starter-kit-support-kidsblock-desktop-micropython-programming", [
    "https://www.keyestudio.com/u_file/2503/products/08/bd2c1e9813.jpg"]),
}
manifest = {}
for slug, (kind, page, urls) in SOURCES.items():
    d = os.path.join(ROOT, "public", "images", "products", slug); os.makedirs(d, exist_ok=True)
    saved = []
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA, "Referer": page})
            raw = urllib.request.urlopen(req, timeout=40).read()
            im = Image.open(io.BytesIO(raw)); im.load()
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.split()[3]); im = bg
            im = im.convert("RGB"); im.thumbnail((1400, 1400))
            name = f"{len(saved)+1}.jpg"; im.save(os.path.join(d, name), "JPEG", quality=88)
            saved.append({"file": f"images/products/{slug}/{name}", "url": u, "w": im.width, "h": im.height})
            print("OK ", slug, name, im.size)
        except Exception as e:
            print("ERR", slug, u[-60:], e)
        time.sleep(1)
    manifest[slug] = {"match": kind, "source_page": page, "images": saved}
json.dump(manifest, open(os.path.join(ROOT, "data", "image_sources.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
