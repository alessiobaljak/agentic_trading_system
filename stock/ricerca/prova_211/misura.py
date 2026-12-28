"""Misura 211 (REGOLE.md): gli scambi con lo sconto (210, V0) sopra il gruppo del secondo demo. Uso: python3 -W ignore -m stock.ricerca.prova_211.misura"""
from pathlib import Path
import pandas as pd
from stock.revisioni.capitale_20261228 import conti as C
from stock.ricerca.prova_194.prova import ann, dis
QUI = Path(__file__).parent; R210 = QUI.parent / "prova_210" / "risultati"


def insieme(gruppo, spy, v0, offerte):
    """offerte: righe con entrata, uscita, quota_del_conto. Entrata e uscita alla chiusura: l'offerta rende dal giorno dopo l'entrata fino all'uscita."""
    x = gruppo.copy(); giorni = pd.Series(False, index=x.index)
    for o in offerte.itertuples():
        d = (x.index >= o.entrata) & (x.index <= o.uscita); q = pd.Series(o.quota_del_conto, index=x.index[d]); q[x.index[d] == o.entrata] = 0.0
        x[d] = (1 - q) * gruppo[d] + v0[d] - (1 - q) * spy[d]; giorni |= d          # il giorno dell'entrata: solo le spese (v0 - spy)
    return x, giorni


def main():
    C.QUI_DATI = {C.PER[0]: C.dati(C.PER[0])}; g = C.gruppo(C.PER[0], [20, 50, 88, 96], "deb")
    s = pd.read_csv(R210 / "serie.csv.gz", parse_dates=["Date"]); s = s[s.Date >= "2016-01-01"].set_index("Date"); g = g.reindex(s.index).fillna(0.0)
    o = pd.read_csv(R210 / "offerte_V0.csv", parse_dates=["entrata", "uscita"]); o = o[(o.periodo == 2) & (o.presa.astype(str) == "True")]; T = {}; tutti = 0
    def riga(n, x): T[n] = {"annuo": ann(x), "discesa": dis(x), **{str(y): 100 * ((1 + z).prod() - 1) for y, z in x.groupby(x.index.year)}}
    riga("SPY", s.SPY); riga("SPY + scambi (210 V0)", s.V0); riga("gruppo del demo, leva 2", g)
    for n, via in (("gruppo + scambi", ()), ("gruppo + scambi, senza McKesson", ("MCK20",)), ("gruppo + scambi, senza Ecolab e Lockheed", ("ECL20", "LMT16"))):
        x, d = insieme(g, s.SPY, s.V0, o[~o.nome.isin(via)]); riga(n, x); tutti = max(tutti, int(d.sum()))
    T = pd.DataFrame(T).T; (QUI / "risultati").mkdir(exist_ok=True); T.to_csv(QUI / "risultati" / "tabella.csv"); print(T.round(1).to_string()); print("offerte", len(o), "giorni", tutti, list(o.nome))


if __name__ == "__main__": main()
