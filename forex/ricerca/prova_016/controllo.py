"""Prova 016: ricalcolo a mano, con cicli semplici e dai soli file dei prezzi, delle differenze e dei tassi, di tre operazioni a caso."""
import pickle, random
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE, G10

Q = Path(__file__).parent
TMP = Q.parent / "dati" / "p016" / "tmp"
NY = "America/New_York"
rng = random.Random(16)
COPPIE = rng.sample(TUTTE, 3)
DIFF = pd.read_csv(Q.parent / "differenze.csv")
TASSI = pd.read_csv(Q.parent / "tassi.csv", index_col=0, parse_dates=True)


def differenza(cp, t):          # t = istante di Greenwich
    n = t.tz_localize("UTC").tz_convert(NY)
    g = DIFF[DIFF.coppia == cp]
    riga = g[(g.giorno == n.dayofweek) & (g.ora == n.hour)]
    mediane = g.pivot_table(index=["giorno", "ora"], columns="anno", values="media").median(axis=1)
    med = mediane.get((n.dayofweek, n.hour), np.nan)
    v = riga[riga.anno == n.year].media
    x = np.nanmax([v.iloc[0] if len(v) else np.nan, med])
    return (mediane.max() if np.isnan(x) else x) + 0.0001


def notizia(t):
    z = lambda zona: t.tz_localize("UTC").tz_convert(zona)
    for zona, h, m, cond in [(NY, 8, 30, None), (NY, 10, 0, None), (NY, 14, 0, None), (NY, 8, 15, "adp"), ("Europe/London", 7, 0, None),
                             ("Europe/London", 12, 0, None), ("Europe/Berlin", 14, 15, None), ("Europe/Berlin", 13, 45, "bce")]:
        l = z(zona)
        if abs((l.hour * 60 + l.minute) - (h * 60 + m)) > 5: continue
        if cond == "adp" and not (l.dayofweek == 2 and l.day <= 7): continue
        if cond == "bce" and not (l.dayofweek == 3 and l.date() < pd.Timestamp("2022-07-01").date()): continue
        return True
    return False


def controlla(cp, n, r):
    d = dati.minuti(cp)
    ny = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
    d = d.assign(utc=d.index).set_index(ny)
    t_seg = pd.Timestamp(r["segnale"]); L = r["lato"]
    prima = d[(d.index < t_seg) & (d.index.dayofweek < 5) & (d.index >= t_seg - pd.Timedelta(days=500))]
    chiavi = [(i.normalize(), i.hour // n) for i in prima.index]
    righe = []
    for k, g in prima.groupby(pd.MultiIndex.from_tuples(chiavi)):
        if len(g) >= 15 * n: righe.append((k[0] + pd.Timedelta(hours=(k[1] + 1) * n), g.h.max(), g.l.min(), g.c.iloc[-1]))
    righe.sort()
    # indicatori con cicli
    ema = atr = pdm = mdm = adx = None; storia = []
    for i, (fine, h, l, c) in enumerate(righe):
        if i == 0: ema, atr, pdm, mdm, adx = c, h - l, 0.0, 0.0, 0.0; pdi = mdi = 0.0
        else:
            _, hp, lp, cp_ = righe[i - 1]
            tr = max(h - l, abs(h - cp_), abs(l - cp_)); su, giu = h - hp, lp - l
            atr += (tr - atr) / 14
            pdm += ((su if su > giu and su > 0 else 0.0) - pdm) / 14
            mdm += ((giu if giu > su and giu > 0 else 0.0) - mdm) / 14
            ema += (c - ema) * 2 / 21
            pdi, mdi = 100 * pdm / atr, 100 * mdm / atr
            adx += ((100 * abs(pdi - mdi) / (pdi + mdi) if pdi + mdi else 0.0) - adx) / 14
        storia.append((ema, atr, pdi, mdi, adx))
    t = len(righe) - 1
    e, a, pdi, mdi, adxx = storia[t]
    tocca = (lambda j: righe[j][2] <= storia[j][0]) if L > 0 else (lambda j: righe[j][1] >= storia[j][0])
    segnale_ok = adxx > 30 and adxx > storia[t - 3][4] and (pdi > mdi if L > 0 else mdi > pdi) and tocca(t) and not any(tocca(t - k) for k in range(1, 6))
    ob = max(x[1] for x in righe[t - 20:t]) if L > 0 else min(x[2] for x in righe[t - 20:t])
    # candele dopo il segnale
    dopo = d[(d.index >= t_seg) & (d.index < t_seg + pd.Timedelta(days=60)) & (d.index.dayofweek < 5)]
    cand = []
    for k, g in dopo.groupby(pd.MultiIndex.from_tuples([(i.normalize(), i.hour // n) for i in dopo.index])):
        if len(g) >= 15 * n: cand.append((k[0] + pd.Timedelta(hours=(k[1] + 1) * n), g.h.max(), g.l.min(), g.c.iloc[-1], k[0] + pd.Timedelta(hours=k[1] * n)))
    cand.sort()
    entrata, stop, liv = None, None, righe[t][1] if L > 0 else righe[t][2]
    minimo = righe[t][2] if L > 0 else righe[t][1]
    chiuse = 0
    for ora, x in dopo.iterrows():
        while chiuse < len(cand) and cand[chiuse][0] <= ora:
            _, h, l, _, _ = cand[chiuse]; chiuse += 1
            liv = min(liv, h) if L > 0 else max(liv, l)
            minimo = min(minimo, l) if L > 0 else max(minimo, h)
        if chiuse >= 3: break
        hh, mm = ora.hour, ora.minute
        if (ora.dayofweek == 4 and hh == 23) or (hh == 23 and mm >= 55) or hh == 0: continue
        mult = 3 if notizia(x.utc) else 1
        dm = differenza(cp, x.utc) * mult
        if (x.h * (1 + dm) >= liv and liv < ob) if L > 0 else (x.l <= liv and liv > ob):
            apre = x.o * (1 + dm) if L > 0 else x.o
            entrata = (ora, max(liv, apre) if L > 0 else min(liv, apre), dm, mult); stop = minimo; break
    t_in, riempito, dx, molt_e = entrata
    # uscita
    indietro = [c for c in cand if c[4] <= t_in]
    if indietro and indietro[-1][0] > t_in: pos = len(indietro) - 1     # dentro una candela valida
    else: pos = len(indietro) - 1
    limite = cand[pos + 20][0] if pos + 20 < len(cand) else None
    sc0 = 0.00002 if {cp[:3], cp[3:]} <= G10 else 0.0001
    fuori = None
    for ora, x in d[d.index >= t_in].iterrows():
        mult = 3 if notizia(x.utc) else 1
        dm = differenza(cp, x.utc) * mult; sc = sc0 * mult
        if limite is not None and ora >= limite: fuori = (ora, x.o, "tempo", dm, sc); break
        toccato = x.l <= stop if L > 0 else x.h * (1 + dm) >= stop
        if toccato:
            if L > 0: sx = stop if ora == t_in else min(stop, x.o)
            else: sx = (stop if ora == t_in else max(stop, x.o * (1 + dm))) / (1 + dm)
            fuori = (ora, sx, "protezione", dm, sc); break
        if ora != t_in and (x.h >= ob * (1 + sc) if L > 0 else x.l * (1 + dm) <= ob * (1 - sc)):
            fuori = (ora, ob if L > 0 else ob / (1 + dm), "obiettivo", dm, 0.0); break
    t_out, sx, motivo, du, sc_u = fuori
    se = riempito / (1 + dx) if L > 0 else riempito

    def in_usd(giorno):
        q = cp[3:]
        if q == "USD": return 1.0
        coppia = q + "USD" if q + "USD" in TUTTE else "USD" + q
        g = dati.giorni(coppia)["c"]; v = g[g.index <= giorno].iloc[-1]
        return v if coppia.startswith(q) else 1 / v
    d0, d1 = t_in.normalize(), t_out.normalize()
    lordo = L * (sx / se - 1) * in_usd(d1) / in_usd(d0 - pd.offsets.BDay(1))
    differenza_giro = max((dx + du) / 2, dx if L > 0 else du)
    notti = []
    for g in pd.bdate_range(d0, d1)[:-1] if d1 > d0 else []:
        noto = TASSI[TASSI.index <= g - pd.Timedelta(days=1)].ffill().iloc[-1]
        if noto[[cp[:3], cp[3:]]].isna().any(): noto = TASSI[TASSI.index <= g - pd.Timedelta(days=1)].ffill().iloc[-1]
        margini = {"CZK": .02, "HUF": .02, "ZAR": .02, "MXN": .02, "PLN": .02, "TRY": .04}
        m = max(margini.get(cp[:3], .0075), margini.get(cp[3:], .0075))
        tre = 3 if g.dayofweek == (3 if cp in ("USDCAD", "USDTRY") else 2) else 1
        notti.append((L * (noto[cp[:3]] - noto[cp[3:]]) / 100 - m) / 360 * tre)
    netto = lordo - differenza_giro - sc0 * molt_e - sc_u + sum(notti)
    vicino = lambda a, b: bool(abs(a - b) < 1e-9)
    return dict(coppia=cp, ore=n, lato="compra" if L > 0 else "vende", segnale_confermato=bool(segnale_ok),
                fine_candela_del_segnale_ny=str(righe[t][0] - pd.Timedelta(hours=7)), entrata_ny=str(t_in - pd.Timedelta(hours=7)),
                uscita_ny=str(t_out - pd.Timedelta(hours=7)), motivo=motivo, motivo_uguale=motivo == r["motivo"],
                ora_entrata_uguale=t_in == pd.Timestamp(r["entrata"]), ora_uscita_uguale=t_out == pd.Timestamp(r["uscita"]),
                prezzi_uguali=vicino(lordo, r["lordo"]), differenza_pct=round(differenza_giro * 100, 5), differenza_uguale=vicino(differenza_giro, r["differenza"]),
                scarto_pct=round((sc0 * molt_e + sc_u) * 100, 5), scarto_uguale=vicino(sc0 * molt_e + sc_u, r["scarto"]),
                notti=len(notti), interessi_pct=round(sum(notti) * 100, 5), interessi_uguali=vicino(sum(notti), r["int_pag"] + r["int_inc"]),
                netto_uguale=vicino(netto, float(r["netto"].sum())))


if __name__ == "__main__":
    out = []
    for cp, n in zip(COPPIE, (4, 1, 2)):
        T = pickle.load(open(TMP / f"{cp}.pkl", "rb"))[n][0]
        out.append(controlla(cp, n, T[rng.randrange(len(T))]))
    t = pd.DataFrame(out).T
    t.to_csv(Q / "controllo_a_mano.csv")
    print(t.to_string())
