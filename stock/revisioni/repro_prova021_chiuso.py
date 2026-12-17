"""Revisione del 17 dicembre 2026: rifà la 021->039 (ASIMM K=252, tenuta 21, quota 5%, pari, costi misurati) sul 2016-2026 con il codice della
prova (sola lettura, nessun file della prova scritto) e misura: riproduzione, anni, gambe, beta, costi (stima d'origine e +0,05), segnale di ieri,
titoli attivi oggi (peso degli usciti), vicine della griglia, concentrazione, salti, simboli riusati, prestito. Scrive solo in stock/revisioni/."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca import chiuso_gruppo1 as cg  # noqa: E402

cg.attiva()   # la 21 è già aperta in aperture.json
from stock.ricerca import dati_comuni as dc  # noqa: E402
from stock.ricerca.prova_006 import prova as p6  # noqa: E402
from stock.ricerca.prova_021 import griglia as gr, motore as mo  # noqa: E402
from stock.ricerca.prova_039 import costi as cs  # noqa: E402

D = dc.DATI
FILE500 = D / "chiuso_giornalieri_universo_500.csv.gz"
NUOVE = D / "chiuso_p21_giornalieri_nuove.csv.gz"
NOME = "ASIMM|K=252|tenuta=21|quota=0.05|copertura=pari"
INI = pd.Timestamp("2025-01-02")
OUT = RADICE / "stock/revisioni/repro_prova021_chiuso_esito.json"


def sh(x):
    x = pd.Series(x).dropna()
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(252)) if len(x) > 2 and sd > 0 else float("nan")


def costruisci():
    mo.FILE_NUOVE = NUOVE
    letto = pd.read_csv

    def rileggi(percorso, *a, **k):
        if str(percorso) == str(D / "giornalieri_universo_500.csv.gz"):
            percorso = FILE500
        return letto(percorso, *a, **k)
    pd.read_csv = rileggi
    try:
        return mo.costruisci()
    finally:
        pd.read_csv = letto


def gira(p21, v, sig=None, ammessi=None, aggiunta=0.0):
    s = mo.segnale(p21, v) if sig is None else sig
    if ammessi is not None:
        vecchi = p21.base.ammessi
        p21.base.ammessi = ammessi
    try:
        cl = mo.classifica(s, p21)
        P, Ps, prima, k = mo.posizioni(cl, p21, v["quota"], v["copertura"])
        r = mo.simula(P, Ps, v["tenuta"], p21, prima, aggiunta)
    finally:
        if ammessi is not None:
            p21.base.ammessi = vecchi
    return r, P, cl, k


def per_anno(x):
    return {int(a): round(sh(g), 2) for a, g in x.groupby(x.index.year)}


def main():
    es = {}
    c = cs.tabella()[("rango 251-500", "chiusura")] * 1.5
    mo.LATI = np.array([c, c, c])
    es["costo_per_lato_usato"] = c
    griglia = {x["nome"]: x for x in gr.griglia()}
    v = griglia[NOME]
    p21 = costruisci()
    b = p21.base
    r, P, cl, k = gira(p21, v)
    x = r["netta"]
    salvata = pd.read_csv(RADICE / "stock/ricerca/prova_021/risultati/chiuso_serie_ASIMM_K252_H21_completa.csv", index_col=0, parse_dates=True).iloc[:, 0]
    es["riproduzione"] = {"scarto_max_con_salvata": float((x - salvata.reindex(x.index)).abs().max()),
                          "sharpe_chiuso_oltre_contanti": sh(x[x.index >= INI] - 0),  # tipo E: la serie e' gia' oltre i contanti
                          "sharpe_sviluppo": sh(x[x.index < INI])}
    es["sharpe_per_anno"] = per_anno(x)
    es["senza_costi_per_anno"] = per_anno(r["senza_costi"])
    es["costo_bp_giorno_per_anno"] = {int(a): round(float(g.mean() * 1e4), 2) for a, g in r["costi"].groupby(r["costi"].index.year)}
    es["ammessi_per_anno"] = {int(a): int(np.median(g)) for a, g in pd.Series(cl.n, index=b.date).groupby(b.date.year)}
    es["k_per_anno"] = {int(a): int(np.median(g)) for a, g in pd.Series(k, index=b.date).groupby(b.date.year)}
    # gambe: guadagno dei lunghi e dei corti (stesse tenute)
    S = mo.fb.tenuta(P, v["tenuta"])
    Sp = np.vstack([np.zeros((1, S.shape[1])), S[:-1]])
    dC = p21.ctx()["dC"]
    gl = pd.Series((np.clip(Sp, 0, None) * dC).sum(1), index=b.date)
    gc = pd.Series((np.clip(Sp, None, 0) * dC).sum(1), index=b.date)
    es["gambe_annuo"] = {int(a): {"lunghi": round(float(gl[gl.index.year == a].mean() * 252), 4), "corti": round(float(gc[gc.index.year == a].mean() * 252), 4)}
                         for a in sorted(set(b.date.year)) if a >= 2017}
    # beta verso lo SPY
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize()
    spy_cc = spy["Close"].pct_change().dropna()
    es["beta"] = {"chiuso": p6.regressione(x[x.index >= INI], spy_cc), "sviluppo": p6.regressione(x[x.index < INI], spy_cc)}
    # costi della stima d'origine (0,10/0,15/0,20%) e +0,05 punti
    mo.LATI = np.array([0.0010, 0.0015, 0.0020])
    r0, *_ = gira(p21, v)
    r5, *_ = gira(p21, v, aggiunta=0.0005)
    mo.LATI = np.array([c, c, c])
    es["costi_stima_origine"] = {"chiuso": sh(r0["netta"][r0["netta"].index >= INI]), "sviluppo": sh(r0["netta"][r0["netta"].index < INI]),
                                 "per_anno": per_anno(r0["netta"])}
    es["costi_stima_piu_005"] = {"chiuso": sh(r5["netta"][r5["netta"].index >= INI]), "sviluppo": sh(r5["netta"][r5["netta"].index < INI])}
    # segnale di ieri (entrata all'asta di chiusura senza usare la chiusura dello stesso giorno)
    sig = mo.segnale(p21, v)
    sig1 = np.vstack([np.full((1, sig.shape[1]), np.nan), sig[:-1]])
    r1, *_ = gira(p21, v, sig=sig1)
    es["segnale_di_ieri"] = {"chiuso": sh(r1["netta"][r1["netta"].index >= INI]), "sviluppo": sh(r1["netta"][r1["netta"].index < INI])}
    # solo titoli attivi oggi
    tit = dc.elenco_titoli().set_index("simbolo")
    att = np.array([tit["stato"].get(s_, "") == "active" for s_ in b.simboli])
    am2 = b.ammessi & att[None, :]
    ra, *_ = gira(p21, v, ammessi=am2)
    es["solo_attivi_oggi_per_anno"] = {"tutti": per_anno(x), "solo_attivi": per_anno(ra["netta"])}
    es["quota_ammessi_inattivi_per_anno"] = {int(a): round(float(1 - am2[b.date.year == a].sum() / max(1, b.ammessi[b.date.year == a].sum())), 4)
                                            for a in sorted(set(b.date.year))}
    # vicine della griglia (stesso segnale, altre tenute, quote, coperture, K)
    vic = {}
    for nome, w in griglia.items():
        if w["segnale"] != "ASIMM":
            continue
        rv, *_ = gira(p21, w)
        vic[nome] = {"sviluppo": round(sh(rv["netta"][rv["netta"].index < INI]), 3), "chiuso": round(sh(rv["netta"][rv["netta"].index >= INI]), 3)}
    es["vicine_ASIMM"] = vic
    # concentrazione nel chiuso e titoli
    xc = x[x.index >= INI]
    es["concentrazione_chiuso"] = {"somma": float(xc.sum()), "5_giorni": float(xc.nlargest(5).sum()),
                                   "3_mesi": float(xc.groupby(xc.index.to_period("M")).sum().nlargest(3).sum()),
                                   "sharpe_senza_5_migliori": sh(xc.drop(xc.nlargest(5).index))}
    m = b.date >= INI
    contrib = pd.Series((Sp[m] * dC[m]).sum(0), index=b.simboli)
    es["titoli_chiuso"] = {"migliori_10": contrib.nlargest(10).round(4).to_dict(), "peggiori_10": contrib.nsmallest(10).round(4).to_dict(),
                           "quota_10_migliori": float(contrib.nlargest(10).sum() / contrib.sum())}
    # salti e simboli: rendimenti di un giorno oltre 50% nei titoli tenuti nel chiuso
    Cf = b.Cf
    Cfp = np.vstack([np.full((1, Cf.shape[1]), np.nan), Cf[:-1]])
    rend = Cf / Cfp - 1
    tenuti = (Sp != 0) & m[:, None]
    jj = np.argwhere(tenuti & (np.abs(np.nan_to_num(rend)) > 0.5))
    es["salti_oltre_50pct_tenuti_chiuso"] = [(str(b.date[i].date()), str(b.simboli[j]), "lungo" if Sp[i, j] > 0 else "corto", round(float(rend[i, j]), 3))
                                             for i, j in jj[:40]]
    # corti: elenco di oggi (prestito) e nomi
    corti = (Sp < 0) & m[:, None]
    nomi_c = b.simboli[np.flatnonzero(corti.any(0))]
    es["corti_chiuso"] = {"titoli": len(nomi_c), "quota_facile_prestito_oggi": float(np.mean([str(tit["facile_prestito"].get(s_, "")) == "True" for s_ in nomi_c])),
                          "quota_vendibile_oggi": float(np.mean([str(tit["vendibile_scoperto"].get(s_, "")) == "True" for s_ in nomi_c]))}
    # esposizione
    es["esposizione_media_chiuso"] = float(r["esposizione"][r["esposizione"].index >= INI].mean())
    OUT.write_text(json.dumps(es, indent=1, default=str), encoding="utf-8")
    print(json.dumps({kk: es[kk] for kk in ("riproduzione", "sharpe_per_anno", "beta")}, default=str)[:2500])


if __name__ == "__main__":
    main()
