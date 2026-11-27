"""ساخت آیکن ویندوز (بدون پس‌زمینه و درشت) از resources/icon.png"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

src = next((c for c in ['resources/icon.png', 'www/assets/logo.png'] if os.path.exists(c)), None)
if not src:
    print('no icon found'); sys.exit(0)

im = Image.open(src).convert('RGBA')
flat = Image.new('RGB', im.size, (255, 255, 255))
flat.paste(im, mask=im.getchannel('A'))
a = np.asarray(flat).astype(np.int16)
has_alpha = np.asarray(im.getchannel('A')).min() < 250

if has_alpha:
    out = im  # آیکن از قبل شفاف است
else:
    minc, maxc = a.min(axis=2), a.max(axis=2)
    pastel = (minc >= 185) & ((maxc - minc) <= 70)          # سفید و سایه‌ی کم‌رنگ
    lab, _ = ndi.label(pastel)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, border[border > 0])                   # پس‌زمینه‌ی بیرونی
    strict = minc >= 238
    lab2, n2 = ndi.label(strict)
    sizes = ndi.sum(strict, lab2, range(1, n2 + 1))
    for i, s in enumerate(sizes, 1):                        # سوراخ‌های داخل لوگو
        if s > 1500:
            bg |= ndi.binary_dilation(lab2 == i, iterations=2)
    alpha = (~bg).astype(np.uint8) * 255
    al = Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    out = Image.fromarray(np.dstack([np.asarray(flat), np.asarray(al)]).astype(np.uint8), 'RGBA')

bb = out.getchannel('A').point(lambda v: 255 if v > 10 else 0).getbbox()
if bb:
    out = out.crop(bb)
s = max(out.size)
sq = Image.new('RGBA', (s, s), (0, 0, 0, 0))
sq.alpha_composite(out, ((s - out.width) // 2, (s - out.height) // 2))
# حاشیه‌ی بسیار کم تا آیکن روی دسکتاپ درشت دیده شود
pad = round(s * 0.02)
big = Image.new('RGBA', (s + 2 * pad, s + 2 * pad), (0, 0, 0, 0))
big.alpha_composite(sq, (pad, pad))
os.makedirs('desktop/build', exist_ok=True)
big.resize((256, 256), Image.LANCZOS).save(
    'desktop/build/icon.ico', sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
big.resize((512, 512), Image.LANCZOS).save('desktop/build/icon-preview.png')
print('icon.ico created')