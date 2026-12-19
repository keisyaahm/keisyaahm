"""Refresh the visible GitHub calendar. No access to private repositories required."""
from datetime import date, timedelta
from pathlib import Path
import re
import urllib.request

url = 'https://github.com/users/keisyaahm/contributions'
with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'keisyaahm-profile'}), timeout=30) as response:
    html = response.read().decode()
cells = dict(re.findall(r'<td\b[^>]*data-date="([\d-]+)"[^>]*\bid="([^"]+)"', html))
counts = {key:int(n.replace(',','')) if n!='No' else 0 for key,n in
          re.findall(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on', html)}
if len(cells)<350:
    raise ValueError('Incomplete contribution calendar')
end = date.fromisoformat(max(cells))
days = [counts[cells[(end-timedelta(days=d)).isoformat()]] for d in range(84)]
weeks = sum(any(days[i:i+7]) for i in range(0,84,7))
total = sum(days)
print(end, weeks, total)
for layout in ('desktop','mobile'):
    svg = Path('assets') / (layout+'.svg')
    src = svg.read_text(encoding='utf-8')
    def replace(pattern, value):
        global src
        src, n = re.subn(pattern, lambda m: m[1]+str(value)+m[2], src)
        if n!=1:
            raise ValueError(pattern)
    replace(r'(<text id="weeks"[^>]*>)\d+( / 12)', weeks)
    replace(r'(<text id="total"[^>]*>)[\d.,]+( kontribusi)', f'{total:,}'.replace(',','.'))
    replace(r'(<rect id="fill" width=")\d+(")', weeks*30)
    replace(r'(<text id="date"[^>]*>)[\d.]+(</text>)', end.strftime('%d.%m.%Y'))
    svg.write_text(src, encoding='utf-8')
