"""Domande 5 e 6: gli ordini di SPY e QQQ alle 9:35 e alle 15:50 (le frazioni di quota non si possono mandare alle aste) invece che all'apertura e alla chiusura, 2025-2026.
Barre da un minuto gia' in casa (nessuno scarico). Un file alla volta.   python3 -W ignore orari_veri.py"""
import glob
import re
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np
import pandas as pd
import conto_mio as M

MEZZE = {"2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}


def minuti(s):
    R = []
    for f in sorted(glob.glob(str(M.DATI / f"alpaca_{s}_1Min_202[4-6]-*_all.csv.gz"))):
        m = re.search(r"_1Min_(\d{4}-\d\d-01)_(\d{4}-\d\d-\d\d)_all", f)
        if not m or not re.search(r"-(01|04|07|10)-01$", m[1]) or m[2] not in ("2025-01-01", "2025-04-01", "2025-07-01", "2025-10-01", "2026-01-01", "2026-04-01", "2026-07-01", "2026-10-01", "2026-12-12"):
            continue
        if m[1] == "2024-10-01" and m[2] != "2025-01-01":
            continue
        d = pd.read_csv(f)
        t = pd.to_datetime(d.iloc[:, 0].astype(str).str[:19])
        col = {c.lower(): c for c in d.columns}
        d = pd.DataFrame({"g": t.dt.strftime("%Y-%m-%d"), "m": t.dt.strftime("%H:%M"), "o": d[col["open"]], "c": d[col["close"]]})
        for g, x in d.groupby("g"):
            x = x.set_index("m")
            fine, prima = ("12:59", "12:50") if g in MEZZE else ("15:59", "15:50")
            a = x.loc["09:30":fine]
            b, e = a.loc[prima:], a.loc["09:35":]
            if len(b) and len(e):
                R.append((pd.Timestamp(g), a.o.iloc[0], e.o.iloc[0], b.o.iloc[0], a.c.iloc[-1]))
    t = pd.DataFrame(R, columns=["g", "ap", "p935", "p1550", "ch"]).drop_duplicates("g").set_index("g").sort_index()
    return t


D = M.dati(); P, info = M.posizioni(D); cal = D["cal"]
T = {s: minuti(s) for s in ("SPY", "QQQ")}
C = cal[(cal >= M.INI) & (cal <= M.FIN)]
sp = T["SPY"].reindex(C)
print("giorni con le barre:", {s: int(T[s].reindex(C)["ap"].notna().sum()) for s in T}, "di", len(C))
for s in T:
    t = T[s].reindex(C); raw = D["px"][s].reindex(C)
    print(f"{s}: 9:35 contro l'apertura, media {((t.p935 / t.ap - 1).mean())*1e4:+.1f} centesimi di punto, dispersione {(t.p935 / t.ap - 1).std()*1e4:.0f}; 15:50 contro la chiusura media {((t.p1550 / t.ch - 1).mean())*1e4:+.1f}, "
          f"dispersione {(t.p1550 / t.ch - 1).std()*1e4:.0f}; rendimento apertura-chiusura delle barre contro Yahoo, scarto medio assoluto {((t.ch / t.ap) - (raw['close'] / raw['open'])).abs().mean()*1e4:.1f}")


def rifai(nome, q, con_ap, con_ch, tetto=M.TETTO):
    W = M.unisci(P, q); m = M.moltiplicatore(D, W)
    g = []
    x, det = M.conto(D, W, m, giornale=g, tetto=tetto)
    x = x.copy()
    eff = pd.Series(0.0, index=x.index)
    for giorno, quando, s, d, ob, E in g:
        if s not in T or giorno not in T[s].index or quando == "ingresso":
            continue
        t = T[s].loc[giorno]
        if quando == "apertura" and con_ap:
            eff[giorno] += d * (t.ch / t.p935 - t.ch / t.ap) / E         # comprato (o venduto) al prezzo delle 9:35 invece dell'apertura
        if quando == "chiusura" and con_ch:
            eff[giorno] += d * (t.ch / t.p1550 - 1) / E
    M.riga(nome, x + eff, D["c"])
    return x + eff


for k, q in (("A", M.Q_A), ("U", M.Q_U)):
    rifai(f"{k} aperture e chiusure (la prova)", q, False, False)
    rifai(f"{k} 9:35 invece dell'apertura", q, True, False)
    rifai(f"{k} 15:50 invece della chiusura", q, False, True)
    rifai(f"{k} tutti e due", q, True, True)
M.riga("SPY tenuto", M.spy_tenuto(D), D["c"])
