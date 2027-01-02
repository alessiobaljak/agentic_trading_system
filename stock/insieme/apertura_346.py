"""Prova 346, apertura del 2025-2026 (REGOLE_346.md sezione 8 e note della sessione; aperture.json voce 346). Versione A, con i confronti che il criterio chiede.
Codice di calcolo_346.py senza modifiche: cambiano la data di fine, i file (ricerca/dati/p224/) e la tavola della notte (quella del periodo chiuso della 176, p176x/tavola_completo).
    python3 -m stock.insieme.apertura_346 parita uguali | parita singole | calcolo"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.insieme import apertura_224 as AP
from stock.insieme import calcolo_224 as K224
from stock.insieme import calcolo_346 as S
from stock.insieme import posizioni as P
from stock.ricerca.prova_176.conto_vero import conto as conto_vero

RIS = S.RIS
USCITA = RIS / "apertura"
VECCHIA, FINE_DATI, FINE, INIZIO = AP.VECCHIA, AP.FINE_DATI, AP.FINE, AP.INIZIO_CHIUSO
CHIUSA = S.Q.DATI / "p176x" / "tavola_completo.parquet"


def carica():
    AP.attacca(FINE_DATI)
    return S.dati()


def notte_chiusa():
    S.TAV["sviluppo"] = CHIUSA          # stesso codice della notte, altra tavola
    S.tavola.cache_clear()
    S.notte.cache_clear()


def taglia(D, ultimo, primo):
    out = AP.taglia_D(D, ultimo, primo)
    n = len(out["cal"])
    out["P"] = {k: (a[:n], b[:n]) for k, (a, b) in D["P"].items()}
    return out


def riga_p(nome, x, y):
    r = S.riga_parita(nome, x, y)
    r["scarto_giorno_massimo"] = float((x - y).dropna().abs().max())
    return r


def parita_uguali():
    """2018-2024 con i file prolungati e la tavola di sviluppo, contro risultati_346/serie.csv.gz."""
    D = carica()
    vault.FINE_SVILUPPO = VECCHIA
    D = taglia(D, VECCHIA, S.INIZIO)
    salvata = AP._read_csv(RIS / "serie.csv.gz", index_col=0, parse_dates=True)
    for nome in ("A", "U vera", "U teorica", "conto224", "vix", "feste", "notte"):
        x = S.serie(D, nome)
        o = salvata[nome]
        d = (x.reindex(o.index) - o).abs()
        s = d[d > 1e-9]
        print(f"{nome}: giorni {len(o)}, mancanti {int(x.reindex(o.index).isna().sum())}, scarto massimo {d.max():.2e}, giorni sopra 1e-9: {len(s)}"
              + (f" (dal {s.index[0].date()} al {s.index[-1].date()})" if len(s) else "") + f", annuo {S.C.annuo(x):.5f} contro {S.C.annuo(o):.5f}")


def parita_singole():
    D0 = carica()
    D = taglia(D0, FINE, INIZIO)
    salvata = AP._read_csv(K224.RIS / "apertura" / "serie.csv.gz", index_col=0, parse_dates=True)
    out = [riga_p("conto224 (motore 346) contro apertura 224", S.motore(D, *D["P"]["conto224"]), salvata["A"]),
           riga_p("vix (motore 346) contro apertura 224", S.motore(D, *D["P"]["vix"]), salvata["VIX_sola"])]
    s = AP._read_csv(S.Q.QUI.parent / "prova_176" / "risultati" / "serie_conto_finale.csv.gz", header=0, names=["periodo", "versione", "data", "r"])
    s = s[(s.periodo == "chiuso") & (s.versione == "10 mila $, leva 1, +0 pb per lato")]
    y = pd.Series(s.r.to_numpy(float), index=pd.to_datetime(s.data))
    Z = S.prudente(pd.read_parquet(CHIUSA))
    x, _ = conto_vero(Z, 1e4, 1, 25)
    x.index = pd.to_datetime(x.index)
    out.append(riga_p("notte contro serie salvata della 176", x, y))
    # feste (leva 1) e vix contro le serie delle loro prove, formule di calcolo_224.parita
    def f(p, col):
        d = AP._read_csv(P.RIC / p, index_col=0, parse_dates=True)
        z = d[col].astype(float).dropna()
        return z[(z.index >= INIZIO) & (z.index <= FINE)]

    serie = {"20": f("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"), "VIX": f("prova_034/risultati/chiuso_2025_2026_giornaliero.csv", "netto")}
    P.serie = lambda: serie
    USCITA.mkdir(parents=True, exist_ok=True)
    K224.RIS, K224.UNDICI = USCITA, ["20", "VIX"]
    K224.parita(taglia(D0, FINE, S.INIZIO))
    t = pd.DataFrame(out)
    t["ok"] = (t.correlazione >= 0.998) & (t.scarto_punti.abs() <= 0.5)
    t.to_csv(USCITA / "parita_pezzi.csv", index=False)
    print(t.round(5).to_string(index=False))
    print("notte: prima notte", Z.g.min(), "ultima", Z.g.max())


def misure(x, c):
    m = AP.mis_periodo(x, c)
    mm = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
    m |= {"mesi_in_guadagno": float((mm > 0).mean()), "mesi": int(len(mm)), "mese_peggiore": float(mm.min()),
          "anni_oltre_composto": K224.per_anno((1 + x) / (1 + c) - 1), "anni_oltre_media": {int(a): float(z.mean() * 252) for a, z in (x - c).groupby(x.index.year)}}
    return m


def calcolo():
    if (USCITA / "serie.csv.gz").exists():
        sys.exit("il 2025-2026 è già stato calcolato: una volta sola")
    tutto = carica()
    notte_chiusa()
    D = taglia(tutto, FINE, INIZIO)
    c = D["cc"]
    nomi = ["A", "U vera", "U teorica", "conto224", "vix", "feste", "notte"]
    X, INFO = {}, {}
    for n in nomi:
        X[n], INFO[n] = S.serie(D, n, dettagli=True)
    for n in ("A", "U vera", "U teorica", "notte"):
        X[f"{n} +1pb"] = S.serie(D, n, extra=1e-4)
    X["SPY"] = D["spy"]
    # fino all'11/12: la 88 e la gamba di fine mese della 153 non comprano IEF in dicembre (nei dati tagliati il mese sembra finito l'11)
    d2 = dict(tutto, H=dict(tutto["H"]))
    da = tutto["cal"] >= pd.Timestamp("2026-12-01")
    for k in ("88", "153"):
        wn, wd = (w.copy() for w in d2["H"][k])
        wn[da, 2], wd[da, 2] = 0.0, 0.0
        d2["H"][k] = (wn, wd)
    wn, wd = K224.unisci(d2, K224.q_A())
    m = K224.moltiplicatore(d2, wn, wd)
    d2["P"] = dict(tutto["P"], conto224=(S.tetta(wn * m[:, None], K224.TETTO), S.tetta(wd * m[:, None], K224.TETTO)))
    L = taglia(d2, FINE_DATI, INIZIO)
    lungo = {"A": S.serie(L, "A"), "A +1pb": S.serie(L, "A", extra=1e-4), "U vera": S.serie(L, "U vera"), "SPY": L["spy"]}
    assert np.allclose(lungo["A"].loc[:FINE].iloc[:-1], X["A"].iloc[:-1], atol=1e-9)
    r = {"inizio": str(D["idx"][0].date()), "fine": str(D["idx"][-1].date()), "giorni": len(D["idx"]), "mis": {k: misure(x, c) for k, x in X.items()}, "info": INFO,
         "fino_11_12": {k: misure(x, L["cc"]) for k, x in lungo.items()}}
    nt = S.notte(1.0)
    nt = nt[(nt.index >= pd.Timestamp("2024-12-31")) & (nt.index < D["cal"][-1])]
    r["notte_A"] = {"notti": int(len(nt)), "prima": str(nt.index[0].date()), "comprato": float(nt.lungo.mean()), "venduto": float(nt.corto.mean()), "commissione_punti": float(nt["com"].mean() * 252 * 100)}
    dev = json.loads((RIS / "lettura.json").read_text())["righe"]["A"]["sharpe"]

    def condizioni(k):
        a, s, u = r["mis"][k], r["mis"]["SPY"], r["mis"]["U vera" + k[1:]]
        return {"1_spy": bool(a["annuo"] > s["annuo"] and a["discesa"] >= s["discesa"]), "2_parti_uguali_vere": bool(a["annuo"] > u["annuo"]),
                "3_due_anni_oltre_interessi": bool(all(v > 0 for v in a["anni_oltre_media"].values()) and all(v > 0 for v in a["anni_oltre_composto"].values())),
                "4_sharpe": bool(a["sharpe"] >= dev / 2), "soglia_sharpe": dev / 2}

    r["condizioni"], r["condizioni_un_centesimo"] = condizioni("A"), condizioni("A +1pb")
    r["passa"] = all(v for k, v in r["condizioni"].items() if k != "soglia_sharpe")
    vault.FINE_SVILUPPO = VECCHIA
    tab = pd.DataFrame(X)
    vault.controlla_serie(tab, prova=346)
    USCITA.mkdir(parents=True, exist_ok=True)
    tab.to_csv(USCITA / "serie.csv.gz", index_label="data")
    (USCITA / "apertura.json").write_text(json.dumps(r, indent=1, default=float), encoding="utf-8")
    with open(S.QUI / "varianti_346.csv", "a") as out:
        for k, et, m, sp in (("A", "no", r["mis"]["A"], r["mis"]["SPY"]), ("A", "0,01% per lato", r["mis"]["A +1pb"], r["mis"]["SPY"]),
                             ("A fino all'11/12/2026", "no", r["fino_11_12"]["A"], r["fino_11_12"]["SPY"]), ("A fino all'11/12/2026", "0,01% per lato", r["fino_11_12"]["A +1pb"], r["fino_11_12"]["SPY"])):
            rossi = " ".join(str(y) for y, v in m["anni_oltre_composto"].items() if v <= 0)
            esito = ("passa" if r["passa"] else "non passa") if (k, et) == ("A", "no") else "informazione"
            out.write(f"\"{k} apertura 2025-2026\",\"{et}\",{m['annuo']:.4f},{m['discesa']:.4f},{m['sharpe']:.3f},{100 * m['mesi_in_guadagno']:.1f},{sp['annuo']:.4f},{sp['discesa']:.4f},,,,,,,,,,,{rossi},\"{esito}\"\n")
    print(r["inizio"], r["fine"], r["giorni"], r["condizioni"], "passa", r["passa"])
    print("un centesimo", r["condizioni_un_centesimo"])
    for blocco in ("mis", "fino_11_12"):
        print(blocco)
        for k, m in r[blocco].items():
            print(f"{k}: annuo {m['annuo']:.4f} dd {m['discesa']:.4f} ({m['discesa_da']}/{m['discesa_a']}) sh {m['sharpe']:.2f} mesi {m['mesi_in_guadagno']:.3f} peggio {m['mese_peggiore']:.3f} $ {m['dollari_finali']:.0f} "
                  + " ".join(f"{y}:{z:.4f}" for y, z in m["anni"].items()) + " oltre " + " ".join(f"{z:.4f}" for z in m["anni_oltre_composto"].values()))
    print("notte", r["notte_A"])
    print("info A", {k: round(v, 3) for k, v in INFO["A"].items()})


if __name__ == "__main__":
    cosa = sys.argv[1]
    if cosa == "calcolo":
        calcolo()
    else:
        {"uguali": parita_uguali, "singole": parita_singole}[sys.argv[2]]()
