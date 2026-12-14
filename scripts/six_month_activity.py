import datetime as d, urllib.request, re, html
from pathlib import Path
end=d.date.today()
m=end.month-6
y=end.year
if m<=0: m+=12; y-=1
import calendar
start=d.date(y,m,min(end.day,calendar.monthrange(y,m)[1]))
url=f"https://github.com/users/kriish2002/contributions?from={start}&to={end}"
req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
page=urllib.request.urlopen(req,timeout=30).read().decode()
cells={}
for tag in re.findall(r'<(?:td|rect)\b[^>]*data-date="[^"]+"[^>]*>',page):
    date=re.search(r'data-date="([^"]+)"',tag)
    level=re.search(r'data-level="([0-4])"',tag)
    if date and level: cells[date.group(1)]=int(level.group(1))
if not cells: raise RuntimeError("No contribution calendar data returned")
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="230" viewBox="0 0 1000 230"><rect width="1000" height="230" rx="12" fill="#201e1a"/>','<text x="35" y="36" fill="#e9dfc8" font-family="Georgia,serif" font-size="22" letter-spacing="3">SIX MONTHS OF ACTIVITY</text>']
parts.append(f'<text x="35" y="60" fill="#a58b5d" font-size="14">{start} — {end}</text>')
colors=['#35312a','#5d5038','#887348','#b79a60','#e9dfc8']
base=start-d.timedelta(days=(start.weekday()+1)%7)
for i in range((end-start).days+1):
    day=start+d.timedelta(days=i)
    offset=(day-base).days
    if day.isoformat() not in cells: continue
    x=35+offset//7*32; y=78+offset%7*18
    parts.append(f'<rect x="{x}" y="{y}" width="27" height="14" rx="2" fill="{colors[cells[day.isoformat()]]}"/>')
parts.append('</svg>')
Path('assets/six-month-activity.svg').write_text(''.join(parts))

# Fetch public search totals for the same rolling window.
import json, os, urllib.parse
def total(endpoint, query):
    url='https://api.github.com/search/'+endpoint+'?'+urllib.parse.urlencode({'q':query,'per_page':1})
    headers={'Accept':'application/vnd.github+json','User-Agent':'six-month-profile'}
    if os.getenv('GITHUB_TOKEN'): headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30) as response:
        result=json.load(response)
    if result.get('incomplete_results'): raise RuntimeError('Incomplete search results')
    return result['total_count']
window=f'{start}..{end}'
rows=[('Public commits',total('commits',f'author:kriish2002 author-date:{window} is:public')),('Pull requests',total('issues',f'author:kriish2002 is:pr created:{window} is:public')),('Issues opened',total('issues',f'author:kriish2002 is:issue created:{window} is:public')),('Active days',sum(v>0 for k,v in cells.items() if start.isoformat()<=k<=end.isoformat()))]
card=['<svg xmlns="http://www.w3.org/2000/svg" width="500" height="210" viewBox="0 0 500 210"><rect width="500" height="210" rx="8" fill="#171717"/>','<text x="25" y="32" fill="#a58b5d" font-family="Arial,sans-serif" font-size="19" font-weight="bold">Krishna Rawat’s GitHub Stats</text>']
for i,(label,value) in enumerate(rows):
    y=65+i*28
    card.append(f'<text x="25" y="{y}" fill="#aaa" font-family="Arial,sans-serif" font-size="15">◇  {label}</text><text x="300" y="{y}" fill="#ddd" font-family="Arial,sans-serif" font-size="15" font-weight="bold">{value}</text>')
card.append(f'<circle cx="422" cy="105" r="43" fill="none" stroke="#a58b5d" stroke-width="5"/><text x="422" y="112" text-anchor="middle" fill="#e9dfc8" font-family="Arial,sans-serif" font-size="22" font-weight="bold">6M</text><text x="25" y="190" fill="#a58b5d" font-size="12">{start} — {end} · Public search totals</text></svg>')
Path('assets/six-month-stats.svg').write_text(''.join(card))
