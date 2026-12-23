"""Verifiche automatiche della prova 159. Uso: python3 -m stock.ricerca.prova_159.verifiche_prova159"""
from __future__ import annotations

import math

import pandas as pd

from stock.ricerca import vault
import numpy as np

from stock.ricerca.prova_159 import eventi as E, prova as P


def main():
    s, cal, div, u, rend, C, ev, tolti = E.prepara_puliti()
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
        assert not e.simbolo.isin(E.ESCLUSI_SIMBOLI).any() and not ((e.simbolo == "LMT") & (e.process_date == "2021-03-24")).any()
        assert not ((e.rapporto > 3) | (e.rapporto < 1 / 3)).any()
    t = q[q.depositato != ""]
    assert all(pd.Timestamp(a) <= cal[cal.searchsorted(pd.Timestamp(p)) - 2] for a, p in zip(t.depositato, t.P))
    print("2 lista di fine M-1, stacco e documento entro P-2: sì; eventi V1", len(ev[5]))
    # 3. un conto rifatto a mano: rendimento da dividendo di AT&T a fine aprile 2020 (nessun frazionamento: il fattore non conta)
    r = rend[(rend.simbolo == "T") & (rend.mese == "2020-05-01")].iloc[0]
    x = div[(div.symbol == "T") & (div.ex_date > r.D - pd.Timedelta(days=365)) & (div.ex_date <= r.D)]
    grezzo = E.pannello("p20_raw_universo.csv.gz", cal).at[r.D, "T"]
    a_mano = float(x.rate.sum()) / float(grezzo)
    assert math.isclose(a_mano, r.rendimento, rel_tol=1e-6)
    print(f"3 AT&T {r.D.date()}: {len(x)} stacchi, somma {x.rate.sum():.3f} / prezzo {grezzo:.2f} = {a_mano:.4f}, come il programma: sì")
    # 4. il blocco controlla la regola nuova
    p0 = P.controlla_passo0()
    finto = E.QUI / "dati" / "controllo_finto.csv"
    pd.DataFrame({"esito": ["coincide"] * 70 + ["non coincide"] * 7}).to_csv(finto, index=False)
    try:
        P.controlla_passo0(finto)
    except P.NonMisurabile:
        print(f"4 passo 0: {p0['giuste']} su {p0['documenti']}, limite {p0['limite_inferiore']:.3f}; con 70 su 77 si rifiuta: sì")
    else:
        raise AssertionError("il calcolo partirebbe")
    # 5. V1 rifatta con un secondo programma, giorno per giorno ed evento per evento
    M = P.Mercato()
    x = M.versione("V1")["serie"]
    per_giorno = {}
    for r in M.ev[5].itertuples():
        per_giorno.setdefault(r.i, []).append(r.simbolo)
    lato = P.C_TIT + P.C_SPY + P.SEC
    y = np.array([M.rs[t] for t in range(M.a, M.n)])
    for t, sim in per_giorno.items():
        w = min(0.10, 1.0 / len(sim))
        for z in sim:
            rt = C[z].iloc[t] if np.isfinite(C[z].iloc[t]) else C[z].iloc[t - 1]
            y[t - M.a] += w * (rt / C[z].iloc[t - 1] - 1 - M.rs[t]) - w * lato
            y[max(t - 1, M.a) - M.a] -= w * lato
    assert np.allclose(x.to_numpy(), y, atol=1e-12)
    print(f"5 V1 rifatta con un secondo programma: uguale su {len(y)} giorni")
    t = M.ev[5].i.iloc[100]
    sim = per_giorno[t]
    print(f"6 a mano {cal[t].date()}: {len(sim)} eventi {sim[:4]}, peso {min(0.10, 1 / len(sim)):.3f}, conto {x.loc[cal[t]]:+.5f}, SPY {M.rs[t]:+.5f}")

if __name__ == "__main__":
    main()
