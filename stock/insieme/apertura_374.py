"""Prova 374, apertura del 2025-2026 (REGOLE_374.md sezione 8 e nota; aperture.json voce 374). Solo la versione A.
Motore di calcolo_374.py e posizioni.py senza modifiche: cambiano la data di fine e i file (quelli prolungati della 224, ricerca/dati/p224/).
    python3 -m stock.insieme.apertura_374 parita uguali|estesi | posizioni | calcolo"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.insieme import apertura_224 as AP
from stock.insieme import calcolo_224 as K
from stock.insieme import calcolo_374 as C
from stock.insieme import posizioni as P

RIS = C.RIS
USCITA = RIS / "apertura"
VECCHIA, FINE_DATI, FINE, INIZIO = AP.VECCHIA, AP.FINE_DATI, AP.FINE, AP.INIZIO_CHIUSO
DATI = AP.DATI
QUATTRO = C.QUATTRO


def carica(fine):
    AP.attacca(fine)
    C.FINE = fine
    return C.carica()


def taglia(D, ultimo, primo):
    n = int(D["cal"].searchsorted(ultimo, side="right"))
    out = dict(D)
    out["cal"] = D["cal"][:n]
    for k in ("gap", "c", "rn", "ri", "prezzo"):
        out[k] = D[k][:n]
    out["H"] = {k: (a[:n], b[:n]) for k, (a, b) in D["H"].items()}
    return C.periodo(out, primo, ultimo)


def parita(fine):
    D = taglia(carica(fine), VECCHIA, C.INIZIO)
    salvata = AP._read_csv(RIS / "serie.csv.gz", index_col=0, parse_dates=True)
    sole = AP._read_csv(RIS / "serie_sole.csv.gz", index_col=0, parse_dates=True)
    nuove = {"A": (C.conto(D, C.VERSIONI["A"]), salvata["A"]), "SPY": (D["spy"], salvata["SPY"])}
    nuove.update({k: (C.sola(D, k), sole[k]) for k in QUATTRO})
    for nome, (x, o) in nuove.items():
        dif = (x.reindex(o.index) - o).abs()
        sopra = dif[dif > 1e-9]
        print(f"fine {fine.date()} {nome}: giorni {len(o)}, mancanti {int(x.reindex(o.index).isna().sum())}, scarto massimo {dif.max():.2e} il {dif.idxmax().date()}, sopra 1e-9: {len(sopra)}"
              + (f" (dal {sopra.index[0].date()} al {sopra.index[-1].date()})" if len(sopra) else "")
              + f", annuo {K.annuo(x):.5f} contro {K.annuo(o):.5f}, discesa {K.discesa(x):.5f} contro {K.discesa(o):.5f}")
    if fine > VECCHIA:
        vault.FINE_SVILUPPO = VECCHIA
        H0 = P.posizioni()[2]
        for k in QUATTRO:
            n = len(D["cal"])
            d = sum(np.abs(D["H"][k][j] - H0[k][j][C.ST].to_numpy(float)[:n]).sum(1) for j in (0, 1))
            j = np.flatnonzero(d > 1e-9)
            if len(j):
                print(f"  posizioni diverse {k}: {len(j)} giorni, dal {D['cal'][j[0]].date()} al {D['cal'][j[-1]].date()}")


def posizioni():
    """Le quattro da sole sul 2025-2026 contro le serie salvate dalle loro prove (formule di calcolo_224.parita)."""
    D = taglia(carica(FINE_DATI), FINE, C.INIZIO)

    def f(p, col):
        d = AP._read_csv(P.RIC / p, index_col=0, parse_dates=True)
        x = d[col].astype(float).dropna()
        return x[(x.index >= INIZIO) & (x.index <= FINE)]

    g = "risultati/chiuso_2025_2026_giornaliero.csv"
    serie = {"20": f("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),
             "35": f("prova_035/" + g, "netto"), "88": f("prova_088/" + g, "netto"), "VIX": f("prova_034/" + g, "netto")}
    serie["88"] = serie["88"] + pd.Series(D["c"], index=D["cal"]).reindex(serie["88"].index)    # la 88 è salvata oltre i contanti
    P.serie = lambda: serie
    USCITA.mkdir(parents=True, exist_ok=True)
    K.RIS, K.UNDICI = USCITA, QUATTRO
    K.parita(D)


def ore_vere(D):
    """SPY e QQQ: apertura -> prezzo delle 9:35, chiusura -> prezzo delle 15:50 (12:50 nelle mezze giornate), dalle barre al minuto di Alpaca in casa. IEF: non in casa."""
    D = dict(D)
    D["rn"], D["ri"] = D["rn"].copy(), D["ri"].copy()
    info = {}
    for j, s in ((0, "SPY"), (1, "QQQ")):
        righe = {}
        for f in sorted(DATI.glob(f"alpaca_{s}_1Min_202[56]-??-01_202?-??-??_all.csv.gz")):
            d = AP._read_csv(f, index_col=0)
            d.columns = [c.lower() for c in d.columns]
            t = pd.to_datetime(d.index.astype(str).str[:19])
            d = pd.DataFrame({"o": d["open"].to_numpy(), "c": d["close"].to_numpy()}, index=t)
            for g, x in d.groupby(d.index.normalize()):
                x = x.between_time("09:30", "15:59")
                mezza = x.index.max().hour < 14 if len(x) else False
                x = x.between_time("09:30", "12:59" if mezza else "15:59")
                a, b = x.between_time("09:35", "15:59"), x.between_time("12:50" if mezza else "15:50", "15:59")
                if len(a) and len(b):
                    righe[g] = (a.o.iloc[0] / x.o.iloc[0], b.o.iloc[0] / x.c.iloc[-1])
        r = pd.DataFrame.from_dict(righe, orient="index", columns=["o", "c"])
        giorni = D["cal"][D["cal"] >= INIZIO]
        giorni = giorni[giorni <= FINE]
        info[s] = {"giorni": len(giorni), "senza_minuti": int(len(giorni.difference(r.index))), "scarto_medio_9_35_pb": float((r.o - 1).mean() * 1e4), "scarto_medio_15_50_pb": float((r.c - 1).mean() * 1e4)}
        r = r.reindex(D["cal"]).fillna(1.0)
        o, c = r.o.to_numpy(), r.c.to_numpy()
        prima = np.r_[1.0, c[:-1]]
        D["rn"][:, j] = (1 + D["rn"][:, j]) * o / prima - 1
        D["ri"][:, j] = (1 + D["ri"][:, j]) * c / o - 1
    return D, info


def misure(x, c):
    m = AP.mis_periodo(x, c)
    mm = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
    m |= {"mesi_in_guadagno": float((mm > 0).mean()), "mesi": int(len(mm)), "mese_peggiore": float(mm.min()),
          "anni_oltre_interessi": K.per_anno((1 + x) / (1 + c) - 1), "anni_media_oltre_interessi": {int(a): float(z.mean() * 252) for a, z in (x - c).groupby(x.index.year)}}
    return m


def calcolo():
    if (USCITA / "serie.csv.gz").exists():
        sys.exit("il 2025-2026 è già stato calcolato: una volta sola")
    tutto = carica(FINE_DATI)
    D = taglia(tutto, FINE, INIZIO)
    c = D["cc"]
    A = C.VERSIONI["A"]
    X, INFO = {}, {}
    X["A"], INFO["A"] = C.conto(D, A, dettagli=True)
    X["SPY"] = D["spy"]
    V, INFO["ore_vere"] = ore_vere(D)
    X["A_ore_vere"] = C.conto(V, A)
    X["A_spese_doppie"] = C.conto(D, A, doppie=True)
    X["A_ritardo"] = C.conto(D, A, ritardo=True)
    for k in QUATTRO:
        X[k] = C.sola(D, k)
    v224 = AP._read_csv(K.RIS / "apertura" / "serie.csv.gz", index_col=0, parse_dates=True)
    assert v224.index.equals(X["A"].index) and np.allclose(v224["SPY"], X["SPY"], atol=1e-9)
    X["224"] = v224["A"]
    # fino all'11/12/2026: la 88 non compra in dicembre (il mese non è finito: nei dati tagliati sembrerebbe finito)
    L = taglia(tutto, FINE_DATI, INIZIO)
    da = L["cal"] >= pd.Timestamp("2026-12-01")
    wn, wd = (w.copy() for w in L["H"]["88"])
    wn[da], wd[da] = 0.0, 0.0
    L["H"] = dict(L["H"], **{"88": (wn, wd)})
    lungo = {"A": C.conto(L, A), "SPY": L["spy"]}
    # peso della finestra di Natale 2024 nel 2025 (la 20 resta comprata fino ai primi giorni di gennaio)
    N = dict(D)
    wn, wd = (w.copy() for w in D["H"]["20"])
    i0 = D["i0"]
    j = i0
    while j < len(wn) and wn[j].sum() > 0:
        wn[j], wd[j] = 0.0, 0.0
        j += 1
    N["H"] = dict(D["H"], **{"20": (wn, wd)})
    senza_natale = C.conto(N, A)
    r = {"inizio": str(D["idx"][0].date()), "fine": str(D["idx"][-1].date()), "giorni": len(D["idx"]), "mis": {k: misure(x, c) for k, x in X.items()}, "info": INFO,
         "fino_11_12": {k: misure(x, L["cc"]) for k, x in lungo.items()},
         "natale": {"sedute_2025": j - i0, "ultima": str(D["cal"][j - 1].date()) if j > i0 else None, "A_senza": misure(senza_natale, c)}}
    a, s = r["mis"]["A"], r["mis"]["SPY"]
    r["condizioni"] = {"nessun_anno_in_perdita": bool(all(v > 0 for v in a["anni"].values())), "piu_dello_spy": bool(a["annuo"] > s["annuo"]),
                       "discesa_non_peggiore": bool(a["discesa"] >= s["discesa"])}
    r["passa"] = all(r["condizioni"].values())
    vault.FINE_SVILUPPO = VECCHIA
    tab = pd.DataFrame(X)
    vault.controlla_serie(tab, prova=374)
    USCITA.mkdir(parents=True, exist_ok=True)
    tab.to_csv(USCITA / "serie.csv.gz", index_label="data")
    (USCITA / "apertura.json").write_text(json.dumps(r, indent=1, default=float), encoding="utf-8")
    righe = [("A apertura 2025-2026", a, s), ("A apertura, ore vere 9:35 e 15:50", r["mis"]["A_ore_vere"], s), ("A apertura, spese doppie", r["mis"]["A_spese_doppie"], s),
             ("A apertura, un giorno di ritardo", r["mis"]["A_ritardo"], s), ("A apertura, fino all'11/12/2026", r["fino_11_12"]["A"], r["fino_11_12"]["SPY"])]
    with open(C.QUI / "varianti_374.csv", "a") as out:
        for n, m, sp in righe:
            rossi = " ".join(str(y) for y, v in m["anni"].items() if v <= 0)
            esito = ("passa" if r["passa"] else "non passa") if n == "A apertura 2025-2026" else "informazione"
            out.write(f"\"{n}\",{m['annuo']:.4f},{m['discesa']:.4f},{m['sharpe']:.3f},{sp['annuo']:.4f},{sp['discesa']:.4f},{m['mesi_in_guadagno']:.3f},,,,,,,{rossi},\"{esito}\"\n")
    print(r["inizio"], r["fine"], r["giorni"], r["condizioni"], "passa", r["passa"])
    for k, m in r["mis"].items():
        print(f"{k}: annuo {m['annuo']:.4f} tot {m['totale']:.4f} dd {m['discesa']:.4f} ({m['discesa_da']}/{m['discesa_a']}) sh {m['sharpe']:.3f} mesi {m['mesi_in_guadagno']:.3f} $ {m['dollari_finali']:.0f} "
              + " ".join(f"{y}:{z:.4f}" for y, z in m["anni"].items()) + " oltre " + " ".join(f"{z:.4f}" for z in m["anni_oltre_interessi"].values())
              + " media " + " ".join(f"{z:.4f}" for z in m["anni_media_oltre_interessi"].values()))
    print("fino 11/12", {k: (round(m["annuo"], 4), round(m["discesa"], 4), {y: round(z, 4) for y, z in m["anni"].items()}) for k, m in r["fino_11_12"].items()})
    n = r["natale"]
    print("natale", n["sedute_2025"], n["ultima"], n["A_senza"]["annuo"], n["A_senza"]["anni"])
    print("info", {k: round(v, 3) for k, v in INFO["A"].items()}, INFO["ore_vere"])
    mensile = (1 + tab[["A", "SPY"]]).groupby([tab.index.year, tab.index.month]).prod() - 1
    print((mensile * 100).round(1).T.to_string())


if __name__ == "__main__":
    cosa = sys.argv[1]
    if cosa == "parita":
        parita(VECCHIA if sys.argv[2] == "uguali" else FINE_DATI)
    else:
        {"posizioni": posizioni, "calcolo": calcolo}[cosa]()
