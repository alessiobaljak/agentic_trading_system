"""Prova 61, periodo chiuso (APERTURA.md): solo 61-V1 (252 giorni) e 61-V2 (126 giorni), stesse funzioni di prova.py (importate, non modificate).
Cambia solo la fine dei dati: file p6c_* (Yahoo e FRED, scaricati il 16/12/2026), tagliati all'11/12/2026. Lancio: python3 -m stock.ricerca.prova_061.chiuso
Come in prova.valuta: l'insieme = SPY al 100% (rendimento chiusura-chiusura corretto) + la gamba netta; confronto = lo SPY.
Criteri (APERTURA.md): 1 rendimento netto dell'insieme > 0; 2 Sharpe oltre i contanti >= meta' del 2016-2024; 3 discesa <= 1,5 x quella del 2016-2024;
4 Sharpe oltre i contanti piu' alto di quello dello SPY negli stessi giorni. Discesa misurata sul rendimento netto vero (equity che parte da 1)."""
from __future__ import annotations

import json

import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_060.chiuso import comp, contanti_nuovi, discesa, misura
from stock.ricerca.prova_061 import prova as P

PROVA = 61
VARIANTI = (1, 2)
ULTIMO = pd.Timestamp("2026-12-11")
INIZIO_CHIUSO = pd.Timestamp("2025-01-02")
FINE_SVILUPPO = vault.FINE_SVILUPPO
RIS = P.RIS


def _tasso(s: str) -> pd.Series:
    d = pd.read_csv(DATI / f"p6c_fred_{s}.csv", index_col=0, parse_dates=True)[s]
    return d[d.index <= ULTIMO]


def _fondo(s: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"p6c_yahoo_{s}.csv", index_col=0, parse_dates=True).sort_index()
    d = d[d.index <= ULTIMO].rename(columns={"Adj Close": "AdjClose"}).copy()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


def carica_nuovo() -> dict:
    assert vault.aperta(PROVA), "apertura non segnata"
    spy = _fondo("SPY").loc["2007-01-03":]
    return {"SPY": spy, "fondi": {s: _fondo(s) for s in P.CLASSI}, "DFF": _tasso("DFF"), "DTB3": _tasso("DTB3")}


def insieme(d: dict, v: int):
    spy_ret = d["SPY"]["AdjClose"].pct_change()
    df, contr, pos, od = P.serie_variante(d, v)
    g = df.loc[P.INIZIO_GIUDIZIO:]
    s = spy_ret.reindex(g.index)
    return s + g["netto"], s, g, od


def main() -> None:
    RIS.mkdir(exist_ok=True)
    vecchio = P.carica()
    nuovo = carica_nuovo()
    out = {"prova": PROVA, "ultimo_giorno_dati": str(ULTIMO.date()), "varianti": {}}
    for v in VARIANTI:
        x0, s0, g0, _ = insieme(vecchio, v)
        cs = contanti_nuovi(x0.index)
        ms = misura(x0, s0, cs)
        xn, sn, gn, od = insieme(nuovo, v)
        com = x0.index.intersection(xn[xn.index <= FINE_SVILUPPO].index)
        scarto = float((x0.reindex(com) - xn.reindex(com)).abs().max())
        xc, sc, gc = xn.loc[INIZIO_CHIUSO:], sn.loc[INIZIO_CHIUSO:], gn.loc[INIZIO_CHIUSO:]
        vault.controlla_serie(xc, prova=PROVA)
        cc = contanti_nuovi(xc.index)
        mc = misura(xc, sc, cc)
        mc["gamba_netta_totale"] = comp(gc["netto"]); mc["gamba_lorda_totale"] = comp(gc["lordo"])
        mc["giorni_con_gamba"] = int((gc["somma_assoluta"] > 0).sum())
        mc["per_anno_gamba_netta"] = {int(a): comp(z) for a, z in gc["netto"].groupby(gc.index.year)}
        mc["aprile_2025_gamba_netta"] = comp(gc["netto"][(gc.index.year == 2025) & (gc.index.month == 4)])
        mc["costo_annuo_gamba"] = float(gc["costo"].sum() / (len(gc) / 252))
        mc["ordini_2025_2026"] = {str(t.date()): {c: round(float(q), 3) for c, q in r.items()} for t, r in od.loc["2025-01-01":].iterrows()}
        cr = {
            "1 rendimento netto positivo": (mc["rend_totale"] > 0, mc["rend_totale"]),
            "2 Sharpe oltre i contanti >= meta' del 2016-2024": (mc["sharpe_oltre_contanti"] >= ms["sharpe_oltre_contanti"] / 2, (mc["sharpe_oltre_contanti"], ms["sharpe_oltre_contanti"] / 2)),
            "3 discesa <= 1,5 x quella del 2016-2024": (abs(mc["discesa"]) <= 1.5 * abs(ms["discesa"]), (mc["discesa"], 1.5 * ms["discesa"])),
            "4 Sharpe oltre i contanti piu' alto dello SPY": (mc["sharpe_oltre_contanti"] > mc["sharpe_spy_oltre_contanti"], (mc["sharpe_oltre_contanti"], mc["sharpe_spy_oltre_contanti"])),
        }
        out["varianti"][P.VARIANTI[v]["nome"]] = {"sviluppo": ms, "chiuso": mc, "scarto_max_dati_nuovi_su_2016_2024": scarto,
                                                  "criteri": {k: [bool(a), b] for k, (a, b) in cr.items()}, "passa": bool(all(a for a, _ in cr.values()))}
        pd.DataFrame({"insieme": xc, "spy": sc, "gamba_netta": gc["netto"], "gamba_lorda": gc["lordo"], "contanti": cc}).to_csv(RIS / f"chiuso_V{v}.csv")
    (RIS / "chiuso_risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    righe = [{"variante": n, "criterio": k, "vero": a, "numeri": json.dumps(b)} for n, r in out["varianti"].items() for k, (a, b) in r["criteri"].items()]
    pd.DataFrame(righe).to_csv(RIS / "chiuso_criteri.csv", index=False)
    for n, r in out["varianti"].items():
        c, s = r["chiuso"], r["sviluppo"]
        print(f"{n}: {c['inizio']}..{c['fine']} gg {c['giorni']} tot {c['rend_totale']*100:.1f}% (SPY {c['rend_totale_spy']*100:.1f}%) gamba netta {c['gamba_netta_totale']*100:.1f}% Sharpe {c['sharpe_oltre_contanti']:.2f} "
              f"(SPY {c['sharpe_spy_oltre_contanti']:.2f}; sviluppo {s['sharpe_oltre_contanti']:.2f}) dd {c['discesa']*100:.1f}% ({c['data_picco']}->{c['data_fondo']}; sviluppo {s['discesa']*100:.1f}%) "
              f"-> {'PASSA' if r['passa'] else 'NO'} {[int(a) for a, _ in r['criteri'].values()]} scarto dati {r['scarto_max_dati_nuovi_su_2016_2024']:.1e}")


if __name__ == "__main__":
    main()
