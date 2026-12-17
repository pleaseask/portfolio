# 把網站轉成 PDF 用的副本：圖片依用途縮小成 jpg，檔案才小。
import sys, os, re, shutil
from PIL import Image
if sys.argv[1] == '--finish':  # 第二步：Edge 印出來的 PDF 補上標題、壓一次，存成正式檔名
    import pymupdf
    out = os.path.join(sys.argv[3], '林煌耆_遊戲企劃作品集.pdf')
    d = pymupdf.open(sys.argv[2])
    d.set_metadata({'title': '林煌耆｜遊戲企劃作品與經歷', 'author': '林煌耆', 'subject': '遊戲企劃作品集', 'creator': '', 'producer': ''})
    d.save(out, garbage=4, deflate=True, use_objstms=1)
    print(out, len(d), 'pages', round(os.path.getsize(out) / 1e6, 2), 'MB')
    sys.exit()
REPO, OUT = sys.argv[1], sys.argv[2]
SIZES = {'pm': (1040, 64), 'pb': (760, 62), 'pf': (600, 64), 'pt': (400, 58)}  # 主圖、得獎圖、代表作卡、縮圖：(最長寬, 品質)
if len(sys.argv) > 3:
    k = float(sys.argv[3]); SIZES = {a: (int(w * k), q) for a, (w, q) in SIZES.items()}
shutil.rmtree(OUT, ignore_errors=True)
for d in SIZES: os.makedirs(os.path.join(OUT, d))
html = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
used = set()
def use(kind, name):
    used.add((kind, name)); return f'{kind}/{name}.jpg'
def swap(kind):
    return lambda m: re.sub(r'img/([\w-]+)\.webp', lambda n: use(kind, n.group(1)), m.group(0))
# 卡片牆列印時不印：整塊拿掉，圖就不會被載入
html = re.sub(r'<div class="wall no-print">.*?</div>(?=\s*(?:<h2|<p|<nav|<table|\{|</section))', '', html, flags=re.S)
html = re.sub(r'<figure class="shot main">.*?</figure>', swap('pm'), html, flags=re.S)
html = re.sub(r'<div class="thumbs big">.*?</div>', swap('pb'), html, flags=re.S)
html = re.sub(r'<span class="cab-screen">.*?</span>', swap('pf'), html, flags=re.S)
html = re.sub(r'img/([\w-]+)\.webp', lambda n: use('pt', n.group(1)), html)
html = html.replace(' loading="lazy"', '')
# 「我怎麼用 AI 工作」搬到第一頁（總覽後面）
m = re.search(r'<section class="view" id="ways".*?</section>', html, flags=re.S)
html = html.replace(m.group(0), ''); h = re.search(r'<section class="view on" id="home".*?</section>', html, flags=re.S)
html = html.replace(h.group(0), h.group(0) + m.group(0))
assert 'class="view co pb" id="co-now"' in html; html = html.replace('class="view co pb" id="co-now"', 'class="view co" id="co-now"')  # 現職接在同一頁
# 字型改用本機做好的靜態字型（只含用到的字），PDF 才小
html = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', html)
FACES = [('Noto Sans TC', 400, 'sans-400'), ('Noto Sans TC', 500, 'sans-500'), ('Noto Sans TC', 700, 'sans-700'), ('Noto Serif TC', 700, 'serif-700'), ('Noto Serif TC', 900, 'serif-900')]
css = ''.join(f'@font-face{{font-family:"{f}";font-weight:{w};src:url(font/{n}.ttf) format("truetype");}}' for f, w, n in FACES)
html, k = re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', '<style>' + css + '</style>', html); assert k == 1
import html as H
text = H.unescape(re.sub(r'<(script|style)\b.*?</\1>', ' ', html, flags=re.S)); text = re.sub(r'<[^>]+>', ' ', text)
chars = ''.join(sorted(set(text) | set('0123456789/ ·…、。「」《》（）')))
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer
os.makedirs(os.path.join(OUT, 'font'))
for src, fam in (('NotoSansTC-VF.ttf', 'sans'), ('NotoSerifTC-VF.ttf', 'serif')):
    opt = subset.Options(); opt.layout_features = ['kern', 'liga', 'locl', 'ccmp', 'mark', 'mkmk']; opt.hinting = False; opt.notdef_outline = True; opt.name_IDs = ['*']
    for f, w, n in FACES:
        if not n.startswith(fam): continue
        t = TTFont('C:/Windows/Fonts/' + src); sb = subset.Subsetter(opt); sb.populate(text=chars); sb.subset(t)
        t = instancer.instantiateVariableFont(t, {'wght': w}); t.save(os.path.join(OUT, 'font', n + '.ttf'))
        print(n, os.path.getsize(os.path.join(OUT, 'font', n + '.ttf')))
print('chars', len(chars))
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(html)
total = 0
for kind, name in sorted(used):
    w, q = SIZES[kind]
    im = Image.open(os.path.join(REPO, 'img', name + '.webp')).convert('RGB')
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    if kind == 'pt' and im.height > im.width * 1.25: im = im.crop((0, 0, im.width, round(im.width * 0.7)))  # 直式長圖的縮圖只留上半
    p = os.path.join(OUT, kind, name + '.jpg'); im.save(p, quality=q, optimize=True, progressive=True); total += os.path.getsize(p)
print('images', len(used), 'bytes', total, 'walls left', html.count('class="wall'))
