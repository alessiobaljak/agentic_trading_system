"""I tre controlli sui dati delle regole, prima di ogni rendimento. Scrive controlli.csv (solo conteggi)."""
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import dati
from forex.ricerca.prova_075 import segnali as sg

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_075")
lunedi = pd.DatetimeIndex(sg.VENERDI + pd.Timedelta(days=3))
righe, posizioni = [], 0
for c in sg.TUTTE:
    e = sg.carica(c)
    s = sg.settimane(e)
    valide = s["valida"].reindex(sg.VENERDI).fillna(False).astype(bool)
    prezzo = e["p"].reindex(lunedi).notna()
    d = sg.decisioni_A(e)
    n = int((d != 0).sum())
    if c in sg.GRUPPO:
        posizioni += n
    righe.append({"coppia": c, "gruppo": c in sg.GRUPPO, "settimane_valide_pct": 100 * valide.mean(), "lunedi_con_prezzo_pct": 100 * prezzo.mean(), "posizioni_settimana": n})
r = pd.DataFrame(righe)
r.to_csv(QUI / "controlli.csv", index=False, float_format="%.3f")
g = r[r["gruppo"]]
print("settimane", len(sg.VENERDI))
print("controllo 1a: minimo settimane valide %.2f (soglia 98), peggiore %s" % (g["settimane_valide_pct"].min(), g.loc[g["settimane_valide_pct"].idxmin(), "coppia"]))
print("controllo 1b: minimo lunedi con prezzo %.2f (soglia 95), media %.2f" % (g["lunedi_con_prezzo_pct"].min(), g["lunedi_con_prezzo_pct"].mean()))
print("controllo 2: posizioni-settimana", posizioni, "(fra 6350 e 6700)")
print("altre 20: minimo valide %.2f, minimo lunedi %.2f" % (r[~r.gruppo].settimane_valide_pct.min(), r[~r.gruppo].lunedi_con_prezzo_pct.min()))

# controllo 3: una coppia e una settimana, S rifatto a mano dai minuti
rng = np.random.default_rng(75)
c = sg.GRUPPO[rng.integers(len(sg.GRUPPO))]
d = sg.decisioni_A(sg.carica(c))
ven = d[d != 0].index[rng.integers(int((d != 0).sum()))]
m = dati.minuti(c, [ven.year - 1, ven.year] if ven.month == 1 else [ven.year])
inizio = (ven - pd.Timedelta(days=5) + pd.Timedelta(hours=17)).tz_localize("America/New_York")
fine = (ven + pd.Timedelta(hours=17)).tz_localize("America/New_York")
ny = m.index.tz_localize("UTC").tz_convert("America/New_York")
m = m[(ny >= inizio) & (ny < fine)]
blocchi = {}
for t, p in zip(m.index, m["c"]):
    k = t.floor("5min")
    h = k.tz_localize("UTC").tz_convert("America/New_York").hour
    if h not in (16, 17):
        blocchi[k] = p
su = giu = 0.0
n = 0
chiavi = sorted(blocchi)
for a, b in zip(chiavi, chiavi[1:]):
    if (b - a).total_seconds() == 300:
        x = np.log(blocchi[b] / blocchi[a])
        n += 1
        su += x * x if x > 0 else 0
        giu += x * x if x < 0 else 0
S = (su - giu) / (su + giu)
s = sg.settimane(sg.carica(c))
vietati = sum(1 for k in chiavi if k.tz_localize("UTC").tz_convert("America/New_York").hour in (16, 17))
riga = sg.carica(c).loc[ven + pd.Timedelta(days=3)]
entra = pd.Timestamp(int(riga["ora"])).tz_localize("UTC")
prima = s.loc[s["valida"] & (s.index < ven), "S"].abs().tail(52)
print(f"controllo 3: {c} settimana {ven.date()}: S a mano {S:.6f} contro {s.at[ven, 'S']:.6f}, rendimenti {n} contro {int(s.at[ven, 'n'])}")
print(f"  blocchi fra 16 e 18: {vietati}; |S| {abs(S):.4f} mediana 52 precedenti {prima.median():.4f} ({len(prima)}); lato {int(d[ven])}")
print(f"  fine settimana del segnale {fine.tz_convert('UTC')}; entrata {entra} (Londra {entra.tz_convert('Europe/London')})")
