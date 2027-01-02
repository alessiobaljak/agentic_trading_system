"""Revisione della prova 383: quanto si paga davvero un ordine a mercato, su un campione di ordini di A e B, con gli scambi veri (archivio pubblico di Binance, solo 2021-2024).

    python3 audits/repro/prova383_scambi_2027-01-02.py <cartella> [quanti per ricetta e anno]

Per ogni ordine: il prezzo del primo scambio a mercato nello stesso verso (chi compra a mercato paga la lettera) 0, 2, 10, 60, 120 secondi dopo l'ora, contro l'apertura dell'ora usata dal conto;
la distanza fra lettera e denaro (primo scambio in acquisto contro primo in vendita, entro 20 secondi); il volume scambiato nel minuto e nel verso. Il giorno scaricato si butta subito."""
import io, os, sys, time, zipfile, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
D = sys.argv[1]; Q = int(sys.argv[2]) if len(sys.argv) > 2 else 60
RIS = "/home/user/agentic_trading_system/research/programma7/risultati_trecentottantatreesima"
rng = np.random.default_rng(20270102); righe = []
for k in ("A", "B"):
    o = pd.read_csv(f"{RIS}/operazioni_{k}.csv.gz"); e = o[["entrata", "moneta", "lato", "valore", "conto"]].rename(columns={"entrata": "ora"}); e["cosa"] = "entrata"; e["verso"] = e["lato"]
    u = o[["uscita", "moneta", "lato", "valore", "conto"]].rename(columns={"uscita": "ora"}); u["cosa"] = "uscita"; u["verso"] = -u["lato"]; x = pd.concat([e, u]); x = x[x["ora"] < 1827 * 24]; x["ricetta"] = k
    if k == "B": x = x[x["ora"] % 4 == 0]
    x["anno"] = pd.to_datetime((x["ora"] // 24 + 18262), unit="D").dt.year
    for y, n in ((2021, Q // 3), (2022, Q // 3), (2023, Q), (2024, Q)): righe.append(x[x["anno"] == y].sample(n, random_state=int(rng.integers(1e9))))
C = pd.concat(righe).reset_index(drop=True); C["giorno"] = pd.to_datetime((C["ora"] // 24 + 18262), unit="D").dt.strftime("%Y-%m-%d"); C["base"] = C["moneta"].str.partition("_prima_del_")[0]
print(len(C), "ordini", C.groupby(["base", "giorno"]).ngroups, "giorni-moneta", flush=True)
def lavora(x):
    (b, g), righe_ = x; ris = []
    for prova in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/daily/aggTrades/{b}/{b}-aggTrades-{g}.zip", timeout=90).read())); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return [dict(i=i, manca=True) for i in righe_.index]
            time.sleep(1)
        except Exception: time.sleep(1 + prova)
    else: return [dict(i=i, manca=True) for i in righe_.index]
    f = z.open(z.namelist()[0]); testa = f.read(20); f = z.open(z.namelist()[0]); d = pd.read_csv(f, header=None if testa[:1].isdigit() else 0, usecols=[1, 2, 5, 6]); d.columns = ["p", "q", "ms", "venduto"]
    v = d["venduto"]; v = v.to_numpy() if v.dtype == bool else (v.astype(str).str.lower() == "true").to_numpy(); ms, p, q = d["ms"].to_numpy(), d["p"].to_numpy(float), d["q"].to_numpy(float)
    for i, r in righe_.iterrows():
        t = int((r["ora"] + 18262 * 24) * 3_600_000); k = np.searchsorted(ms, t)
        if k >= len(ms): ris.append(dict(i=i, manca=True)); continue
        o = dict(i=i, manca=False, apertura=p[k], primo_dopo_ms=int(ms[k] - t), ultimo_prima=p[k - 1] if k else np.nan); suo = ~v if r["verso"] > 0 else v
        for s in (0, 2, 10, 60, 120):
            a = np.searchsorted(ms, t + s * 1000); w = np.flatnonzero(suo[a:a + 20000]); o[f"p{s}"] = p[a + w[0]] if len(w) and ms[a + w[0]] < t + s * 1000 + 120_000 else np.nan
        a, e = k, np.searchsorted(ms, t + 20_000); c, s_ = np.flatnonzero(~v[a:e]), np.flatnonzero(v[a:e]); o["lettera_denaro"] = (p[a + c[0]] / p[a + s_[0]] - 1) if len(c) and len(s_) else np.nan
        e = np.searchsorted(ms, t + 60_000); o["volume_minuto"] = float((p[a:e] * q[a:e]).sum()); o["volume_minuto_verso"] = float((p[a:e] * q[a:e])[suo[a:e]].sum())
        # un ordine da 10 volte piu' grande che si mangia gli scambi veri nello stesso verso dal primo secondo: prezzo medio
        for cap, nome in ((1000., "1k"), (10000., "10k")):
            val = r["valore"] / r["conto"] * cap; w = a + np.flatnonzero(suo[a:np.searchsorted(ms, t + 120_000)]); cu = np.cumsum(p[w] * q[w]); n = np.searchsorted(cu, val) + 1
            o["valore_" + nome] = val; o["mangia_" + nome] = float((p[w[:n]] * q[w[:n]]).sum() / q[w[:n]].sum()) if len(w) and cu[-1] >= val else np.nan
        ris.append(o)
    return ris
t0 = time.time(); S = []
with ThreadPoolExecutor(4) as ex:
    for n, r in enumerate(ex.map(lavora, list(C.groupby(["base", "giorno"])))):
        S += r
        if n % 100 == 0: print(n, round(time.time() - t0), flush=True)
C.join(pd.DataFrame(S).set_index("i")).to_csv(os.path.join(D, "scambi.csv"), index=False); print("fatto", round(time.time() - t0), flush=True)
