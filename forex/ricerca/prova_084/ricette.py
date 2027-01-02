"""Prova 84, le ricette congelate. File usati oltre a questo: `base.py` (griglia, prezzi, spese), `segnale84.py` (voto di liquidità e punti), `motore84.py` (conto e ordini), tutti in questa
cartella. I dati arrivano solo da `anni_di_ricerca` e `offerte`.

    PYTHONPATH=. python3 -m forex.ricerca.prova_084.ricette N          N = 1, 2, 3

Dal 2016 a `anni_di_ricerca.FINE`. Salva `serie_ricetta_N.csv` (giorno, netto: un numero per ogni giorno di `calendario()`), `operazioni_ricetta_N.csv.gz` (ordini, senza prezzi) e
`voci_ricetta_N.csv` (per anno: lordo, differenza, scarto, interessi, leva, perdita peggiore dentro il giorno). Con una parola in più, `doppie`, rifà il conto con la differenza doppia e stampa soltanto.

L'idea comune. Fra la chiusura di New York e l'apertura di Tokyo le offerte sono poche, sottili e distanti: chi deve comprare o vendere lì sposta il prezzo, e il prezzo torna indietro nei
due giorni dopo, quando riaprono Londra e New York. Ogni giorno alle 19:00 di New York si misura quanto si è mossa ogni valuta, contro la media delle otto principali, nei soli minuti
«senza padrone» delle ultime 48 e 72 ore di mercato, e si sta dalla parte opposta fino alle 19:00 del giorno dopo, quando le quote si rifanno. Cambia solo come si riconoscono quei minuti.

2. Offerte: cinque valute (euro, sterlina, yen, franco, dollaro canadese). Il peso di un minuto è la media di tre: voto di liquidità di oggi dell'euro-dollaro (poche offerte, quantità
   piccole, prezzi distanti, contro gli ultimi 20 giorni), lo stesso della sterlina-dollaro, voto medio dell'euro-dollaro a quell'ora negli ultimi 20 giorni. I due dollari oceanici
   restano fuori: a quell'ora sono già nella loro mattina.
3. Orologio: sette valute, nessuna offerta. Contano i minuti dalle 15:00 alle 20:00 di New York in cui il mercato di casa della valuta è chiuso (ore di casa in `segnale84.CASA`).
1. Tutte e due: media dei punti della 2 e della 3 (per i due dollari oceanici metà dei punti della 3).

Quote: punti (fra -3 e +3) per 1,25% del conto, diviso per il movimento tipico di un giorno della valuta (60 giorni) e per la radice del numero di valute; mai più di 1,5 volte il
conto contro il dollaro in una valuta sola (un salto del 20% come quello del franco del 15 gennaio 2015 costa al più il 30%); leva al massimo 5 quando si apre;
ordini a lotti di 1.000 unità su un conto di 10.000 $; gli ordini passano per le coppie fra le valute scelte che costano meno. Se nelle ultime 24 ore di mercato manca più di metà delle
offerte, le ricette 1 e 2 chiudono tutto e aspettano; la 3 continua. Nessuna scelta a caso, nessun modello da riallenare: le medie mobili usano solo i giorni finiti."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, esame
from forex.ricerca.prova_084.base import NY
from forex.ricerca.prova_084.motore84 import conto, tempo
from forex.ricerca.prova_084.segnale84 import SETTE, fuori_casa, in_quote, punti, punti_per_valuta, tre_voti

QUI, ORA, RISCHIO, TETTO, LEVA = Path(__file__).parent, 19, .0125, 1.5, 5.0
CINQUE, OCEANICHE = ["EUR", "GBP", "JPY", "CHF", "CAD"], [SETTE.index("AUD"), SETTE.index("NZD")]


def fascia(da: float, a: float) -> np.ndarray:
    """1 nei passi con l'ora di New York compresa fra `da` e `a` (esclusa), 0 negli altri. Il passo t porta il movimento dei 5 minuti che finiscono in t."""
    ny = tempo()[0].tz_localize("UTC").tz_convert(NY); h = np.asarray(ny.hour + ny.minute / 60); return ((h >= da) & (h < a)).astype(float)


def dalle_offerte() -> np.ndarray: return punti(tre_voti(), ORA)


def dall_orologio() -> np.ndarray: return punti_per_valuta(fuori_casa() * fascia(15, 20)[:, None], ORA)


def voluti(n: int, tetto: float = TETTO):
    """(quote volute per giorno e valuta, valute)"""
    x, v = senza_tetto(n); return np.clip(x, -tetto, tetto), v


def senza_tetto(n: int):
    if n == 1: z = dalle_offerte(); z[:, OCEANICHE] = 0; return in_quote((z + dall_orologio()) / 2, SETTE, RISCHIO, ORA, ("EURUSD", "GBPUSD")), SETTE
    if n == 2: return in_quote(dalle_offerte(), CINQUE, RISCHIO, ORA, ("EURUSD", "GBPUSD")), CINQUE
    if n == 3: return in_quote(dall_orologio(), SETTE, RISCHIO, ORA, ()), SETTE
    raise ValueError("ricette 1, 2, 3")


def ricetta(n: int, mult: float = 1.0) -> dict: x, v = voluti(n); return conto(x, v, ORA, LEVA, mult, dentro=True)


if __name__ == "__main__":
    n = int(sys.argv[1]); doppie = "doppie" in sys.argv[2:]; r = ricetta(n, 2.0 if doppie else 1.0); x, g, o = r["serie"], r["giorni"], r["ordini"]; k = (1 + x).cumprod(); giri = o["quota"].sum() / 2
    if not doppie:
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_ricetta_{n}.csv"); o.round(7).to_csv(QUI / f"operazioni_ricetta_{n}.csv.gz", index=False)
        v = g.groupby(g.index.year)[["lordo", "differenza", "scarto", "interessi", "interessi_incassati"]].sum(); v["leva_media"], v["leva_massima"] = g["leva"].groupby(g.index.year).mean(), g["leva"].groupby(g.index.year).max(); v["peggio_nel_giorno"] = r["minimi"].groupby(r["minimi"].index.year).min(); v["netto"] = (1 + x).groupby(x.index.year).prod() - 1; v.round(5).to_csv(QUI / f"voci_ricetta_{n}.csv", index_label="anno")
    t = esame.sharpe(x) * np.sqrt(esame.giorni_efficaci(x.to_numpy()) / esame.GIORNI)
    print(f"ricetta {n}{' con differenza doppia' if doppie else ''}, {x.index[0].date()} - {x.index[-1].date()}: {100 * (k.iloc[-1] ** (esame.GIORNI / len(x)) - 1):.1f} punti l'anno, t robusto {t:.2f}, Sharpe {esame.sharpe(x):.2f}, discesa {100 * (k / k.cummax().clip(lower=1) - 1).min():.1f}%, mesi in guadagno {esame.mesi_in_guadagno(x):.0f}")
    print("per anno", {int(a): round(100 * float(v), 1) for a, v in ((1 + x).groupby(x.index.year).prod() - 1).items()}); print(f"ordini {len(o)}, lordo {1e4 * g['lordo'].sum() / giri:.1f} e spese {1e4 * (g['differenza'] + g['scarto'] - g['interessi']).sum() / giri:.1f} punti base per giro")
