"""Builds README.md and assets/*.svg from public GitHub data. Standard library only.

Run: GITHUB_TOKEN=$(gh auth token) python3 scripts/build.py
Edit the texts in LOG, STACK, CARDS, LINKS and header(); never edit the generated files.
"""
import datetime as dt
import hashlib, json, math, os, random, re, urllib.parse, urllib.request
from collections import defaultdict
from html import escape as X

USER='renatoaug'
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)

# ---- data: only what any visitor can see
def get(url,token=None):
    h={'User-Agent':'profile-readme'}
    if token: h['Authorization']='Bearer '+token
    with urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=30) as r: return r.read().decode()
def api(path): return json.loads(get('https://api.github.com/'+path,os.environ['GITHUB_TOKEN']))
def count(kind):
    r=api('search/issues?q='+urllib.parse.quote(f'author:{USER} is:public type:{kind}'))
    if r['incomplete_results']: raise SystemExit(f'incomplete search results for {kind}')
    return r['total_count']
cal=get(f'https://github.com/users/{USER}/contributions')
total=re.search(r'(?s)<h2[^>]*>\s*([\d,]+)',cal)[1]
cnt={m[0]:(0 if m[1]=='No' else int(m[1].replace(',',''))) for m in re.findall(r'for="(contribution-day[^"]+)"[^>]*>(No|[\d,]+) contribution',cal)}
days=sorted((dt.date.fromisoformat(re.search(r'data-date="([^"]+)',t)[1]),int(re.search(r'data-level="(\d)',t)[1]),cnt[re.search(r' id="([^"]+)',t)[1]]) for t in re.findall(r'<td[^>]*data-date[^>]*>',cal))
best=run=0
for d,l,n in days:
    run=run+1 if n else 0; best=max(best,run)
cur=0; z=days[:-1] if days[-1][2]==0 else days
for d,l,n in reversed(z):
    if not n: break
    cur+=1
if len(days)<360: raise SystemExit(f'calendar has only {len(days)} days; did the page change?')
own=[r for r in api(f'users/{USER}/repos?per_page=100') if not r['fork'] and not r['private']]
for r in own: r['langs']=api(f"repos/{USER}/{r['name']}/languages")
stars=sum(r['stargazers_count'] for r in own)
prs,iss=count('pr'),count('issue')
content_core=api('repos/lfnovo/content-core')['stargazers_count']

# ---- look
TH={
'dark':dict(ramp=['#2b0716','#4d0825','#7a0238','#a30046','#d6005c','#ff2f86','#ff7fb0','#ffd3e3'],fg='#f4f4fa',sub='#9b9bab',ac='#ff2f86',line='#30363d',empty='#1c1c24',lv=['#1c1c24','#5c0a2c','#a30046','#ff006e','#ff7fb0'],let=['#ff006e','#ff2f86','#ff4d8f'],noise=['#2b0716','#4d0825','#a30046','#ff006e'],lang=['#ff006e','#ff7fb0','#7b4de0','#b79bff','#f4f4fa','#6e6e80']),
'light':dict(ramp=['#2a0313','#5c0a2c','#8c0340','#c00055','#e8307c','#f573a8','#fbb0cd','#fdd9e7'],fg='#1f2328',sub='#59636e',ac='#d6005c',line='#d1d9e0',empty='#ebedf0',lv=['#ebedf0','#ffc2d9','#ff7fb0','#e60063','#8c0340'],let=['#a30046','#d6005c','#ff006e'],noise=['#fdd9e7','#fbb0cd','#f573a8','#d6005c'],lang=['#d6005c','#f573a8','#6a3fd0','#ab90ee','#1f2328','#9aa3ad'])}
MONO='ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'
def svg(w,h,label,body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{X(label)}">
<style>text{{font-family:{MONO}}}.a{{animation:i .5s ease-out both}}@keyframes i{{from{{opacity:0}}}}@media (prefers-reduced-motion:reduce){{.a{{animation:none}}}}</style>
{body}
</svg>'''
def T(x,y,s,c,z=15,w=400,a='start'): return f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{a}">{X(str(s))}</text>'
def R(x,y,s,c,extra=''): return f'<path fill="{c}" d="{sq(x,y,s)}"{extra}/>'
def head(t,name,cmd,x=0): return R(x,8,11,t['ac'])+T(x+20,19,name,t['fg'],16,700)+T(x+20+len(name)*9.7+14,19,cmd,t['sub'],14)
PORTRAIT=open(f'{HERE}/portrait.txt').read().splitlines()
F={'R':'11110 10001 10001 11110 10100 10010 10001','E':'11111 10000 10000 11110 10000 10000 11111',
'N':'10001 11001 11001 10101 10011 10011 10001','A':'01110 10001 10001 11111 10001 10001 10001',
'T':'11111 00100 00100 00100 00100 00100 00100','O':'01110 10001 10001 10001 10001 10001 01110'}
W,H=840,194
def sq(x,y,s): return f'M{x:g} {y:g}h{s:g}v{s:g}h-{s:g}z'
def header(pal,fg,sub,accent,noise):
    port=defaultdict(list)
    for r,row in enumerate(PORTRAIT):
        for c,ch in enumerate(row):
            if ch=='.': continue
            d=int(min(11,max(0,(64-r)/8+random.random()*4)))
            port[(int(ch),d)].append(sq(c*3,1+r*3,2.5))
    p=[f'<path class="p" style="animation-delay:{d*.09:.2f}s" fill="{pal[l]}" d="{"".join(q)}"/>' for (l,d),q in sorted(port.items())]
    P,NX,NY=17.8,219,1
    let=defaultdict(list); noi=defaultdict(list)
    on=set()
    for i,ch in enumerate('RENATO'):
        for r,row in enumerate(F[ch].split()):
            for c,b in enumerate(row):
                if b=='1': on.add((i*6+c,r))
    for c in range(35):
        for r in range(7):
            s=sq(round(NX+c*P,1),round(NY+r*P,1),15.3)
            noi[(random.choice(noise),random.randrange(6))].append(s)
            if (c,r) in on: let[(random.choice(accent),int(c/35*8))].append(s)
    n=[f'<path class="n" style="animation-delay:{d*.08:.2f}s" fill="{k}" d="{"".join(q)}"/>' for (k,d),q in noi.items()]
    t=[f'<path class="l" style="animation-delay:{1+d*.09:.2f}s" fill="{k}" d="{"".join(q)}"/>' for (k,d),q in let.items()]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Renato, AI Engineer at Supernova Labs, Curitiba, Brazil">
<style>
.p,.l,.t{{animation:i .5s ease-out both}}
.n{{opacity:0;animation:n 1.5s ease-in-out both}}
.t{{animation-delay:1.9s;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
@keyframes i{{from{{opacity:0}}}}
@keyframes n{{0%{{opacity:0}}35%,60%{{opacity:1}}100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.p,.l,.t,.n{{animation:none}}}}
</style>
{"".join(p)}
{"".join(n)}
{"".join(t)}
<g class="t"><text x="219" y="160" font-size="22" font-weight="600" fill="{fg}">AI Engineer at Supernova Labs</text>
<path fill="{accent[0]}" d="{sq(219,178,12)}"/><text x="240" y="190" font-size="17" fill="{sub}">Curitiba, PR, Brazil</text></g>
</svg>'''

# ---- content
L=defaultdict(int)
for r in own:
    for n,size in r['langs'].items(): L[n]+=size
tot=sum(L.values()); top=sorted(L.items(),key=lambda x:-x[1]); top=top[:5]+[('Other',sum(v for _,v in top[5:]))]
raw=[v/tot*100 for _,v in top]; cells=[int(p) for p in raw]
for i in sorted(range(6),key=lambda i:cells[i]-raw[i])[:100-sum(cells)]: cells[i]+=1
LOG=[('building applied AI at Supernova Labs','Aug 2026'),('shipped PlatJourney, a PlayStation platinum companion','2026'),('shipped Clauddy, a desktop pet for Claude Code limits','2026'),('took over engineering for Qulture.Rocks','2025'),('led engineering at UOL EdTech, up to 30 engineers','2022'),('became Head of Engineering at Skore','2021'),('joined Skore as a junior developer','2018'),('init: full stack developer','2016')]
STACK=[('python','Python','#3776AB'),('typescript','TypeScript','#3178C6'),('rust','Rust',None),('rubyonrails','Rails','#D30001'),('react','React','#149ECA'),('nextdotjs','Next.js',None),('nuxtdotjs','Nuxt','#00B96B'),('nestjs','NestJS','#E0234E'),('fastapi','FastAPI','#009688'),('langgraph','LangGraph',None),('surrealdb','SurrealDB','#FF00A0'),('postgresql','PostgreSQL','#4F86C6'),('googlecloud','GCP','#4285F4'),('amazonwebservices','AWS','#FF9900'),('kubernetes','Kubernetes','#326CE5'),('docker','Docker','#2496ED')]
def icon(n,x,y,s,c):
    d=re.findall(r' d="([^"]+)"',open(f'{HERE}/icons/{n}.svg').read())
    return f'<g transform="translate({x} {y}) scale({s/24})" fill="{c}">'+''.join(f'<path d="{q}"/>' for q in d)+'</g>'
sr={r['name']:r['stargazers_count'] for r in own}
CARDS=[('platjourney','PlatJourney','',['Tells PlayStation trophy hunters what','to do next: missables, a route for today','and which platinum to chase after.'],'TypeScript · Python · RAG · MCP','https://platjourney.com'),
('clauddy','Clauddy',sr['claude-usage-monitor'],['A pixel-art desktop pet that tracks your','Claude Code limits and reacts to them.'],'Rust · TypeScript','https://github.com/renatoaug/claude-usage-monitor'),
('content-core','content-core',content_core,['Extracts what matters from any media','source: documents, audio, video, web.','Open source, I contribute to it.'],'Python · contributor','https://github.com/lfnovo/content-core'),
('medeve','Me Deve','',['Receivables and friendly reminders for','small merchants who sell on credit.','186,955 registered users.'],'Nuxt.js · NestJS · Firestore','https://medeve.com.br')]
LINKS=[('website','rames.io',None,'https://rames.io'),('linkedin','LinkedIn','linkedin','https://www.linkedin.com/in/renatoames'),('instagram','Instagram','instagram','https://www.instagram.com/renato.ames'),('email','Email','gmail','mailto:orenato.ames@gmail.com')]
def put(n,t,s): open(f'{ROOT}/assets/{n}-{t}.svg','w').write(s)
os.makedirs(ROOT+'/assets',exist_ok=True)
for tn,t in TH.items():
    random.seed(7)
    put('header',tn,header(t['ramp'],t['fg'],t['sub'],t['let'],t['noise']))
    b=head(t,'about','git log --graph'); y0=52
    b+=f'<path d="M6 {y0}V{y0+31*(len(LOG)-1)}" stroke="{t["ac"]}" stroke-width="2"/>'
    for i,(m,d) in enumerate(LOG):
        y=y0+i*31; b+=R(0,y-6,12,t['ac'])
        b+=T(28,y+5,hashlib.sha1(m.encode()).hexdigest()[:7],t['sub'],14); x=100
        if i==0: b+=T(x,y+5,'(HEAD -> main)',t['ac'],15,600); x+=136
        b+=T(x,y+5,m,t['fg'],15)+T(840,y+5,d,t['sub'],14,400,'end')
    put('about',tn,svg(840,y0+31*len(LOG)-8,'About: '+'; '.join(m for m,_ in LOG),b))
    b=head(t,'stack',f'ls ~/stack | wc -l → {len(STACK)}')
    for i,(n,l,c) in enumerate(STACK):
        x,y=(i%8)*105,42+(i//8)*92
        b+=icon(n,x+36.5,y+10,32,c or t['fg'])+T(x+52.5,y+66,l,t['sub'],13,400,'middle')
    put('stack',tn,svg(840,222,'Stack: '+', '.join(l for _,l,_ in STACK),b))
    # stats: bar height on a log scale, the exact number sits on top
    b=head(t,'stats','log scale'); vals=[(int(total.replace(',','')),'contribs'),(prs,'PRs'),(iss,'issues'),(stars,'stars'),(len(own),'repos')]; mx=math.log(vals[0][0]+1)
    for i,(v,l) in enumerate(vals):
        k=max(1,round(math.log(v+1)/mx*14)); x=6+i*88
        for j in range(k): b+=f'<g class="a" style="animation-delay:{j*.05+i*.06:.2f}s">'+''.join(R(x+q*11,204-j*11,9.5,t['let'][(j+q*2+i)%3]) for q in range(5))+'</g>'
        b+=T(x+27,196-(k-1)*11,f'{v:,}',t['fg'],15,700,'middle')+T(x+27,234,l,t['sub'],13,400,'middle')
    b+=head(t,'languages','public repos',480); seq=[i for i,n in enumerate(cells) for _ in range(n)]
    for r in range(10): b+=f'<g class="a" style="animation-delay:{r*.06:.2f}s">'+''.join(R(480+c*17,48+r*17,15,t['lang'][seq[r*10+c]]) for c in range(10))+'</g>'
    for i,(n,_) in enumerate(top): b+=R(674,56+i*27,11,t['lang'][i])+T(694,66+i*27,n,t['fg'],14)+T(840,66+i*27,f'{raw[i]:.1f}%',t['sub'],14,400,'end')
    put('stats',tn,svg(840,244,f'{total} contributions in the last year, {prs} public pull requests, {iss} public issues, {stars} stars, {len(own)} repositories',b))
    b=head(t,'streak','git log --since=1.year'); st=days[0][0]; wk=defaultdict(str); lm=None; lx=-99
    for d,l,n in days:
        w,r=divmod((d-st).days,7); wk[w]+=R(w*12.2,62+r*12.2,10.4,t['lv'][l])
        if r==0 and d.month!=lm:
            lm=d.month
            if w*12.2-lx>30 and w<51: b+=T(w*12.2,52,d.strftime('%b'),t['sub'],12); lx=w*12.2
    b+=''.join(f'<g class="a" style="animation-delay:{w*.02:.2f}s">{q}</g>' for w,q in wk.items())
    for i,(v,l) in enumerate([(total,'contributions'),(f'{cur} days','current streak'),(f'{best} days','longest this year')]): b+=T(840,54+i*40,v,t['ac'] if i==0 else t['fg'],17,700,'end')+T(840,71+i*40,l,t['sub'],12,400,'end')
    put('streak',tn,svg(840,158,f'{total} contributions in the last year, current streak {cur} days, longest {best} days',b))
    put('projects',tn,svg(840,30,'Projects',head(t,'projects','ls ~/projects')))
    for n,name,s,desc,tech,_ in CARDS:
        b=f'<rect x=".5" y=".5" width="409" height="149" rx="6" fill="none" stroke="{t["line"]}"/>'+R(18,20,11,t['ac'])+T(38,31,name,t['ac'],16,700)
        if s!='': b+=T(392,31,f'★ {s}',t['sub'],14,400,'end')
        b+=''.join(T(18,58+i*20,q,t['fg'],14) for i,q in enumerate(desc))+T(18,133,tech,t['sub'],13)
        put('card-'+n,tn,svg(410,160,f'{name}: '+' '.join(desc),b))
    for n,l,ic,_ in LINKS:
        b=(icon(ic,30,10,20,t['ac']) if ic else ''.join(R(30+c*7,10+r*7,6,t['ac']) for r in range(3) for c in range(3)))+T(62,26,l,t['fg'],15,600)
        put('link-'+n,tn,svg(200,40,l,b))
    b=T(0,20,'$ git push origin main',t['fg'],15,700)+T(0,42,f'Writing objects: 100% ({total}/{total}), done.',t['sub'],14)+''.join(R(i*14,54,12,t['ramp'][min(5,1+i//12)] if tn=='dark' else t['ramp'][max(2,6-i//12)]) for i in range(60))
    put('footer',tn,svg(840,72,'git push origin main',b))
def pic(n,alt,w,href=None):
    s=f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{n}-dark.svg"><img src="assets/{n}-light.svg" width="{w}" alt="{X(alt)}"></picture>'
    return f'<a href="{href}">{s}</a>' if href else s
P=[pic('header','Renato, AI Engineer at Supernova Labs, Curitiba, Brazil','100%'),pic('about','About','100%'),pic('stack','Stack','100%'),pic('stats','GitHub stats and languages','100%'),pic('streak','Contribution streak','100%'),pic('projects','Projects','100%'),
'<p align="center">\n'+'\n'.join(pic('card-'+c[0],c[1]+': '+' '.join(c[3]),'49%',c[5]) for c in CARDS)+'\n</p>','<p align="center">\n'+'\n'.join(pic('link-'+n,l,'23%',h) for n,l,_,h in LINKS)+'\n</p>',pic('footer','git push origin main','100%')]
md='\n\n'.join(P)+'\n'; open(ROOT+'/README.md','w').write(md)
