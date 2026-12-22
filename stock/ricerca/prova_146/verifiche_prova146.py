"""Prova 146: controlli sui conti e, in fondo, diagnosi fatte DOPO aver visto i numeri (non sono varianti, non cambiano esame né criterio).
Lancio: python3 -W ignore -m stock.ricerca.prova_146.verifiche_prova146"""
import sys

sys.dont_write_bytecode = True
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_146 import prova as P

d, mancanti = P.carica()
c = contanti_giornalieri(d.index)
fine_m, primo = P.calendario_mese(d.index)
sg = P.segnali(d)
ok = []


def controllo(nome, cond):
    ok.append(bool(cond))
    print(("OK  " if cond else "NO  ") + nome)


# 1. segnale soglia rifatto in altro modo: valori in denaro dei due fondi, un δ alla volta
rs, ri = d.spy_c.pct_change().fillna(0).to_numpy(), d.ief_c.pct_change().fillna(0).to_numpy()
tot = np.zeros(len(d))
for k in range(26):
    a, b = 60.0, 40.0
    for t in range(1, len(d)):
        a *= 1 + rs[t]
        b *= 1 + ri[t]
        dev = a / (a + b) - 0.6
        tot[t] += dev
        if abs(dev) >= k / 1000 - 1e-12:
            a, b = 0.6 * (a + b), 0.4 * (a + b)
controllo("S(t) uguale con il calcolo in denaro", np.allclose(tot / 26, sg.S.to_numpy(), atol=1e-12))

# 2. un mese a mano (marzo 2020): calendario e posizioni
m = sg.loc["2020-02-20":"2020-04-02"]
giorni = d.loc["2020-03-01":"2020-03-31"].index
controllo("marzo 2020: negli ultimi 5 giorni = -segno(C del giorno)",
          np.array_equal(sg.calendario.loc[giorni[-5:]], -np.sign(sg.C.loc[giorni[-5:]])) and sg.calendario.loc[giorni[1:-5]].eq(0).all())
primo_apr = d.loc["2020-04-01":].index[0]
controllo("1 aprile 2020 = segno di C del quart'ultimo giorno di marzo (%s)" % giorni[-4].date(),
          sg.calendario.loc[primo_apr] == np.sign(sg.C.loc[giorni[-4]]) and sg.calendario_1545.loc[primo_apr] == np.sign(sg.C.loc[giorni[-4]]))
controllo("C azzerato dopo l'ultimo giorno del mese", np.isclose(sg.C.loc[primo_apr], (lambda a, b: a / (a + b) - 0.6)(
    0.6 * d.spy_c.loc[primo_apr] / d.spy_c.loc[giorni[-1]], 0.4 * d.ief_c.loc[primo_apr] / d.ief_c.loc[giorni[-1]])))

# 3. nessuno sguardo avanti
uguali = True
for g in ["2016-03-15", "2018-12-24", "2020-03-09", "2022-06-30", "2024-11-29"]:
    n = d.index.get_loc(pd.Timestamp(g)) + 1
    s2 = P.segnali(d.iloc[:n], fine_m[:n], primo[:n])
    uguali &= np.allclose(s2.to_numpy(), sg.iloc[:n].to_numpy(), atol=1e-12)
controllo("segnali uguali tagliando la storia in 5 date", uguali)
uguali = True
for g in ["2016-03-31", "2020-03-09", "2020-03-26", "2022-06-30"]:
    t = d.index.get_loc(pd.Timestamp(g))
    d2 = d.copy()
    d2.iloc[t, d2.columns.get_loc("spy_c")] *= 1.07
    d2.iloc[t, d2.columns.get_loc("ief_c")] *= 0.96
    s2 = P.segnali(d2, fine_m, primo)
    uguali &= np.allclose(s2[["w_1545", "w5_1545"]].iloc[t], sg[["w_1545", "w5_1545"]].iloc[t], atol=1e-12)
controllo("il segnale delle 15:45 non usa la chiusura dello stesso giorno", uguali)

# 4. conto rifatto in forma vettoriale (senza costi): V1, V2, V3, V5, V6
i0 = d.index.get_loc(pd.Timestamp("2016-01-04"))
gc = np.r_[1, np.diff(d.index.values).astype("timedelta64[D]").astype(int)]
for v in ["V1", "V2", "V3", "V5", "V6"]:
    qs, qi = P.pesi(v, sg, "_1545")
    r = P.simula(d, qs, qi, c.to_numpy(), i0, len(d) - 1, costi=False)
    s0, q0 = qs[i0:-1], qi[i0:-1]
    lun = np.maximum(s0, 0) + np.maximum(q0, 0)
    cor = -np.minimum(s0, 0) - np.minimum(q0, 0)
    x = (s0 * rs[i0 + 1:] + q0 * ri[i0 + 1:] + np.maximum(1 - lun, 0) * c.to_numpy()[i0 + 1:]
         - np.maximum(lun - 1, 0) * 0.0675 * gc[i0 + 1:] / 360 - cor * 0.03 * gc[i0 + 1:] / 360)
    controllo(v + ": conto uguale al calcolo vettoriale senza costi", np.allclose(x, r.x.to_numpy(), atol=1e-12))
    controllo(v + ": lunghi + corti mai oltre 2 nel voluto, nessuna chiusura forzata",
              (np.abs(qs) + np.abs(qi)).max() <= 2 + 1e-12 and r.forzata.sum() == 0)

# 5. costi: un giorno a mano (V3, costo del ribilancio dal giorno prima)
qs, qi = P.pesi("V3", sg, "_1545")
r = P.simula(d, qs, qi, c.to_numpy(), i0, len(d) - 1)
det = pd.read_csv(P.RIS / "dettaglio_V3.csv", index_col=0, parse_dates=True)
controllo("V3 salvato = V3 rifatto", np.allclose(det.x, r.x, atol=1e-7))
t = i0 + 100
vs, vi = qs[t - 1] * (1 + rs[t]), qi[t - 1] * (1 + ri[t])
E1 = 1 + qs[t - 1] * rs[t] + qi[t - 1] * ri[t] + max(1 - max(qs[t - 1], 0) - max(qi[t - 1], 0), 0) * c.iloc[t] \
    - (-min(qs[t - 1], 0) - min(qi[t - 1], 0)) * 0.03 * gc[t] / 360
ds, di = qs[t] * E1 - vs, qi[t] * E1 - vi
k = abs(ds) * 0.0002 + abs(di) * 0.0005 + (max(-ds, 0) + max(-di, 0)) * 20.6e-6
controllo("V3: costo di un giorno a mano (%.6f contro %.6f)" % (k, r.costo.loc[d.index[t]]), np.isclose(k, r.costo.loc[d.index[t]], rtol=2e-3))

# 6. periodo chiuso e V6
for f in sorted(P.RIS.glob("*.csv")) + sorted(P.DATI.glob("*.csv")):
    t_ = pd.read_csv(f)
    col = [k for k in t_.columns if k.lower() in ("data", "date")]
    if col and pd.to_datetime(t_[col[0]]).max() > vault.FINE_SVILUPPO:
        controllo("date oltre il 2024 in " + f.name, False)
controllo("nessuna data dal 2025 nei file salvati", all(ok))
controllo("V6 = w di V1 di 63 giorni prima", np.allclose(P.pesi("V6", sg, "_1545")[0][63:], P.pesi("V1", sg, "_1545")[0][:-63]))
print("controlli:", sum(ok), "su", len(ok))

# ------------------------------------------------------------------ DIAGNOSI dopo i numeri (non sono varianti)
print("\nDIAGNOSI (fatte dopo aver visto i risultati)")
j = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
for nome, via in (("tutto", j.index == j.index), ("senza marzo 2020", ~((j.index.year == 2020) & (j.index.month == 3))),
                  ("senza febbraio-aprile 2020", ~((j.index.year == 2020) & j.index.month.isin([2, 3, 4]))),
                  ("senza tutto il 2020", j.index.year != 2020)):
    k = j[via]
    print("%-28s V1 %5.2f%% SPY %5.2f%% diff %+.2f | V3 %5.2f%% contanti %.2f%%" % (
        nome, 100 * P.annuo(k.V1), 100 * P.annuo(k.SPY), 100 * (P.annuo(k.V1) - P.annuo(k.SPY)), 100 * P.annuo(k.V3), 100 * P.annuo(k.contanti)))
diff = (j.V1 - j.SPY)
print("10 giorni migliori di V1 contro SPY: somma %.1f punti; somma di tutta la differenza in 9 anni %.1f punti"
      % (100 * diff.nlargest(10).sum(), 100 * diff.sum()))
# replica come nello studio: coppia w(t) x (SPY - IEF)(t+1), segnale e ordine alla chiusura di t, senza costi (non eseguibile)
spread = pd.Series(rs - ri, index=d.index)
y = (sg.w.shift(1) * spread).iloc[1:]
for a, b in (("2003", "2023-03-17"), ("2003", "2015"), ("2016", "2024")):
    z = y.loc[a:b]
    print("replica senza costi %s..%s: media annua %.2f%%, volatilità %.2f%%, rapporto %.2f"
          % (a, b, 100 * z.mean() * 252, 100 * z.std() * np.sqrt(252), z.mean() / z.std() * np.sqrt(252)))
for nome, col in (("soglia", "soglia"), ("calendario", "calendario")):
    z = (sg[col].clip(-1, 1).shift(1) * spread).loc["2016":]
    print("replica senza costi, solo %s 2016-2024: media %.2f%%, rapporto %.2f" % (nome, 100 * z.mean() * 252, z.mean() / z.std() * np.sqrt(252)))
if "--registra" in sys.argv:
    P.registra("diagnosi_dopo_i_numeri", {"v": "V1 per sotto-periodi e replica senza costi"},
               note="fatta dopo aver visto i risultati; non è una variante; vedi RISULTATI.md")
