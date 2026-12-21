"""Prova 121, periodo chiuso 2025-01-02 / 2026-12-11, versione fissata: 34 con SSO al posto dello SPY (V5). Stesso codice di prova.py (x_chiusura).
Quote della 34 dalla sua serie chiusa salvata (prova_034/risultati/chiuso_2025_2026_giornaliero.csv): giorno di solo costo (-0,01%) = ingresso, resto = dentro.
Lancio: python3 -m stock.ricerca.prova_121.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca.prova_121 import prova as P
from stock.ricerca.prova_034 import prova as p34

QUI = P.QUI
K = 0.0001


def main():
    s = pd.read_csv(P.R / "prova_034/risultati/chiuso_2025_2026_giornaliero.csv", index_col=0, parse_dates=True)["netto"]
    idx = s.index
    nz = (s != 0).to_numpy(); q = (nz & ~(np.abs(s.to_numpy() + K) < 1e-8)).astype(float)
    c = g.contanti(idx).to_numpy(float)
    def inst(simb):
        d = pd.read_csv(QUI / "dati_chiuso/yahoo_SSO_2026-12-11.csv", index_col=0, parse_dates=True) if simb == "SSO" else g.yahoo("SPY")
        C = d["AdjClose"].astype(float); O = (d["Open"] * d["AdjClose"] / d["Close"]).astype(float)
        return P.Inst(C, O, idx)
    spy, sso = inst("SPY"), inst("SSO")
    # controllo: la 34 rifatta con le mie quote e lo SPY (costi della 34: 0,01% per lato + SEC, contanti zero) contro il suo file chiuso
    rif = P.x_chiusura(q, spy, np.zeros(len(q)), sc=K, sec=p34.SEC)
    scarto = float(np.abs(rif - s.to_numpy()).max())
    x = P.x_chiusura(q, sso, c)                      # V5: SSO al posto dello SPY, scarto 0,02% per lato, SEC, contanti nei giorni fermi
    cs = pd.Series(c, index=idx); ret_spy = pd.Series(spy.r, index=idx)
    rows = {"34_SSO_V5": g._m(pd.Series(x, index=idx), cs, "C0"), "34_base": g._m(s, cs, "C0"), "SPY_tenuto": g._m(ret_spy, cs, "C0")}
    out = pd.DataFrame(rows).T; out.insert(0, "giorni_mancanti_SSO", [sso.mancanti, 0, 0]); out["scarto_controllo_34"] = [scarto, np.nan, np.nan]
    (QUI / "risultati").mkdir(exist_ok=True)
    out.to_csv(QUI / "risultati/chiuso_2025_2026.csv", index_label="serie")
    pd.Series(x, index=idx, name="34_SSO_V5").to_csv(QUI / "risultati/chiuso_2025_2026_giornaliero.csv")
    f = lambda v: f"{v*100:+.1f}%"
    L = ["# Prova 121: periodo chiuso 2025-01-02 / 2026-12-11 (una sola versione: 34 con SSO al posto dello SPY, V5)", "",
         "Aperto con `vault.segna_apertura(121, ...)`; stesso codice della V5 (`prova.x_chiusura`), nessun ritocco; non committato.",
         f"Quote: dalla serie chiusa della 34 (`prova_034/risultati/chiuso_2025_2026_giornaliero.csv`, prodotta da `prova_034/chiuso_2025_2026.py`), non dal codice; SSO Yahoo fino all'11/12/2026 (`dati_chiuso/`, giorni senza prezzo {sso.mancanti}); contanti `chiuso_g1.contanti`.",
         f"Controllo: la 34 rifatta con le mie quote e lo SPY contro il suo file chiuso: scarto massimo giornaliero {scarto:.2e}. {len(idx)} giorni, {int(q.sum())} dentro.", "",
         "| | Sharpe oltre i contanti | annuo sul conto | discesa | giorni in guadagno | 2025 | 2026 |", "|---|---|---|---|---|---|---|"]
    for k, r in rows.items():
        L.append(f"| {k} | {r['sharpe_oltre_contanti']:.2f} | {f(r['annuo_conto'])} | {f(r['discesa_max'])} | {r['giorni_in_guadagno']*100:.1f}% | {f(r['anno_2025'])} | {f(r['anno_2026'])} |")
    (QUI / "CHIUSO_2025_2026.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(out.round(4).to_string())


if __name__ == "__main__":
    main()
