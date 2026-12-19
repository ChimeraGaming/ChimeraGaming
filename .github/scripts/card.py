import math, random, html, datetime
from pathlib import Path
from featured import api, top_projects
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
E=html.escape
USER='ChimeraGaming'

def draw(user,repos,pins,weeks,languages,shown):
    r=random.Random(42); W=1200; H=1080
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', '''<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#020617"/><stop offset=".55" stop-color="#123849"/><stop offset="1" stop-color="#071421"/></linearGradient><linearGradient id="aur" x2="0" y2="1"><stop stop-color="#a78bfa" stop-opacity="0"/><stop offset=".45" stop-color="#44ffbf" stop-opacity=".7"/><stop offset="1" stop-color="#13bfae" stop-opacity="0"/></linearGradient><linearGradient id="snow" x2="0" y2="1"><stop stop-color="#e3f5ff"/><stop offset="1" stop-color="#314c65"/></linearGradient><clipPath id="clip"><rect width="1200" height="1080" rx="28"/></clipPath></defs><g clip-path="url(#clip)"><rect width="1200" height="1080" fill="url(#sky)"/>''']
    def add(s): a.append(s)
    def text(x,y,s,size=22,color='#e6f5ff',anchor='start',weight='normal'):
        add(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}" stroke="#06101c" stroke-width="1.5" stroke-opacity=".65" paint-order="stroke fill">{E(str(s))}</text>')
    # Smooth luminous ribbons and layered alpine ridges.
    add('<defs><filter id="glow" x="-30%" y="-50%" width="160%" height="200%"><feGaussianBlur stdDeviation="22"/></filter><linearGradient id="veil" x2="0" y2="1"><stop stop-color="#020817" stop-opacity=".12"/><stop offset=".48" stop-color="#020817" stop-opacity=".35"/><stop offset="1" stop-color="#020817" stop-opacity=".82"/></linearGradient></defs>')
    for i in range(160):
        add(f'<circle cx="{r.randrange(W)}" cy="{r.randrange(650)}" r="{r.uniform(.3,1.5):.1f}" fill="#d9eeff" opacity="{r.uniform(.15,.7):.2f}"/>')
    for i,c in enumerate(['#8964ee','#21cfa7','#78ffca','#21a8c9']):
        y=75+i*45
        add(f'<path d="M-100 {y+180} C180 {y-170} 350 {y-100} 610 {y+70} S1040 {y+180} 1300 {y-60}" fill="none" stroke="{c}" stroke-width="{95-i*12}" opacity=".30" filter="url(#glow)"><animateTransform attributeName="transform" type="translate" values="0 0;20 18;0 0" dur="{18+i*3}s" repeatCount="indefinite"/></path>')
    for layer in range(3):
        base=760+layer*100
        pts=[]
        for x in range(-40,1261,8):
            y=base-110*math.sin(x/125+layer)-65*math.sin(x/53+layer*2)-22*math.sin(x/17)-r.randrange(0,12)
            pts.append((x,int(y)))
        ridge='M'+' L'.join(f'{x} {y}' for x,y in pts)+' L1260 1080 L-40 1080Z'
        add(f'<path d="{ridge}" fill="{["#57798c","#38566c","#20384c"][layer]}"/>')
        for j in range(0,len(pts)-8,3):
            x,y=pts[j]; xx,yy=pts[j+3]; xxx,yyy=pts[j+7]
            add(f'<path d="M{x} {y} L{xx} {yy} L{xxx} {yyy} L{xx+35} {yy+75+r.randrange(90)} L{xx+10} {yy+30}Z" fill="#d1e5ef" opacity="{r.uniform(.08,.32):.2f}"/>')
    add('<rect width="1200" height="1080" fill="url(#veil)"/>')
    for i in range(150):
        x=r.randrange(W); y=r.randrange(H); rad=r.uniform(.5,3.3); d=r.randrange(15,55)
        add(f'<circle cx="{x}" cy="{y}" r="{rad:.1f}" fill="#effaff" opacity="{r.uniform(.15,.65):.2f}"><animateTransform attributeName="transform" type="translate" values="0 -1080;45 1080" dur="{d}s" begin="-{r.randrange(d)}s" repeatCount="indefinite"/></circle>')
    def panel(y,h): add(f'<rect x="42" y="{y}" width="1116" height="{h}" rx="0" fill="#071523" fill-opacity="0"/>')
    text(600,65,USER,42,anchor='middle',weight='bold'); text(600,100,'Just making things that I want to make.',23,anchor='middle')
    for x,label,n,icon in [(320,'Stars',sum(v['stargazers_count'] for v in repos),'star'),(600,'Repositories',len(repos),'repo'),(880,'Followers',user['followers'],'people')]:
        if icon=='star': add(f'<path transform="translate({x-60} 120)" d="M12 0 16 9 26 10 18 17 20 27 12 22 3 27 5 17 -2 10 8 9Z" fill="#f2cc60"/>')
        elif icon=='repo': add(f'<rect x="{x-60}" y="120" width="22" height="27" rx="3" fill="none" stroke="#9ce8da" stroke-width="3"/>')
        else: add(f'<g fill="none" stroke="#9ce8da" stroke-width="3"><circle cx="{x-48}" cy="127" r="7"/><path d="M{x-60} 147 Q{x-60} 133 {x-48} 135 Q{x-36} 133 {x-36} 147"/></g>')
        text(x,145,f'{n:,}',32,anchor='middle',weight='bold'); text(x,172,label,19,anchor='middle')
    panel(195,310); text(600,232,'Contribution Activity',28,'#a6f4e0','middle','bold')
    maximum=max((d['contributionCount'] for w in weeks for d in w['contributionDays']),default=1) or 1
    for x,w in enumerate(weeks):
        for d in w['contributionDays']:
            y=d['weekday']; n=d['contributionCount']; px=115+x*(1030/max(1,len(weeks)-1))-y*9; py=285+x*2.7+y*8; h=0 if not n else 5+52*math.sqrt(n/maximum); c='#28454c' if not n else '#65e6aa'
            add(f'<g transform="translate({px} {py})"><path d="M0 {-h} 15 {-h-4} 24 {-h+1} 9 {-h+5}Z" fill="{c}"/><path d="M0 {-h} 9 {-h+5} 9 5 0 0Z" fill="#247a58"/><path d="M9 {-h+5} 24 {-h+1} 24 1 9 5Z" fill="#10543f"/></g>')
    text(600,480,f'{sum(d["contributionCount"] for w in weeks for d in w["contributionDays"]):,} contributions · Past year',20,anchor='middle')
    panel(520,220); text(600,555,f'Languages · Smali [{"Shown" if shown else "Hidden"}]',26,'#a6f4e0','middle','bold')
    ls=Counter(languages); 
    if not shown: ls.pop('Smali',None)
    total=sum(ls.values()); top=ls.most_common(7); other=total-sum(v for _,v in top)
    if other: top.append(('Other',other))
    palette={'Java':'#b07219','Lua':'#5555ae','Python':'#3572a5','JavaScript':'#f1e05a','PowerShell':'#5391fe','Kotlin':'#a97bff','CSS':'#663399','Smali':'#dce4e9','Shell':'#89e051'}; colors=[palette.get(n,'#91b9c8') for n,v in top]; x=80
    for i,(name,v) in enumerate(top):
        width=1040*v/total; add(f'<rect x="{x}" y="575" width="{width}" height="12" fill="{colors[i]}"/>'); x+=width
        xx=85+(i%2)*550; yy=620+(i//2)*29; add(f'<circle cx="{xx}" cy="{yy-6}" r="6" fill="{colors[i]}"/>'); text(xx+17,yy,name,24); text(xx+490,yy,f'{100*v/total:.2f}%',24,anchor='end')
    if not total: text(600,635,'No language data',20,anchor='middle')
    panel(755,285); text(600,791,'Featured Projects',28,'#a6f4e0','middle','bold'); text(85,826,'LICENSE',17); text(320,826,'PROJECT',17); text(1100,826,'★',22,'#f2cc60','end')
    for i,p in enumerate(pins):
        y=857+i*29; info=p.get('licenseInfo') or {}; label=info.get('spdxId') or 'No License'; label='Custom License' if label=='NOASSERTION' else label
        text(85,y,label,23); text(320,y,p['name'],24,'#a6f4e0'); text(1100,y,p['stargazerCount'],24,'#f2cc60','end')
    add('</g></svg>'); return ''.join(a)

def main():
    user=api('https://api.github.com/users/'+USER); repos=[]; page=1
    while True:
        batch=api(f'https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}'); repos+=batch
        if len(batch)<100: break
        page+=1
    query='query { user(login:"ChimeraGaming") { contributionsCollection { contributionCalendar { weeks { contributionDays { weekday contributionCount } } } } } }'
    result=api('https://api.github.com/graphql',{'query':query})
    if result.get('errors'): raise RuntimeError(result['errors'])
    data=result['data']['user']; repos=[p for p in repos if not p.get('private')]; pins=top_projects(repos); weeks=data['contributionsCollection']['contributionCalendar']['weeks']; languages=Counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for lang in pool.map(lambda p:api(p['languages_url']),repos): languages.update(lang)
    for shown in (False,True):
        svg=draw(user,repos,pins,weeks,languages,shown)
        parts=[('card',0,1080)] if not shown else [('languages',520,220)]
        for name,y,h in parts:
            part=svg.replace('height="1080" viewBox="0 0 1200 1080"',f'height="{h}" viewBox="0 {y} 1200 {h}"',1)
            Path(f'arctic-{name}.svg').write_text(part,encoding='utf-8')
if __name__=='__main__': main()
