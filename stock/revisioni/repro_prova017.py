"""Revisione della prova 17 (backtest-auditor, 12 dicembre 2026): conti rifatti da zero, senza importare prova.py.
Legge solo le barre già scaricate in stock/ricerca/dati/ (periodo di sviluppo); non scarica e non apre il periodo chiuso.
Lanciare dalla radice: python3 -I stock/revisioni/repro_prova017.py  -> stampa poche righe, scrive repro_prova017_esito.json"""
import glob, json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]
DATI = R / "stock/ricerca/dati"
P17 = R / "stock/ricerca/prova_017"
NY = "America/New_York"
OUT = {}


def minuti(s):
    fs = sorted(glob.glob(str(DATI / f"alpaca_{s}_1Min_*_all.csv.gz")))
    d = pd.concat([pd.read_csv(f, index_col=0) for f in fs])
    d.index = pd.to_datetime(d.index, utc=True).tz_convert(NY)
    d = d[~d.index.duplicated()].sort_index()
    assert d.index.max().tz_localize(None) < pd.Timestamp("2025-01-01"), "periodo chiuso nei dati"
    return d


def giornalieri(s):
    d = pd.read_csv(DATI / f"alpaca_{s}_1Day_2016-01-01_2024-12-31_all.csv.gz", index_col=0)
    d.index = pd.to_datetime(d.index, utc=True).tz_convert(NY).tz_localize(None).normalize()
    return d[d.index <= "2024-12-31"]


ev = pd.read_csv(P17 / "riunioni_fed_2016_2024.csv", parse_dates=["giorno_annuncio"])
eventi = list(ev.loc[ev.tipo == "programmata", "giorno_annuncio"])
spyd, qqqd = giornalieri("SPY"), giornalieri("QQQ")
gb = spyd.index
OUT["dati"] = {"riunioni": len(eventi), "per_anno": pd.Series([e.year for e in eventi]).value_counts().sort_index().to_dict(),
               "giorni_spy": len(spyd), "giorni_qqq": len(qqqd), "stessi_giorni": bool(spyd.index.equals(qqqd.index)),
               "eventi_non_in_borsa": [str(e.date()) for e in eventi if e not in gb],
               "giorni_settimana": pd.Series([e.day_name() for e in eventi]).value_counts().to_dict()}

M = {s: minuti(s) for s in ("SPY", "QQQ")}


def prezzo(m, giorno, hhmm, campo, tol=5, dopo=True):
    t = pd.Timestamp(f"{giorno.date()} {hhmm}", tz=NY)
    x = m[(m.index >= t) & (m.index <= t + pd.Timedelta(minutes=tol))] if dopo else m[(m.index <= t) & (m.index >= t - pd.Timedelta(minutes=tol))]
    if not len(x):
        return None, None
    r = x.iloc[0] if dopo else x.iloc[-1]
    return float(r[campo]), r.name


def finestra(s, D, e_ora="14:00", u_ora="13:59", e_giorno=-1):
    i = gb.get_loc(D); P = gb[i + e_giorno]
    pe, te = prezzo(M[s], P, e_ora, "Open", dopo=True)
    pu, tu = prezzo(M[s], D, u_ora, "Close", dopo=False)
    if pe is None or pu is None:
        return None
    return {"P": P, "D": D, "lordo": pu / pe - 1, "cal": (D - P).days, "te": te, "tu": tu}


def netto(f, peso, leva):
    return peso * f["lordo"] - 0.0002 * 2 * peso - (0.05 * (peso - 1) * f["cal"] / 365 if leva else 0)


def t_ev(x):
    x = np.asarray(x, float); return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))


# 1) etichetta delle barre: dove sta il salto delle 14:00 nei giorni dell'annuncio contro gli altri giorni
def salto(s, giorni, hh):
    out = []
    for g in giorni:
        m = M[s]; x = m[m.index.normalize().tz_localize(None) == g]
        t = pd.Timestamp(f"{g.date()} {hh}", tz=NY)
        if t in x.index:
            b = x.loc[t]; out.append((abs(b["Close"] / b["Open"] - 1), b["Volume"]))
    a = np.array(out)
    return {"abs_rend_medio_%": round(float(a[:, 0].mean() * 100), 4), "volume_mediano": float(np.median(a[:, 1])), "n": len(a)}


ann = [e for e in eventi]
vigilie = [gb[gb.get_loc(e) - 1] for e in eventi]
OUT["etichetta_barre"] = {s: {hh: {"annuncio": salto(s, ann, hh), "giorno_prima": salto(s, vigilie, hh)} for hh in ("13:58", "13:59", "14:00", "14:01")}
                          for s in ("SPY", "QQQ")}

# 2) le tre varianti rifatte
VAR = {"v1": ("SPY", "14:00"), "v2": ("SPY", "15:59"), "v3": ("QQQ", "14:00")}
F = {}
for v, (s, eo) in VAR.items():
    F[v] = pd.DataFrame([f for f in (finestra(s, D, eo) for D in eventi) if f]).set_index("D")
ris = pd.read_csv(P17 / "risultati/finestre_v3.csv", index_col=0, parse_dates=True)
OUT["v3_confronto_finestre"] = {"n_mie": len(F["v3"]), "n_prova": len(ris),
                                "max_diff_lordo": float((F["v3"]["lordo"].values - ris["lordo"].values).__abs__().max())}
for v in VAR:
    for peso, leva in ((2, True), (1, False)):
        n = netto(F[v], peso, leva)
        OUT[f"{v}_peso{peso}"] = {"media_%": round(n.mean() * 100, 4), "positive": round(float((n > 0).mean()), 3), "t": round(t_ev(n), 3),
                                  "anni": {int(a): round(float(x.mean() * 100), 3) for a, x in n.groupby(n.index.year)},
                                  "somma_per_anno_%": {int(a): round(float(x.sum() * 100), 3) for a, x in n.groupby(n.index.year)}}

v3 = netto(F["v3"], 1, False); v3l = netto(F["v3"], 2, True)
# 3) concentrazione e senza le migliori
s = v3.sort_values(ascending=False)
OUT["v3_concentrazione"] = {"somma_%": round(v3.sum() * 100, 3), "quota_5_migliori": round(float(s.iloc[:5].sum() / v3.sum()), 3),
                            "t_senza_5_migliori": round(t_ev(s.iloc[5:]), 3), "t_senza_migliore": round(t_ev(s.iloc[1:]), 3),
                            "5_migliori": [(str(d.date()), round(x * 100, 3)) for d, x in s.iloc[:5].items()],
                            "5_peggiori": [(str(d.date()), round(x * 100, 3)) for d, x in s.iloc[-5:].items()],
                            "mediana_%": round(float(v3.median() * 100), 4)}
# t con scarto robusto «HC» come nel codice e senza costi
OUT["v3_t_lordo_senza_costi"] = round(t_ev(F["v3"]["lordo"]), 3)

# 4) sensibilità: ore di entrata e di uscita spostate (la finestra di 24 ore del -20% .. +20% circa)
sens = {}
for eo in ("09:45", "11:00", "12:30", "13:00", "13:30", "14:00", "14:30", "15:00", "15:30"):
    for uo in ("13:00", "13:30", "13:55", "13:59"):
        f = [finestra("QQQ", D, eo, uo) for D in eventi]; f = pd.DataFrame([x for x in f if x]).set_index("D")
        n = netto(f, 1, False)
        an = n.groupby(n.index.year).mean()
        sens[f"{eo}->{uo}"] = {"n": len(n), "media_%": round(n.mean() * 100, 3), "t": round(t_ev(n), 2), "anni_neg": [int(a) for a in an.index[an <= 0]]}
OUT["v3_sensibilita"] = sens

# 5) controllo con finestre finte: stessa finestra (14:00 -> 13:59 del giorno dopo) su tutte le coppie di giorni di borsa senza annuncio
bars = M["QQQ"]
# solo i giorni che il cache contiene (6 giorni prima di ogni annuncio): sono i «giorni vicini», non a caso
gg = sorted(set(bars.index.normalize().tz_localize(None)) & set(gb))
fin = []
evset = set(eventi)
for j in range(1, len(gg)):
    D = gg[j]
    if D in evset or gg[j - 1] != gb[gb.get_loc(D) - 1] or D.weekday() >= 5:
        continue
    if gb[gb.get_loc(D) - 1] in evset:
        continue
    f = finestra("QQQ", D)
    if f:
        fin.append(f["lordo"])
fin = np.array(fin)
OUT["placebo_giorni_vicini_qqq"] = {"n": len(fin), "media_lorda_%": round(float(fin.mean() * 100), 4), "t": round(float(fin.mean() / (fin.std(ddof=1) / math.sqrt(len(fin)))), 2)}
# QQQ chiusura su chiusura, media per giorno nei giorni di borsa 2016-2024
rq = qqqd["Close"].pct_change().dropna()
OUT["qqq_medio_giorno_%"] = round(float(rq.mean() * 100), 4)
OUT["qqq_sharpe_252"] = round(float(rq.mean() / rq.std() * math.sqrt(252)), 3)
# serie giornaliera come la prova e Sharpe
serie = pd.Series(0.0, index=spyd["Close"].pct_change().dropna().index); serie.loc[v3.index] = v3.values
OUT["v3_peso1_serie"] = {"sharpe_252": round(float(serie.mean() / serie.std() * math.sqrt(252)), 3),
                         "giorni": len(serie), "annuo_somma_%": round(float(serie.mean() * 252 * 100), 3)}
OUT["v3_peso2_discesa_su_riunioni"] = round(float(((1 + v3l).cumprod() / (1 + v3l).cumprod().cummax() - 1).min()), 4)
OUT["v3_peggiore_peso2_%"] = round(float(v3l.min() * 100), 3)

Path(__file__).with_name("repro_prova017_esito.json").write_text(json.dumps(OUT, indent=1, default=str, ensure_ascii=False))
for k in ("dati", "v3_confronto_finestre", "v3_peso1", "v3_peso2", "v3_concentrazione", "placebo_giorni_vicini_qqq"):
    print(k, json.dumps(OUT[k], default=str)[:400])
