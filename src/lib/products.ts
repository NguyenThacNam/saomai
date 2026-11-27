import raw from '../../data/products.json';
import imageSources from '../../data/image_sources.json';

export interface Category {
  id: string;
  name: string;
  color: string;
}

export const categories: Category[] = [
  { id: 'lop-hoc', name: 'Lớp học thông minh', color: '#0b57c2' },
  { id: 'khoa-hoc', name: 'Thí nghiệm khoa học', color: '#6c2a91' },
  { id: 'co-khi', name: 'Cơ khí và chế tạo', color: '#d9760a' },
  { id: 'che-tao-so', name: 'Chế tạo số và điện tử', color: '#0e8577' },
];

// Phân nhóm theo STT trong báo giá
const categoryByStt: Record<number, string> = {
  13: 'lop-hoc', 14: 'lop-hoc', 17: 'lop-hoc', 18: 'lop-hoc',
  22: 'khoa-hoc', 23: 'khoa-hoc', 24: 'khoa-hoc', 25: 'khoa-hoc', 26: 'khoa-hoc',
  27: 'co-khi', 28: 'co-khi', 31: 'co-khi', 32: 'co-khi', 33: 'co-khi',
  29: 'che-tao-so', 30: 'che-tao-so', 34: 'che-tao-so', 35: 'che-tao-so',
};

export interface SpecGroup {
  title: string;
  items: { text: string; sub: boolean }[];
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
  for (const line of lines) {
    if (line.startsWith('*')) {
      const title = line.replace(/^\*+\s*/, '').replace(/[:;]\s*$/, '');
      groups.push({ title, items: [] });
      continue;
    }
    const sub = /^[▪+•]/.test(line);
    const text = line.replace(/^[-▪+•]\s*/, '').replace(/;\s*$/, '');
    if (text) groups[groups.length - 1].items.push({ text, sub });
  }
  return groups.filter((g) => g.title || g.items.length);
}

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
    specGroups: parseSpec(p.spec),
    searchText: fold([p.name, model, brand, p.origin, category.name, p.spec].join(' ')).replace(/\s+/g, ' '),
  };
});

export function formatPrice(n: number | null): string {
  if (n === null) return 'Liên hệ';
  return n.toLocaleString('vi-VN') + ' ₫';
}
