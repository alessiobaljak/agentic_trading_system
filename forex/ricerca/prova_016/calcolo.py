"""Prova 016: segnali, ordini e uscite di ogni coppia sulle candele di N ore. Regole in REGOLE.md, letture in AMBIGUITA.md.
Uso: python3 -m forex.ricerca.prova_016.calcolo cambi | coppie [COPPIA ...]"""
import pickle, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

TMP = Path(__file__).parents[1] / "dati" / "p016" / "tmp"
DURATE = (1, 2, 4)
ORA = np.timedelta64(1, "h")
GIORNI = pd.bdate_range("2016-01-01", "2024-12-31")
CAL = dati.calendario()
POSTO = CAL.searchsorted(GIORNI)                       # i giorni fuori calendario vanno al giorno dopo


def cambi():
    v = sorted({c[3:] for c in TUTTE})
    pd.DataFrame({x: dati.in_dollari(x).reindex(GIORNI, method="ffill").bfill() for x in v}).to_parquet(TMP / "cambi.parquet")


def notizie(utc):
    out = np.zeros(len(utc), bool)
    for zona, ore in (("America/New_York", ("8:30", "10:00", "14:00", "8:15")), ("Europe/London", ("7:00", "12:00")), ("Europe/Berlin", ("14:15", "13:45"))):
        t = utc.tz_convert(zona); m = t.hour.to_numpy() * 60 + t.minute.to_numpy()
        for o in ore:
            h, mm = map(int, o.split(":")); x = np.abs(m - (h * 60 + mm)) <= 5
            if o == "8:15": x &= (t.dayofweek == 2) & (t.day <= 7)
            if o == "13:45": x &= (t.dayofweek == 3) & (t.tz_localize(None) < pd.Timestamp("2022-07-01"))
            out |= np.asarray(x)
    return out


def minuti(coppia):
    d = dati.minuti(coppia)
    utc = d.index.tz_localize("UTC")
    s = utc.tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)   # giorno di scambio da mezzanotte
    ok = (s.normalize() <= pd.Timestamp("2024-12-31")) & (s.dayofweek < 5)
    d, utc, s = d[ok], utc[ok], s[ok]
    nt = notizie(utc); molt = np.where(nt, 3.0, 1.0)
    m = {k: d[k].to_numpy() for k in "ohlc"}
    m["s"] = s.to_numpy().astype("datetime64[ns]"); m["d"] = spese.differenza(coppia, utc) * molt
    m["sc"] = spese.scarto(coppia) * molt
    h, mi = s.hour.to_numpy(), s.minute.to_numpy()
    m["vietato"] = ((s.dayofweek.to_numpy() == 4) & (h == 23)) | ((h == 23) & (mi >= 55)) | (h == 0)
    return m


def candele(m, n):
    s = pd.DatetimeIndex(m["s"]); g = s.normalize()
    inizio = g + pd.to_timedelta((s.hour // n) * n, unit="h")
    c = pd.DataFrame({k: m[k] for k in "ohlc"}).groupby(inizio).agg(dati.AGG)
    c = c[pd.Series(1, index=inizio).groupby(level=0).size() >= 15 * n]
    c["fine"] = c.index + pd.Timedelta(hours=n)
    return c


def indicatori(c):
    h, l, cl = c["h"], c["l"], c["c"]
    liscia = lambda x: x.ewm(alpha=1 / 14, adjust=False).mean()
    prima = cl.shift(1)
    tr = pd.concat([h - l, (h - prima).abs(), (l - prima).abs()], axis=1).max(axis=1)
    su, giu = h.diff(), -l.diff()
    pdm = su.where((su > giu) & (su > 0), 0.0); mdm = giu.where((giu > su) & (giu > 0), 0.0)
    atr = liscia(tr); pdi, mdi = 100 * liscia(pdm) / atr, 100 * liscia(mdm) / atr
    adx = liscia((100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.nan)).fillna(0))
    return cl.ewm(span=20, adjust=False).mean(), atr, pdi, mdi, adx


def segnali(c):
    ema, atr, pdi, mdi, adx = indicatori(c)
    forte = (adx > 30) & (adx > adx.shift(3))
    forte.iloc[:99] = False
    su = forte & (pdi > mdi) & (c["l"] <= ema) & ((c["l"] > ema).astype(float).shift(1).rolling(5).sum() == 5)
    giu = forte & (mdi > pdi) & (c["h"] >= ema) & ((c["h"] < ema).astype(float).shift(1).rolling(5).sum() == 5)
    return [(i, 1) for i in np.flatnonzero(su.to_numpy())], [(i, -1) for i in np.flatnonzero(giu.to_numpy())], ema.to_numpy(), atr.to_numpy()


def primo(x):
    i = np.flatnonzero(x)
    return int(i[0]) if len(i) else None


def ordine(m, c, t, lato, ema, atr):
    """L'ordine a stop dopo il segnale della candela t. Torna (fine dell'ordine, dati dell'entrata o None, ordine annullato per buco)."""
    H, L, C, fine = c["h"].to_numpy(), c["l"].to_numpy(), c["c"].to_numpy(), c["fine"].to_numpy().astype("datetime64[ns]")
    s, n = m["s"], len(c)
    obiettivo = H[max(0, t - 20):t].max() if lato > 0 else L[max(0, t - 20):t].min()
    ultima = t + 3
    for k in (1, 2):
        j = t + k
        if j < n and (C[j] < ema[j] - atr[j] if lato > 0 else C[j] > ema[j] + atr[j]): ultima = j; break
    a = np.searchsorted(s, fine[t]); b = np.searchsorted(s, fine[ultima]) if ultima < n else len(s)
    chiusura = fine[min(ultima, n - 1)]
    if a >= b: return chiusura, None, False
    fatte = np.searchsorted(fine, s[a:b], side="right") - 1      # ultima candela chiusa prima di ogni minuto
    k = fatte - t
    livelli = np.minimum.accumulate(H[t:t + 3]) if lato > 0 else np.maximum.accumulate(L[t:t + 3])
    liv = livelli[np.clip(k, 0, len(livelli) - 1)]
    d = m["d"][a:b]
    if lato > 0: scatta = (m["h"][a:b] * (1 + d) >= liv) & (liv < obiettivo)
    else: scatta = (m["l"][a:b] <= liv) & (liv > obiettivo)
    i = primo(scatta & ~m["vietato"][a:b])
    if i is None: return chiusura, None, False
    x, livello = a + i, liv[i]
    apre = m["o"][x] * (1 + m["d"][x]) if lato > 0 else m["o"][x]
    oltre = lato * (apre - livello) > 0
    if oltre and x > 0 and s[x] - s[x - 1] > ORA:
        g0, g1 = pd.Timestamp(s[x - 1]), pd.Timestamp(s[x])
        if not (g0.dayofweek == 4 and g1.dayofweek == 0): return s[x], None, True
    riempito = max(livello, apre) if lato > 0 else min(livello, apre)
    ultima_chiusa = t + int(k[i])
    stop = L[t:ultima_chiusa + 1].min() if lato > 0 else H[t:ultima_chiusa + 1].max()
    e = int(np.searchsorted(c.index.to_numpy().astype("datetime64[ns]"), s[x], side="right") - 1)   # candela dell'entrata
    return s[x], dict(x=x, riempito=riempito, stop=stop, obiettivo=obiettivo, e=e, livello=livello), False


def uscita(m, c, lato, v):
    """Indice del minuto di uscita, prezzo di uscita espresso come prezzo di vendita, motivo."""
    fine = c["fine"].to_numpy().astype("datetime64[ns]"); s, x, stop, ob = m["s"], v["x"], v["stop"], v["obiettivo"]
    j = v["e"] + 20
    a_tempo = int(np.searchsorted(s, fine[j])) if j < len(c) else len(s)
    z = min(a_tempo, len(s))
    d, sc = m["d"][x:z], m["sc"][x:z]
    if lato > 0:
        tocca_s = m["l"][x:z] <= stop
        tocca_o = m["h"][x:z] >= ob * (1 + sc)
    else:
        tocca_s = m["h"][x:z] * (1 + d) >= stop
        tocca_o = m["l"][x:z] * (1 + d) <= ob * (1 - sc)
    tocca_o[:1] = False                                           # nel minuto dell'entrata solo la protezione
    i, k = primo(tocca_s), primo(tocca_o)
    if i is not None and (k is None or i <= k):
        u = x + i
        if lato > 0: sx = stop if i == 0 else min(stop, m["o"][u])
        else:
            ask = stop if i == 0 else max(stop, m["o"][u] * (1 + m["d"][u]))
            sx = ask / (1 + m["d"][u])
        return u, sx, "protezione"
    if k is not None:
        u = x + k
        return u, ob if lato > 0 else ob / (1 + m["d"][u]), "obiettivo"
    if a_tempo < len(s): return a_tempo, m["o"][a_tempo], "tempo"
    return len(s) - 1, m["c"][-1], "fine"


def conti(coppia, m, lato, v, u, sx, motivo, segni, cambio):
    """Guadagni in frazione del valore della posizione, giorno per giorno."""
    x, s = v["x"], m["s"]
    dx, du = m["d"][x], m["d"][u]
    se = v["riempito"] / (1 + dx) if lato > 0 else v["riempito"]
    sp_metà = (dx + du) / 2
    sp = max(sp_metà, dx if lato > 0 else du)                      # il modo più caro di contare la differenza
    sc_e, sc_u = m["sc"][x], 0.0 if motivo == "obiettivo" else m["sc"][u]
    g0, g1 = np.searchsorted(GIORNI.to_numpy(), [s[x].astype("datetime64[D]"), s[u].astype("datetime64[D]")])
    q = coppia[3:]
    fx = cambio[q].to_numpy(); fe = fx[max(g0 - 1, 0)]
    segno_u = lambda prezzo, g: lato * (prezzo / se - 1) * fx[g] / fe
    n = g1 - g0 + 1
    lordo = np.array([segno_u(segni[g], g) for g in range(g0, g1)] + [segno_u(sx, g1)])
    notti = spese.notte(coppia, GIORNI[g0:g1], lato) if g1 > g0 else np.zeros(0)
    notti = np.append(np.asarray(notti, float), 0.0)
    triple = np.where(GIORNI[g0:g1 + 1].dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1); triple[-1] = 0
    lira = -0.20 / 360 * triple if coppia in ("USDTRY", "EURTRY") and lato > 0 else np.zeros(n)
    spesa_g, scarti_g = np.zeros(n), np.zeros(n)
    spesa_g[0] += dx / 2; spesa_g[-1] += sp - dx / 2
    scarti_g[0] += sc_e; scarti_g[-1] += sc_u
    netto = np.diff(lordo, prepend=0.0) - spesa_g - scarti_g + notti
    return dict(coppia=coppia, lato=lato, motivo=motivo, entrata=s[x], uscita=s[u], dist=abs(v["riempito"] - v["stop"]) / v["riempito"],
                g=POSTO[g0:g1 + 1], netto=netto, spesa=spesa_g, lira=lira, lordo=lordo[-1], differenza=sp, differenza_metà=sp_metà,
                differenza_intera=dx if lato > 0 else du, scarto=sc_e + sc_u, int_pag=notti[notti < 0].sum(), int_inc=notti[notti > 0].sum(),
                notizia=bool(m["sc"][x] > spese.scarto(coppia) * 2))


def coppia_intera(coppia):
    m = minuti(coppia); cambio = pd.read_parquet(TMP / "cambi.parquet")
    segni = pd.Series(m["c"], index=pd.DatetimeIndex(m["s"]).normalize()).groupby(level=0).last().reindex(GIORNI, method="ffill").bfill().to_numpy()
    out = {}
    for n in DURATE:
        c = candele(m, n)
        su, giu, ema, atr = segnali(c)
        fine = c["fine"].to_numpy().astype("datetime64[ns]")
        occupato, trade, conta = np.datetime64("1900-01-01", "ns"), [], dict(candele=len(c), segnali=0, ignorati=0, buco=0, non_scattati=0)
        giorno = (c["fine"] - pd.Timedelta(hours=n)).dt.normalize()
        conta["giorni_senza_candele"] = int(len(CAL.difference(pd.DatetimeIndex(giorno.unique()))))
        conta["candele_per_anno"] = c.groupby(giorno.dt.year.to_numpy()).size().to_dict()
        for t, lato in sorted(su + giu):
            conta["segnali"] += 1
            if fine[t] < occupato: conta["ignorati"] += 1; continue
            occupato, v, buco = ordine(m, c, t, lato, ema, atr)
            if v is None:
                conta["buco" if buco else "non_scattati"] += 1; continue
            u, sx, motivo = uscita(m, c, lato, v)
            r = conti(coppia, m, lato, v, u, sx, motivo, segni, cambio)
            r["segnale"] = fine[t]; r["candela"] = int(t); trade.append(r)
        out[n] = (trade, conta)
    with open(TMP / f"{coppia}.pkl", "wb") as f: pickle.dump(out, f)
    return coppia


if __name__ == "__main__":
    TMP.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "cambi": cambi()
    else:
        with Pool(2) as p:
            for i, c in enumerate(p.imap_unordered(coppia_intera, sys.argv[2:] or TUTTE)): pass
        print("fatte", i + 1)
