"""Revisione 028/029: orologio dei prezzi 2000-2024 nelle settimane fra i due cambi d'ora (quelle che orologio_bce.py non guarda) e negli eventi che pesano di più. Solo minuti di scarto, nessun prezzo."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from forex.ricerca.orologio_bce import ufficiali
from forex.revisioni.repro.p028_conti import R, T, COPPIE, grezzi, mio, utc
b = ufficiali(); ny = b.index.tz_localize("America/New_York") + pd.Timedelta(hours=12); fr = (b.index + pd.Timedelta(hours=12)).tz_localize("Europe/Berlin")
diff = np.array([(a.utcoffset().total_seconds() - c.utcoffset().total_seconds()) / 3600 for a, c in zip(fr, (b.index + pd.Timedelta(hours=12)).tz_localize("America/New_York"))]); misti = pd.Series(diff != 6, index=b.index)
PASSI = list(range(-180, 181, 5)); righe = {}; ris = []
P = {c: grezzi(c) for c in COPPIE}
def err(c, giorni, k):
    u = (b[c[3:]] / b[c[:3]]).reindex(giorni); t = (giorni + pd.Timedelta(hours=14, minutes=15)).tz_localize("Europe/Berlin").tz_convert("UTC").tz_localize(None) + pd.Timedelta(minutes=k)
    p = P[c]["c"].reindex(t, method="ffill", tolerance=pd.Timedelta(minutes=5)).to_numpy(float); return np.abs(p / u.to_numpy() - 1)
for nome, sel in (("settimane fra i due cambi d'ora", misti), ("tutti gli altri giorni", ~misti)):
    for anni, lab in (((2000, 2006), "2000-2006"), ((2007, 2012), "2007-2012"), ((2013, 2018), "2013-2018"), ((2019, 2024), "2019-2024")):
        g = b.index[sel & (b.index.year >= anni[0]) & (b.index.year <= anni[1])]
        m = [np.nanmedian(np.concatenate([err(c, g, k) for c in COPPIE])) * 1e4 for k in PASSI]
        print(f"{nome}, {lab}: {len(g)} giorni, spostamento migliore {PASSI[int(np.argmin(m))]} minuti (scarto {min(m):.1f}; un'ora prima {m[PASSI.index(-60)]:.1f}, un'ora dopo {m[PASSI.index(60)]:.1f})")
# per anno nelle settimane miste, tutte le coppie insieme
for a in range(2001, 2013):      # nel 2000 i prezzi cominciano dopo il cambio d'ora
    g = b.index[misti & (b.index.year == a)]
    if not len(g): continue
    m = [np.nanmedian(np.concatenate([err(c, g, k) for c in COPPIE])) * 1e4 for k in PASSI]; righe[a] = (len(g), PASSI[int(np.nanargmin(m))], round(np.nanmin(m), 1))
print("per anno, solo settimane miste (giorni, minuti, scarto):", righe)
# minuto più ampio fra le 12 e le 16 nei giorni di decisione delle settimane miste e nei cinque migliori/peggiori
amp = {}
for d in mio[(mio >= "2000-05-30")]:
    o = []
    for c in COPPIE:
        v = P[c].loc[utc(d, 12):utc(d, 16)]
        if len(v) > 60: w = (v.h - v.l) / v.c; o.append((w.idxmax().tz_localize("UTC").tz_convert("America/New_York").strftime("%H:%M")))
    amp[d] = o
mm = [d for d in amp if bool(misti.get(d, False))]
print("decisioni nelle settimane miste:", len(mm));
for d in sorted(set(mm) | {pd.Timestamp(x) for x in ("2008-12-16", "2011-08-09", "2009-04-29", "2011-09-21", "2008-09-16", "2011-12-13")}):
    if d.year <= 2012: print("  ", d.date(), "minuto più ampio per coppia:", amp[d])
