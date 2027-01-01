"""Controllo a mano di tre ordini scelti a caso (seme 37): conti rifatti dai file grezzi, poi confronto col motore."""
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_037 import motore as M

grezzi = {}
def grezzo(v):
    if v not in grezzi:
        d = pd.concat([pd.read_parquet(f) for f in sorted((M.QUI.parent / "dati" / "minuti").glob(M.coppia(v) + "_*.parquet")) if 2015 <= int(f.stem[-4:]) <= 2024])
        grezzi[v] = d[~d.index.duplicated()].sort_index()
    return grezzi[v]

tas = pd.read_csv(M.QUI.parent / "tassi.csv", index_col=0, parse_dates=True)
sto = pd.read_csv(M.TMP / "tassi_storia.csv", index_col=0, parse_dates=True)
tutti = pd.concat([sto[sto.index < tas.index[0]][tas.columns], tas]) / 100
def tasso(v, g):      # noto il giorno prima
    return float(tutti[v][tutti.index <= g - pd.Timedelta(days=1)].iloc[-1])
cal = M.calendario_lungo()
def alle16(v, g):
    t = (g + pd.Timedelta(hours=16)).tz_localize(M.NY).tz_convert("UTC").tz_localize(None)
    d = grezzo(v); x = d[d.index < t].iloc[-1]
    p = float(x["c"]) * (1 + spese.differenza(M.coppia(v), [t])[0] / 2)
    return p if M.diretta(v) else 1 / p

def a_mano(fine_mese, prima):
    giorni = cal[(cal >= prima) & (cal <= fine_mese)]
    ordine = sorted(M.VALUTE, key=lambda v: (-round(tasso(v, fine_mese), 8), v))
    lista_prima = sorted(M.VALUTE, key=lambda v: (-round(tasso(v, prima), 8), v))
    fd, fi = 1.0, 1.0
    prezzi = {v: [alle16(v, g) for g in giorni] for v in M.VALUTE}
    for k in range(1, len(giorni)):
        n = (giorni[k] - giorni[k - 1]).days
        rend = {v: prezzi[v][k] / prezzi[v][k - 1] - 1 + (tasso(v, giorni[k]) - tasso("USD", giorni[k])) * n / 360 for v in M.VALUTE}
        fd *= 1 + sum(rend.values()) / 15
        fi *= 1 + 0.1 * sum(rend[v] for v in lista_prima[:5]) - 0.1 * sum(rend[v] for v in lista_prima[-5:])
    li = {v: (0.1 if v in ordine[:5] else -0.1 if v in ordine[-5:] else 0.0) for v in M.VALUTE}
    return np.sign(fd - 1), np.sign(fi - 1), li

P = M.prepara(M.VALUTE, minuti=False)
sg = M.segnali(P, M.VALUTE, "A"); bers = M.bersagli(sg, M.VALUTE)
D = sorted(bers)
rng = np.random.default_rng(37)
scelti, versi = [], set()
while len(scelti) < 3:
    k = int(rng.integers(1, len(D) - 1)); v = M.VALUTE[int(rng.integers(15))]
    w = bers[D[k]][v]
    if abs(w) < 1e-9: continue
    compra_coppia = (w > 0) == M.diretta(v)
    if len(scelti) == 1 and compra_coppia == scelti[0][3]: continue
    if len(scelti) == 2 and M.diretta(v) in {M.diretta(s[1]) for s in scelti} and len({M.diretta(s[1]) for s in scelti}) == 1 and M.diretta(v) == M.diretta(scelti[0][1]): continue
    scelti.append((k, v, w, compra_coppia))

for k, v, w, compra in scelti:
    fine, prima = D[k], D[k - 1]
    md, mi, li = a_mano(fine, prima)
    peso = 2 * (md / 15 + mi * li[v])
    entrata = cal[cal.get_loc(fine) + 1]
    t = (entrata + pd.Timedelta(hours=3, minutes=10)).tz_localize(M.NY).tz_convert("UTC").tz_localize(None)
    d = grezzo(v); x = d[d.index >= t].iloc[0]; te, pe = x.name, float(x["o"])
    fine_g = (entrata + pd.Timedelta(hours=17)).tz_localize(M.NY).tz_convert("UTC").tz_localize(None)
    p17 = float(d[d.index < fine_g]["c"].iloc[-1]); p0 = float(d[d.index < fine_g - pd.Timedelta(days=(entrata - fine).days)]["c"].iloc[-1])
    c = M.coppia(v); k3 = M.forte(te, M.momenti_forti())
    diff, sc = float(spese.differenza(c, [te])[0]), spese.scarto(c)
    E = 10000.0
    V = peso * E
    u = V / pe if M.diretta(v) else -V
    noz = abs(u) * (pe if M.diretta(v) else 1.0)
    costo_d = k3 * diff * noz if u > 0 else 0.0
    costo_s = k3 * sc * noz
    prezzo = u * (p17 - pe) * (1.0 if M.diretta(v) else 1 / p0)
    nn = 3 if entrata.dayofweek == (3 if c in spese.GIOVEDI else 2) else 1
    lato = 1 if u > 0 else -1
    marg = max(0.02 if x_ in ("CZK", "HUF", "ZAR", "MXN", "PLN") else 0.0075 for x_ in (c[:3], c[3:]))
    i_mano = (lato * (tasso(c[:3], entrata) - tasso(c[3:], entrata)) - marg) / 360 * nn
    i_comune = float(spese.notte(c, [entrata], lato)[0])
    valore = abs(u) * (p17 if M.diretta(v) else 1.0)
    G, O, _ = M.simula(P, M.VALUTE, {fine: bers[fine]}, da=entrata, fino=entrata)
    r = G.iloc[0]
    ord_ = O[O["coppia"] == c].iloc[0]
    print(f"--- decisione {fine.date()} {c} ({'compra' if compra else 'vende'} la coppia); peso a mano {peso:+.5f} motore {bers[fine][v]:+.5f}")
    print(f"  entrata UTC {te} (NY {te.tz_localize('UTC').tz_convert(M.NY).strftime('%H:%M %z')}) motore {ord_['ora_utc']}; prezzo {pe:.5f} motore {P['pe'].at[entrata, v]:.5f}; 17:00 {p17:.5f} motore {P['p17'].at[entrata, v]:.5f}")
    print(f"  differenza {diff*1e4:.3f} punti base, scarto {sc*1e4:.2f}, per {k3:.0f}; costo differenza {-costo_d/E:.8f} motore {r['vd_'+v]:.8f}; scarto {-costo_s/E:.8f} motore {r['vs_'+v]:.8f}")
    print(f"  prezzo {prezzo/E:+.8f} motore {r['vp_'+v]:+.8f}")
    print(f"  notte {nn}: tassi {c[:3]} {tasso(c[:3], entrata):.4f} {c[3:]} {tasso(c[3:], entrata):.4f} margine {marg}; a mano {i_mano*valore/E:+.8f} comune {i_comune*valore/E:+.8f} motore {r['vi_'+v]+r['vo_'+v]:+.8f}")
