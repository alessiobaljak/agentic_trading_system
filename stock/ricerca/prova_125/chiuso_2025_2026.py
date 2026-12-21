"""Prova 125, periodo chiuso 2025-01-02 / 2026-12-11, una sola versione: V2 (SPY, pavimento 80% dell'anno, m 6, Lmax 2), stesso codice (`prova.cppi`).
Lancio dalla radice: python3 -m stock.ricerca.prova_125.chiuso_2025_2026"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import vault
from stock.ricerca.prova_125 import prova as P

MOTIVO = ("regole della 125 (ae91471): variante con annuo piu' alto fra quelle che passano il criterio del proprietario nel 2016-2024 = V2 (16,4%; "
          "V5 15,4%, V6 16,1% passano ma sono sotto); stesso codice, nessun ritocco")


def main():
    if not vault.aperta(125):
        vault.segna_apertura(125, MOTIVO)
    g.sposta_fine()
    d = g.yahoo("SPY")
    d = d[(d.index >= g.INI) & (d.index <= g.FIN)]
    idx = d.index
    c = g.contanti(idx).to_numpy(float)
    gc = np.r_[1, np.diff(idx.values).astype("timedelta64[D]").astype(int)].astype(float)
    ron, rin, manc = P.rischi_da_prezzi(d.rename(columns={"AdjClose": "Adj Close"}), idx)
    # il giorno prima del 2/1/2025 non e' nel campione: la prima notte non c'e' (ron[0]=0), si parte all'apertura
    r, tipo, frac, m, lmax = P.VARIANTI["V2"]
    x, w, bl, toc = P.cppi(ron, rin, c, gc, idx.year.to_numpy(), m, lmax, frac, tipo)
    cc = d["AdjClose"].astype(float).pct_change().to_numpy(float); cc[0] = rin[0]
    spy = pd.Series(cc, index=idx)
    ms = P.misure(x, spy, c, idx)
    me = P.misure(spy.to_numpy(float), spy, c, idx)
    xs = pd.Series(x, index=idx)
    a25 = float((1 + xs[xs.index.year == 2025]).prod() - 1); a26 = float((1 + xs[xs.index.year == 2026]).prod() - 1)
    s25 = float((1 + spy[spy.index.year == 2025]).prod() - 1); s26 = float((1 + spy[spy.index.year == 2026]).prod() - 1)
    (P.RIS).mkdir(exist_ok=True)
    pd.DataFrame({"V2": x, "SPY": cc}, index=idx).to_csv(P.RIS / "chiuso_2025_2026_giornaliero.csv")
    f = lambda v: f"{v*100:+.1f}%"
    L = ["# Prova 125: periodo chiuso 2025-01-02 / 2026-12-11 (una sola versione: V2)", "",
         "Aperto con `vault.segna_apertura(125, ...)` (una volta); stesso codice del 2016-2024 (`prova.cppi`), nessun ritocco; non committato.",
         f"V2: SPY, pavimento 80% del valore del primo giorno dell'anno (2025 e 2026), m 6, Lmax 2, banda 0,10, scarto 0,02%, debito 6,75%/360. SPY Yahoo (`dati/chiuso_g1_yahoo_SPY.csv`), contanti `chiuso_g1.contanti`. {len(idx)} giorni, giorni senza prezzo {manc}.",
         f"Giorni bloccati a quota zero {int(bl.sum())}, volte che il pavimento e' toccato {toc}, quota media {w.mean():.2f}.", "",
         "| | Sharpe oltre i contanti | annuo sul conto | discesa | t robusto | 2025 | 2026 |", "|---|---|---|---|---|---|---|",
         f"| V2 | {ms['sharpe']:.2f} | {f(ms['annuo'])} | {f(ms['discesa'])} | {ms['t']:.2f} | {f(a25)} | {f(a26)} |",
         f"| SPY tenuto | {me['sharpe']:.2f} | {f(me['annuo'])} | {f(me['discesa'])} | {me['t']:.2f} | {f(s25)} | {f(s26)} |", "",
         f"Criterio del proprietario sul periodo chiuso (annuo sopra lo SPY, discesa non peggiore): {ms['criterio']}. Nessun giudizio di credibilita'."]
    (P.QUI / "CHIUSO_2025_2026.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[4:12]))


if __name__ == "__main__":
    main()
