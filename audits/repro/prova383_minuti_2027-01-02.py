"""Revisione della prova 383: candele a 1 minuto (con il volume) delle monete-mese usate da A e B e che in casa non ci sono, dall'archivio pubblico di Binance, solo 2021-2024.

    python3 audits/repro/prova383_minuti_2027-01-02.py <cartella> [elenco]   # «elenco» = solo quante sono"""
import io, os, sys, zipfile, time
from concurrent.futures import ThreadPoolExecutor
import urllib.request
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from research.src import lettori as le
D = sys.argv[1]; M = os.path.join(D, "minuti"); os.makedirs(M, exist_ok=True)
RIS = "/home/user/agentic_trading_system/research/programma7/risultati_trecentottantatreesima"
serve = {}
for k in ("A", "B"):
    o = pd.read_csv(f"{RIS}/operazioni_{k}.csv.gz"); t0 = 18262
    for r in o[["entrata", "uscita", "moneta", "valore"]].itertuples(index=False):
        a = pd.Timestamp((r.entrata // 24 + t0) * 86400, unit="s"); b = pd.Timestamp((min(r.uscita, 1827 * 24 - 1) // 24 + t0) * 86400, unit="s")
        for p in pd.period_range(a, b, freq="M"):
            serve[(r.moneta, str(p))] = serve.get((r.moneta, str(p)), 0) + 1
def manca(x):                                                  # il mese non c'e', o non ha tutti i giorni (in casa ci sono solo i giorni in cui la moneta era fra le prime 100)
    base = x[0].partition("_prima_del_")[0]
    from research.programma7 import trecentoquattordicesima as m
    f = m.DATI / base / f"{x[1]}.npz"
    return not f.exists() or len(np.load(f)["giorni"]) < pd.Period(x[1]).days_in_month
da = sorted([x for x in serve if manca(x)], key=lambda x: -int(x[1][:4]))
print("monete-mese usate", len(serve), "da scaricare", len(da), pd.Series([x[1][:4] for x in da]).value_counts().to_dict(), flush=True)
if len(sys.argv) > 2: sys.exit()
def prendi(x):
    s, mese = x; base = s.partition("_prima_del_")[0]; f = os.path.join(M, f"{base}-{mese}.npz")
    if os.path.exists(f): return 1
    for prova in range(4):
        try:
            b = urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/monthly/klines/{base}/1m/{base}-1m-{mese}.zip", timeout=60).read()
            z = zipfile.ZipFile(io.BytesIO(b)); d = pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False)
            if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:]
            d = d.iloc[:, [0, 1, 2, 3, 4, 7]].astype(float); i = (d[0].to_numpy() // 60000).astype(np.int64); g0 = int(i.min() // 1440); g1 = int(i.max() // 1440)
            X = np.full(((g1 - g0 + 1) * 1440, 5), np.nan, np.float32); X[i - g0 * 1440] = d.iloc[:, 1:].to_numpy(np.float32)
            np.savez_compressed(f, g0=g0, x=X.reshape(-1, 1440, 5)); return 1
        except urllib.error.HTTPError as e:
            if e.code == 404: return 0
        except Exception:
            time.sleep(1 + prova)
    return -1
import urllib.error
t = time.time()
with ThreadPoolExecutor(8) as ex: r = list(ex.map(prendi, da))
print("presi", r.count(1), "non esistono", r.count(0), "falliti", r.count(-1), round(time.time() - t), "s", [x for x, y in zip(da, r) if y != 1][:20], flush=True)
