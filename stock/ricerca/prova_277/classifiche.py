"""Estrae le classifiche 2015-2024 dalle pagine salvate (Fortune e Great Place to Work) in classifiche.csv."""
import re, json, csv, html, datetime as dt, pathlib
from scarica import scarica, DOVE

QUI = pathlib.Path('/home/user/agentic_trading_system/stock/ricerca/prova_277')
F = 'https://fortune.com/ranking/best-companies/{}/'
G = 'https://www.greatplacetowork.com/best-workplaces/100-best/{}'

def fortune(anno):
    f, _ = scarica(F.format(anno))
    t = f.read_text(errors='ignore')
    d = json.loads(re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S).group(1))['props']['pageProps']
    voci = d['franchise']['lists'][0]['items']
    meta = sorted(set(re.findall(r'"(\w*(?:[Dd]ate|publish|Publish)\w*)"\s*:\s*"?([0-9][0-9T:\-\.]{7,24})', t)))
    return voci, meta, d

def gptw(anno):
    f, c = scarica(G.format(anno))
    if f is None:
        return []
    t = f.read_text(errors='ignore')
    out = []
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        d = json.loads(b, strict=False)
        for e in d.get('itemListElement', []):
            out.append((int(e['position']), html.unescape(e['item']['name'])))
    return out

if __name__ == '__main__':
    righe = []
    for anno in range(2015, 2025):
        voci, meta, _ = fortune(anno)
        for v in voci:
            dati = v.get('data') or '{}'
            dati = json.loads(dati) if isinstance(dati, str) else dati
            righe.append(dict(anno=anno, fonte='fortune', posto=v.get('rank'), nome=html.unescape(v['title']),
                              ticker=dati.get('Ticker') or dati.get('Stock symbol') or '', chiavi='|'.join(k for k in dati if re.search('(?i)tick|public|stock|symbol', k)), url=F.format(anno)))
        g = gptw(anno)
        righe += [dict(anno=anno, fonte='gptw', posto=p, nome=n, ticker='', chiavi='', url=G.format(anno)) for p, n in g]
        print(anno, 'fortune', len(voci), 'gptw', len(g), [m for m in meta if m[1].startswith(str(anno)[:2]) or len(m[1]) == 10][:4])
    with open(QUI / 'classifiche.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(righe[0]))
        w.writeheader()
        w.writerows(righe)
    print('chiavi', sorted({r['chiavi'] for r in righe}))
