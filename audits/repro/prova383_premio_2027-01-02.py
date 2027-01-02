"""Revisione della prova 383: il premio del perpetuo che in casa manca, dall'archivio pubblico di Binance (solo mesi fino a dicembre 2024).

    python3 audits/repro/prova383_premio_2027-01-02.py <cartella>

Scrive <cartella>/lieve.npz (nomi, universo, volumi, presenza del premio) e <cartella>/premio_pieno.npy: il premio di casa, con i buchi riempiti dai file pubblici."""
import io, os, sys, time, zipfile, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from research.src import lettori as le
D = sys.argv[1]; p = le.giornaliere(); nomi, t0 = list(p["simboli"]), int(p["t0"]); G, N = p["close"].shape; P = le.premio_orario(p).astype(np.float32); vs = np.asarray(le.volume_a_pronti(p), float)
qv = pd.DataFrame(p["quote_volume"]).where(lambda x: x > 0).where(np.isfinite(p["close"])); med = qv.rolling(30, min_periods=30).median().shift(1); pos = (-med.where(med > 0)).rank(axis=1, method="first").to_numpy(); amm = pos <= 150
np.savez(os.path.join(D, "lieve.npz"), nomi=np.array(nomi), t0=t0, amm=amm, pos=pos.astype(np.float32), med=med.to_numpy(np.float32), premio_ore=np.isfinite(P).reshape(G, 24, N).sum(1).astype(np.int8), pronti=np.isfinite(vs) & (vs > 0), close=p["close"].astype(np.float32), qv=p["quote_volume"].astype(np.float32))
date = pd.to_datetime(np.arange(G) + t0, unit="D"); man = amm & (np.isfinite(P).reshape(G, 24, N).sum(1) < 20); mai = ~np.isfinite(P).any(0) & amm.any(0)
print("monete passate dalle 150:", int(amm.any(0).sum()), "senza nessun premio:", int(mai.sum()), {y: round(float(man[date.year == y].sum() / amm[date.year == y].sum()), 4) for y in range(2021, 2025)}, flush=True)
mesi = sorted({(j, date[g].strftime("%Y-%m")) for g, j in zip(*np.nonzero(np.isfinite(p["close"]) & (np.isfinite(P).reshape(G, 24, N).sum(1) < 24))) if amm[:, j].any()}); print("mesi da chiedere", len(mesi), flush=True)
def prendi(x):
    j, m = x; b = nomi[j].partition("_prima_del_")[0]
    for prova in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/monthly/premiumIndexKlines/{b}/1h/{b}-1h-{m}.zip", timeout=60).read())); d = pd.read_csv(z.open(z.namelist()[0]), header=None)
            if not str(d.iloc[0, 0]).isdigit(): d = d.iloc[1:]
            return j, (d[0].astype(np.int64).to_numpy() // 3_600_000) - t0 * 24, d[4].astype(float).to_numpy()
        except urllib.error.HTTPError as e:
            if e.code == 404: return j, None, None
        except Exception: pass
        time.sleep(1 + prova)
    return j, "errore", None
nuovo = P.copy(); no = er = 0
with ThreadPoolExecutor(8) as ex:
    for (j, h, c), x in zip(ex.map(prendi, mesi), mesi):
        if h is None: no += 1; continue
        if isinstance(h, str): er += 1; continue
        k = (h >= 0) & (h < G * 24); h, c = h[k], c[k]; v = ~np.isfinite(nuovo[h, j]); nuovo[h[v], j] = c[v]
dentro = np.ones((G, N), bool)
for j, n in enumerate(nomi):                                  # le monete rilanciate: a ogni colonna i soli suoi giorni
    _, da, al = le._base(n); dentro[:, j] = (np.arange(G) + t0 >= da) & (np.arange(G) + t0 < al)
nuovo[~np.repeat(dentro, 24, 0)] = np.nan; np.save(os.path.join(D, "premio_pieno.npy"), nuovo)
man2 = amm & (np.isfinite(nuovo).reshape(G, 24, N).sum(1) < 20); print("non esistono", no, "errori", er, "ore di casa cambiate", int((np.isfinite(P) & (P != nuovo)).sum()), "manca ancora", {y: round(float(man2[date.year == y].sum() / amm[date.year == y].sum()), 4) for y in range(2021, 2025)}, flush=True)
# confronto: gli stessi file pubblici contro quelli di casa su 40 monete-mese a caso
rng = np.random.default_rng(1); ok = sorted({(j, date[g].strftime("%Y-%m")) for g, j in zip(*np.nonzero(amm & (np.isfinite(P).reshape(G, 24, N).sum(1) == 24)))}); cam = [ok[i] for i in rng.choice(len(ok), 40, replace=False)]
with ThreadPoolExecutor(8) as ex: r = [(float(np.nanmax(np.abs(P[h[(h >= 0) & (h < G * 24)], j] - c[(h >= 0) & (h < G * 24)])))) for j, h, c in ex.map(prendi, cam) if h is not None and not isinstance(h, str)]
print("campione di casa contro archivio:", len(r), "scarto massimo", max(r), flush=True)
