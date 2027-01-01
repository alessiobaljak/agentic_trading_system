"""Prova 006: ordini a limite di notte. Vedi REGOLE.md e AMBIGUITA.md."""
from __future__ import annotations
import numpy as np, pandas as pd
from forex.ricerca import dati, spese

COPPIE = "EURUSD GBPUSD USDCHF USDCAD EURGBP EURCHF EURCAD GBPCHF GBPCAD CADCHF".split()
VERSIONI = {"A": dict(k=1.0, obiettivo=True), "B": dict(k=1.5, obiettivo=True), "C": dict(k=1.0, obiettivo=False)}
MIN = pd.Timedelta(minutes=1)
_D = {}

def carica(c):
    if c not in _D:
        d = dati.minuti(c)
        _D[c] = (d.index.values.astype("datetime64[m]"), d["o"].to_numpy(), d["h"].to_numpy(), d["l"].to_numpy(), d["c"].to_numpy(),
                 spese.differenza(c, d.index))
    return _D[c]

def cambio(valuta, t):
    if valuta == "USD": return 1.0
    c = "GBPUSD" if valuta == "GBP" else "USD" + valuta
    ts, _, _, _, cl, _ = carica(c)
    x = cl[np.searchsorted(ts, np.datetime64(t, "m"), "right") - 1]
    return x if valuta == "GBP" else 1 / x

def notti():
    """Sere di New York domenica-giovedì: (sera, 19:00, 24:00, 07:00 di Londra del giorno dopo) in ora di Greenwich."""
    sere = [g for g in pd.date_range("2016-01-01", "2024-12-30") if g.dayofweek in (6, 0, 1, 2, 3)]
    u = lambda x, tz: np.datetime64(x.tz_localize(tz).tz_convert("UTC").tz_localize(None), "m")
    h = pd.Timedelta(hours=1)
    return [(g, u(g + 19 * h, "America/New_York"), u(g + 24 * h, "America/New_York"), u(g + 31 * h, "Europe/London")) for g in sere]

def finestra(c, n):
    """P0 e minuti della notte (indici a:b) per la coppia c; P0 = None se manca."""
    ts, o, h, l, cl, _ = carica(c); _, t0, _, tx = n
    a, b = np.searchsorted(ts, t0), np.searchsorted(ts, tx)
    p0 = cl[a - 1] if a > 0 and ts[a - 1] >= t0 - np.timedelta64(15, "m") else None
    return p0, a, b

def escursioni(c, N):
    _, _, h, l, _, _ = carica(c); out, P = np.full(len(N), np.nan), []
    for i, n in enumerate(N):
        p0, a, b = finestra(c, n); P.append((p0, a, b))
        if p0 is not None and b - a >= 210: out[i] = max(h[a:b].max() - p0, p0 - l[a:b].min()) / p0
    s = pd.Series(out).rolling(20, min_periods=15).median().shift(1)
    s[:20] = pd.Series(out).expanding(min_periods=15).median().shift(1)[:20]
    return s.to_numpy(), P

def notte_coppia(c, n, p0, a, b, s, k, obiettivo, doppia=1.0, notizie=True):
    """None = nessun riempimento; 'due' = i due livelli nello stesso minuto; altrimenti il diario dell'operazione."""
    ts, o, h, l, _, d = carica(c); sera, t0, tf, tx = n
    La, Lv = p0 * (1 - k * s), p0 * (1 + k * s)
    f = a + np.searchsorted(ts[a:b], tf)
    dd = d[a:f] * doppia
    ha = l[a:f] * (1 + dd) <= La * (1 - dd); hv = h[a:f] >= Lv * (1 + dd)
    hit = ha | hv
    if not hit.any(): return None
    i = int(hit.argmax())
    if ha[i] and hv[i]: return "due"
    lato = 1 if ha[i] else -1; e = a + i
    ent = La if lato > 0 else Lv
    S = p0 * (1 - 3 * s) if lato > 0 else p0 * (1 + 3 * s)
    sc = spese.scarto(c); D = d[e:b] * doppia
    st = (l[e:b] <= S) if lato > 0 else (h[e:b] * (1 + D) >= S)
    tp = np.zeros(b - e, bool)
    if obiettivo:
        tp = (h[e:b] >= p0 * (1 + D)) if lato > 0 else (l[e:b] * (1 + D) <= p0 * (1 - D))
        tp[0] = False
    ist = int(st.argmax()) if st.any() else 10 ** 9; itp = int(tp.argmax()) if tp.any() else 10 ** 9
    if ist <= itp and ist < 10 ** 9:
        j = e + ist; motivo = "stop"; dj = d[j] * doppia
        if lato > 0: usc = (o[j] if o[j] <= S else S) * (1 - sc); diff = d[e] * doppia; sl = sc
        else:
            ap = o[j] * (1 + dj); usc = (ap if ap >= S else S) * (1 + sc); diff = dj; sl = sc
    elif itp < 10 ** 9:
        j = e + itp; motivo = "obiettivo"; usc = p0; sl = 0.0
        diff = (d[e] if lato > 0 else d[j]) * doppia
    else:
        j = b
        if j >= len(ts): return None
        motivo = "ora"; dj = d[j] * doppia
        m = 3 if notizie and "GBP" in c and pd.Timestamp(ts[j]).year >= 2020 else 1
        sl = sc * m
        if lato > 0:
            usc = o[j] * (1 - sl) * (1 - (dj if m == 3 else 0)); diff = d[e] * doppia + (dj if m == 3 else 0)
        else:
            usc = o[j] * (1 + dj * m) * (1 + sl); diff = dj * m
    return dict(coppia=c, sera=sera, lato=lato, e=ts[e], u=ts[j], motivo=motivo, ent=ent, usc=usc, diff=float(diff), scarto=float(sl), p0=p0, s=s)

def operazioni(v, doppia=1.0, notizie=True):
    par = VERSIONI[v]; N = notti()
    pre = {c: escursioni(c, N) for c in COPPIE}
    ops, conta = [], dict(senza_p0=0, senza_s=0, due_livelli=0, rifiutate=0, possibili=len(N) * len(COPPIE))
    for i, n in enumerate(N):
        cand = []
        for c in COPPIE:
            s, P = pre[c]; p0, a, b = P[i]
            if p0 is None: conta["senza_p0"] += 1; continue
            if not np.isfinite(s[i]): conta["senza_s"] += 1; continue
            r = notte_coppia(c, n, p0, a, b, s[i], doppia=doppia, notizie=notizie, **par)
            if r == "due": conta["due_livelli"] += 1
            elif r is not None: cand.append(r)
        prese = []
        for r in sorted(cand, key=lambda r: (r["e"], r["coppia"])):
            aperte = [p for p in prese if p["u"] >= r["e"]]
            def versi(p): return {(p["coppia"][:3], p["lato"]), (p["coppia"][3:], -p["lato"])}
            if len(aperte) >= 10 or any(sum(x in versi(p) for p in aperte) >= 4 for x in versi(r)):
                conta["rifiutate"] += 1; continue
            prese.append(r)
        ops += prese
    return ops, conta

def valuta_ops(ops):
    """Aggiunge giorno di scambio, guadagno in frazione del valore della posizione (in dollari) e interessi."""
    cal = dati.calendario()
    righe = []
    for r in ops:
        c = r["coppia"]; g = r["sera"] + pd.Timedelta(days=1)
        fx = cambio(c[3:], r["u"]) / cambio(c[3:], r["e"])
        lordo_netto = r["lato"] * (r["usc"] / r["ent"] - 1) * fx
        ny = lambda t: (pd.Timestamp(t).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        giorni = pd.date_range(ny(r["e"]), ny(r["u"]))[:-1]
        notte = float(spese.notte(c, giorni, r["lato"]).sum()) if len(giorni) else 0.0
        righe.append(dict(giorno=cal[cal.searchsorted(g)], coppia=c, lato=r["lato"], entrata_utc=pd.Timestamp(r["e"]), uscita_utc=pd.Timestamp(r["u"]),
                          uscita=r["motivo"], lordo=lordo_netto + r["diff"] + r["scarto"], differenza=r["diff"], scarto=r["scarto"], interessi=notte,
                          netto=lordo_netto + notte))
    return pd.DataFrame(righe)
