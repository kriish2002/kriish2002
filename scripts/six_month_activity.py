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
