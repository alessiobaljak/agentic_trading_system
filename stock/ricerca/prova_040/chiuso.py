"""Prova 40, periodo chiuso (APERTURA.md): solo X2 (TLT), costo 0,05% per lato su SPY e TLT piu' tassa SEC.
Importa prova.py senza modificarlo; cambiano solo i dati (p40c_*) e il costo. Lancio: python3 -m stock.ricerca.prova_040.chiuso"""
from __future__ import annotations

import json

import pandas as pd

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_036 import prova as p36
from stock.ricerca.prova_040 import prova as p40

QUI = p40.QUI
RIS = QUI / "risultati"
LATO_NUOVO = 0.0005
INIZIO_CHIUSO = pd.Timestamp("2025-01-02")
VECCHI = {"SPY": DATI / "SPY.csv", "TLT": DATI / "p28_yahoo_TLT.csv", "VIX": DATI / "p34_yahoo_VIX.csv"}


def leggi(n: str) -> pd.DataFrame:
    d = pd.read_csv(DATI / f"p40c_yahoo_{n}.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(d, prova=40)
    return d


def confronto() -> dict:
    """Dati nuovi contro vecchi sui giorni in comune (fino al 31/12/2024): rendimenti giornalieri e livelli."""
    out = {}
    for n, f in VECCHI.items():
        v = pd.read_csv(f, index_col=0, parse_dates=True)
        v = v.rename(columns={"Adj Close": "AdjClose"})
        nu = vault.taglia(leggi(n))
        com = v.index.intersection(nu.index)
        r = {"giorni_in_comune": len(com), "giorni_solo_vecchi": len(v.index.difference(nu.index)), "giorni_solo_nuovi": len(nu.index.difference(v.index))}
        if n != "VIX":
            ret = lambda s: s["AdjClose"].astype(float).pct_change().reindex(com)
            dr = (ret(v) - ret(nu)).abs().dropna()
            r["scarto_max_rendimento_adj"] = float(dr.max())
            r["giorni_scarto_sopra_1e-6"] = int((dr > 1e-6).sum())
        r["scarto_max_close_assoluto"] = float((v["Close"].reindex(com) - nu["Close"].reindex(com)).abs().max())
        out[n] = r
    return out


def serie() -> dict:
    spy, tlt, vix = leggi("SPY"), leggi("TLT"), leggi("VIX")
    s = spy["AdjClose"].astype(float)
    d = {"spy": s, "VIX": vix["Close"].astype(float).reindex(s.index)}
    ret = s.pct_change()
    pos = p36.posizione(p36.peso_segnale(p36.voti(d), "continuo"))
    rx = tlt["AdjClose"].astype(float).pct_change().reindex(s.index)
    return {"ret": ret, "pos": pos, "rx": rx}


def misura(s: dict, ini, fin) -> tuple[dict, pd.Series]:
    fi = (s["ret"].index >= ini) & (s["ret"].index <= fin)
    if s["pos"][fi].isna().any() or s["rx"][fi].isna().any():
        raise RuntimeError("buchi nel periodo")
    x = p40.simula_x(s["pos"], s["ret"], s["rx"])[fi]
    lordo = p40.simula_x(s["pos"], s["ret"], s["rx"], costi=False)[fi]
    m = p36.misure(x, lordo, s["pos"][fi], s["ret"][fi])
    m["rend_totale"] = float((1 + x).prod() - 1)
    m["rend_totale_spy"] = float((1 + s["ret"][fi]).prod() - 1)
    m["giorni_fuori_spy"] = int((s["pos"][fi] < 1).sum())
    m["giorni_peso_zero"] = int((s["pos"][fi] == 0).sum())
    m["peso_spy_medio"] = float(s["pos"][fi].mean())
    m["peggiori"] = [(str(i.date()), float(v), float(s["ret"][i]), float(s["pos"][i])) for i, v in x.nsmallest(8).items()]
    m["fine"] = str(x.index[-1].date())
    return m, x


def main() -> None:
    RIS.mkdir(exist_ok=True)
    p40.LATO = LATO_NUOVO   # unica modifica: il costo per lato (SEC come nella prova)
    assert p40.SEC == p36.SEC == 0.0000206
    conf = confronto()
    s = serie()
    fine = s["ret"].index[-1]
    ms, xs = misura(s, p36.INIZIO, p36.FINE)
    mc, xc = misura(s, INIZIO_CHIUSO, fine)
    cr = {
        "1 rendimento netto positivo": (mc["rend_totale"] > 0, mc["rend_totale"]),
        "2 Sharpe >= meta dello sviluppo": (mc["sharpe"] >= ms["sharpe"] / 2, (mc["sharpe"], ms["sharpe"] / 2)),
        "3 discesa <= 1,5 x sviluppo": (abs(mc["discesa_max"]) <= 1.5 * abs(ms["discesa_max"]), (mc["discesa_max"], 1.5 * ms["discesa_max"])),
        "4 Sharpe piu' alto dello SPY": (mc["sharpe"] > mc["sharpe_spy"], (mc["sharpe"], mc["sharpe_spy"])),
    }
    out = {"confronto_dati": conf, "sviluppo": ms, "chiuso": mc, "criteri": {k: [bool(v[0]), v[1]] for k, v in cr.items()}, "lato": LATO_NUOVO, "sec": p40.SEC}
    (RIS / "chiuso_risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    pd.DataFrame({"X2_netto": xc, "SPY": s["ret"][xc.index], "peso_spy": s["pos"][xc.index]}).to_csv(RIS / "chiuso_giornaliero.csv")
    print("dati (solo_vecchi, solo_nuovi, scarto rend, scarto close):", {n: (c["giorni_solo_vecchi"], c["giorni_solo_nuovi"], c.get("scarto_max_rendimento_adj"), c["scarto_max_close_assoluto"]) for n, c in conf.items()})
    print(f"sviluppo {ms['inizio']}..{ms['fine']} gg {ms['giorni']}: Sharpe {ms['sharpe']:.3f} dd {ms['discesa_max']*100:.1f}% annuo {ms['annuo_composto']*100:.1f}%")
    print(f"chiuso {mc['inizio']}..{mc['fine']} gg {mc['giorni']}: Sharpe {mc['sharpe']:.3f} dd {mc['discesa_max']*100:.1f}% tot {mc['rend_totale']*100:.1f}% SPY Sharpe {mc['sharpe_spy']:.3f} SPY tot {mc['rend_totale_spy']*100:.1f}%")
    for k, v in cr.items():
        print(("SI " if v[0] else "NO "), k, v[1])
    print("anni:", {a: round(r * 100, 1) for a, r in mc["anno_composto"].items()})


if __name__ == "__main__":
    main()
