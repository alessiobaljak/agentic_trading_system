"""Verifiche automatiche della prova 159. Uso: python3 -m stock.ricerca.prova_159.verifiche_prova159"""
from __future__ import annotations

import math

import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_159 import eventi as E, prova as P


def main():
    s, cal, div, u, rend, C, ev = E.prepara()
    # 1. nessun dato dal 2025
    for x in (s, C, pd.DataFrame(index=cal)):
        vault.controlla_serie(x)
    assert max(div.ex_date.max(), div.process_date.max(), u.mese.max(), rend.D.max()) <= vault.FINE_SVILUPPO
    q = pd.read_csv(E.QUI / "risultati" / "controllo_date.csv", keep_default_na=False, dtype=str)
    for col in ("P", "process_date", "depositato", "data_letta"):
        assert q[col][q[col] != ""].max() <= "2024-12-31", col
    print("1 nessun dato dal 2025: sì")
    # 2. lista e date note all'ordine (chiusura di P-1)
    D = rend.drop_duplicates("mese").set_index("mese").D
    for quota, e in ev.items():
        assert (e.i_ex <= e.i - 2).all()
        assert all(D[p.to_period("M").to_timestamp()] <= cal[i - 1] for p, i in zip(e.P, e.i))
    t = q[q.depositato != ""]
    assert all(pd.Timestamp(a) <= cal[cal.searchsorted(pd.Timestamp(p)) - 2] for a, p in zip(t.depositato, t.P))
    print("2 lista di fine M-1, stacco e documento entro P-2: sì; eventi V1", int(ev[5].prezzo_prima.sum()))
    # 3. un conto rifatto a mano: rendimento da dividendo di AT&T a fine aprile 2020 (nessun frazionamento: il fattore non conta)
    r = rend[(rend.simbolo == "T") & (rend.mese == "2020-05-01")].iloc[0]
    x = div[(div.symbol == "T") & (div.ex_date > r.D - pd.Timedelta(days=365)) & (div.ex_date <= r.D)]
    grezzo = E.pannello("p20_raw_universo.csv.gz", cal).at[r.D, "T"]
    a_mano = float(x.rate.sum()) / float(grezzo)
    assert math.isclose(a_mano, r.rendimento, rel_tol=1e-6)
    print(f"3 AT&T {r.D.date()}: {len(x)} stacchi, somma {x.rate.sum():.3f} / prezzo {grezzo:.2f} = {a_mano:.4f}, come il programma: sì")
    # 4. il calcolo si rifiuta di partire
    try:
        P.controlla_passo0()
    except P.NonMisurabile:
        print("4 il calcolo si rifiuta di partire: sì")
    else:
        raise AssertionError("il calcolo partirebbe")


if __name__ == "__main__":
    main()
