"""Render the built theme as WordPress would serve it (pretty permalinks), for a local browser check. No PHP needed:
the generated PHP in parts/ is only echo sso_url / sso_js_url / theme URI calls."""
import html as H,json,os,re,shutil,sys
W=os.path.dirname(os.path.abspath(__file__)); T=os.path.join(W,'sight-savers-optics'); O=os.path.join(W,'preview')
D=json.load(open(os.path.join(W,'pages.json'),encoding='utf-8')); P=D['pages']
TH='/wp-content/themes/sight-savers-optics'
SV=json.load(open(os.environ['SSO_SAVED'],encoding='utf-8')) if os.environ.get('SSO_SAVED') else {}  # simulate saved edits (text only escaped; no contact swap)
CF=os.path.join(W,'content.json'); C=json.load(open(CF,encoding='utf-8')) if os.path.exists(CF) else {'groups':{}}
os.makedirs(O,exist_ok=True)
for x in os.listdir(O):
    q=os.path.join(O,x); shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)
shutil.copytree(T,O+TH)
def url(key,lang='en',tail=''):
    path=('ar/' if lang=='ar' else '')+('' if key=='index' else key)
    return '/'+(path+'/' if path else '')+tail if not tail.startswith('?') or True else ''
def u(key,lang='en',tail=''):
    path=('ar/' if lang=='ar' else '')+('' if key=='index' else key)
    base='/'+(path.strip('/')+'/' if path else '')
    q,h=(tail.split('#',1)+[''])[:2] if '#' in tail else (tail,'')
    return base+(q if q else '')+('#'+h if '#' in tail else '')
args=lambda s:[x.strip().strip("'") for x in s.split(',')]
urls={'en':{},'ar':{}}
for k in P: l,key=k.split('/',1); urls[l][key]=u(key,l)
for k,p in P.items():
    lang,key=k.split('/',1)
    body=open(os.path.join(T,'parts',lang,key+'.php'),encoding='utf-8').read().split('?>',1)[1]
    # editable slots (editable.py) with nothing saved: the original content
    body=re.sub(r"<\?php \$sso_im = sso_img\( '([^']*)', (\d+) \); if \( \$sso_im \) : \?>(.*?)<\?php echo \$sso_im; \?>>(.*?)<\?php else : \?>(.*?)<\?php endif; \?>",
                lambda m:(m.group(3)+'src="%s">'%H.escape(SV[m.group(1)+'|'+m.group(2)+'|img']) if m.group(1)+'|'+m.group(2)+'|img' in SV else m.group(5)),body,flags=re.S)
    def slot(m):
        k='%s|%s|%s'%(m.group(2),m.group(3),('alt_' if m.group(1)=='alt' else '')+m.group(4))
        if k in SV: return H.escape(SV[k],quote=True)
        return C['groups'][m.group(2)]['rows'][m.group(3)].get(m.group(4),'')
    body=re.sub(r"<\?php sso_(t|alt)\( '([^']*)', (\d+), '(en|ar)' \); \?>",slot,body)
    body=body.replace("<?php echo esc_url( get_template_directory_uri() ); ?>",TH)
    body=re.sub(r"<\?php echo esc_url\( sso_url\( (.*?) \) \); \?>",lambda m:u(*args(m.group(1))).replace('&','&amp;'),body)
    body=re.sub(r"<\?php echo sso_js_url\( (.*?) \); \?>",lambda m:u(*args(m.group(1))).replace('/','\\/'),body)
    assert '<?php' not in body,(k,re.search(r'<\?php.{0,80}',body).group(0))
    extra=re.sub(r'\{\{(u|a):([^}]*)\}\}',lambda m:TH+'/assets/'+m.group(2) if m.group(1)=='a' else u(*(lambda x:[x[1],x[0],x[2]])((m.group(2).split('|')+['',''])[:3])),p['head_extra'])
    css=''.join(f'<link rel="stylesheet" href="{TH}/assets/{c}">'+(f"<style>{p['css_inline'][str(i)]}</style>" if str(i) in p.get('css_inline',{}) else '') for i,c in enumerate(p['css']))
    hj=''.join(f'<script src="{TH}/assets/{s}"></script>' for s in p['js_head'])
    sw={'home':'/','theme':TH,'page':key,'lang':lang,'urls':urls,'langRedirect':False,'book':{'url':'/wp-admin/admin-post.php','nonce':'test'}}
    js=f'<script>window.SSO_WP={json.dumps(sw,ensure_ascii=False)};</script><script src="{TH}/assets/wp-shim.js"></script>'+''.join(f'<script{" defer" if s["defer"] else ""} src="{TH}/assets/{s["src"]}"></script>' for s in p['js'])
    rob=f'<meta name="robots" content="{p["robots"]}">' if p['robots'] else ''
    NT=' translate="no"'  # as header-ar.php
    html=(f'<!doctype html><html lang="{lang}" dir="{p["dir"]}"{NT if lang=="ar" else ""} data-theme="p2" data-root="{TH}/"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{p["title"]}</title><meta name="description" content="{p["desc"]}">{rob}{extra}{css}{hj}<script>{p["head_js"]}</script></head>'
          f'<body class="{p["body_class"]}">{body}{js}</body></html>')
    out=os.path.join(O,u(key,lang).strip('/'),'index.html')
    os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'w',encoding='utf-8').write(html)
print('rendered',len(P),'pages ->',O)
