"""Le ricette congelate della prova 87. Da sole su qualunque anno:

    PYTHONPATH=. python3 -m forex.ricerca.prova_087.ricette N

calcola la ricetta N dal 2016 a `anni_di_ricerca.FINE` e salva `serie_ricetta_N.csv` (un numero per ogni giorno di calendario()),
`operazioni_ricetta_N.csv.gz` (ogni ordine) e `operazioni_intere_ricetta_N.csv.gz` (dall'apertura alla chiusura): coppia, lato, quote, guadagni in frazione; niente prezzi, niente quote dei fondi.

RICETTA 1, imparata: undici coppie, tre gruppi di fondi; segni e pesi li decide `impara.py` all'inizio di ogni anno con i soli anni gia' finiti.
RICETTA 2, tre gambe: gli stessi flussi con segni e pesi scritti a mano.
  ATLANTICO  euro-dollaro (e, piu' piccole, sterlina, corona svedese e norvegese contro dollaro): soldi americani nei fondi sull'Europa, meno soldi europei nei fondi sull'America. Si segue il flusso.
  INCROCI    euro contro australiano, canadese, yen, neozelandese: soldi americani nei fondi sull'Europa, meno quelli nei fondi di quel paese. Si segue il flusso.
  CINA       australiano, neozelandese e canadese contro dollaro: soldi americani nei fondi sulla Cina. Si va CONTRO il flusso.
RICETTA 3, due gambe: la 2 senza la Cina.
I flussi sono noti dalle 8:05 di Londra del secondo giorno lavorativo dopo (`base.noti`). Ogni posizione = scala * segnale / oscillazione della coppia negli ultimi 120 giorni,
decisa alle 8:05 di Londra a mercato, cambiata solo se si sposta di oltre `SOGLIA`; tutte insieme al massimo 5 volte il conto. Nessuna protezione, nessun obiettivo."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_087 import base, impara, motore, prezzi, segnali as s

CARTELLA = Path(__file__).parent
CINA = ["FXI", "MCHI", "GXC"]
INCROCI_EURO = {"EURAUD": "AUD", "EURCAD": "CAD", "EURJPY": "JPY", "EURNZD": "NZD"}
MATERIE_PRIME = {"AUDUSD": 1, "NZDUSD": 1, "USDCAD": -1}
BLOCCO = {"GBPUSD": 1, "USDSEK": -1, "USDNOK": -1}
TAGLIO, GIORNI_OSCILLAZIONE, SOGLIA, LEVA = 2.0, 120, 0.05, 5.0


def _oscillazione(coppia: str) -> pd.Series:
    """Oscillazione tipica della coppia da un giorno all'altro alle 8:05 di Londra, ultimi 120 giorni fino a ieri."""
    o = prezzi.ore(coppia); p = o[8].fillna(o["dopo8"]); return p.pct_change(fill_method=None).rolling(GIORNI_OSCILLAZIONE, min_periods=60).std().shift(1).reindex(ar.calendario(), method="ffill")


def _unita(segnale: pd.Series, coppia: str) -> pd.Series:
    """Quota del conto che fa oscillare il conto dell'1% al giorno con segnale 1."""
    return base.noti(segnale.dropna(), ar.calendario()).clip(-TAGLIO, TAGLIO).fillna(0) / _oscillazione(coppia) * 0.01


def quote_imparate(scala: float) -> pd.DataFrame:
    p = impara.previsioni().clip(-2.5, 2.5); return pd.DataFrame({c: scala * p[c] / _oscillazione(c) * 0.01 for c in p.columns})


def quote(atlantico: float, incroci: float, cina: float, blocco: float = 0.0) -> pd.DataFrame:
    """Quote volute per coppia e per giorno; i numeri sono la scala di ogni gamba (1 = 1% al giorno con segnale 1)."""
    eu, us = s.tipico(s.EUROPA), s.tipico(s.AMERICA); w = {}
    atl = s.somma(s._scala(eu - us.fillna(0))); w["EURUSD"] = atlantico * _unita(atl, "EURUSD")
    if blocco:
        for c, lato in BLOCCO.items(): w[c] = lato * blocco * _unita(atl, c)
    for c, v in INCROCI_EURO.items(): w[c] = incroci / len(INCROCI_EURO) ** .5 * _unita(s.somma(s._scala(eu - s.tipico(s.PROPRI[v]).fillna(0))), c)
    if cina:
        k = s.somma(s.tipico(CINA))
        for c, lato in MATERIE_PRIME.items(): w[c] = -lato * cina / len(MATERIE_PRIME) ** .5 * _unita(k, c)
    return pd.DataFrame(w)


RICETTE = {1: ("imparata", dict(scala=.16)), 2: ("tre gambe", dict(atlantico=.25, blocco=.10, incroci=.26, cina=.13)), 3: ("due gambe", dict(atlantico=.28, blocco=.11, incroci=.29, cina=0.0))}


def voluto(n: int) -> pd.DataFrame: nome, k = RICETTE[n]; return quote_imparate(**k) if nome == "imparata" else quote(**k)


def calcola(n: int, **k) -> dict: return motore.conto(voluto(n), leva=LEVA, soglia=SOGLIA, **k)


def intere(x: dict) -> pd.DataFrame:
    """Le operazioni intere: da quando una coppia si apre, o cambia lato, a quando si chiude o cambia lato (l'ultima puo' essere ancora aperta). Guadagni in frazione del conto."""
    g = x["lordo"].index; netto = x["lordo"] - x["spese"] + x["interessi_pagati"] + x["interessi_incassati"]; out = []
    for c, e in x["operazioni"].groupby("coppia"):
        lato = np.sign(e.quota_dopo.where(e.quota_dopo.abs() > 1e-9, 0)); cambia = lato != lato.shift(); inizi = e.giorno[cambia]
        for a, z, l in zip(inizi, [*inizi.iloc[1:], g[-1]], lato[cambia]):
            if l != 0: k = slice(a, z); out.append((c, "comprata" if l > 0 else "venduta", a, z, float(e.quota_dopo[(e.giorno >= a) & (e.giorno < z)].abs().max()), x["lordo"].loc[k, c].sum(), netto.loc[k, c].sum()))
    return pd.DataFrame(out, columns=["coppia", "lato", "apre", "chiude", "quota_massima", "lordo", "netto"]).sort_values(["apre", "coppia"])


def salva(n: int) -> dict:
    x = calcola(n); x["serie"].rename("netto").rename_axis("giorno").to_csv(CARTELLA / f"serie_ricetta_{n}.csv", float_format="%.8f")
    intere(x).to_csv(CARTELLA / f"operazioni_intere_ricetta_{n}.csv.gz", index=False, float_format="%.6f")
    o = x["operazioni"]; u = motore.istante(pd.DatetimeIndex(o.giorno)); g = (x["lordo"] + x["interessi_pagati"] + x["interessi_incassati"] - x["spese"]).stack()
    o.insert(0, "ora_greenwich", u.tz_localize(None).strftime("%Y-%m-%d %H:%M")); o["lato"] = np.where(o.cambio_quota > 0, "compra", "vende")
    o["netto_coppia_nel_giorno"] = g.reindex(pd.MultiIndex.from_arrays([pd.DatetimeIndex(o.giorno), o.coppia])).to_numpy()
    o.drop(columns="giorno").to_csv(CARTELLA / f"operazioni_ricetta_{n}.csv.gz", index=False, float_format="%.6f"); return x


if __name__ == "__main__":
    n = int(sys.argv[1]); x = salva(n); y = x["serie"]; print(f"ricetta {n}: {len(y)} giorni, {len(x['operazioni'])} ordini, leva massima {x['leva_massima']:.2f}"); print(((1 + y).groupby(y.index.year).prod() - 1).mul(100).round(2).to_string())
