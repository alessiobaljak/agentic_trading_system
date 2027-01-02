"""Revisione della prova 383: il volume a pronti che in casa manca per lo stesso motivo del premio (`scarico_spot.py` usa lo stesso elenco di monete), dall'archivio pubblico, solo mesi fino a dicembre 2024.

    python3 audits/repro/prova383_pronti_2027-01-02.py <cartella>      # dopo prova383_premio; scrive <cartella>/pronti_pieno.npy e dice se la lista dei contratti in casa e' intera"""
import io, os, re, sys, time, zipfile, urllib.parse, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
D = sys.argv[1]; z = np.load(os.path.join(D, "lieve.npz"), allow_pickle=True); nomi = [str(x) for x in z["nomi"]]; t0 = int(z["t0"]); amm = z["amm"]; pronti = z["pronti"]; G, N = amm.shape; date = pd.to_datetime(np.arange(G) + t0, unit="D")
E = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
def leggi(u):
    u = urllib.parse.quote(u, safe=':/?&=%')
    for k in range(4):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
        time.sleep(1 + k)
    raise RuntimeError(u)
mai = np.flatnonzero(amm.any(0) & ~pronti.any(0)); print("monete delle 150 senza nessun volume a pronti in casa:", len(mai), flush=True)
def una(j):
    b = nomi[j].partition("_prima_del_")[0]; m = re.fullmatch(r"(1000000|10000|1000|1M)([A-Z0-9]+USDT)", b); riga = np.full(G, np.nan); usato = ""
    for n in [b] + ([m.group(2)] if m else []):
        t = (leggi(f"{E}?prefix=data/spot/monthly/klines/{n}/1d/&max-keys=1000") or b"").decode(); ch = [k for k in re.findall(r"<Key>([^<]+\.zip)</Key>", t) if re.search(r"-(\d{4}-\d{2})\.zip$", k).group(1) <= "2024-12"]
        if re.findall(r"<Key>([^<]+\.zip)</Key>", t): usato = n
        for k in ch:
            y = leggi("https://data.binance.vision/" + k); f = zipfile.ZipFile(io.BytesIO(y)); d = pd.read_csv(f.open(f.namelist()[0]), header=None); g = (d[0].astype(np.int64).to_numpy() // 86_400_000) - t0; ok = (g >= 0) & (g < G); riga[g[ok]] = d[7].astype(float).to_numpy()[ok]
        if usato: break
    return j, usato, riga
with ThreadPoolExecutor(8) as ex: r = list(ex.map(una, mai))
V = np.full((G, N), np.nan)
for j, u, x in r: V[:, j] = x
np.save(os.path.join(D, "pronti_pieno.npy"), V); col = [j for j, u, x in r if np.isfinite(x[:]).any()]
ris = {}
for y in range(2021, 2025):
    s = date.year == y; a = amm[s]; ris[y] = dict(senza_in_casa=round(float((a & ~pronti[s]).sum() / a.sum()), 4), riempiti=round(float((a & ~pronti[s] & np.isfinite(V[s])).sum() / a.sum()), 4))
print("con un mercato a pronti vero ma assente in casa:", len(col), [nomi[j] for j in col][:50], ris, flush=True)
# la lista dei contratti: tutti i perpetui in USDT dell'archivio con candele giornaliere prima del 2025, contro quelli di casa
t = []; marker = ""
while True:
    x = leggi(f"{E}?prefix=data/futures/um/monthly/klines/&delimiter=/&max-keys=1000" + (f"&marker={marker}" if marker else "")).decode(); p = re.findall(r"<Prefix>data/futures/um/monthly/klines/([^/<]+)/</Prefix>", x); t += p
    if "<IsTruncated>true" not in x: break
    marker = f"data/futures/um/monthly/klines/{p[-1]}/"
casa = {n.partition("_prima_del_")[0] for n in nomi}; can = [s for s in t if s.endswith("USDT") and s not in casa]
def prima(s):
    x = (leggi(f"{E}?prefix=data/futures/um/monthly/klines/{s}/1d/&max-keys=3") or b"").decode(); m = re.findall(r"-(\d{4}-\d{2})\.zip</Key>", x); return s, m[0] if m else ""
with ThreadPoolExecutor(8) as ex: q = list(ex.map(prima, can))
print("contratti USDT nell'archivio", len([s for s in t if s.endswith("USDT")]), "in casa", len(casa), "assenti ma nati prima del 2025:", [(s, m) for s, m in q if m and m < "2025"], flush=True)
