"""Controlli 15.1 e 15.2: orologio e minuti di ogni guida, anno per anno e per parte dell'anno. Scrive controllo_orologio.csv e controllo_minuti.csv."""
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.prova_089 import comune as C

APERTURA = {"SPXUSD": ("America/New_York", 9 * 60 + 30), "JPXJPY": ("Asia/Tokyo", 540), "GRXEUR": ("Europe/Berlin", 540),
            "UKXGBP": ("Europe/London", 480), "AUXAUD": ("Australia/Sydney", 600), "HKXHKD": ("Asia/Hong_Kong", 570)}
VICINA = {"SPXUSD": ("AUDJPY", 1), "AUXAUD": ("AUDJPY", 1), "HKXHKD": ("AUDJPY", 1), "JPXJPY": ("USDJPY", 1), "GRXEUR": ("EURJPY", 1),
          "UKXGBP": ("GBPJPY", 1), "BCOUSD": ("USDCAD", -1), "XAUUSD": ("AUDUSD", 1)}
RITARDI = [-60, -30, -5, -2, -1, 0, 1, 2, 5, 30, 60]


def parte(indice):
    t = indice.tz_localize("UTC")
    def legale(z):
        x = t.tz_convert(z)
        return np.array((x.tz_localize(None) - t.tz_localize(None)) != (x.tz_localize(None) - t.tz_localize(None)).min())
    def scarto(z):
        return (t.tz_convert(z).tz_localize(None) - t.tz_localize(None)) / pd.Timedelta(hours=1)
    ny = np.asarray(scarto("America/New_York")) == -4
    lo = np.asarray(scarto("Europe/London")) == 1
    return np.where(ny & lo, "estate", np.where(~ny & ~lo, "inverno", "fra"))


righe, conta = [], []
coppie = {}
for s in C.GUIDE:
    nome, segno = VICINA[s]
    if nome not in coppie:
        coppie[nome] = dati.minuti(nome, C.ANNI)["c"]
    for a in C.ANNI:
        f = C.DOVE / f"{s}_{a}.parquet"
        if not f.exists():
            conta.append((s, a, 0, 0, 0))
            continue
        d = pd.read_parquet(f)
        d = d[d.index < pd.Timestamp("2025-01-01")]
        g = d.groupby((d.index + pd.Timedelta(hours=2)).normalize()).size()
        conta.append((s, a, len(d), len(g), int((g >= 0.8 * g.quantile(0.9)).sum())))
        c = d["c"].astype(float)
        amp = (d["h"].astype(float) - d["l"].astype(float)) / c
        m = coppie[nome]
        m = m[m.index.year == a]
        idx = C.minuti_int(c.index)
        base = idx.min() - 100
        n = idx.max() - base + 200
        def pieno(serie, indice):
            x = np.full(n, np.nan)
            i = C.minuti_int(indice) - base
            ok = (i >= 0) & (i < n)
            x[i[ok]] = np.asarray(serie)[ok]
            return x
        pg, pc = np.log(pieno(c.to_numpy(), c.index)), segno * np.log(pieno(m.to_numpy(float), m.index))
        rg, rc = np.r_[np.nan, np.diff(pg)], np.r_[np.nan, np.diff(pc)]
        tempi = pd.to_datetime((np.arange(n) + base) * 60, unit="s")
        pp_tutti = parte(tempi)
        pp_dati = parte(d.index)
        for p in ("estate", "inverno", "fra"):
            r = {"guida": s, "anno": a, "parte": p, "coppia": nome}
            if s in APERTURA:
                z, atteso = APERTURA[s]
                x = amp[pp_dati == p]
                loc = x.index.tz_localize("UTC").tz_convert(z)
                q = x.groupby(loc.hour * 60 + loc.minute).agg(["median", "size"])
                giorni = len(pd.Index(loc.date).unique())
                q = q[q["size"] >= 0.5 * giorni]
                piu = int(q["median"].idxmax()) if len(q) else -1
                r.update(minuto_piu_agitato=f"{piu // 60:02d}:{piu % 60:02d}", passa_apertura=abs(piu - atteso) <= 1)
            else:
                r.update(minuto_piu_agitato="", passa_apertura=True)
            cor = {}
            sel = pp_tutti == p
            for k in RITARDI:                                     # k > 0: la guida anticipa di k minuti
                i = np.nonzero(sel)[0]
                i = i[(i - k >= 0) & (i - k < n)]
                x, y = rg[i - k], rc[i]
                ok = np.isfinite(x) & np.isfinite(y)
                x, y = x[ok], y[ok]
                if len(x) > 500:
                    lim_x, lim_y = np.quantile(np.abs(x), 0.999), np.quantile(np.abs(y), 0.999)
                    cor[k] = np.corrcoef(np.clip(x, -lim_x, lim_x), np.clip(y, -lim_y, lim_y))[0, 1]
            if cor:
                best = max(cor, key=lambda k: abs(cor[k]))
                r.update(ritardo=best, legame=round(cor[best], 4), legame_0=round(cor.get(0, np.nan), 4),
                         legame_1=round(cor.get(1, np.nan), 4), passa_legame=best in (0, 1))
            else:
                r.update(ritardo=None, passa_legame=False)
            righe.append(r)
    print(s, "fatto", flush=True)
t = pd.DataFrame(righe)
t["passa"] = t["passa_apertura"] & t["passa_legame"]
t.to_csv(C.QUI / "controllo_orologio.csv", index=False)
pd.DataFrame(conta, columns=["guida", "anno", "minuti", "giorni", "giorni_quasi_pieni"]).to_csv(C.QUI / "controllo_minuti.csv", index=False)
