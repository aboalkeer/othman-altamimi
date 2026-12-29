# Makes the 1200x630 share image of every article: python _build/share.py  (needs Microsoft Edge)
import re, subprocess, sys, tempfile, html
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / '_build'))
from articles import ARTICLES
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
# short text for the picture: big line + small line
T = {
    'insights-irr': ('المالية', 'معدل العائد الداخلي', 'IRR', 'معناه، وحسابه في Excel، ومتى يخدعك'),
    'insights-valuation': ('المالية', 'كم تساوي شركتك فعلًا؟', 'Valuation', 'التقييم المالي للشركات بمثال محسوب'),
    'insights-due-diligence': ('المالية', 'ماذا تفحص قبل أن تستثمر؟', 'Due Diligence', 'الفحص النافي للجهالة خطوة بخطوة'),
    'insights-growth-quality': ('النمو والقيادة', 'أخطر رقم في الشركة', '', 'عندما يخدعك نمو المبيعات'),
    'insights-2027': ('النمو والقيادة', 'لماذا قد تخسر الشركات في 2027؟', '', 'بسبب نجاحها القديم'),
    'insights-7-eleven': ('الامتياز التجاري', 'ماذا تعلّمت من 7-Eleven؟', '', 'عن التوسع والامتياز التجاري'),
}
CSS = '''*{margin:0;box-sizing:border-box}html,body{overflow:hidden}.s{width:1200px;height:630px;overflow:hidden;background:#0e4c50;color:#fff;font-family:Tajawal,sans-serif;position:relative}
.r{position:absolute;border:1.5px solid rgba(166,230,232,.16);border-radius:50%}
.p{position:absolute;left:56px;top:56px;width:372px;height:574px;border-radius:40px 40px 0 0;background:#239298;overflow:hidden}
.p img{position:absolute;left:50%;bottom:0;height:540px;transform:translateX(-50%)}
.t{position:absolute;right:72px;top:64px;bottom:60px;width:640px;display:flex;flex-direction:column;align-items:flex-start}
.c{font-size:26px;font-weight:700;color:#062b2e;background:#a6e6e8;border-radius:999px;padding:9px 24px 6px}
.m{margin:auto 0}h1{font-size:74px;font-weight:800;line-height:1.22;text-wrap:balance}
.e{display:block;direction:ltr;text-align:right;font-family:Inter,sans-serif;font-weight:800;font-size:54px;color:#a6e6e8;margin-top:8px;letter-spacing:-.02em}
p{font-size:33px;font-weight:500;color:rgba(255,255,255,.88);margin-top:18px;line-height:1.45}
.f{width:100%;display:flex;align-items:center;justify-content:space-between;border-top:2px solid rgba(255,255,255,.18);padding-top:22px}
.f b{font-size:29px;font-weight:800}.f span{font-family:Inter,sans-serif;font-size:22px;font-weight:600;color:#a6e6e8;direction:ltr}
bdi{white-space:nowrap}.bar{position:absolute;right:0;top:0;width:10px;height:100%;background:#d52242}'''
def one(a, tmp):
    slug = a['slug']; cat, h1, en, sub = T[slug]
    h = re.sub(r'(7-Eleven)', r'<bdi>\1</bdi>', html.escape(h1))
    img = (ROOT / 'assets/othman.png').as_uri()
    doc = f'''<!doctype html><html lang="ar" dir="ltr"><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;800&family=Tajawal:wght@500;700;800&display=block" rel="stylesheet"><style>{CSS}</style>
<div class="s" dir="rtl"><div class="bar"></div><div class="r" style="width:640px;height:640px;left:-80px;top:120px"></div><div class="r" style="width:900px;height:900px;left:-210px;top:-10px"></div>
<div class="p"><img src="{img}"></div><div class="t"><span class="c">{cat}</span><div class="m"><h1>{h}</h1>{f'<span class="e">{en}</span>' if en else ''}<p>{sub}</p></div>
<div class="f"><b>عثمان التميمي</b><span>othman-altamimi.com</span></div></div></div></html>'''
    f = tmp / f'{slug}.html'; f.write_text(doc, encoding='utf-8'); png = tmp / f'{slug}.png'
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', f'--user-data-dir={tmp / ("u" + slug)}',
                    '--force-device-scale-factor=1', '--window-size=1200,630', '--virtual-time-budget=8000', f'--screenshot={png}', f.as_uri()],
                   timeout=60, capture_output=True)
    im = Image.open(png).convert('RGB'); assert im.size == (1200, 630), im.size
    out = ROOT / f'assets/share/{slug[9:]}.jpg'; im.save(out, quality=86, optimize=True, progressive=False)
    return f'{out.name} {out.stat().st_size // 1024}KB'
if __name__ == '__main__':
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d, ThreadPoolExecutor(3) as ex:
        for r in ex.map(lambda a: one(a, Path(d)), ARTICLES): print(r)
