"""Revisione della prova 383: lettera e denaro veri all'ora 00:00 UTC per gli ordini di A e B (archivio bookTicker di Binance, c'e' da maggio 2023 a marzo 2024).

    python3 audits/repro/prova383_libro_2027-01-02.py <cartella> [quanti]

Si scaricano solo i primi 1,5 MB di ogni file (i primi secondi del giorno) e si butta tutto il resto."""
import os, sys, struct, time, zlib, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
D = sys.argv[1]; Q = int(sys.argv[2]) if len(sys.argv) > 2 else 400
RIS = "/home/user/agentic_trading_system/research/programma7/risultati_trecentottantatreesima"; X = []
for k in "AB":
    o = pd.read_csv(f"{RIS}/operazioni_{k}.csv.gz")
    for c, s in (("entrata", 1), ("uscita", -1)): X.append(pd.DataFrame(dict(ricetta=k, ora=o[c], moneta=o.moneta, verso=s * o.lato, valore=o.valore / o.conto * 1000)))
X = pd.concat(X); X = X[(X.ora % 24 == 0) & (X.ora < 1827 * 24)]; X["giorno"] = pd.to_datetime(X.ora // 24 + 18262, unit="D"); X = X[(X.giorno >= "2023-05-17") & (X.giorno <= "2024-03-29")]; print("ordini alle 00:00 nel periodo", len(X)); X = X.sample(min(Q, len(X)), random_state=3).reset_index(drop=True)
def uno(r):
    b = r.moneta.partition("_prima_del_")[0]; g = r.giorno.strftime("%Y-%m-%d"); u = f"https://data.binance.vision/data/futures/um/daily/bookTicker/{b}/{b}-bookTicker-{g}.zip"
    for prova in range(3):
        try: y = urllib.request.urlopen(urllib.request.Request(u, headers={"Range": "bytes=0-1500000"}), timeout=60).read(); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
        time.sleep(1)
    else: return None
    n, m = struct.unpack("<HH", y[26:30]); t = zlib.decompressobj(-15).decompress(y[30 + n + m:]).decode().split("\n")[:-1]; c = t[0].split(","); righe = [x.split(",") for x in t[1:] if x.count(",") == len(c) - 1]
    d = pd.DataFrame(righe, columns=c); ms = d["event_time"].astype(float).to_numpy(); t0 = r.giorno.value // 10 ** 6; p = {a: d[a].astype(float).to_numpy() for a in ("best_bid_price", "best_ask_price", "best_bid_qty", "best_ask_qty")}; o = dict(primo=ms[0] - t0, ultimo=ms[-1] - t0)
    for s in (0, 2, 5):
        k = np.searchsorted(ms, t0 + s * 1000); k = min(k, len(ms) - 1)
        if ms[k] - t0 > s * 1000 + 30000: continue
        bi, a = p["best_bid_price"][k], p["best_ask_price"][k]; o[f"mezza{s}"] = (a - bi) / (a + bi) * 1e4; o[f"prezzo{s}"] = a if r.verso > 0 else bi; o[f"davanti{s}"] = (p["best_ask_qty"][k] * a) if r.verso > 0 else (p["best_bid_qty"][k] * bi)
    return o
with ThreadPoolExecutor(6) as ex: R = list(ex.map(uno, X.itertuples()))
Y = X.join(pd.DataFrame([r or {} for r in R])); Y.to_csv(os.path.join(D, "libro.csv"), index=False); print("letti", sum(r is not None for r in R), "su", len(X))
z = np.load(os.path.join(D, "lieve.npz"), allow_pickle=True); C = {n: i for i, n in enumerate(z["nomi"])}; Y["posto"] = [z["pos"][int(h) // 24, C[m]] for h, m in zip(Y.ora, Y.moneta)]; Y["fascia"] = pd.cut(Y.posto, [0, 20, 50, 100, 150]).astype(str)
print("mezza distanza fra lettera e denaro, in centesimi di punto percentuale (0,02% = 2)"); print(Y.groupby("fascia")[["mezza0", "mezza2", "mezza5"]].agg(["mean", "median"]).round(2).to_string()); print("tutti", Y[["mezza0", "mezza2", "mezza5"]].describe(percentiles=[.5, .9, .95]).round(2).to_string())
print("valore in prima fila: mediana e 10%", Y.groupby("fascia").davanti0.quantile([.1, .5]).unstack().round(0).to_string()); print("ordine piu' grande della prima fila: conto 1.000", float((Y.valore > Y.davanti0).mean()), "conto 10.000", float((Y.valore * 10 > Y.davanti0).mean()))
