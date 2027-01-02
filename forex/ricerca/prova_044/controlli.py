"""Prova 044: i controlli prima dei rendimenti (sezione 13): programma su due coppie, niente futuro, tre operazioni rifatte a mano, segnale a caso.

python3 -m forex.ricerca.prova_044.controlli programma|futuro|mano|caso"""
from __future__ import annotations
import sys
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from forex.ricerca import esame, spese
from forex.ricerca.prova_044 import base, motore as mt

ADESSO = lambda: pd.Timestamp.now("UTC").strftime("%H:%M:%S")


def programma():
    rng = np.random.default_rng(44); peggiore = 0.0
    for c in ("EURUSD", "USDTRY"):
        scelti = rng.choice(mt.TOT, 60, replace=False)
        K = mt.serie_coppia(c, scelti)
        for j, i in enumerate(scelti):
            peggiore = max(peggiore, float(np.abs(K[j] - mt.serie_di(mt.miscela(c, [int(i)]))).max()))
        # motore contro un conto passo per passo in Python
        for i in scelti[:6]:
            d, r, verso = mt.scomponi(i); a, b, f = mt.REGOLE[r]; P = mt.passi(c, d); S = mt.compatti(c, d)
            p = 0; y = np.zeros(mt.N)
            for k in range(len(P["te"])):
                v = int(S[a, k])
                if b >= 0 and S[b, k] != v: v = 0
                if f >= 0 and not S[f, k]: v = 0
                q = v * verso
                if P["bandiera"][k] == 2 or (P["bandiera"][k] == 1 and q != p): q = 0
                y[P["giorno"][k]] += q * P["mossa"][k] - max(q - p, 0) * P["compera"][k] - abs(q - p) * P["sc"][k] + (P["intL"][k] if q > 0 else P["intS"][k] if q < 0 else 0)
                p = q
            peggiore = max(peggiore, float(np.abs(y - mt.serie_coppia(c, [int(i)])[0]).max()))
        sh, t = mt.sharpe_t(K)
        for j in range(0, 60, 7):
            v = K[j].astype(float); atteso = esame.sharpe(v) * np.sqrt(esame.giorni_efficaci(v) / 260)
            if v.std() > 0: assert abs(atteso - t[j]) < 1e-6 and abs(esame.sharpe(v) - sh[j]) < 1e-6
    print(ADESSO(), "programma: 60 regole per 2 coppie, differenza massima in un giorno fra motore, miscela e conto in Python:", f"{peggiore:.2e}")
    assert peggiore < 1e-6


def futuro():
    tagli = ["2016-03-11 15:00", "2019-06-28 12:37", "2022-11-09 03:00"]; righe = 0; diverse = 0
    for c in ("EURUSD", "GBPJPY", "USDTRY"):
        d, ny = base.minuti_ny(c); intero = base.segnali_candele(d, ny)
        for t in tagli:
            d2, ny2 = base.minuti_ny(c, fino=t); corto = base.segnali_candele(d2, ny2)
            limite = pd.Timestamp(t).tz_localize("UTC").tz_convert(base.NY).tz_localize(None)
            for p in base.DURATE:
                x, M = intero[p]; x2, M2 = corto[p]
                n = int((x["fine"] <= limite).sum()); n2 = int((x2["fine"] <= limite).sum())
                assert n == n2 and (x["fine"][:n].values == x2["fine"][:n].values).all(), (c, t, p)
                diverse += int((M[:, :n] != M2[:, :n]).sum()); righe += M.shape[0] * n
    print(ADESSO(), f"niente futuro: 3 coppie, 3 tagli, 3 durate, {righe} segnali confrontati, diversi {diverse}")
    assert diverse == 0


def _grezzo(coppia, anno):
    return pd.read_parquet(base.QUI.parent / "dati" / "minuti" / f"{coppia}_{anno}.parquet")


def mano():
    """Tre operazioni di regole prese a caso, rifatte dai file a un minuto, dalla tabella delle differenze e dalla tabella dei tassi."""
    rng = np.random.default_rng(440); ny_z = ZoneInfo("America/New_York"); utc = ZoneInfo("UTC")
    tassi = pd.read_csv(base.QUI.parent / "tassi.csv", index_col=0, parse_dates=True)
    piani = [("EURUSD", "4h", 1, 2017), ("USDJPY", "1h", -1, 2018), ("GBPCHF", "1g", 1, 2019)]
    for coppia, durata, lato, anno in piani:
        while True:
            i = int(rng.integers(0, mt.NR)) + mt.NR * base.DURATE.index(durata)
            m = mt.miscela(coppia, [i]); Q = m["Q"]; te = pd.to_datetime(m["te"])
            cambi = np.flatnonzero(np.diff(np.r_[0.0, Q]) != 0)
            buone = [(a, b) for a, b in zip(cambi[:-1], cambi[1:]) if Q[a] == lato and te[a].year == anno
                     and (te[b] - te[a]) > timedelta(hours=30) and (te[b] - te[a]) < timedelta(days=6)]
            if buone: break
        a, b = buone[int(rng.integers(0, len(buone)))]
        g = _grezzo(coppia, anno)
        for k in (a, b):
            t = te[k]; loc = t.tz_localize("UTC").tz_convert(ny_z)
            prima_ = g.loc[:t - timedelta(minutes=1)].index[-1].tz_localize("UTC").tz_convert(ny_z)
            print(f"  {coppia} {mt.codice(i)}: esecuzione {t} UTC = {loc:%a %H:%M} New York; minuto precedente nel file {prima_:%H:%M}; spesa di compera {m['compera'][k]*100:.4f}% scarto {m['scarto'][k]*100:.4f}%"
                  f" (commissione 0,007% + tabella {spese.differenza(coppia, [t])[0]*100-0.007:.4f}%, notizia {'si' if base.notizie(coppia, [t])[0] else 'no'})")
        # movimento passo per passo (la posizione si riporta allo stesso valore a ogni candela)
        prezzi_passi = [float(g.loc[te[k], "o"]) for k in range(a, b + 1)]
        lordo = lato * sum(prezzi_passi[k + 1] / prezzi_passi[k] - 1 for k in range(len(prezzi_passi) - 1))
        spesa = (m["compera"][a] + m["scarto"][a] + m["scarto"][b]) if lato > 0 else (m["scarto"][a] + m["compera"][b] + m["scarto"][b])
        d0 = (te[a].tz_localize("UTC").tz_convert(ny_z) + timedelta(hours=7)).date(); d1 = (te[b].tz_localize("UTC").tz_convert(ny_z) + timedelta(hours=7)).date()
        inte = 0.0; notti = 0; d = d0
        while d < d1:
            if d.weekday() < 5:
                n = 3 if d.weekday() == 2 else 1; noto = tassi.loc[:pd.Timestamp(d) - timedelta(days=1)].ffill().iloc[-1] / 100
                inte += (lato * (noto[coppia[:3]] - noto[coppia[3:]]) - 0.0075) / 360 * n; notti += n
            d += timedelta(days=1)
        atteso = lordo - spesa + inte
        # dal motore: passi a..b-1 più la spesa di chiusura del passo b
        chiusura = (m["compera"][b] if lato < 0 else 0) + m["scarto"][b]
        avuto = float(m["netto"][a:b].sum()) - chiusura
        print(f"  lato {lato:+d}, notti {notti}, giorni {d0} - {d1}: movimento {lordo*100:+.4f}% spese {spesa*100:.4f}% interessi {inte*100:+.4f}% netto a mano {atteso*100:+.4f}% netto del programma {avuto*100:+.4f}%")
        assert abs(atteso - avuto) < 1e-6
    print(ADESSO(), "tre operazioni a mano: uguali")


def caso():
    rng = np.random.default_rng(4444); medie = []
    for _ in range(20):
        g = np.zeros(mt.N)
        for c in base.GRUPPO28:
            P = mt.passi(c, "1h"); q = rng.integers(-1, 2, len(P["mossa"]))
            g += 3 / 28 * np.bincount(P["giorno"][:], weights=q * P["mossa"], minlength=mt.N)
        medie.append(g[:mt.N1].mean() / g[:mt.N1].std() * np.sqrt(mt.N1))
    print(ADESSO(), f"segnale a caso prima delle spese (2016-2020, candele di 1 ora, 28 coppie): t medio {np.mean(medie):+.2f}, dispersione {np.std(medie):.2f}, 20 estrazioni")


if __name__ == "__main__":
    for nome in sys.argv[1:]: {"programma": programma, "futuro": futuro, "mano": mano, "caso": caso}[nome]()
