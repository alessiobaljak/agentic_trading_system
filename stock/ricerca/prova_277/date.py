"""Cerca nelle pagine salvate ogni traccia della data di annuncio."""
import re, json, datetime as dt
from scarica import scarica

for anno in range(2015, 2025):
    for u in (f'https://fortune.com/ranking/best-companies/{anno}/', f'https://www.greatplacetowork.com/best-workplaces/100-best/{anno}'):
        f, c = scarica(u)
        if f is None:
            continue
        t = f.read_text(errors='ignore')
        tr = set()
        for k, v in re.findall(r'(publish_?[dD]ate|dateGmt|datePublished|pubdate|article:published_time|dateCreated|publishedDate)\W{1,20}?(\d{10}\b|\d{4}-\d{2}-\d{2})', t):
            tr.add(k[:14] + '=' + (dt.datetime.utcfromtimestamp(int(v)).strftime('%Y-%m-%d %H:%M') if v.isdigit() else v))
        mesi = re.findall(r'(?:January|February|March|April|May) \d{1,2}, ' + str(anno), t)
        print(anno, 'F' if 'fortune' in u else 'G', sorted(tr)[:4], sorted(set(mesi))[:3])
