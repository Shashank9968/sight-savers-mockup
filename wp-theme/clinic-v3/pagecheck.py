import sys,json,os,re
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
B='http://127.0.0.1:8790'
P=json.load(open('wp3/pages.json',encoding='utf-8'))['pages']
paths=[]
for k in P:
    l,key=k.split('/',1); p=('ar/' if l=='ar' else '')+('' if key=='index' else key+'/'); paths.append('/'+p)
# optional shard 'i/n' so the pages can be checked in parallel parts
if len(sys.argv)>1:
    i,n=map(int,sys.argv[1].split('/')); paths=paths[i::n]
exists=lambda path: os.path.exists('wp3/preview'+path+('index.html' if path.endswith('/') else ''))
bad_total=0
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome')
    for path in paths:
        pg=b.new_page(viewport={'width':1280,'height':900})
        fails=[];errs=[]
        pg.on('response',lambda r:fails.append(r.status.__str__()+' '+r.url) if r.status>=400 and '127.0.0.1' in r.url else None)
        pg.on('requestfailed',lambda r:fails.append('FAILED '+r.url) if '127.0.0.1' in r.url else None)
        pg.on('pageerror',lambda e:errs.append(str(e)[:150]))
        pg.goto(B+path,wait_until='networkidle'); pg.wait_for_timeout(300)
        pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(500)
        hrefs=pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
        broken=set()
        for h in hrefs:
            if h.startswith(('http','mailto:','tel:','#','javascript')) and not h.startswith(B): continue
            if '.html' in h: broken.add('STATIC '+h); continue
            pth=urlparse(h).path
            if pth and not exists(pth): broken.add(h)
        n=len(fails)+len(errs)+len(broken); bad_total+=n
        print(('OK  ' if not n else 'BAD ')+path, '' if not n else {'http':fails[:5],'js':errs[:3],'links':sorted(broken)[:6]})
        pg.close()
    b.close()
print('PAGES',len(paths),'PROBLEMS',bad_total)
