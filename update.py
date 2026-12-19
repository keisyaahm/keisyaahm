"""Render public GitHub activity and the tech stack as classic desktop windows."""
import base64
import json
import os
from pathlib import Path
from datetime import datetime, timezone, timedelta
import urllib.request
from xml.etree import ElementTree as ET

def stats():
    end = datetime.now(timezone.utc).date()
    start = end - timedelta(days=364)
    query = """
    query($from: DateTime!, $to: DateTime!) {
      user(login:"keisyaahm") {
        contributionsCollection(from:$from,to:$to) {
          totalCommitContributions totalPullRequestContributions
          contributionCalendar {
            weeks { contributionDays {date contributionCount} }
          }
        }
      }
    }"""
    body = dict(query=query, variables={'from':f'{start}T00:00:00Z','to':f'{end}T23:59:59Z'})
    req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps(body).encode(),
            headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'User-Agent':'Keisya-Activity'})
    with urllib.request.urlopen(req, timeout=25) as res:
        data = json.load(res)
    if data.get('errors'):
        raise ValueError(data['errors'][0]['message'])
    stats = data['data']['user']['contributionsCollection']
    lookup = {d['date']:d['contributionCount'] for w in stats['contributionCalendar']['weeks'] for d in w['contributionDays']}
    days = [lookup[(start+timedelta(days=i)).isoformat()] for i in range(365)]
    return dict(end=end.isoformat(), total=sum(days), commits=stats['totalCommitContributions'],
                prs=stats['totalPullRequestContributions'], days=days,
                weeks=sum(any(days[i:i+7]) for i in range(281,365,7)))



SILVER='#c4c4c4'
LIGHT='#fff'
DARK='#101010'
NAVY='#000080'
TEAL='#139b98'
FONT=base64.b64encode(Path('art/Jersey10-Regular.ttf').read_bytes()).decode()
ET.register_namespace('', 'http://www.w3.org/2000/svg')
ET.register_namespace('xlink','http://www.w3.org/1999/xlink')
ICONS=ET.parse('art/skills.svg').getroot()
NAMES=['Figma','HTML','CSS','JavaScript','React','Tailwind','Node.js','Express','Python','Java','C','C++','MySQL','PostgreSQL','MongoDB','Git']

def rect(x,y,w,h,c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'

def group(x,y,content,scale=1,attr=''):
    return f'<g transform="translate({x} {y}) scale({scale})" {attr}>{content}</g>'

def text(x,y,value,size=21,color=DARK,anchor='start',font='Tahoma,Arial,sans-serif',weight=400):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" fill="{color}">{value}</text>'

def pixel(x,y,value,size=28,color=DARK,anchor='start'):
    return text(x,y,value,size,color,anchor,'Jersey,monospace')

def bevel(x,y,w,h,c=SILVER,inset=False):
    a,b,d,e=('#808080',DARK,LIGHT,'#ddd') if inset else ('#eee',LIGHT,DARK,'#777')
    return (rect(x,y,w,h,d)+rect(x,y,w-2,h-2,a)+rect(x+2,y+2,w-4,h-4,e)+
            rect(x+2,y+2,w-6,h-6,b)+rect(x+4,y+4,w-8,h-8,c))

def sprite(rows):
    colors={'#':'#0a0a0a','w':'white','g':'#bfbfbf','s':'#777','d':'#444','b':'#0d1196','c':'#10efee',
            'y':'#ffee46','o':'#edaa00','r':'#ff2748','p':'#ff96c4','v':'#b675ff','l':'#06b740','t':'#00ff66'}
    return '<g shape-rendering="crispEdges">'+''.join(rect(x,y,1,1,colors[v]) for y,line in enumerate(rows.strip().split()) for x,v in enumerate(line) if v!='.')+'</g>'

art={
'pc':"""
..#############..
.#wwwwwwwwwwwgs#.
.#wggggggggggss#.
.#wg#########ss#.
.#wg#bbbbbbb#ss#.
.#wg#bppbppb#ss#.
.#wg#bprrrpb#ss#.
.#wg#bbrrrbb#ss#.
.#wg#bbbrbbb#ss#.
.#wg#########ss#.
.#wgggggggglgss#.
..#############..
...#gggggggss#...
.###############.
#wwwwwwwwwwwwwwg#
#wgtlgggg#####gs#
#gggggggggggggss#
.###############.
""",
'folder':"""
..#####.........
.#wyyyw#........
.#wyoyyw#######.
.#wwwwwwwwwwwwg#
.#wyoyoyoyoyoys#
##############s#
#wwwwwwwwwwwg#s#
#wyoyoyoyoyoy#s#
#wyyyyyyyyyyo#s#
#wyoyoyoyoyoy#s#
#wyyyyyyyyyyo#s#
#wyoyoyoyoyoy#s#
#wyyyyyyyyyyo##
#oooooooooooo#
##############
""",
'disc':"""
.....######.....
...##gggggg##...
..#wwgggggvvc#..
.#gwwwgggvvccy#.
.#ggwwwgvvccyg#.
#ggggwg##ccyggg#
#ggggg#ss#ggggg#
#gggg#swws#gggg#
#gggg#swws#gggg#
#ggggg#ss#ggggg#
#gggycc##gwgggg#
.#gyccvvggwwwg#.
.#yccvvggggwww#.
..#cvvggggggw#..
...##gggggg##...
.....######.....
""",
'cursor':"""
#............
##...........
#w#..........
#ww#.........
#www#........
#wwww#.......
#wwwww#......
#wwwwww#.....
#wwwwwww#....
#wwwwwwww#...
#wwwwwwwww#..
#wwwwww####..
#www#ww#.....
#ww#.#ww#....
#w#..#ww#....
##....#ww#...
......#ww#...
.......##....
""",
'hour':"""
############
#wwwwwwwwww#
############
.##wwwwww##.
.##wyyyyw##.
..#wyyyyw#..
...#wyyw#...
....#ww#....
.....##.....
....#ww#....
...#wyww#...
..#wwyyww#..
.##wyyyyw##.
.##yyyyyy##.
############
#wwwwwwwwww#
############
""",
'file':"""
.#########....
.#wwwwwww##...
.#wwwwwww#w#..
.#wwwwwww#ww#.
.#wwwwwww#####
.#wwwwwwwwwws#
.#wwsssssssws#
.#wwwwwwwwwws#
.#wwsssssssws#
.#wwwwwwwwwws#
.#wwsssssssws#
.#wwwwwwwwwws#
.#wwsssswwwws#
.#wwwwwwwwwws#
.#wwwwwwwwwws#
.#ggggggggggs#
.#############
""",
'flag':"""
........####....
......##rrr#####
#..#.##rrrr#lll#
..##.#rrrrr#lll#
.###.#rrrrr#lll#
..##.###########
#..#.#bbbbb#yyy#
..##.#bbbbb#yyy#
.###.#bbbbb#yyy#
..##.#bbb####yy#
#..#.####....###
.....#.........#
""",
'chart':"""
###############
#wwwwwwwwwwwww#
#wgggggggggggw#
#wgwwwwwwwbbwgw#
#wgwwwwwwwbbwgw#
#wgwwwwwwwbbwgw#
#wgwwwllwwbbwgw#
#wgwwwllwwbbwgw#
#wgrrwllwwbbwgw#
#wgrrwllwwbbwgw#
#wgrrwllwwbbwgw#
#wgggggggggggw#
#wwwwwwwwwwwww#
###############
"""}
sprites={k:sprite(v) for k,v in art.items()}
def icon(name,x,y,s):
    return group(x,y,sprites[name],s)

def window(w,h,title,ico,inner,full=True):
    controls=bevel(w-36,9,26,25)
    for i in range(6):
        controls+=rect(w-30+i*2,15+i*2,4,3,DARK)+rect(w-20-i*2,15+i*2,4,3,DARK)
    if full:
        controls+=bevel(w-91,9,26,25)+rect(w-85,26,13,3,DARK)+bevel(w-64,9,26,25)
        controls+=rect(w-58,15,14,13,DARK)+rect(w-56,19,10,7,SILVER)
    return (rect(4,4,w,h,'#003e41')+bevel(0,0,w,h)+rect(6,6,w-12,31,NAVY)+icon(ico,13,11,1.25)+
            pixel(42,30,title,28,LIGHT)+controls+inner)

def intro():
    body=bevel(13,49,350,139,LIGHT,True)+icon('pc',30,78,4.4)
    body+=pixel(126,105,'Keisya',60,NAVY)+group(271,99,rect(0,0,17,5,NAVY),attr='class="blink"')
    body+=text(128,134,'@keisyaahm',20)+text(128,162,'UI/UX  +  Frontend',20)
    return window(376,201,'keisya.txt - Notepad','file',body)

def graph(s):
    w=558
    content=bevel(13,50,532,285,LIGHT,True)
    days=s['days']
    content+=text(33,86,'Last 365 days',21,NAVY,weight=700)+text(517,86,s['end'].replace('-','.'),18,'#454545','end')
    content+=rect(33,99,485,2,'#bbb')
    for j,(k,label) in enumerate([('total','Contributions'),('commits','Commits'),('prs','Pull requests')]):
        x=108+165*j
        content+=pixel(x,156,str(s[k]),60,NAVY,'middle')+text(x,183,label,20,DARK,'middle')
    content+=rect(33,199,485,2,'#bbb')
    content+=pixel(34,232,'Activity',28)
    colors=['#e0e3e8','#9bcaca','#27a8a6','#075f98','#000080']
    for i in range(5):
        content+=rect(446+15*i,218,12,12,colors[i])
    for i,n in enumerate(days):
        x,y=divmod(i+6,7)
        level=0 if not n else 1 if n<=2 else 2 if n<=5 else 3 if n<10 else 4
        content+=rect(38+x*9,249+y*10,8,9,colors[level])
    content+=bevel(13,343,532,35,SILVER,True)+pixel(24,368,f"{sum(bool(n) for n in days)} active days",24)
    content+=pixel(530,368,f"Best streak: {streak(days)} days",24,DARK,'end')
    return window(w,390,'GitHub Stats.exe','chart',content)

def streak(days):
    longest=current=0
    for n in days:
        current=current+1 if n else 0
        longest=max(longest,current)
    return longest

def progress(s):
    body=text(20,71,'Active weeks',20)+pixel(353,73,f"{s['weeks']} / 12",30,NAVY,'end')
    body+=bevel(18,84,340,38,'#e5e5e5',True)
    for i in range(s['weeks']):
        body+=group(26+27.3*i,91,rect(0,0,24,24,NAVY),attr=f'class="block" style="animation-delay:{0.12*i:.2f}s"')
    body+=text(19,148,f"{sum(s['days'][-84:])} contributions in 12 weeks",18)
    return window(376,164,'Weekly activity','hour',body,False)

def stack(mobile):
    width, cols = (472,4) if mobile else (792,8)
    h=470 if mobile else 272
    step=(width-32)/cols
    body=bevel(12,48,width-24,h-60,LIGHT,True)
    for idx in range(len(NAMES)):
        x=16+(idx%cols+.5)*step
        y=64+(idx//cols)*98
        logo=ET.tostring(ICONS[idx][0],encoding='unicode')
        body+=group(x-26,y,logo,52/256)
        body+=text(x,y+76,NAMES[idx],18 if mobile else 16,DARK,'middle')
    return window(width,h,'Tech Stack','folder',body)

def task(w,date,mobile):
    bar=rect(0,0,w,54,SILVER)+rect(0,0,w,2,LIGHT)
    bar+=bevel(6,6,124,42)+icon('flag',16,14,2)+pixel(57,37,'Start',33)
    for x,ico,label,active in [(143,'chart','GitHub Stats',True),(358,'folder','Tech Stack',False)]:
        if mobile and x>150: break
        bar+=bevel(x,6,207,42,'#dedede' if active else SILVER,active)+icon(ico,x+11,15,1.6)+pixel(x+46,35,label,26)
    bar+=bevel(w-152,7,146,40,SILVER,True)+pixel(w-79,35,date.replace('-','.'),24,DARK,'middle')
    return bar

def draw(s,mobile):
    w,h=(512,1330) if mobile else (1024,799)
    body=rect(0,0,w,h,TEAL)
    if mobile:
        body+=group(18,21,intro())+icon('folder',422,64,4)+pixel(454,151,'Files',24,LIGHT,'middle')
        body+=group(16,239,graph(s),.86)+group(22,590,progress(s))+icon('hour',429,624,4)
        body+=group(18,780,stack(True))
    else:
        body+=group(37,32,graph(s))
        body+=group(614,47,intro())+group(597,268,progress(s))
        body+=group(119,447,stack(False))
        body+=icon('folder',24,479,4)+pixel(56,563,'Files',24,LIGHT,'middle')
        body+=icon('disc',932,546,4)+pixel(964,634,'CD-ROM',23,LIGHT,'middle')
        body+=icon('cursor',570,404,3)
    body+=group(0,h-54,task(w,s['end'],mobile))
    css=f'@font-face{{font-family:Jersey;src:url(data:font/ttf;base64,{FONT}) format("truetype")}}'+"""
    @media(prefers-reduced-motion:no-preference){
      .blink{animation:blink 1.1s steps(1) infinite}
      @keyframes blink{50%{opacity:0}}
      .block{animation:load 5s linear infinite}
      @keyframes load{0%,10%,100%{opacity:1}5%{opacity:.56}}
    }"""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{css}</style>{body}</svg>\n'

def render(s):
    for variant in ('desktop','mobile'):
        content=draw(s,variant=='mobile')
        ET.fromstring(content)
        Path(f'assets/{variant}.svg').write_text(content,encoding='utf-8')

if __name__=='__main__':
    s=stats()
    print({k:v for k,v in s.items() if k!='days'})
    render(s)
