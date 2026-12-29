import os
import re
"""Builds index.html (EN) and ar.html (AR) from one template.
Run:  python _build/build.py      (from the project folder)
"""
import json, re, pathlib
from urllib.parse import quote
from faq_content import FAQ_EN, FAQ_AR, HOME_PICK
from articles import ARTICLES
from article_extra import EXTRA, NOTE
import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
B = ROOT / '_build'
CSS = (B / 'styles.css').read_text(encoding='utf-8')
JS = (B / 'app.js').read_text(encoding='utf-8')
POSTS = (B / 'posts.js').read_text(encoding='utf-8')
D = 'https://othman-altamimi.com'
IMG_SZ = {'alarabi': (218, 200), 'alshareef-partners': (202, 200), 'bestshield': (685, 200), 'joria': (69, 200), 'kivahan': (225, 200), 'shabah': (565, 200), 'tamakun': (559, 200), 'signature-white': (732, 245)}
def wh(n):
    w, h = IMG_SZ[n]
    return f' width="{w}" height="{h}"'
SIG = 'assets/signature-white.png"' + wh('signature-white')
MODIFIED = '2026-12-16'
# Umami Cloud website id (visitor statistics, https://cloud.umami.is). Empty = no tracking code on the site.
UMAMI_ID = os.environ.get('UMAMI_ID', '')
# Counts contact clicks by name only. Never sends what a visitor types in the form.
TRACK = '' if not UMAMI_ID else '''<script defer src="https://cloud.umami.is/script.js" data-website-id="''' + UMAMI_ID + '''" data-domains="othman-altamimi.com"></script>
<script>(()=>{const t=n=>{try{window.umami&&umami.track(n)}catch(e){}};
document.addEventListener('click',e=>{const a=e.target.closest&&e.target.closest('a[href]');if(!a)return;const h=a.href;
h.startsWith('https://wa.me/')?t('whatsapp'):h.startsWith('tel:')?t('call'):h.startsWith('mailto:')?t('email'):h.includes('linkedin.com/')&&t('linkedin')});
document.addEventListener('submit',e=>{if(e.target.id==='noteForm')t('whatsapp-form')})})()</script>
'''
PHONE, EMAIL = '966541741760', 'othmanaltamimi77@gmail.com'
LI = 'https://www.linkedin.com/in/othman-altamimi-1358871b8/'

# ---------------------------------------------------------------- icons (Lucide)
ICONS = {
 'circle-help': '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
 'plus': '<path d="M5 12h14"/><path d="M12 5v14"/>',
 'award': '<circle cx="12" cy="8" r="6"/><path d="M15.48 12.89 17 22l-5-3-5 3 1.52-9.11"/>',
 'target': '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
 'rocket': '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
 'briefcase': '<rect width="20" height="14" x="2" y="7" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
 'lightbulb': '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
 'message-circle': '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
 'calendar': '<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
 'map-pin': '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
 'trending-up': '<path d="M22 7 13.5 15.5 8.5 10.5 2 17"/><path d="M16 7h6v6"/>',
 'users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
 'layers': '<path d="m12 2 10 5-10 5L2 7l10-5Z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
 'network': '<rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><path d="M12 12V8"/>',
 'link': '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
 'megaphone': '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
 'bar-chart-3': '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
 'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
 'calculator': '<rect width="16" height="20" x="4" y="2" rx="2"/><path d="M8 6h8"/><path d="M16 14v4"/><path d="M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01"/>',
 'clock': '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 'graduation-cap': '<path d="M22 10 12 5 2 10l10 5 10-5Z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>',
 'globe': '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
 'pen-line': '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
 'plane': '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
 'mail': '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
 'phone': '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
 'linkedin': '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect width="4" height="12" x="2" y="9"/><circle cx="4" cy="4" r="2"/>',
 'check': '<path d="M20 6 9 17l-5-5"/>',
 'arrow-up-right': '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
 'arrow-right': '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
 'arrow-left': '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
 'arrow-up': '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
 'send': '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
 'x': '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
 'menu': '<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
 'book-open': '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
}
SPRITE = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + ''.join(
    f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items()) + '</defs></svg>'

def ic(name, cls=''):
    assert name in ICONS, name
    return f'<svg class="i{(" " + cls) if cls else ""}" aria-hidden="true"><use href="#i-{name}"/></svg>'

def tile(name, size='t40', tone=''):
    return f'<span class="tile {size} {tone}">{ic(name)}</span>'

# ---------------------------------------------------------------- content
EN = dict(
 lang='en', dir='ltr', file='index.html', other='ar.html', other_lang='ar', other_label='العربية', self_url=D + '/',
 site_name='Othman Altamimi', title='Othman Altamimi - Business Development &amp; Franchising',
 desc='Business developer in Riyadh helping brands grow and franchise across Saudi Arabia and the GCC: 350+ points of sale and 10+ franchises. Book a consultation.',
 og_desc='I help brands scale across Saudi Arabia through franchising and B2B distribution — with the numbers investors trust.',
 locale='en_US', alt_locale='ar_SA', og_alt='Othman Altamimi, business development and franchise consultant in Riyadh', skip='Skip to content', menu='Menu', close='Close',
 nav=[('results', 'award', 'Results'), ('services', 'target', 'Services'), ('process', 'rocket', 'Process'),
      ('experience', 'briefcase', 'Experience'), ('insights', 'lightbulb', 'Insights'), ('contact', 'message-circle', 'Contact')],
 sig_alt='Othman Altamimi', eyebrow='Riyadh · Business Development &amp; Franchise',
 h1_pre='Othman Altamimi, franchise and business development consultant in Riyadh: ',
 h1='Scale your brand across Saudi Arabia <em>by the numbers.</em>',
 pillars=[('layers', 'Franchising'), ('link', 'B2B distribution'), ('bar-chart-3', 'Investor-grade numbers')],
 cta='Book a consultation', wa_text="Hi Othman, I'd like to book a consultation.",
 chips=[('map-pin', '350+', 'POS in KSA · 22+ in GCC'), ('trending-up', '+22%', 'year one'), ('graduation-cap', 'MBA · 2025', '9+ yrs in KSA')],
 portrait_alt='Othman Altamimi', logos='Brands &amp; companies I’ve worked with',
 res_h2='Growth you can measure',
 results=[('map-pin', '350+', 'From zero to nationwide', 'Retail network built since Nov 2024'),
          ('trending-up', '+22%', 'Year-one growth', 'Company-wide performance'),
          ('users', '25+', 'A team from zero', 'Strategy, structure and KPIs'),
          ('layers', '10+', 'Franchises in year one', 'Onboarding, ops and brand standards'),
          ('globe', '22+', 'Across the GCC', 'Points of sale in Gulf markets')],
 nf_lead='Every move is tested against', nf=['Revenue', 'Gross margin', 'EBITDA', 'Cash flow', 'Payback', 'ROIC'],
 svc_h2='How I help you grow',
 aud=[('layers', 'Brand owners ready to franchise'), ('bar-chart-3', 'Investors evaluating a franchise'), ('link', 'Companies scaling via distributors')],
 discuss='Discuss your case',
 services=[('target', 'Business development strategy', 'Growth plans with measurable targets'),
           ('network', 'Building a BD department', 'Structure, hiring, KPIs and reporting'),
           ('link', 'B2B partnerships &amp; distribution', 'Distributors, dealers, corporate clients'),
           ('layers', 'Franchise development', 'Onboarding, operations, brand standards'),
           ('megaphone', 'Marketing strategy &amp; campaigns', 'Positioning, digital and on-ground'),
           ('bar-chart-3', 'Sales systems &amp; CRM', 'Pipelines, forecasting, tracking')],
 proc_h2='How I work',
 formats=[('clock', 'Strategy session'), ('briefcase', 'Project-based'), ('users', 'Ongoing advisory')],
 step_lbl='Step',
 steps=[('search', 'Diagnose', 'Market, model, current numbers'),
        ('calculator', 'Plan in numbers', 'Targets, unit economics, payback'),
        ('rocket', 'Execute &amp; track', 'Partners, team, KPIs, monthly review')],
 exp_h2='From content to leading growth',
 creds=[('graduation-cap', 'MBA', 'Class of 2025'), ('award', 'B.Sc. IT', 'Arab Open University'),
        ('award', 'Google', 'Digital Marketing')],
 roles=[('rocket', 'Nov 2024 — Now', 'BD &amp; Franchise Brand Manager', 'Best Shield · Riyadh', 'bestshield', True),
        ('link', '2022 — 2024', 'Business Development Manager', 'Alshareef &amp; Associates · Basar Investment · Joria', 'alshareef-partners', False),
        ('megaphone', '2019 — 2021', 'Marketing Manager', 'KivaHan Coffee', 'kivahan', False),
        ('target', '2017 — 2019', 'Marketing Specialist', 'Hroofy Agency', '', False),
        ('pen-line', '2016 — 2017', 'Creative Writer &amp; Marketer', 'EKKAH Production', '', False)],
 minis=[('350+', 'POS'), ('+22%', 'Growth'), ('25+', 'Team'), ('10+', 'Franchises')],
 ins_h2='Insights on franchising &amp; growth', followers='<span class="num">1,770+</span> followers', follow='Follow', prev='Previous', next='Next',
 reader_title='Othman Altamimi · LinkedIn',
 faq_h2='Frequently asked questions',
 art_nav='Articles', read_art='Read as an article', faq=FAQ_EN, faq_nav='FAQ', faq_file='faq.html', faq_other='ar-faq.html', faq_all='All questions', home='Home',
 faq_title='Business Development &amp; Franchise FAQ | Othman Altamimi',
 faq_desc='Answers on business development, growth plans, B2B distribution, franchising in Saudi Arabia and the numbers investors check, from consultant Othman Altamimi.',
 faq_h1='Business development, growth &amp; franchising <em>questions, answered.</em>',
 faq_lead='Straight answers on business development, growth, distribution, franchising in Saudi Arabia and the numbers investors check.',
 faq_cta_h='Have a question that isn’t here?', faq_cta='Ask Othman on WhatsApp',
 ct_h2='Let’s talk numbers.',
 chans=[('message-circle', 'WhatsApp', 'Fastest reply', 'wa', True), ('mail', 'Email', EMAIL, 'mail', False),
        ('phone', 'Call', '+966 541 741 760', 'tel', False), ('linkedin', 'LinkedIn', 'Othman Altamimi', 'li', False)],
 note='Quick note', f_name='Name', f_company='Company', f_topic='Topic', f_msg='Message (optional)',
 topics=[('layers', 'Franchise'), ('target', 'BD strategy'), ('network', 'BD team'), ('link', 'B2B'), ('megaphone', 'Marketing'), ('bar-chart-3', 'CRM')],
 submit='Continue in WhatsApp',
 foot='© 2026 Othman Altamimi · Riyadh', top='Back to top', fab='Chat on WhatsApp', call='Call',
 txt=dict(read='Read', onLinkedIn='Open on LinkedIn', waHi="Hi Othman, I'd like to book a consultation.", waName='Name', waCompany='Company', waTopic='Topic',
          filters=[['all', 'All'], ['series', '✈️ مطور أعمال في إجازة'], ['franchise', 'Franchise'], ['finance', 'Finance'], ['growth', 'Growth &amp; Leadership'], ['bestshield', 'Best Shield']]),
 view_li='View on LinkedIn',
)

AR = dict(
 lang='ar', dir='rtl', file='ar.html', other='./', other_lang='en', other_label='English', self_url=D + '/ar.html',
 site_name='عثمان التميمي', title='عثمان التميمي - مطور أعمال ومستشار امتياز تجاري',
 desc='مطور أعمال في الرياض يساعد العلامات التجارية على النمو والتوسع بالامتياز في السعودية والخليج: أكثر من 350 نقطة بيع و10 امتيازات. احجز استشارتك.',
 og_desc='أساعد العلامات التجارية على التوسع في المملكة عبر الامتياز التجاري والتوزيع — بأرقام يثق بها المستثمرون.',
 locale='ar_SA', alt_locale='en_US', og_alt='عثمان التميمي، مستشار تطوير الأعمال والامتياز التجاري في الرياض', skip='انتقل إلى المحتوى', menu='القائمة', close='إغلاق',
 nav=[('results', 'award', 'الإنجازات'), ('services', 'target', 'الخدمات'), ('process', 'rocket', 'المنهجية'),
      ('experience', 'briefcase', 'الخبرات'), ('insights', 'lightbulb', 'رؤى'), ('contact', 'message-circle', 'تواصل')],
 sig_alt='عثمان التميمي', eyebrow='الرياض · تطوير الأعمال والامتياز التجاري',
 h1_pre='عثمان التميمي، مستشار تطوير الأعمال والامتياز التجاري في الرياض: ',
 h1='أساعد علامتك التجارية على التوسع في المملكة <em>بلغة الأرقام.</em>',
 pillars=[('layers', 'الامتياز التجاري'), ('link', 'التوزيع بين الشركات'), ('bar-chart-3', 'أرقام بمعايير المستثمرين')],
 cta='احجز استشارة', wa_text='مرحبًا عثمان، أرغب بحجز استشارة.',
 chips=[('map-pin', '350+', 'نقطة بيع · وأكثر من 22 في الخليج'), ('trending-up', '+22%', 'في السنة الأولى'), ('graduation-cap', 'MBA · 2025', '+9 سنوات في المملكة')],
 portrait_alt='عثمان التميمي', logos='علامات وشركات عملت معها',
 res_h2='نمو يُقاس',
 results=[('map-pin', '350+', 'من الصفر إلى كل المملكة', 'شبكة بيع بُنيت منذ نوفمبر 2024'),
          ('trending-up', '+22%', 'نمو السنة الأولى', 'في الأداء العام للشركة'),
          ('users', '25+', 'فريق من الصفر', 'استراتيجية وهيكل ومؤشرات أداء'),
          ('layers', '10+', 'فروع امتياز في السنة الأولى', 'تأهيل الشركاء والتشغيل ومعايير العلامة'),
          ('globe', '22+', 'في دول الخليج', 'نقطة بيع في أسواق الخليج')],
 nf_lead='كل خطوة تُختبر بـ', nf=['الإيرادات', 'هامش الربح', 'EBITDA', 'التدفق النقدي', 'فترة الاسترداد', 'ROIC'],
 svc_h2='كيف أساعدك على النمو',
 aud=[('layers', 'أصحاب العلامات الجاهزة للامتياز'), ('bar-chart-3', 'مستثمرون يقيّمون فرصة امتياز'), ('link', 'شركات تتوسع عبر الموزعين')],
 discuss='ناقش حالتك',
 services=[('target', 'استراتيجية تطوير الأعمال', 'خطط نمو بأهداف قابلة للقياس'),
           ('network', 'تأسيس إدارة تطوير الأعمال', 'الهيكل والتوظيف والمؤشرات والتقارير'),
           ('link', 'الشراكات وقنوات التوزيع', 'الموزعون والوكلاء وعملاء الشركات'),
           ('layers', 'تطوير الامتياز التجاري', 'تأهيل الشركاء والتشغيل ومعايير العلامة'),
           ('megaphone', 'استراتيجية التسويق والحملات', 'التموضع والحملات الرقمية والميدانية'),
           ('bar-chart-3', 'أنظمة المبيعات وCRM', 'خطوط البيع والتوقعات وقياس الأداء')],
 proc_h2='منهجية العمل',
 formats=[('clock', 'جلسة استراتيجية'), ('briefcase', 'مشروع محدد'), ('users', 'استشارات مستمرة')],
 step_lbl='الخطوة',
 steps=[('search', 'التشخيص', 'السوق ونموذج العمل والأرقام الحالية'),
        ('calculator', 'خطة بالأرقام', 'الأهداف واقتصاديات الوحدة وفترة الاسترداد'),
        ('rocket', 'التنفيذ والمتابعة', 'الشركاء والفريق والمؤشرات ومراجعة شهرية')],
 exp_h2='من صناعة المحتوى إلى قيادة النمو',
 creds=[('graduation-cap', 'ماجستير إدارة الأعمال', 'دفعة 2025'), ('award', 'بكالوريوس تقنية المعلومات', 'الجامعة العربية المفتوحة'),
        ('award', 'Google', 'التسويق الرقمي')],
 roles=[('rocket', 'نوفمبر 2024 — الآن', 'مدير تطوير الأعمال والامتياز التجاري', 'بست شيلد · الرياض', 'bestshield', True),
        ('link', '2022 — 2024', 'مدير تطوير الأعمال', 'الشريف وشركاه · بصر للاستثمار · جوريا', 'alshareef-partners', False),
        ('megaphone', '2019 — 2021', 'مدير التسويق', 'KivaHan Coffee', 'kivahan', False),
        ('target', '2017 — 2019', 'أخصائي تسويق', 'وكالة حروفي', '', False),
        ('pen-line', '2016 — 2017', 'كاتب إبداعي ومسوّق', 'عكّة للإنتاج', '', False)],
 minis=[('350+', 'نقطة بيع'), ('+22%', 'نمو'), ('25+', 'فريق'), ('10+', 'فروع امتياز')],
 ins_h2='رؤى في الامتياز والنمو', followers='<span class="num">1,770+</span> متابع', follow='تابِع', prev='السابق', next='التالي',
 reader_title='عثمان التميمي · لينكدإن',
 faq_h2='أسئلة شائعة',
 art_nav='المقالات', read_art='اقرأه كمقال', faq=FAQ_AR, faq_nav='الأسئلة الشائعة', faq_file='ar-faq.html', faq_other='faq.html', faq_all='كل الأسئلة', home='الرئيسية',
 faq_title='أسئلة تطوير الأعمال والنمو والامتياز | عثمان التميمي',
 faq_desc='إجابات عن تطوير الأعمال وخطط النمو والتوزيع بين الشركات والامتياز التجاري في السعودية والأرقام التي يفحصها المستثمر، من المستشار عثمان التميمي.',
 faq_h1='أسئلة تطوير الأعمال والنمو والامتياز <em>بإجابات واضحة.</em>',
 faq_lead='إجابات مباشرة عن تطوير الأعمال والنمو والتوزيع والامتياز التجاري في السعودية والأرقام التي يفحصها المستثمر.',
 faq_cta_h='عندك سؤال غير موجود هنا؟', faq_cta='اسأل عثمان على واتساب',
 ct_h2='لنتحدث بالأرقام.',
 chans=[('message-circle', 'واتساب', 'أسرع رد', 'wa', True), ('mail', 'البريد', EMAIL, 'mail', False),
        ('phone', 'اتصال', '+966 541 741 760', 'tel', False), ('linkedin', 'لينكدإن', 'عثمان التميمي', 'li', False)],
 note='رسالة سريعة', f_name='الاسم', f_company='الشركة', f_topic='الموضوع', f_msg='رسالتك (اختياري)',
 topics=[('layers', 'الامتياز'), ('target', 'استراتيجية النمو'), ('network', 'فريق التطوير'), ('link', 'شراكات B2B'), ('megaphone', 'التسويق'), ('bar-chart-3', 'CRM والمبيعات')],
 submit='أكمل في واتساب',
 foot='© 2026 عثمان التميمي · الرياض', top='العودة للأعلى', fab='تواصل عبر واتساب', call='اتصال',
 txt=dict(read='اقرأ', onLinkedIn='افتح على لينكدإن', waHi='مرحبًا عثمان، أرغب بحجز استشارة.', waName='الاسم', waCompany='الشركة', waTopic='الموضوع',
          filters=[['all', 'الكل'], ['series', '✈️ مطور أعمال في إجازة'], ['franchise', 'الامتياز التجاري'], ['finance', 'المالية'], ['growth', 'النمو والقيادة'], ['bestshield', 'بست شيلد']]),
 view_li='عرض على لينكدإن',
)

LOGOS = [('bestshield', ''), ('tamakun', ''), ('shabah', ''), ('alshareef-partners', 'sq'), ('alarabi', 'sq'), ('kivahan', 'sq'), ('joria', 'sq')]
LOGO_ALT = {'bestshield': 'Best Shield', 'tamakun': 'Tamakun', 'shabah': 'Shabah', 'alshareef-partners': 'Alshareef &amp; Partners',
            'alarabi': 'Alarabi', 'kivahan': 'KivaHan Coffee', 'joria': 'Joria'}


def stat(v):
    return ic('check') if v == '__check__' else f'<span class="num">{v}</span>'


TAG_ICON = {'series': 'plane', 'franchise': 'layers', 'finance': 'bar-chart-3', 'growth': 'lightbulb', 'bestshield': 'award'}
_P = [(re.findall(r'"([^"]+)"', t), x) for t, x in re.findall(r'\{tags:\[(.*?)\],\s*text:`(.*?)`\}', POSTS, re.S)]
_U = re.findall(r'"((?:share|ugcPost|activity):\d+)"', POSTS.split('POST_URNS', 1)[1])
assert len(_P) == len(_U), (len(_P), len(_U))

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def post_meta(text, i):
    lines = [x.strip() for x in text.split('\n') if x.strip()]
    title, num = lines[0], f'{i + 1:02d}'
    if re.search('مطور أعمال في إجازة', lines[0]):
        m = re.search(r'الحلقة\s*(\d+)', lines[0]); num = '0' + m.group(1) if m else '00'
        if len(lines) > 1 and not lines[1].startswith('#'): title = lines[1]
    return re.sub(r'#[^\s#]+', '', title).strip(), num

def posts_html(L):
    lbls = dict(L['txt']['filters']); out = []
    for i, (tags, text) in enumerate(_P):
        title, num = post_meta(text, i)
        body = ''.join(f'<p>{esc(x.strip())}</p>' for x in text.split('\n') if x.strip())
        url = f'https://www.linkedin.com/feed/update/urn:li:{_U[i]}/'
        out.append(f'<article class="icard v{i % 3}"><div class="icard-top">{tile(TAG_ICON.get(tags[0], "lightbulb"), "t46")}'
                   f'<span class="ghost num">{num}</span></div><h3 class="ttl" dir="rtl" lang="ar">{esc(title)}</h3>'
                   f'<div class="pre" dir="rtl" lang="ar">{body}</div><div class="icard-foot"><span class="tag">{lbls.get(tags[0], "")}</span>'
                   f'<a class="ext" href="{url}" target="_blank" rel="noopener" aria-label="{L["txt"]["onLinkedIn"]}">{ic("arrow-up-right", "flip")}</a></div></article>')
    return ''.join(out)


def strip(t):
    return re.sub(r'<[^>]+>', '', t).replace('&amp;', '&')


def art_pill(L, cur=False):
    return f'<a class="pill" href="articles.html"{" aria-current=\"true\"" if cur else ""}{" hreflang=ar" if L["lang"] == "en" else ""}>{ic("book-open")}<span>{L["art_nav"]}</span></a>'

def ft_links(L):
    return f'<a class="ft-link" href="articles.html">{L["art_nav"]}</a> · <a class="ft-link" href="{L["faq_file"]}">{L["faq_nav"]}</a>'

def page(L):
    wa = f'https://wa.me/{PHONE}?text={quote(L["wa_text"])}'
    links = {'wa': wa, 'mail': f'mailto:{EMAIL}', 'tel': f'tel:+{PHONE}', 'li': LI}
    flip = 'flip'

    nav = ''.join(f'<a class="pill" data-nav href="#{k}">{ic(i)}<span>{t}</span></a>' for k, i, t in L['nav'])
    nav += art_pill(L) + f'<a class="pill" href="{L["faq_file"]}">{ic("circle-help")}<span>{L["faq_nav"]}</span></a>'
    sheet = ''.join(f'<a href="#{k}">{ic(i)}{t}</a>' for k, i, t in L['nav'])
    sheet += f'<a href="articles.html">{ic("book-open")}{L["art_nav"]}</a>'
    sheet += f'<a href="{L["faq_file"]}">{ic("circle-help")}{L["faq_nav"]}</a>'
    pillars = ''.join(f'<li>{tile(i, "t32", "acc")}{t}</li>' for i, t in L['pillars'])
    c = L['chips']
    chips = (f'<div class="fchip c1 fl">{tile(c[0][0], "t38")}<div><b class="num">{c[0][1]}</b><small>{c[0][2]}</small></div></div>'
             f'<div class="fchip c2 fl2">{tile(c[1][0], "t38")}<div><b class="num">{c[1][1]}</b><small>{c[1][2]}</small></div></div>'
             f'<div class="fchip c3 fl">{tile(c[2][0], "t38")}<div><b>{c[2][1]}</b><small>{c[2][2]}</small></div></div>')
    logo_imgs = ''.join(f'<img class="{cl}" src="assets/logos/{n}.png" alt="{LOGO_ALT[n]}"{wh(n)} decoding="async">' for n, cl in LOGOS)
    logo_dup = ''.join(f'<img class="{cl}" src="assets/logos/{n}.png" alt="" aria-hidden="true"{wh(n)} loading="lazy" decoding="async">' for n, cl in LOGOS)

    slides = ''.join(
        f'<div class="slide">{tile(i, "t64", "acc")}<div><div class="big num">{stat(s)}</div><p>{t}</p></div></div>'
        for i, s, t, _ in L['results'])
    rsteps = ''.join(
        f'<div class="rstep" data-res="{n}">{tile(i, "t52")}<div class="st">{stat(s)}</div><h3>{t}</h3><p>{sub}</p></div>'
        for n, (i, s, t, sub) in enumerate(L['results']))
    nf = ''.join(f'<span>{ic("check")}{x}</span>' for x in L['nf'])

    aud = ''.join(f'<div class="aud lift">{tile(i, "t38")}{t}</div>' for i, t in L['aud'])
    cards = ''.join(
        f'<article class="scard {"dk" if n % 2 == 0 else "lt"}" style="--n:{n}">'
        f'<div class="scard-top">{tile(i, "t68")}<span class="ghost num">0{n + 1}</span></div>'
        f'<div><h3>{t}</h3><p>{line}</p></div></article>'
        for n, (i, t, line) in enumerate(L['services']))

    fmts = ''.join(f'<span>{ic(i)}{t}</span>' for i, t in L['formats'])
    steps = ''.join(
        f'<div class="step rv"><div class="circle">{ic(i)}</div><span class="lab">{L["step_lbl"]} <span class="num">0{n + 1}</span></span>'
        f'<h3>{t}</h3><p>{line}</p></div>'
        for n, (i, t, line) in enumerate(L['steps']))

    creds = ''.join(f'<div class="cred lift">{ic(i)}<b>{t}</b><span>{s}</span></div>' for i, t, s in L['creds'])
    minis = ''.join(f'<div><b class="num">{stat(v) if v == "__check__" else v}</b><span>{l}</span></div>' for v, l in L['minis'])
    roles = ''
    for i, when, role, org, logo, now in L['roles']:
        lg = ''
        if logo:
            sq = '' if logo == 'bestshield' else ' sq'
            lg = f'<img class="rlogo{sq}" src="assets/logos/{logo}.png" alt="{LOGO_ALT[logo]}"{wh(logo)} loading="lazy" decoding="async">'
        roles += (f'<li class="role rv{" now" if now else ""}"><span class="dot">{ic(i)}</span><div class="rcard">'
                  f'<div class="rtop"><div><span class="date">{when}</span><h3>{role}</h3><h4>{org}</h4></div>{lg}</div>'
                  f'{f"<div class=minis>{minis}</div>" if now else ""}</div></li>')

    socials = ''.join(
        f'<a class="iconbtn" href="{links[k]}"{" target=_blank rel=noopener" if k in ("wa", "li") else ""} aria-label="{t}" title="{t}">{ic(i)}</a>'
        for i, t, s, k, pri in L['chans'])
    chans = ''.join(
        f'<a class="chan lift{" pri" if pri else ""}" href="{links[k]}"{" target=_blank rel=noopener" if k in ("wa", "li") else ""}>'
        f'{tile(i, "t48")}<div><b>{t}</b><span{" dir=ltr" if k in ("tel", "mail") else ""}>{s}</span></div></a>'
        for i, t, s, k, pri in L['chans'])
    topics = ''.join(
        f'<button type="button" class="topic" data-topic="{t}" aria-pressed="{"true" if n == 0 else "false"}">{ic(i)}{t}</button>'
        for n, (i, t) in enumerate(L['topics']))

    home_faq = [L['faq'][g][2][q] for g, q in HOME_PICK]
    faq = ''.join(f'<details class="rv"><summary><h3>{q}</h3>{ic("plus")}</summary><p>{a}</p></details>' for q, a in home_faq)
    pid = D + "/#othman"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": D + "/#website", "url": D + "/", "name": "Othman Altamimi",
         "alternateName": ["عثمان التميمي", "othman-altamimi.com"], "inLanguage": ["en", "ar"], "publisher": {"@id": pid}},
        {"@type": "ProfilePage", "@id": L["self_url"] + "#webpage", "url": L["self_url"], "name": strip(L["title"]),
         "description": strip(L["desc"]), "inLanguage": L["lang"], "isPartOf": {"@id": D + "/#website"},
         "mainEntity": {"@id": pid}, "dateModified": MODIFIED,
         "primaryImageOfPage": {"@type": "ImageObject", "url": D + "/assets/og-image.jpg", "width": 1200, "height": 630}},
        {"@type": "Person", "@id": pid, "name": "Othman Altamimi", "alternateName": "عثمان التميمي",
         "url": D + "/", "description": strip(L["desc"]),
         "image": {"@type": "ImageObject", "url": D + "/assets/othman.png", "width": 487, "height": 647},
         "jobTitle": "Business Development & Franchise Brand Manager",
         "worksFor": {"@type": "Organization", "name": "Best Shield"},
         "address": {"@type": "PostalAddress", "addressLocality": "Riyadh", "addressCountry": "SA"},
         "email": "mailto:" + EMAIL, "telephone": "+" + PHONE, "sameAs": [LI],
         "knowsLanguage": ["ar", "en"],
         "alumniOf": [{"@type": "CollegeOrUniversity", "name": "Entrepreneurship & Business University"},
                      {"@type": "CollegeOrUniversity", "name": "Arab Open University"}],
         "hasCredential": [{"@type": "EducationalOccupationalCredential", "credentialCategory": "degree", "name": "MBA"},
                           {"@type": "EducationalOccupationalCredential", "credentialCategory": "degree", "name": "B.Sc. Information Technology"}],
         "knowsAbout": ["Business Development", "Franchising", "Franchise Consulting", "B2B Distribution", "Retail Expansion",
                        "Market Expansion in Saudi Arabia", "Investor Relations", "Financial Analysis", "Marketing Strategy", "CRM"]},
        {"@type": "FAQPage", "@id": L["self_url"] + "#faq", "inLanguage": L["lang"], "isPartOf": {"@id": L["self_url"] + "#webpage"},
         "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in home_faq]}]}

    return f'''<!doctype html>
<html lang="{L["lang"]}" dir="{L["dir"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{L["title"]}</title>
<meta name="description" content="{L["desc"]}">
<meta name="author" content="Othman Altamimi">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta property="og:site_name" content="{L["site_name"]}">
<meta property="og:title" content="{L["title"]}">
<meta property="og:description" content="{L["og_desc"]}">
<meta property="og:locale" content="{L["locale"]}">
<meta property="og:locale:alternate" content="{L["alt_locale"]}">
<meta property="og:type" content="profile">
<meta property="profile:first_name" content="Othman">
<meta property="profile:last_name" content="Altamimi">
<meta property="og:url" content="{L["self_url"]}">
<meta property="og:image" content="{D}/assets/og-image.jpg">
<meta property="og:image:secure_url" content="{D}/assets/og-image.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{L["og_alt"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{L["title"]}">
<meta name="twitter:description" content="{L["og_desc"]}">
<meta name="twitter:image" content="{D}/assets/og-image.jpg">
<meta name="twitter:image:alt" content="{L["og_alt"]}">
<meta name="theme-color" content="#0e4c50">
<link rel="canonical" href="{L["self_url"]}">
<link rel="alternate" hreflang="en" href="{D}/">
<link rel="alternate" hreflang="ar" href="{D}/ar.html">
<link rel="alternate" hreflang="x-default" href="{D}/">
<link rel="icon" href="assets/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="assets/favicon-48.png">
<link rel="icon" type="image/png" sizes="96x96" href="assets/favicon-96.png">
<link rel="icon" type="image/png" sizes="192x192" href="assets/favicon-192.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" as="image" href="assets/othman.webp" type="image/webp" fetchpriority="high">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{CSS}
</style>
</head>
<body>
{SPRITE}
<a class="skip" href="#main">{L["skip"]}</a>

<header class="nav" id="nav">
  <div class="wrap nav-in">
    <a class="brand" href="#top" aria-label="{L["sig_alt"]}"><img src="{SIG} alt="{L["sig_alt"]}"></a>
    <nav class="pills" aria-label="{L["menu"]}">{nav}</nav>
    <div class="nav-end">
      <a class="iconbtn" href="{L["other"]}" hreflang="{L["other_lang"]}" lang="{L["other_lang"]}" aria-label="{L["other_label"]}" title="{L["other_label"]}">{ic("globe")}</a>
      <button class="iconbtn burger" id="burger" type="button" aria-label="{L["menu"]}" aria-expanded="false" aria-controls="sheet">{ic("menu")}</button>
    </div>
  </div>
  <span class="prog" aria-hidden="true"></span>
</header>

<div class="sheet" id="sheet" hidden>
  <div class="sheet-top"><img src="{SIG} alt=""><button class="iconbtn" id="sheetClose" type="button" aria-label="{L["close"]}">{ic("x")}</button></div>
  <nav aria-label="{L["menu"]}">{sheet}</nav>
</div>

<main id="main">
<section class="hero" id="top" data-sec="top">
  <span class="sentinel" data-top></span>
  <div class="wrap hero-in">
    <div class="hero-txt">
      <div class="sig in"><video id="heroSig" src="assets/signature.mp4" muted autoplay playsinline webkit-playsinline disablepictureinpicture preload="auto" aria-hidden="true"></video><img src="{SIG} alt="{L["sig_alt"]}"></div>
      <h1 class="in d1"><span class="sr">{L["h1_pre"]}</span>{L["h1"]}</h1>
      <ul class="pillars in d2">{pillars}</ul>
      <a class="btn cta lg pulse in d3" id="heroCta" href="{wa}" target="_blank" rel="noopener">{ic("message-circle")}{L["cta"]}</a>
    </div>
    <div class="hero-vis in d2" aria-hidden="false">
      <div class="panel"></div><span class="ring" aria-hidden="true"></span>
      <picture><source type="image/webp" srcset="assets/othman.webp"><img class="portrait" src="assets/othman.png" alt="{L["portrait_alt"]}" width="487" height="647" fetchpriority="high"></picture>
      {chips}
    </div>
  </div>
  <div class="logos">
    <span class="lab">{L["logos"]}</span>
    <div class="marq"><div class="grp">{logo_imgs}{logo_dup}{logo_dup}</div><div class="grp" aria-hidden="true">{logo_dup}{logo_dup}{logo_dup}</div></div>
  </div>
</section>

<section id="results" data-sec="results">
  <div class="wrap">
    <div class="sec-head rv">{tile("award", "t48", "drk")}<h2 class="h2">{L["res_h2"]}</h2></div>
    <div class="story">
      <div class="story-panel" aria-hidden="true">
        <div class="spanel">{slides}</div>
        <div class="segs">{"<i></i>" * len(L["results"])}</div>
      </div>
      <div class="story-steps">{rsteps}</div>
    </div>
    <div class="nf rv"><b>{L["nf_lead"]}</b>{nf}</div>
  </div>
</section>

<section class="svcs" id="services" data-sec="services">
  <div class="wrap svc-in">
    <aside class="svc-side">
      {tile("target", "t48", "drk")}
      <h2 class="h2">{L["svc_h2"]}</h2>
      <a class="more" href="#contact">{L["discuss"]}{ic("arrow-right", flip)}</a>
    </aside>
    <div class="stack">{cards}</div>
  </div>
</section>

<section class="proc" id="process" data-sec="process">
  <div class="wrap">
    <div class="proc-head rv">
      <div class="sec-head">{tile("rocket", "t48", "acc")}<h2 class="h2">{L["proc_h2"]}</h2></div>
      <div class="fmts">{fmts}</div>
    </div>
    <div class="steps"><span class="conn" aria-hidden="true"><i></i></span>{steps}</div>
  </div>
</section>

<section id="experience" data-sec="experience">
  <div class="wrap exp-in">
    <aside class="exp-side">
      {tile("briefcase", "t48", "drk")}
      <h2 class="h2">{L["exp_h2"]}</h2>
      <div class="creds">{creds}</div>
    </aside>
    <ol class="tl"><span class="tl-base" aria-hidden="true"></span><span class="tl-fill" aria-hidden="true"></span>{roles}</ol>
  </div>
</section>

<section id="insights" data-sec="insights">
  <div class="wrap">
    <div class="ins-head rv">
      <div class="sec-head">{tile("lightbulb", "t48", "drk")}<h2 class="h2">{L["ins_h2"]}</h2><span class="badge">{L["followers"]}</span></div>
      <div class="ins-tools">
        <button class="iconbtn" id="prev" type="button" aria-label="{L["prev"]}">{ic("arrow-left", flip)}</button>
        <button class="iconbtn" id="next" type="button" aria-label="{L["next"]}">{ic("arrow-right", flip)}</button>
        <a class="btn line" href="{LI}recent-activity/all/" target="_blank" rel="noopener">{ic("linkedin")}{L["follow"]}</a>
      </div>
    </div>
    <div class="filters" id="filters" role="group" aria-label="{L["ins_h2"]}"></div>
    <div class="row" id="row">{posts_html(L)}</div>
  </div>
  <dialog class="reader" id="reader" aria-labelledby="rdTitle">
    <div class="rd-head"><b id="rdTitle">{L["reader_title"]}</b><button class="iconbtn" id="rdClose" type="button" aria-label="{L["close"]}">{ic("x")}</button></div>
    <div class="rd-body" id="rdBody" dir="auto" lang="ar"></div>
    <div class="rd-foot"><a class="btn cta" id="rdLink" href="#" target="_blank" rel="noopener">{ic("linkedin")}{L["view_li"]}</a><a class="btn soft" id="rdArt" href="#" hidden>{ic("book-open")}{L["read_art"]}</a></div>
  </dialog>
</section>

<section class="faq" id="faq" data-sec="faq">
  <div class="wrap faq-in">
    <div class="sec-head rv">{tile("circle-help", "t48", "drk")}<h2 class="h2">{L["faq_h2"]}</h2></div>
    <div class="qa">{faq}</div>
    <a class="more faq-more" href="{L["faq_file"]}">{L["faq_all"]}{ic("arrow-right", flip)}</a>
  </div>
</section>

<section class="contact" id="contact" data-sec="contact">
  <div class="wrap ct-in">
    <div class="ct-left">
      {tile("message-circle", "t48", "acc")}
      <h2 class="h2">{L["ct_h2"]}</h2>
    </div>
    <form class="form" id="noteForm">
      <h3>{ic("send", flip)}{L["note"]}</h3>
      <div class="fld"><label for="nName">{L["f_name"]}</label><input id="nName" name="name" autocomplete="name" required></div>
      <div class="fld"><label for="nCompany">{L["f_company"]}</label><input id="nCompany" name="company" autocomplete="organization"></div>
      <span class="lbl" id="topicLbl">{L["f_topic"]}</span>
      <div class="topics" role="group" aria-labelledby="topicLbl">{topics}</div>
      <div class="fld"><label for="nMsg">{L["f_msg"]}</label><textarea id="nMsg" name="message"></textarea></div>
      <button class="btn cta" type="submit">{ic("message-circle")}{L["submit"]}</button>
    </form>
  </div>
</section>
</main>

<footer>
  <div class="wrap ft">
    <img src="{SIG} loading="lazy" decoding="async" alt="{L["sig_alt"]}">
    <p>{L["foot"]} · {ft_links(L)}</p>
    <nav class="socials" aria-label="{L["ct_h2"]}">{socials}</nav>
    <button class="iconbtn" id="toTop" type="button" aria-label="{L["top"]}">{ic("arrow-up")}</button>
  </div>
</footer>

<a class="fab pulse" href="{wa}" target="_blank" rel="noopener" aria-label="{L["fab"]}">{ic("message-circle")}</a>
<div class="mbar">
  <a class="btn cta" href="{wa}" target="_blank" rel="noopener">{ic("message-circle")}{L["cta"]}</a>
  <a class="iconbtn" href="tel:+{PHONE}" aria-label="{L["call"]}">{ic("phone")}</a>
</div>

<script>
window.TXT = {json.dumps(L["txt"], ensure_ascii=False)};
window.ARTS = {json.dumps({a['post']: a['slug'] + '.html' for a in ARTICLES})};
{POSTS}
{JS}
</script>
{TRACK}</body>
</html>
'''



def faq_page(L):
    wa = f'https://wa.me/{PHONE}?text={quote(L["wa_text"])}'
    links = {'wa': wa, 'mail': f'mailto:{EMAIL}', 'tel': f'tel:+{PHONE}', 'li': LI}
    self_url = f'{D}/{L["faq_file"]}'
    en_url, ar_url = f'{D}/faq.html', f'{D}/ar-faq.html'
    home = './' if L['lang'] == 'en' else 'ar.html'
    nav = ''.join(f'<a class="pill" href="{home}#{k}">{ic(i)}<span>{t}</span></a>' for k, i, t in L['nav'])
    nav += art_pill(L) + f'<a class="pill" href="{L["faq_file"]}" aria-current="true">{ic("circle-help")}<span>{L["faq_nav"]}</span></a>'
    socials = ''.join(
        f'<a class="iconbtn" href="{links[k]}"{" target=_blank rel=noopener" if k in ("wa", "li") else ""} aria-label="{t}" title="{t}">{ic(i)}</a>'
        for i, t, s_, k, pri in L['chans'])
    jump = ''.join(f'<a class="fq-jump" href="#g{n}">{ic(i)}{t}</a>' for n, (i, t, _) in enumerate(L['faq']))
    groups = ''.join(
        f'<section class="fq-group" id="g{n}"><h2>{tile(i, "t40", "drk")}{t}</h2><div class="qa">'
        + ''.join(f'<details{" open" if n == 0 and m == 0 else ""}><summary><h3>{q}</h3>{ic("plus")}</summary><p>{a}</p></details>' for m, (q, a) in enumerate(qs))
        + '</div></section>' for n, (i, t, qs) in enumerate(L['faq']))
    allq = [qa for _, _, qs in L['faq'] for qa in qs]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "FAQPage", "@id": self_url + "#faq", "url": self_url, "name": strip(L["faq_title"]), "description": strip(L["faq_desc"]),
         "inLanguage": L["lang"], "isPartOf": {"@id": D + "/#website"}, "author": {"@id": D + "/#othman"}, "dateModified": MODIFIED,
         "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in allq]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": L["home"], "item": L["self_url"]},
            {"@type": "ListItem", "position": 2, "name": strip(L["faq_h2"]), "item": self_url}]},
        {"@type": "Person", "@id": D + "/#othman", "name": "Othman Altamimi", "alternateName": "عثمان التميمي", "url": D + "/", "sameAs": [LI]}]}
    return f'''<!doctype html>
<html lang="{L["lang"]}" dir="{L["dir"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{L["faq_title"]}</title>
<meta name="description" content="{L["faq_desc"]}">
<meta name="author" content="Othman Altamimi">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta property="og:site_name" content="{L["site_name"]}">
<meta property="og:title" content="{L["faq_title"]}">
<meta property="og:description" content="{L["faq_desc"]}">
<meta property="og:locale" content="{L["locale"]}">
<meta property="og:locale:alternate" content="{L["alt_locale"]}">
<meta property="og:type" content="website">
<meta property="og:url" content="{self_url}">
<meta property="og:image" content="{D}/assets/og-image.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{L["og_alt"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{L["faq_title"]}">
<meta name="twitter:description" content="{L["faq_desc"]}">
<meta name="twitter:image" content="{D}/assets/og-image.jpg">
<meta name="theme-color" content="#0e4c50">
<link rel="canonical" href="{self_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="ar" href="{ar_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="icon" href="assets/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="assets/favicon-48.png">
<link rel="icon" type="image/png" sizes="96x96" href="assets/favicon-96.png">
<link rel="icon" type="image/png" sizes="192x192" href="assets/favicon-192.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{CSS}
</style>
</head>
<body class="is-scrolled fq-page">
{SPRITE}
<a class="skip" href="#main">{L["skip"]}</a>
<header class="nav" id="nav">
  <div class="wrap nav-in">
    <a class="brand" href="{home}" aria-label="{L["home"]}"><img src="{SIG} alt="{L["sig_alt"]}"></a>
    <nav class="pills" aria-label="{L["menu"]}">{nav}</nav>
    <div class="nav-end">
      <a class="iconbtn" href="{L["faq_other"]}" hreflang="{L["other_lang"]}" lang="{L["other_lang"]}" aria-label="{L["other_label"]}" title="{L["other_label"]}">{ic("globe")}</a>
      <a class="iconbtn fq-home" href="{home}" aria-label="{L["home"]}" title="{L["home"]}">{ic("arrow-left", "flip")}</a>
    </div>
  </div>
</header>
<main id="main">
  <section class="fq-hero">
    <div class="wrap">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{home}">{L["home"]}</a><span aria-hidden="true">/</span><span aria-current="page">{L["faq_h2"]}</span></nav>
      <h1>{L["faq_h1"]}</h1>
      <p>{L["faq_lead"]}</p>
      <div class="fq-jumps">{jump}</div>
    </div>
  </section>
  <div class="faq fq-body"><div class="wrap faq-in">{groups}
    <div class="fq-cta"><h2>{L["faq_cta_h"]}</h2><a class="btn cta lg" href="{wa}" target="_blank" rel="noopener">{ic("message-circle")}{L["faq_cta"]}</a></div>
  </div></div>
</main>
<footer>
  <div class="wrap ft">
    <img src="{SIG} loading="lazy" decoding="async" alt="{L["sig_alt"]}">
    <p>{L["foot"]} · {ft_links(L)}</p>
    <nav class="socials" aria-label="{L["ct_h2"]}">{socials}</nav>
  </div>
</footer>
{TRACK}</body>
</html>
'''


def post_date(i):
    ms = int(_U[i].split(':')[1]) >> 22
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).date()

AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

def bidi(t):
    """Keep mixed tokens like 7-Eleven in the right order inside Arabic text."""
    return re.sub(r'(?<![\w-])(\d+-[A-Za-z][\w-]*)', r'<bdi>\1</bdi>', t)

def post_body(text):
    """Post text exactly as published (no word changed), laid out as an article:
    lead, sub-headings, card lists, numbered steps, quote and a closing takeaway."""
    lines = [x.rstrip() for x in text.strip().split('\n')]
    tags = []
    if lines and re.fullmatch(r'(#[^\s#]+\s*)+', lines[-1].strip()):
        tags = lines.pop().split()
    # group into blocks: paragraphs (list of lines) and lists (kind, items); blank lines never split a list
    blocks, para = [], []
    for x in lines + ['']:
        t = x.strip()
        m = re.match(r'^(\*|\d+\.)\s+(.*)', t)
        if m:
            if para: blocks.append(('p', para)); para = []
            k = 'ul' if m.group(1) == '*' else 'ol'
            if blocks and blocks[-1][0] == k: blocks[-1][1].append(m.group(2))
            else: blocks.append((k, [m.group(2)]))
        elif not t:
            if para: blocks.append(('p', para)); para = []
        else:
            para.append(t)
    E = lambda t: bidi(esc(t))
    def term(t):  # "Term: description" -> bold term
        m = re.match(r'^([^:：]{1,32}:)\s*(.+)$', t)
        return f'<b>{E(m.group(1))}</b> <span>{E(m.group(2))}</span>' if m else f'<span>{E(t)}</span>'
    series = ''
    if blocks and blocks[0][0] == 'p' and 'الحلقة' in blocks[0][1][0] and '|' in blocks[0][1][0]:
        series = blocks.pop(0)[1][0]
    out, take, closing = [], None, None
    for n, (k, v) in enumerate(blocks):
        last = n == len(blocks) - 1
        if k in ('ul', 'ol'):
            plain = k == 'ul' and not any(re.match(r'^[^:：]{1,32}:\s*.+$', x) for x in v) and max(len(x) for x in v) <= 40
            out.append(f'<{k} class="a-{k}{" a-chips" if plain else ""}">' + ''.join(f'<li>{term(x) if k == "ul" else E(x)}</li>' for x in v) + f'</{k}>')
            continue
        one = len(v) == 1
        t0 = v[0]
        if n == 0:
            out.append('<p class="a-lead">' + '<br>'.join(E(x) for x in v) + '</p>'); continue
        if one and t0 in ('الخلاصة:',):
            take = len(out); out.append(None); continue
        if one and re.match(r'^[«"“].*[»"”]\.?$', t0):
            out.append(f'<blockquote class="a-quote">{E(t0)}</blockquote>'); continue
        if one and re.match(r'^مثال:\s', t0):
            out.append(f'<div class="a-note"><b>مثال:</b><p>{E(t0[5:].strip())}</p></div>'); continue
        if not one and len(v[0]) <= 24 and v[0].endswith(':'):
            out.append(f'<div class="{"a-take" if last else "a-note"}"><b>{E(v[0])}</b><p>' + '<br>'.join(E(x) for x in v[1:]) + '</p></div>'); continue
        if one and len(t0) <= 45 and t0[-1] in ':؟?' and not last:
            out.append(f'<h2 class="a-h">{E(t0)}</h2>'); continue
        out.append('<p>' + '<br>'.join(E(x) for x in v) + '</p>')
    if take is not None:
        rest = [x for x in out[take + 1:]]
        out = out[:take] + ['<div class="a-take"><b>الخلاصة:</b>' + ''.join(rest) + '</div>']
    elif out and out[-1].startswith('<p>'):
        out[-1] = '<p class="a-end">' + out[-1][3:]
    head = f'<span class="a-series">{E(series)}</span>' if series else ''
    return head + ''.join(out), tags

def extra_words(slug):
    x = EXTRA.get(slug)
    if not x: return 0
    flat = lambda v: ' '.join(flat(i) for i in v) if isinstance(v, (list, tuple)) else str(v)
    return len(flat([x['blocks'], x['faq']]).split())

def read_time(a):
    mins = max(1, round((len(_P[a['post']][1].split()) + extra_words(a['slug'])) / 180))
    return {1: 'قراءة دقيقة', 2: 'قراءة دقيقتين'}.get(mins, f'قراءة {mins} دقائق')

def extra_html(slug):
    """Added explanation under the post. Never mixed with the post text."""
    x = EXTRA.get(slug)
    if not x: return ''
    def E(t):
        t = bidi(esc(t))
        return re.sub(r'(=IRR\(A1:A4\)|(?<!\d)-100000)', r'<bdi class="code">\1</bdi>', t)
    def li(t):
        m = re.match(r'^([^:]{1,32}:)\s+(.+)$', t)
        return f'<li><b>{E(m.group(1))}</b> <span>{E(m.group(2))}</span></li>' if m else f'<li><span>{E(t)}</span></li>'
    out = []
    for blk in x['blocks']:
        k = blk[0]
        if k == 'h': out.append(f'<h3 class="a-h" id="{blk[1]}">{E(blk[2])}</h3>')
        elif k == 'p': out.append(f'<p>{E(blk[1])}</p>')
        elif k == 'ul': out.append('<ul class="a-ul">' + ''.join(li(t) for t in blk[1]) + '</ul>')
        elif k == 'ol': out.append('<ol class="a-ol">' + ''.join(f'<li><span>{E(t)}</span></li>' for t in blk[1]) + '</ol>')
        elif k == 'note': out.append(f'<div class="a-note"><b>{E(blk[1])}</b><p>{E(blk[2])}</p></div>')
        elif k == 'table':
            h = blk[1]
            w = ' w' if max(len(c) for r in blk[2] for c in r[1:]) > 22 else ''
            out.append(f'<table class="a-tb{w}"><thead><tr>' + ''.join(f'<th scope="col">{E(c)}</th>' if c else '<td></td>' for c in h) + '</tr></thead><tbody>'
                       + ''.join(f'<tr><th scope="row">{E(r[0])}</th>' + ''.join(f'<td data-l="{E(h[i + 1])}">{E(c)}</td>' for i, c in enumerate(r[1:])) + '</tr>' for r in blk[2]) + '</tbody></table>')
    toc = ''.join(f'<a href="#{b_[1]}">{E(b_[2])}</a>' for b_ in x['blocks'] if b_[0] == 'h') + '<a href="#qa">أسئلة شائعة</a>'
    qa = ''.join(f'<details><summary><h4>{E(q)}</h4>{ic("plus")}</summary><p>{E(t)}</p></details>' for q, t in x['faq'])
    rel = ''.join(f'<a class="more" href="{u}.html">{t}{ic("arrow-right", "flip")}</a>' for u, t in x['related'])
    return (f'<section class="art-x" id="explain" aria-labelledby="xh"><div class="x-head"><span class="x-lab">{ic("book-open")}شرح موسّع</span>'
            f'<h2 id="xh">افهمها أكثر، بالأمثلة والأرقام</h2><p>{x["intro"]}</p><nav class="x-toc" aria-label="محتويات الشرح">{toc}</nav></div>'
            f'<div class="art-text">{"".join(out)}<h3 class="a-h" id="qa">أسئلة شائعة</h3></div><div class="qa">{qa}</div>'
            f'<div class="x-rel">{rel}</div><p class="x-note">{NOTE}</p></section>')


def ltr_head(h):
    """Keeps names like 7-Eleven in order in link previews and browser tabs (invisible left-to-right mark)."""
    fix = lambda m: m.group(0).replace('7-Eleven', '\u200e7-Eleven\u200e')
    h = re.sub(r'<title>.*?</title>', fix, h, count=1)
    return re.sub(r'<meta (?:name="(?:description|twitter:[a-z:]+)"|property="og:[a-z:]+") content="[^"]*"', fix, h)


def article_page(a, n):
    L = AR
    share = f'{D}/assets/share/{a["slug"][9:]}.jpg'
    i = a['post']; tags_, text = _P[i]
    url = f'{D}/{a["slug"]}.html'
    li_url = f'https://www.linkedin.com/feed/update/urn:li:{_U[i]}/'
    d = post_date(i); d_ar = f'{d.day} {AR_MONTHS[d.month - 1]} {d.year}'
    rt = read_time(a)
    xtra = EXTRA.get(a['slug']); updated = xtra['updated'] if xtra else MODIFIED
    body, htags = post_body(text)
    seo_t = a.get('seo') or a['title']
    if len(seo_t) + 16 <= 60: seo_t += ' | عثمان التميمي'
    wa = f'https://wa.me/{PHONE}?text={quote(L["wa_text"])}'
    links = {'wa': wa, 'mail': f'mailto:{EMAIL}', 'tel': f'tel:+{PHONE}', 'li': LI}
    socials = ''.join(
        f'<a class="iconbtn" href="{links[k]}"{" target=_blank rel=noopener" if k in ("wa", "li") else ""} aria-label="{t}" title="{t}">{ic(i_)}</a>'
        for i_, t, s_, k, pri in L['chans'])
    nav = ''.join(f'<a class="pill" href="ar.html#{k}">{ic(i_)}<span>{t}</span></a>' for k, i_, t in L['nav'])
    nav += art_pill(L) + f'<a class="pill" href="{L["faq_file"]}">{ic("circle-help")}<span>{L["faq_nav"]}</span></a>'
    cats = dict(L['txt']['filters'])
    cat = cats.get(tags_[0], '')
    others = [b for b in ARTICLES if b is not a][:3]
    rel = ''.join(f'<a class="art-rel" href="{b["slug"]}.html"><span class="tag">{cats.get(_P[b["post"]][0][0], "")}</span><b>{bidi(b["title"])}</b>{ic("arrow-left")}</a>' for b in others)
    ht = ''.join(f'<span>{esc(h)}</span>' for h in htags)
    jump = f'<a class="x-jump" href="#explain">{ic("book-open")}انتقل إلى الشرح الموسّع</a>' if xtra else ''
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "@id": url + "#article", "headline": a["title"], "description": a["desc"], "inLanguage": "ar",
         "datePublished": d.isoformat(), "dateModified": updated, "url": url, "mainEntityOfPage": url,
         "image": share, "wordCount": len(text.split()) + extra_words(a["slug"]),
         "keywords": [h.lstrip('#').replace('_', ' ') for h in htags],
         "author": {"@id": D + "/#othman"}, "publisher": {"@id": D + "/#othman"}, "isPartOf": {"@id": D + "/#website"},
         "sameAs": li_url},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": D + "/ar.html"},
            {"@type": "ListItem", "position": 2, "name": "المقالات", "item": D + "/articles.html"},
            {"@type": "ListItem", "position": 3, "name": a["title"], "item": url}]},
        {"@type": "Person", "@id": D + "/#othman", "name": "Othman Altamimi", "alternateName": "عثمان التميمي", "url": D + "/",
         "jobTitle": "Business Development & Franchise Brand Manager", "sameAs": [LI]}]}
    if xtra:
        ld["@graph"].append({"@type": "FAQPage", "@id": url + "#qa", "inLanguage": "ar", "isPartOf": {"@id": url + "#article"},
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": t}} for q, t in xtra['faq']]})
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{seo_t}</title>
<meta name="description" content="{a["desc"]}">
<meta name="author" content="عثمان التميمي">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta property="og:site_name" content="{L["site_name"]}">
<meta property="og:title" content="{a["title"]}">
<meta property="og:description" content="{a["desc"]}">
<meta property="og:locale" content="ar_SA">
<meta property="og:type" content="article">
<meta property="article:published_time" content="{d.isoformat()}">
<meta property="article:author" content="{D}/ar.html">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{share}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(a["title"])} - عثمان التميمي">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{a["title"]}">
<meta name="twitter:description" content="{a["desc"]}">
<meta name="twitter:image" content="{share}">
<meta name="theme-color" content="#0e4c50">
<link rel="canonical" href="{url}">
<link rel="icon" href="assets/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="48x48" href="assets/favicon-48.png">
<link rel="icon" type="image/png" sizes="96x96" href="assets/favicon-96.png">
<link rel="icon" type="image/png" sizes="192x192" href="assets/favicon-192.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{CSS}
</style>
</head>
<body class="is-scrolled fq-page">
{SPRITE}
<a class="skip" href="#main">{L["skip"]}</a>
<header class="nav" id="nav">
  <div class="wrap nav-in">
    <a class="brand" href="ar.html" aria-label="الرئيسية"><img src="{SIG} alt="{L["sig_alt"]}"></a>
    <nav class="pills" aria-label="{L["menu"]}">{nav}</nav>
    <div class="nav-end">
      <a class="iconbtn" href="./" hreflang="en" lang="en" aria-label="English" title="English">{ic("globe")}</a>
      <a class="iconbtn fq-home" href="ar.html" aria-label="الرئيسية" title="الرئيسية">{ic("arrow-left", "flip")}</a>
    </div>
  </div>
</header>
<main id="main">
  <article>
    <span class="art-prog" aria-hidden="true"></span>
    <header class="fq-hero art-hero">
      <div class="wrap art-grid">
        <div class="art-head">
          <nav class="crumbs" aria-label="مسار التنقل"><a href="ar.html">الرئيسية</a><span aria-hidden="true">/</span><a href="articles.html">المقالات</a></nav>
          <span class="art-cat">{ic(TAG_ICON.get(tags_[0], "lightbulb"))}{cat}</span>
          <h1>{bidi(a["title"])}</h1>
          <div class="art-meta">
            <picture><source type="image/webp" srcset="assets/othman.webp"><img src="assets/othman.png" alt="" width="487" height="647"></picture>
            <div><b>عثمان التميمي</b><span><time datetime="{d.isoformat()}">{d_ar}</time> · {rt}</span></div>
          </div>
          {jump}
        </div>
      </div>
    </header>
    <div class="art-body">
      <div class="wrap art-grid">
        <div class="art-main">
          <div class="art-text">{body}</div>
          <div class="art-tags">{ht}</div>
          <a class="btn line-d" href="{li_url}" target="_blank" rel="noopener">{ic("linkedin")}نُشر أولًا على لينكدإن</a>
          {extra_html(a["slug"])}
        </div>
        <aside class="art-side">
          <div class="side-card">
            <picture><source type="image/webp" srcset="assets/othman.webp"><img src="assets/othman.png" alt="" width="487" height="647" loading="lazy"></picture>
            <b>عثمان التميمي</b>
            <span>مستشار تطوير الأعمال والامتياز التجاري، الرياض</span>
            <ul class="side-facts"><li><b class="num">350+</b>نقطة بيع</li><li><b class="num">+22%</b>نمو</li><li><b class="num">10+</b>امتياز</li></ul>
            <a class="btn cta" href="{wa}" target="_blank" rel="noopener">{ic("message-circle")}{L["cta"]}</a>
          </div>
        </aside>
      </div>
      <div class="wrap">
        <section class="art-more" aria-labelledby="more{n}">
          <div class="art-more-h"><h2 id="more{n}">مقالات أخرى</h2><a class="more" href="articles.html">كل المقالات{ic("arrow-right", "flip")}</a></div>
          <div class="art-rels">{rel}</div>
        </section>
      </div>
    </div>
  </article>
</main>
<footer>
  <div class="wrap ft">
    <img src="{SIG} loading="lazy" decoding="async" alt="{L["sig_alt"]}">
    <p>{L["foot"]} · {ft_links(L)}</p>
    <nav class="socials" aria-label="{L["ct_h2"]}">{socials}</nav>
  </div>
</footer>
<script>(()=>{{const p=document.querySelector('.art-prog');const f=()=>{{const h=document.documentElement;p.style.transform='scaleX('+Math.min(1,h.scrollTop/((h.scrollHeight-h.clientHeight)||1))+')'}};addEventListener('scroll',f,{{passive:true}});f()}})();</script>
{TRACK}</body>
</html>
'''


def articles_page():
    L = AR
    url = D + '/articles.html'
    title = 'مقالات في تطوير الأعمال والاستثمار والامتياز | عثمان التميمي'
    desc = 'مقالات عثمان التميمي في تطوير الأعمال والتوسع والامتياز التجاري والتقييم المالي والاستثمار، مبنية على خبرة عملية في السوق السعودي.'
    cats = dict(L['txt']['filters'])
    cards = ''
    for a in ARTICLES:
        tags_, text = _P[a['post']]; d = post_date(a['post'])
        rt = read_time(a)
        cards += (f'<a class="al-card" href="{a["slug"]}.html"><span class="al-top"><span class="tag">{ic(TAG_ICON.get(tags_[0], "lightbulb"))}{cats.get(tags_[0], "")}</span>'
                  f'<time datetime="{d.isoformat()}">{d.day} {AR_MONTHS[d.month - 1]} {d.year}</time></span>'
                  f'<h2>{bidi(a["title"])}</h2><p>{bidi(a["desc"])}</p><span class="al-go">{rt}<span>اقرأ المقال{ic("arrow-left")}</span></span></a>')
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "ar",
         "isPartOf": {"@id": D + "/#website"}, "author": {"@id": D + "/#othman"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": n + 1, "url": f'{D}/{a["slug"]}.html', "name": a["title"]} for n, a in enumerate(ARTICLES)]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": D + "/ar.html"},
            {"@type": "ListItem", "position": 2, "name": "المقالات", "item": url}]}]}
    html = article_page(ARTICLES[0], 0)
    # built from an article page: put the general share image back
    html = re.sub(r'(<meta (?:property|name)="(?:og|twitter):image" content=")[^"]*', rf'\g<1>{D}/assets/og-image.jpg', html)
    html = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda m: m.group(1) + AR['og_alt'], html)
    head_end = html.index('<script type="application/ld+json">')
    head = html[:head_end]
    a0 = ARTICLES[0]
    head = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', head)
    for o, n in [
                 (f'content="{a0["title"]}"', f'content="{title}"'), (f'content="{a0["desc"]}"', f'content="{desc}"'),
                 (f'{D}/{a0["slug"]}.html', url), ('content="article"', 'content="website"')]:
        head = head.replace(o, n)
    head = re.sub(r'<meta property="article:[^>]+>\n', '', head)
    rest = html[head_end:]
    rest = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('\\', '\\\\') + '</script>', rest, count=1, flags=re.S)
    rest = rest.replace('<a class="pill" href="articles.html">', '<a class="pill" href="articles.html" aria-current="true">')
    main = f'''<main id="main">
  <section class="fq-hero">
    <div class="wrap">
      <nav class="crumbs" aria-label="مسار التنقل"><a href="ar.html">الرئيسية</a><span aria-hidden="true">/</span><span aria-current="page">المقالات</span></nav>
      <h1>مقالات في النمو والاستثمار والامتياز</h1>
      <p>أفكار عملية من خبرتي في تطوير الأعمال والتوسع وبناء الامتيازات في السوق السعودي.</p>
    </div>
  </section>
  <div class="art-body al-body"><div class="wrap"><div class="al-grid">{cards}</div>
    <div class="fq-cta"><h2>تبي تطبّق هذا على شركتك؟</h2><a class="btn cta lg" href="https://wa.me/{PHONE}?text={quote(L["wa_text"])}" target="_blank" rel="noopener">{ic("message-circle")}{L["cta"]}</a></div>
  </div></div>
</main>'''
    rest = re.sub(r'<main id="main">.*?</main>', lambda m: main, rest, count=1, flags=re.S)
    rest = re.sub(r'<script>\(\(\)=>\{const p=document.querySelector\(\'\.art-prog\'\).*?</script>\n', '', rest, flags=re.S)
    return head + rest


(ROOT / 'articles.html').write_text(articles_page(), encoding='utf-8')
print('wrote articles.html')

for n, a in enumerate(ARTICLES):
    html = ltr_head(article_page(a, n))
    (ROOT / (a['slug'] + '.html')).write_text(html, encoding='utf-8')
    print('wrote', a['slug'] + '.html', len(html), 'bytes')

for L in (EN, AR):
    html = faq_page(L)
    (ROOT / L['faq_file']).write_text(html, encoding='utf-8')
    print('wrote', L['faq_file'], len(html), 'bytes')

for L in (EN, AR):
    html = page(L)
    (ROOT / L['file']).write_text(html, encoding='utf-8')
    print('wrote', L['file'], len(html), 'bytes')
