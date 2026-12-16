"""Prova 60, periodo chiuso (APERTURA.md): solo 60-V1 e 60-V5, stesse funzioni di prova.py (importate, non modificate).
Cambia solo la fine dei dati: file p6c_* (Yahoo e FRED, scaricati il 16/12/2026), tagliati all'11/12/2026. Lancio: python3 -m stock.ricerca.prova_060.chiuso
Criteri (APERTURA.md): 1 rendimento netto > 0; 2 Sharpe oltre i contanti >= meta' del 2016-2024; 3 discesa <= 1,5 x quella del 2016-2024;
4 Sharpe oltre i contanti piu' alto di quello dello SPY negli stessi giorni.
Lo Sharpe oltre i contanti usa prova_001/esame.py con contanti=...; la discesa si misura sul rendimento netto vero (equity che parte da 1),
uguale per 2016-2024 e per il periodo chiuso; la discesa della serie oltre i contanti si scrive accanto."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from stock.ricerca import contanti as CT
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_060 import prova as P

PROVA = 60
VARIANTI = (1, 5)
ULTIMO = pd.Timestamp("2026-12-11")
INIZIO_CHIUSO = pd.Timestamp("2025-01-02")
FINE_SVILUPPO = vault.FINE_SVILUPPO
RIS = P.RIS


def _tasso(s: str) -> pd.Series:
    d = pd.read_csv(DATI / f"p6c_fred_{s}.csv", index_col=0, parse_dates=True)[s]
    return d[d.index <= ULTIMO]


def carica_nuovo() -> dict:
    assert vault.aperta(PROVA), "apertura non segnata"
    spy = pd.read_csv(DATI / "p6c_yahoo_SPY.csv", index_col=0, parse_dates=True).sort_index()
    spy = spy[spy.index <= ULTIMO].rename(columns={"Adj Close": "AdjClose"})
    spy["AdjOpen"] = spy["Open"] * spy["AdjClose"] / spy["Close"]
    return {"SPY": spy, "DFF": _tasso("DFF"), "DTB3": _tasso("DTB3")}


def contanti_nuovi(idx) -> pd.Series:
    """contanti.contanti_giornalieri (stessa funzione, non modificata) con i tassi DTB3 fino all'11/12/2026 al posto del file fermo al 2024."""
    s = _tasso("DTB3").dropna()
    orig = CT._leggi
    CT._leggi = lambda: s
    try:
        return CT.contanti_giornalieri(idx)
    finally:
        CT._leggi = orig


def discesa(x: pd.Series) -> dict:
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())])
    pic = np.maximum.accumulate(eq)
    dd = eq / pic - 1
    k = int(dd.argmin())
    giorni = list(x.index)
    ip = int(np.argmax(eq[:k + 1]))
    return {"discesa": float(dd.min()), "data_fondo": str(giorni[k - 1].date()) if k > 0 else None,
            "data_picco": str(giorni[ip - 1].date()) if ip > 0 else "inizio periodo"}


def comp(x: pd.Series) -> float:
    return float((1 + x).prod() - 1)


def misura(x: pd.Series, spy: pd.Series, cont: pd.Series) -> dict:
    ex = E.esame(x, spy, contanti=cont)
    m = {"giorni": int(len(x)), "inizio": str(x.index[0].date()), "fine": str(x.index[-1].date()),
         "rend_totale": comp(x), "rend_totale_spy": comp(spy), "sharpe_oltre_contanti": ex["misure"]["sharpe"],
         "sharpe_spy_oltre_contanti": ex["confronto_spy"]["misure"]["sharpe"], "discesa_oltre_contanti_esame": ex["misure"]["discesa_max"],
         "sharpe_senza_contanti": E.sharpe(x), "annuo_composto": ex["misure"]["annuo_composto"]}
    m.update(discesa(x))
    m["discesa_spy"] = discesa(spy)
    m["per_anno"] = {int(a): comp(z) for a, z in x.groupby(x.index.year)}
    m["per_anno_spy"] = {int(a): comp(z) for a, z in spy.groupby(spy.index.year)}
    ap = x[(x.index.year == 2025) & (x.index.month == 4)]
    m["aprile_2025"] = comp(ap) if len(ap) else None
    m["aprile_2025_spy"] = comp(spy.reindex(ap.index)) if len(ap) else None
    return m


def main() -> None:
    from stock.ricerca.contanti import contanti_giornalieri
    RIS.mkdir(exist_ok=True)
    vecchio = P.carica()                      # dati ufficiali del 2016-2024 (come nella prova)
    nuovo = carica_nuovo()
    out = {"prova": PROVA, "ultimo_giorno_dati": str(ULTIMO.date()), "varianti": {}}
    for v in VARIANTI:
        ds = P.conto(P.VARIANTI[v], vecchio["SPY"], vecchio["DFF"], vecchio["DTB3"])
        ds = ds[ds.index <= FINE_SVILUPPO]
        cs = contanti_nuovi(ds.index)
        assert float((cs - contanti_giornalieri(ds.index)).abs().max()) < 1e-12   # stesso numero della funzione ufficiale sul 2016-2024
        ms = misura(ds["netto"], ds["spy"], cs)
        dn = P.conto(P.VARIANTI[v], nuovo["SPY"], nuovo["DFF"], nuovo["DTB3"])
        com = ds.index.intersection(dn[dn.index <= FINE_SVILUPPO].index)
        scarto = float((ds["netto"].reindex(com) - dn["netto"].reindex(com)).abs().max())
        dc = dn.loc[INIZIO_CHIUSO:]
        vault.controlla_serie(dc, prova=PROVA)
        cc = contanti_nuovi(dc.index)
        mc = misura(dc["netto"], dc["spy"], cc)
        mc["quota_media"] = float(dc["E"].mean()); mc["giorni_oltre_1"] = int((dc["E"] > 1).sum())
        mc["rotazione_annua"] = float(dc["dE"].abs().sum() / (len(dc) / 252))
        mc["quota_in_aprile_2025"] = {str(k.date()): float(q) for k, q in dc["E"].loc["2025-03-28":"2025-04-30"].items()}
        cr = {
            "1 rendimento netto positivo": (mc["rend_totale"] > 0, mc["rend_totale"]),
            "2 Sharpe oltre i contanti >= meta' del 2016-2024": (mc["sharpe_oltre_contanti"] >= ms["sharpe_oltre_contanti"] / 2, (mc["sharpe_oltre_contanti"], ms["sharpe_oltre_contanti"] / 2)),
            "3 discesa <= 1,5 x quella del 2016-2024": (abs(mc["discesa"]) <= 1.5 * abs(ms["discesa"]), (mc["discesa"], 1.5 * ms["discesa"])),
            "4 Sharpe oltre i contanti piu' alto dello SPY": (mc["sharpe_oltre_contanti"] > mc["sharpe_spy_oltre_contanti"], (mc["sharpe_oltre_contanti"], mc["sharpe_spy_oltre_contanti"])),
        }
        out["varianti"][P.VARIANTI[v]["nome"]] = {"sviluppo": ms, "chiuso": mc, "scarto_max_dati_nuovi_su_2016_2024": scarto,
                                                  "criteri": {k: [bool(a), b] for k, (a, b) in cr.items()}, "passa": bool(all(a for a, _ in cr.values()))}
        pd.DataFrame({"netto": dc["netto"], "quota": dc["E"], "spy": dc["spy"], "contanti": cc}).to_csv(RIS / f"chiuso_V{v}.csv")
    (RIS / "chiuso_risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    righe = [{"variante": n, "criterio": k, "vero": a, "numeri": json.dumps(b)} for n, r in out["varianti"].items() for k, (a, b) in r["criteri"].items()]
    pd.DataFrame(righe).to_csv(RIS / "chiuso_criteri.csv", index=False)
    for n, r in out["varianti"].items():
        c, s = r["chiuso"], r["sviluppo"]
        print(f"{n}: {c['inizio']}..{c['fine']} gg {c['giorni']} tot {c['rend_totale']*100:.1f}% (SPY {c['rend_totale_spy']*100:.1f}%) Sharpe {c['sharpe_oltre_contanti']:.2f} "
              f"(SPY {c['sharpe_spy_oltre_contanti']:.2f}; sviluppo {s['sharpe_oltre_contanti']:.2f}) dd {c['discesa']*100:.1f}% ({c['data_picco']}->{c['data_fondo']}; sviluppo {s['discesa']*100:.1f}%) "
              f"-> {'PASSA' if r['passa'] else 'NO'} {[int(a) for a, _ in r['criteri'].values()]} scarto dati {r['scarto_max_dati_nuovi_su_2016_2024']:.1e}")


if __name__ == "__main__":
    main()
