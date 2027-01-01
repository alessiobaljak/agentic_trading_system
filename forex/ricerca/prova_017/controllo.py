"""Controllo a mano di tre operazioni scelte a caso (seme 17), di coppie diverse, più due da venduto (una protezione, un obiettivo): tutto rifatto da capo, con cicli, senza le funzioni del motore."""
import datetime as dt
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE, G10
from forex.ricerca.prova_017 import motore

NY, UTC = ZoneInfo("America/New_York"), ZoneInfo("UTC")
caso = np.random.default_rng(17)
coppie = [str(x) for x in caso.choice(TUTTE, 3, replace=False)]
tab = pd.read_csv("forex/ricerca/differenze.csv")


def in_ny(t):
    return t.to_pydatetime().replace(tzinfo=UTC).astimezone(NY)


def differenza(coppia, t):
    n = in_ny(t); g = tab[(tab.coppia == coppia) & (tab.giorno == n.weekday()) & (tab.ora == n.hour)]
    per_anno = g.groupby("anno").media.mean(); anno = min(max(n.year, 2016), 2024)
    v = max(per_anno.median(), per_anno.get(anno, per_anno.median())) + 0.0001
    k = 1
    for zona, ore in (("America/New_York", ((8, 30), (10, 0), (14, 0))), ("Europe/London", ((7, 0), (12, 0))), ("Europe/Berlin", ((14, 15),))):
        x = t.to_pydatetime().replace(tzinfo=UTC).astimezone(ZoneInfo(zona))
        if x.weekday() < 5 and any(abs(x.hour * 60 + x.minute - a * 60 - b) <= 5 for a, b in ore): k = 3
    return v * k, k


altro = np.random.default_rng(18)
extra = [str(x) for x in altro.permutation([c for c in TUTTE if c not in coppie])]


def con_obiettivo(c):
    motore.coppia_intera(c); op = pd.read_parquet(motore.USCITA / f"op_{c}.parquet")
    return ((op.versione == "C") & (op.tipo == "obiettivo") & (op.lato == -1)).any()


for coppia, versione, vuole in [(c, v, None) for c, v in zip(coppie, "CAB")] + [(extra[0], "C", "stop"), (next(c for c in extra[1:] if con_obiettivo(c)), "C", "obiettivo")]:
    motore.coppia_intera(coppia)
    op = pd.read_parquet(motore.USCITA / f"op_{coppia}.parquet"); op = op[op.versione == versione]
    scelte = op if vuole is None else op[(op.tipo == vuole) & (op.lato == -1)]    # in più: una protezione e un obiettivo, da venduto
    r = scelte.iloc[int((caso if vuole is None else altro).integers(len(scelte)))]
    n = motore.PASSI[versione]; d = dati.minuti(coppia)
    fine = r.segnale_fine.to_pydatetime(); giorno = fine.replace(hour=0, minute=0)
    if fine == giorno: giorno -= dt.timedelta(days=1)
    lunedi = giorno - dt.timedelta(days=giorno.weekday())
    d = d[(d.index >= lunedi - dt.timedelta(days=60)) & (d.index <= fine + dt.timedelta(days=9))]
    barre = {}
    for t, o, h, l, c in zip(d.index, d.o, d.h, d.l, d.c):
        s = in_ny(t).replace(tzinfo=None) + dt.timedelta(hours=7)
        k = s.replace(hour=s.hour - s.hour % n, minute=0)
        if k not in barre: barre[k] = [o, h, l, c, 0]
        b = barre[k]; b[1] = max(b[1], h); b[2] = min(b[2], l); b[3] = c; b[4] += 1
    valide = [(k, b) for k, b in sorted(barre.items()) if b[4] >= 15 * n]
    chiavi = [k for k, _ in valide]; i = chiavi.index(fine - dt.timedelta(hours=n)); o, h, l, c, _ = valide[i][1]
    prima = [b for k, b in valide if lunedi - dt.timedelta(days=7) <= k < lunedi - dt.timedelta(days=2)]
    H, L = max(b[1] for b in prima), min(b[2] for b in prima)
    tr = [b[1] - b[2] if j == 0 else max(b[1] - b[2], abs(b[1] - valide[j - 1][1][3]), abs(b[2] - valide[j - 1][1][3])) for j, (_, b) in enumerate(valide[:i])]
    A = sum(tr[:20]) / 20
    for x in tr[20:]: A = (A * 19 + x) / 20
    lato = int(r.lato); amp = h - l
    figura = (l < L and c > L and min(o, c) - l >= 2 / 3 * amp) if lato == 1 else (h > H and c < H and h - max(o, c) >= 2 / 3 * amp)
    figura = figura and amp >= A and (fine - giorno) <= dt.timedelta(hours=20)
    # primo segnale della settimana in questo verso
    finestra = d
    te = None
    fine_ny = (fine - dt.timedelta(hours=7)).replace(tzinfo=NY).astimezone(UTC).replace(tzinfo=None)
    dopo = finestra[finestra.index >= fine_ny]; te = dopo.index[0]
    sc = 0.00002 if {coppia[:3], coppia[3:]} <= G10 else 0.0001
    de, ke = differenza(coppia, te); oe = dopo.o.iloc[0]
    E = oe * (1 + de) if lato == 1 else oe
    S = (l if lato == 1 else h) * (1 - lato * sc); T = E + 2 * (E - S)
    limite = giorno + dt.timedelta(hours=23)
    for t, mo, mh, ml in zip(dopo.index, dopo.o, dopo.h, dopo.l):
        dm, km = differenza(coppia, t)
        if in_ny(t).replace(tzinfo=None) + dt.timedelta(hours=7) >= limite: tipo, u, tu, su, ex = "ora", mo, t, sc * km, 0.0; break
        stop = ml <= S if lato == 1 else mh * (1 + dm) >= S
        preso = mh >= T * (1 + sc * km) if lato == 1 else ml * (1 + dm) <= T * (1 - sc * km)
        if stop:
            salto = mo <= S if lato == 1 else mo * (1 + dm) >= S
            u = mo if salto else (S if lato == 1 else S / (1 + dm))
            tipo, tu, su, ex = "stop", t, sc * km, 0.0 if salto else sc * km; break
        if preso: tipo, u, tu, su, ex = "obiettivo", (T if lato == 1 else T / (1 + dm)), t, 0.0, 0.0; break
    dx, _ = differenza(coppia, tu)
    costo_d = max((de + dx) / 2, de if lato == 1 else dx)
    q = coppia[3:]
    if q == "USD": fx0 = fx1 = 1.0
    else:
        nome = q + "USD" if q + "USD" in TUTTE else "USD" + q; f = dati.minuti(nome).c
        if nome.startswith("USD"): f = 1 / f
        fx0, fx1 = float(f[f.index < te].iloc[-1]), float(f[f.index < tu].iloc[-1])
    lordo = lato * (u / oe - 1) * fx1 / fx0
    netto = lordo - costo_d - sc * ke - su - ex
    quota = min(1.0, 0.005 / (abs(E - S) / E))
    stessa_sett = op[(op.lato == lato) & (op.giorno >= pd.Timestamp(lunedi)) & (op.giorno < pd.Timestamp(lunedi) + pd.Timedelta(days=7))]
    esiti = {"candela valida e figura": bool(figura), "unica della settimana in questo verso": len(stessa_sett) == 1,
             "ora di entrata": te == r.entrata, "ora di uscita": tu == r.uscita, "tipo di uscita": tipo == r.tipo,
             "guadagno lordo": abs(lordo - r.lordo) < 1e-10, "differenza": abs(costo_d - r["diff"]) < 1e-10,
             "scarto": abs(sc * ke + su - r.scarto) < 1e-12 and abs(ex - r.scarto_extra) < 1e-12,
             "interessi (stesso giorno, zero)": r.notte == 0 and r.giorno == r.giorno_uscita, "netto": abs(netto - r.netto) < 1e-10, "quota": abs(quota - r.quota) < 1e-9}
    print(coppia, versione, "lato", lato, "| entrata", te, "| uscita", tu, tipo, "| tutto uguale" if all(esiti.values()) else {k for k, v in esiti.items() if not v})
    print(f"   lordo {lordo:+.5%} differenza {costo_d:.5%} scarto {sc * ke + su + ex:.5%} netto {netto:+.5%} quota {quota:.3f} | notizia entrata {ke == 3}")
