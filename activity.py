from datetime import datetime, timezone, timedelta
import subprocess, time
from pathlib import Path

today = datetime.now(timezone.utc).date()
start = today - timedelta(days=55)
weeks = []
for i in range(8):
    day = start + timedelta(days=i*7)
    query = f'author:MayankIsDumb is:public author-date:{day}..{day+timedelta(days=6)}'
    for attempt in range(4):
        try:
            count = subprocess.check_output([
                'gh', 'api', '-X', 'GET', 'search/commits', '-f', 'q='+query,
                '-f', f'per_page={attempt+1}', '--jq',
                'if .incomplete_results then error("Incomplete search") else .total_count end'])
            break
        except subprocess.CalledProcessError:
            if attempt == 3:
                raise
            time.sleep(5 * 2**attempt)
    weeks.append((day.strftime('%b %d'),int(count)))
print(weeks)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 216" width="960" height="216" font-family="monospace" fill="#fff2df">',
       '<rect width="960" height="216" fill="#151831"/>',
       f'<text x="30" y="37" font-size="23" font-weight="bold">{sum(n for _,n in weeks)} public commits</text>',
       f'<text x="930" y="36" font-size="17" text-anchor="end" fill="#d4c5ef">8 weeks through {today:%b %d, %Y}</text>']
peak = max(1,max(n for _,n in weeks))
for i,(date,n) in enumerate(weeks):
    x = 88 + i*112
    height = max(3,round(88*n/peak))
    color = '#ffbe82' if n==peak else '#ac9bfb' if n else '#534f77'
    svg += [f'<rect x="{x-32}" y="{166-height}" width="64" height="{height}" fill="{color}"/>',
            f'<text x="{x}" y="{156-height}" text-anchor="middle" font-size="18">{n}</text>',
            f'<text x="{x}" y="195" text-anchor="middle" font-size="17" fill="#d4c5ef">{date}</text>']
Path('assets/activity.svg').write_text('\n'.join(svg+['</svg>','']),encoding='utf8')
