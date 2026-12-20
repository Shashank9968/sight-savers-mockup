import os,re,sys
T=sys.argv[1]; A=os.path.join(T,'assets')
MEDIA=re.compile(r'\.(jpe?g|png|webp|svg|gif|avif|mp4|webm|ico)$',re.I)
text=''
for root,_,fs in os.walk(T):
    for f in fs:
        if f.endswith(('.php','.css','.js','.json','.html','.txt','.webmanifest')):
            text+=open(os.path.join(root,f),encoding='utf-8',errors='ignore').read()+'\n'
names=set(re.findall(r'[\w.-]+\.(?:jpe?g|png|webp|svg|gif|avif|mp4|webm|ico)',text,re.I))
# JS that builds names from parts: keep anything whose stem prefix appears with a template (frames/...)
dyn=set(re.findall(r'assets/img/([\w-]+)/\$\{',text))
gone=0;size=0;kept=0
for root,_,fs in os.walk(A):
    rel=os.path.relpath(root,A).replace(os.sep,'/')
    for f in fs:
        if not MEDIA.search(f): continue
        if f in names or any(rel==('img/'+d) for d in dyn) or rel.startswith('fonts'):
            kept+=1; continue
        p=os.path.join(root,f); size+=os.path.getsize(p); os.remove(p); gone+=1
for root,ds,fs in sorted(os.walk(A),reverse=True):
    if not os.listdir(root): os.rmdir(root)
print('removed',gone,'unused media files, %.1f MB; kept %d'%(size/1e6,kept))
