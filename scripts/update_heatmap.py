"""Render public GitHub contribution activity as a self-contained SVG."""
from pathlib import Path
from datetime import date, datetime, timezone, timedelta
from urllib.request import Request, urlopen
import os, re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
USER = os.environ.get('GH_PROFILE_USER', 'yashika-1406')

def read_days(html):
    soup = BeautifulSoup(html, 'html.parser')
    days = {}
    for cell in soup.select('[data-date][data-level]'):
        day = date.fromisoformat(cell['data-date'])
        level = int(cell['data-level'])
        if not 0 <= level <= 4: raise ValueError('Unexpected contribution level')
        days[day] = level
    if len(days) < 300:
        raise ValueError('Incomplete public calendar; retaining previous graph')
    return days

def render(days):
    start = min(days) - timedelta(days=(min(days).weekday()+1)%7)
    palette = ['#161b22','#0e4429','#006d32','#26a641','#39d353']
    weeks = (max(days)-start).days//7+1
    width = max(740, 55+weeks*13)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="180" viewBox="0 0 {width} 180" font-family="monospace">',f'<rect x=".5" y=".5" width="{width-1}" height="179" rx="12" fill="#0d1117" stroke="#30363d"/>',f'<text x="20" y="28" fill="#7ee787" font-size="15">$ git log --activity</text>']
    for day,level in sorted(days.items()):
        offset = (day-start).days; x = 36+offset//7*13; y=46+offset%7*13
        parts.append(f'<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{palette[level]}"><title>{day.isoformat()} | activity level {level}</title></rect>')
    active=sum(level>0 for level in days.values())
    parts.append(f'<text x="20" y="160" fill="#8b949e" font-size="12">{active} active days | refreshed {datetime.now(timezone.utc).date()} UTC</text></svg>')
    return '\n'.join(parts)

def main():
    if not re.fullmatch(r'[A-Za-z0-9-]{1,39}', USER): raise ValueError('Invalid username')
    req=Request(f'https://github.com/users/{USER}/contributions',headers={'User-Agent':'GitHub-profile-calendar/1.0'})
    with urlopen(req,timeout=30) as response: html=response.read().decode('utf-8')
    output=render(read_days(html))
    path=ROOT/'contrib-heatmap.svg'; tmp=path.with_suffix('.tmp'); tmp.write_text(output,encoding='utf-8'); tmp.replace(path)

if __name__=='__main__': main()
