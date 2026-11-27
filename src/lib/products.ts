import raw from '../../data/products.json';
import imageSources from '../../data/image_sources.json';

export interface Category {
  id: string;
  name: string;
  color: string;
  blurb: string;
}

export const categories: Category[] = [
  { id: 'lop-hoc', name: 'Lớp học thông minh', color: '#0b57c2', blurb: 'Trình chiếu, ghi hình bài giảng và sạc thiết bị cho cả lớp.' },
  { id: 'khoa-hoc', name: 'Thí nghiệm khoa học', color: '#0d7a55', blurb: 'Dụng cụ đo, kính hiển vi và bộ thí nghiệm cho môn Khoa học tự nhiên.' },
  { id: 'co-khi', name: 'Cơ khí và chế tạo', color: '#c2540a', blurb: 'Mô hình truyền động, dụng cụ cầm tay và máy gia công cho giờ thực hành.' },
  { id: 'che-tao-so', name: 'Chế tạo số và điện tử', color: '#6c2a91', blurb: 'In 3D, gia công CNC, linh kiện điện tử và bộ học lập trình.' },
];

// Ảnh minh họa phòng học STEM dùng cho sản phẩm chưa có ảnh riêng.
// Mỗi sản phẩm lấy một vùng khác nhau của ảnh (object-position) để lưới không lặp y hệt.
export const ILLUSTRATION = '/images/minh-hoa/phong-hoc-stem.jpg';
const illustrationFocus = ['18% 92%', '86% 92%', '40% 80%', '66% 36%', '62% 74%', '96% 42%'];

// Phân nhóm theo STT trong báo giá
const categoryByStt: Record<number, string> = {
  13: 'lop-hoc', 14: 'lop-hoc', 17: 'lop-hoc', 18: 'lop-hoc',
  22: 'khoa-hoc', 23: 'khoa-hoc', 24: 'khoa-hoc', 25: 'khoa-hoc', 26: 'khoa-hoc',
  27: 'co-khi', 28: 'co-khi', 31: 'co-khi', 32: 'co-khi', 33: 'co-khi',
  29: 'che-tao-so', 30: 'che-tao-so', 34: 'che-tao-so', 35: 'che-tao-so',
};

export interface SpecGroup {
  title: string;
  items: { key: string; text: string; sub: boolean }[];
}

export interface Product {
  slug: string;
  name: string;
  model: string;
  brand: string;
  origin: string;
  unit: string;
  /** Giá bán lấy từ cột B (ô dưới chữ "Nam"); null = chưa có giá, web hiện "Liên hệ" */
  price: number | null;
  category: Category;
  images: string[];
  imageIsSimilar: boolean;
  /** Có giá trị khi sản phẩm chưa có ảnh riêng: vị trí cắt trong ảnh minh họa */
  illustrationFocus: string | null;
  specGroups: SpecGroup[];
  searchText: string;
}

/** Bỏ dấu tiếng Việt để tìm kiếm không phân biệt dấu. */
export function fold(s: string): string {
  return s
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .toLowerCase();
}

function parseSpec(spec: string): SpecGroup[] {
  const lines = spec.split('\n').map((l) => l.trim()).filter(Boolean);
  // Dòng đầu thường lặp lại tên sản phẩm
  if (lines[0]?.startsWith('*')) lines.shift();
  const groups: SpecGroup[] = [{ title: '', items: [] }];
  const current = () => groups[groups.length - 1];

  // Một dòng trong Excel thường gộp nhiều ý: tách theo "; " (dòng dài) hoặc "./" "/-"
  const push = (raw: string, sub: boolean) => {
    const cleaned = raw.replace(/^[-▪+•]\s*/, '').trim();
    if (!cleaned) return;
    let parts = cleaned.split(/\.\/\s*|\/\s*-\s*/);
    parts = parts.flatMap((t) => (t.length > 110 && t.includes('; ') ? t.split(/;\s+/) : [t]));
    for (let t of parts) {
      t = t.replace(/^[-–•▪+]\s*/, '').replace(/[;.,]\s*$/, '').trim();
      if (!t) continue;
      const m = t.match(/^([^:()]{2,40}):\s*(.+)$/);
      if (m) current().items.push({ key: m[1].trim(), text: m[2].trim(), sub });
      else current().items.push({ key: '', text: t, sub });
    }
  };

  for (const line of lines) {
    if (line.startsWith('*')) {
      const body = line.replace(/^\*+\s*/, '');
      const m = body.match(/^([^:]{2,60}):\s*(.*)$/);
      if (m) {
        groups.push({ title: m[1].trim(), items: [] });
        if (m[2]) push(m[2], false);
      } else {
        groups.push({ title: body.replace(/[:;.]\s*$/, ''), items: [] });
      }
      continue;
    }
    push(line, /^[▪+•]/.test(line));
  }
  return groups.filter((g) => g.title || g.items.length);
}

let illustrationIndex = 0;
export const products: Product[] = (raw as any[]).map((p) => {
  const parts = String(p.code_origin).split('/').map((s: string) => s.trim());
  const src = (imageSources as Record<string, any>)[p.slug];
  const category = categories.find((c) => c.id === categoryByStt[p.stt]) ?? categories[0];
  const model = parts[0];
  const brand = parts.length >= 3 ? parts[1] : '';
  return {
    slug: p.slug,
    name: p.name,
    model,
    brand,
    origin: p.origin,
    unit: p.unit,
    price: typeof p.price === 'number' ? p.price : null,
    category,
    images: src ? src.images.map((i: any) => '/' + i.file) : [],
    imageIsSimilar: src?.match === 'similar',
    illustrationFocus: src?.images?.length ? null : illustrationFocus[illustrationIndex++ % illustrationFocus.length],
    specGroups: parseSpec(p.spec),
    searchText: fold([p.name, model, brand, p.origin, category.name, p.spec].join(' ')).replace(/\s+/g, ' '),
  };
});

export function formatPrice(n: number | null): string {
  if (n === null) return 'Liên hệ';
  return n.toLocaleString('vi-VN') + ' ₫';
}
