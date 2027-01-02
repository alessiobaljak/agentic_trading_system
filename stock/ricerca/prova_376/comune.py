"""Prova 376: costi, esame e registro uguali per tutte le prove rifatte (REGOLE.md, letture in AMBIGUITA.md).

Ogni prova prepara   S[livello][versione] = dict(conto=serie giornaliera del conto intero, interessi compresi; op=operazioni; spese=somma delle spese in frazione del conto)
e chiama   giudica_tutte(prova, S, spy, fissata=...)   che scrive varianti.csv, avanzamento.md e dati/p376/serie_NNN.csv.gz.
"""
from __future__ import annotations

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")

import csv
import json
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_018 import conto as C

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
MIEI = DATI / "p376"
MIEI.mkdir(parents=True, exist_ok=True)
VARIANTI, AVANZA = QUI / "varianti.csv", QUI / "avanzamento.md"

LIVELLI = ("vere", "0,01%", "0,02%", "zero")
SEC, FINRA = 0.0000206, 0.000166
SCIVOLO_STOP = 0.0001
ASTA = 0.0043                                   # dollari per azione per lato
DEBITO = 0.0675 / 360
PRESTITO = 0.03 / 365
_VERI = {"SPY": 0.00005, "QQQ": 0.00005, "IEF": 0.000054}


def lato_vero(fondo: str) -> float:
    """Lo scarto per lato di un fondo: SPY, QQQ, IEF dalle regole, IWM, TQQQ, TLT dalla misura di questa prova (il più alto fra le due ore)."""
    if fondo in _VERI:
        return _VERI[fondo]
    t = pd.read_csv(QUI / "per_fondo.csv")
    return float(t.loc[t.fondo == fondo, "costo_da_usare"].max())


def lato(fondo: str, livello: str) -> float:
    return {"vere": lato_vero, "0,01%": lambda f: 0.0001, "0,02%": lambda f: 0.0002, "zero": lambda f: 0.0}[livello](fondo)


def scivolo(livello: str) -> float:
    return 0.0 if livello == "zero" else SCIVOLO_STOP


def tassa(prezzo_vendita, livello: str):
    """SEC e FINRA in frazione del valore venduto."""
    return 0.0 * np.asarray(prezzo_vendita, float) if livello == "zero" else SEC + FINRA / np.asarray(prezzo_vendita, float)


def spy_totale() -> pd.Series:
    """SPY con i dividendi, da chiusura a chiusura (SPY.csv di Yahoo, README)."""
    d = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True).sort_index())
    return d["Adj Close"].pct_change()


def contanti(indice) -> pd.Series:
    return contanti_giornalieri(indice)


def mesi_buoni(conto: pd.Series) -> float:
    g = conto.groupby(conto.index.to_period("M"))
    m = (1 + conto).groupby(conto.index.to_period("M")).prod() - 1
    m = m[g.size() >= 10]
    return float((m > 0).mean() * 100)


def _sh(x) -> float:
    return E.sharpe(x)


def valuta(conto: pd.Series, cc: pd.Series, spy: pd.Series, sh_versioni: list | None, sh_diff: list | None, n: int) -> dict:
    """Le tre condizioni e tutti i numeri di una versione a un livello di spesa."""
    conto = conto.dropna(); cc = cc.reindex(conto.index).fillna(0.0); s = spy.reindex(conto.index)
    if s.isna().any():
        raise ValueError(f"lo SPY manca in {int(s.isna().sum())} giorni della serie")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ex = E.esame(conto, s, contanti=cc, sharpe_versioni=sh_versioni if n > 1 else None, n_versioni=n)
    g = giudizio(ex)
    m, iv, cs = ex["misure"], ex["in_vigore"], ex["confronto_spy"]
    mc, ms = E.misure(conto), E.misure(s)
    ne = min(iv["giorni_efficaci"], m["giorni"])
    d = (conto - s); md = E.misure(d)
    ne_d = min(max(3, int(round(len(d) * E.rapporto_robusto(d, E.RITARDI)))), len(d))
    p_diff = C.sharpe_corretto(md["sharpe"], ne_d, md["asimmetria"], md["curtosi"], sh_diff, n) if n > 1 else E.prob_non_fortuna(md["sharpe"], ne_d, md["asimmetria"], md["curtosi"])
    p_spy = cs["probabilita_di_battere_lo_spy"]
    sconto = ex["esame"]["sconto"]
    comp = ex["per_anno_composto"]
    return dict(giorni=m["giorni"], annuo=mc["annuo_composto"], annuo_oltre=m["annuo_composto"], discesa=mc["discesa_max"], sharpe=m["sharpe"], spy_annuo=ms["annuo_composto"],
                spy_discesa=ms["discesa_max"], spy_sharpe=cs["misure"]["sharpe"], t=iv["t_robusto"], t_tetto=m["sharpe"] * np.sqrt(ne / E.GIORNI),
                p_sconto=sconto["probabilita"] if sconto else iv["probabilita"],
                p_spy=p_spy, p_spy_tetto=E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=cs["misure"]["sharpe"]), p_diff=p_diff,
                anni_perdita=g["anni_in_perdita"], anni_prima=g["anni_prima"], anni_composti_neg=[a for a, v in comp.items() if not v > 0], per_anno=comp,
                per_anno_conto={int(a): float((1 + v).prod() - 1) for a, v in conto.groupby(conto.index.year)},
                mesi=mesi_buoni(conto), mesi_spy=mesi_buoni(s), corr_spy=float(conto.corr(s)) if conto.std() > 0 else float("nan"),
                c1=bool(mc["annuo_composto"] > ms["annuo_composto"] and mc["discesa_max"] >= ms["discesa_max"]), c2=bool(g["passa"]),
                c3=bool(p_spy >= 0.80 and p_diff >= 0.80), scritta=g["scritta"])


CAMPI = (["ora_utc", "prova", "versione", "fondo", "lettura", "fissata", "n_versioni", "giorni", "operazioni", "annuo_conto", "discesa", "sharpe_oltre", "spese_annue", "spy_annuo", "spy_discesa",
          "spy_sharpe", "t_robusto", "t_con_tetto", "prob_sconto", "prob_battere_spy", "prob_differenza", "anni_perdita_dal_2021", "anni_perdita_prima", "anni_perdita_composti",
          "mesi_buoni", "mesi_buoni_spy", "somiglianza_spy", "cond1", "cond2", "cond3"] + [f"a{a}" for a in range(2016, 2025)]
         + [f"{k}_{c}" for k in ("001", "002", "zero", "origine") for c in ("annuo", "discesa", "sharpe", "spese_annue", "cond2")] + ["note"])
_SIGLE = {"0,01%": "001", "0,02%": "002", "zero": "zero", "origine": "origine"}


def _f(x):
    return f"{x:.5f}" if isinstance(x, (float, np.floating)) else x


def giudica_tutte(prova: int, S: dict, spy: pd.Series, fissata: str, fondi: dict, n: int | None = None, lettura: str = "", note: str = "", cc: pd.Series | None = None,
                  riga_avanzamento: bool = True, leva: dict | None = None) -> dict:
    """S[livello][versione] = dict(conto, op, spese). Scrive una riga per versione e una riga di avanzamento. Rende R[livello][versione]."""
    n = n or len(S["vere"])
    R: dict = {}
    for liv, V in S.items():
        contabili = {k: v["conto"].dropna() for k, v in V.items()}
        for v in contabili.values():
            vault.controlla_serie(v, prova=376)
        cs = {k: (cc if cc is not None else contanti(x.index)) for k, x in contabili.items()}
        sh = [_sh(x - cs[k].reindex(x.index).fillna(0.0)) for k, x in contabili.items()]
        sd = [_sh(x - spy.reindex(x.index)) for x in contabili.values()]
        R[liv] = {k: valuta(x, cs[k], spy, sh, sd, n) for k, x in contabili.items()}
    nuovo = not VARIANTI.exists()
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with VARIANTI.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        for k, r in R["vere"].items():
            s0 = S["vere"][k]; anni = r["giorni"] / 252
            riga = dict(ora_utc=ora, prova=prova, versione=k, fondo=fondi.get(k, ""), lettura=lettura, fissata="si" if k == fissata else "", n_versioni=n, giorni=r["giorni"], operazioni=s0["op"],
                        annuo_conto=r["annuo"], discesa=r["discesa"], sharpe_oltre=r["sharpe"], spese_annue=s0["spese"] / anni, spy_annuo=r["spy_annuo"], spy_discesa=r["spy_discesa"],
                        spy_sharpe=r["spy_sharpe"], t_robusto=r["t"], t_con_tetto=r["t_tetto"], prob_sconto=r["p_sconto"], prob_battere_spy=r["p_spy"], prob_differenza=r["p_diff"],
                        anni_perdita_dal_2021=" ".join(map(str, r["anni_perdita"])), anni_perdita_prima=" ".join(map(str, r["anni_prima"])), anni_perdita_composti=" ".join(map(str, r["anni_composti_neg"])),
                        mesi_buoni=r["mesi"], mesi_buoni_spy=r["mesi_spy"], somiglianza_spy=r["corr_spy"], cond1="si" if r["c1"] else "no", cond2="si" if r["c2"] else "no", cond3="si" if r["c3"] else "no",
                        note=note, **{f"a{a}": v for a, v in r["per_anno_conto"].items()})
            for liv, sig in _SIGLE.items():
                if liv in R and k in R[liv]:
                    q = R[liv][k]
                    riga.update({f"{sig}_annuo": q["annuo"], f"{sig}_discesa": q["discesa"], f"{sig}_sharpe": q["sharpe"], f"{sig}_spese_annue": S[liv][k]["spese"] / anni, f"{sig}_cond2": "si" if q["c2"] else "no"})
            w.writerow({c: _f(v) for c, v in riga.items()})
    tag = f"{prova:03d}{('_' + lettura) if lettura else ''}".replace(" ", "_")
    pd.DataFrame({f"{liv}|{k}": S[liv][k]["conto"] for liv in S for k in S[liv]}).round(9).to_csv(MIEI / f"serie_{tag}.csv.gz") if len(S["vere"]) <= 40 else \
        pd.DataFrame({k: S["vere"][k]["conto"] for k in S["vere"]}).round(8).to_csv(MIEI / f"serie_{tag}.csv.gz")
    (MIEI / f"esami_{tag}.json").write_text(json.dumps(R, default=str, ensure_ascii=False), encoding="utf-8")
    if riga_avanzamento:
        r = R["vere"][fissata]
        passano = [k for k, q in R["vere"].items() if q["c2"]]
        testo = (f"| {ora[11:16]} | {prova} {lettura} | {n} | {fissata} | {r['annuo']*100:.2f}% | {r['discesa']*100:.1f}% | {r['spy_annuo']*100:.2f}% | {r['spy_discesa']*100:.1f}% | {r['t']:.2f} | {r['p_sconto']:.2f} | "
                 f"{r['p_spy']:.2f}/{r['p_diff']:.2f} | {' '.join(map(str, r['anni_perdita'])) or 'nessuno'} | {'si' if r['c1'] else 'no'} / {'si' if r['c2'] else 'no'} / {'si' if r['c3'] else 'no'} | {r['mesi']:.0f} | {len(passano)} | {note} |\n")
        scrivi_avanzamento(testo)
    return R


TESTA = ("# Prova 376: avanzamento\n\nUna riga per prova, con le spese vere, sulla versione fissata. Le altre versioni sono in `varianti.csv`.\n\n"
         "| ora | prova | versioni | fissata | guadagno l'anno del conto | discesa | SPY l'anno | discesa SPY | t robusto | probabilità con sconto | contro lo SPY | anni in perdita dal 2021 | condizioni 1 / 2 / 3 | mesi in guadagno su 100 | versioni che passano la 2 | nota |\n"
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")


def scrivi_avanzamento(testo: str) -> None:
    if not AVANZA.exists():
        AVANZA.write_text(TESTA, encoding="utf-8")
    with AVANZA.open("a", encoding="utf-8") as fh:
        fh.write(testo)


def non_si_puo(prova: int, motivo: str) -> None:
    """Una prova che non si può rifare: riga nel registro e nell'avanzamento."""
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    nuovo = not VARIANTI.exists()
    with VARIANTI.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow(dict(ora_utc=ora, prova=prova, versione="nessuna", note="non rifatta: " + motivo))
    scrivi_avanzamento(f"| {ora[11:16]} | {prova} | 0 | | | | | | | | | | | | | non rifatta: {motivo} |\n")


def stampa(R: dict, fissata: str, quante: int = 8) -> None:
    ordine = [fissata] + [k for k in sorted(R["vere"], key=lambda k: -R["vere"][k]["sharpe"]) if k != fissata]
    for k in ordine[:quante]:
        r = R["vere"][k]
        altri = " ".join(f"{liv}:{R[liv][k]['annuo']*100:.1f}%/{R[liv][k]['sharpe']:.2f}" for liv in R if liv != "vere" and k in R[liv])
        print(f"{'*' if k == fissata else ' '}{k[:44]:44s} conto {r['annuo']*100:5.1f}% dd {r['discesa']*100:4.0f}% sh {r['sharpe']:5.2f} t {r['t']:.2f} p {r['p_sconto']:.2f} spy {r['p_spy']:.2f}/{r['p_diff']:.2f} "
              f"neg {r['anni_perdita']} prima {r['anni_prima']} c {int(r['c1'])}{int(r['c2'])}{int(r['c3'])} mesi {r['mesi']:.0f} | {altri}")
    r = R["vere"][fissata]
    print(f" SPY {r['spy_annuo']*100:.1f}% dd {r['spy_discesa']*100:.0f}% sh {r['spy_sharpe']:.2f} mesi {r['mesi_spy']:.0f}; passano la 2: {[k for k, q in R['vere'].items() if q['c2']][:6]}")
