"""L'indagine della Fed sui prestiti bancari (Senior Loan Officer Opinion Survey, SLOOS): le date di pubblicazione delle indagini
regolari e la serie DRTSCILM di FRED (la percentuale netta delle banche americane che stringono le condizioni dei prestiti commerciali e
industriali alle imprese grandi e medie). Serve alla idea I152 del banco di prova (`stock/prove/banco/SCHEDA_I152.md`,
`stock/prove/banco_lotto4b.py`).

**Le date di pubblicazione** (`PUBBLICAZIONI`), scritte a mano come `fomc.py`: per ogni indagine regolare (gennaio, aprile, luglio,
ottobre) dal gennaio 2010 all'ottobre 2024, la riga «Last update» in fondo alla pagina dell'indagine nell'archivio della Fed
(https://www.federalreserve.gov/data/sloos.htm, i collegamenti «January», «April», «July», «October» di ogni anno: le pagine
`/boarddocs/SnLoanSurvey/AAAAMM/default.htm` fino al gennaio 2017, `/data/sloos/AAAAMM/default.htm` nel 2017 e
`/data/sloos/sloos-AAAAMM.htm` dal 2018), lette il 7 dicembre 2026. Su otto indagini controllate (ottobre 2010, gennaio, aprile e
ottobre 2012, gennaio 2016, luglio 2018, aprile 2020, ottobre 2024) la data torna con l'intestazione «Last-Modified» del PDF del
rapporto completo, alle 14 di New York: l'ora in cui la Fed pubblica (il PDF dell'ottobre 2018 è stato ricaricato nel novembre 2019:
vale la pagina, 13 novembre 2018). **Un'eccezione**: la pagina dell'aprile 2018 dice «Last update: June 06,
2019» (aggiornata un anno dopo); vale la data del PDF del rapporto completo (`/data/documents/sloos-201804-fullreport.pdf`,
«Last-Modified: Tue, 08 May 2018 18:00:34 GMT», le 14 di New York). L'indagine speciale del settembre 2020 non entra (non è nella serie
trimestrale). Ogni data cade nel primo o nel secondo mese del trimestre, mai negli ultimi 30 giorni (un test lo controlla): il segnale
della scheda guarda solo il trimestre della pubblicazione, quindi un errore di qualche giorno non lo cambia.

**La serie di FRED**: https://fred.stlouisfed.org/graph/fredgraph.csv?id=DRTSCILM, gratuita, trimestrale; la riga con la data
AAAA-MM-01 (MM 1, 4, 7 o 10) è l'indagine di quel mese. **Il controllo della scheda** (sezione 3) prima del calcolo: tre righe (una per
anno: 2016, 2020, 2024) contro le tabelle pubblicate dalla Fed (tabella 1, domanda 1A, «Standards for large and middle-market firms»,
colonna «All Respondents», numero di banche): la percentuale netta = (strette di molto + strette un po' − allargate un po' − allargate di
molto) / totale × 100. Se una non torna (oltre 0,06 punti: FRED arrotonda a un decimale) il programma si ferma.
"""
from __future__ import annotations

import io
from datetime import date, datetime, time

import pandas as pd
import requests

from stock.dati import file_pubblici

URL_FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DRTSCILM"
# FRED non risponde (la connessione resta appesa) a un'intestazione che non comincia con «python-requests/»: provato l'8 dicembre 2026,
# due lanci della I152 fermati dopo 4 prove da 120 secondi; con questa risponde in meno di un secondo.
INTESTAZIONI_FRED = {"User-Agent": f"python-requests/{requests.__version__} stock-research"}
CHIUSO_DAL = date(2025, 1, 1)
ORA = time(14, 0)                     # la Fed pubblica l'indagine alle 14 di New York
TOLLERANZA = 0.06                     # punti percentuali: FRED arrotonda a un decimale

# (anno, mese dell'indagine) → il giorno della pubblicazione (la riga «Last update» della pagina dell'archivio; aprile 2018: il PDF)
PUBBLICAZIONI: dict[tuple[int, int], date] = {k: date(*v) for k, v in {
    (2010, 1): (2010, 2, 1), (2010, 4): (2010, 5, 3), (2010, 7): (2010, 8, 16), (2010, 10): (2010, 11, 8),
    (2011, 1): (2011, 1, 31), (2011, 4): (2011, 5, 2), (2011, 7): (2011, 8, 15), (2011, 10): (2011, 11, 7),
    (2012, 1): (2012, 1, 30), (2012, 4): (2012, 4, 30), (2012, 7): (2012, 8, 6), (2012, 10): (2012, 10, 31),
    (2013, 1): (2013, 2, 4), (2013, 4): (2013, 5, 6), (2013, 7): (2013, 8, 5), (2013, 10): (2013, 11, 4),
    (2014, 1): (2014, 2, 3), (2014, 4): (2014, 5, 5), (2014, 7): (2014, 8, 4), (2014, 10): (2014, 11, 3),
    (2015, 1): (2015, 2, 2), (2015, 4): (2015, 5, 4), (2015, 7): (2015, 8, 3), (2015, 10): (2015, 11, 2),
    (2016, 1): (2016, 2, 1), (2016, 4): (2016, 5, 2), (2016, 7): (2016, 8, 1), (2016, 10): (2016, 11, 7),
    (2017, 1): (2017, 2, 6), (2017, 4): (2017, 5, 8), (2017, 7): (2017, 7, 31), (2017, 10): (2017, 11, 6),
    (2018, 1): (2018, 2, 5), (2018, 4): (2018, 5, 8), (2018, 7): (2018, 8, 6), (2018, 10): (2018, 11, 13),
    (2019, 1): (2019, 2, 4), (2019, 4): (2019, 5, 6), (2019, 7): (2019, 8, 5), (2019, 10): (2019, 11, 4),
    (2020, 1): (2020, 2, 3), (2020, 4): (2020, 5, 4), (2020, 7): (2020, 8, 3), (2020, 10): (2020, 11, 9),
    (2021, 1): (2021, 2, 1), (2021, 4): (2021, 5, 3), (2021, 7): (2021, 8, 3), (2021, 10): (2021, 11, 8),
    (2022, 1): (2022, 1, 31), (2022, 4): (2022, 5, 9), (2022, 7): (2022, 8, 1), (2022, 10): (2022, 11, 7),
    (2023, 1): (2023, 2, 6), (2023, 4): (2023, 5, 8), (2023, 7): (2023, 7, 31), (2023, 10): (2023, 11, 6),
    (2024, 1): (2024, 2, 5), (2024, 4): (2024, 5, 6), (2024, 7): (2024, 8, 5), (2024, 10): (2024, 11, 12),
}.items()}

# Il controllo della scheda: (riga di FRED, banche strette, banche allargate, banche in tutto, la fonte)
CONTROLLI = (
    (date(2016, 1, 1), 9, 3, 73, "indagine di gennaio 2016, tabella 1, domanda 1A (federalreserve.gov/boarddocs/snloansurvey/201602/"
     "table1.htm): strette 1 + 8, allargate 2 + 1, su 73"),
    (date(2020, 4, 1), 30, 3, 65, "indagine di aprile 2020, tabella 1, domanda 1A (federalreserve.gov/data/sloos/sloos-202004-table-1.htm):"
     " strette 10 + 20, allargate 3 + 0, su 65"),
    (date(2024, 7, 1), 8, 3, 63, "indagine di luglio 2024, tabella 1, domanda 1A (federalreserve.gov/data/sloos/sloos-202407-table-1.htm):"
     " strette 2 + 6, allargate 3 + 0, su 63"),
)


def leggi_fred(testo: str) -> pd.Series:
    """Il file CSV di FRED: la data della riga (il primo giorno del mese dell'indagine) → il valore (vuoti tolti)."""
    d = pd.read_csv(io.StringIO(testo))
    if d.shape[1] < 2:
        raise ValueError(f"il file di FRED ha le colonne {list(d.columns)}")
    d = d.iloc[:, :2]
    d.columns = ["giorno", "valore"]
    x = pd.Series(pd.to_numeric(d["valore"], errors="coerce").to_numpy(float), index=pd.Index(pd.to_datetime(d["giorno"]).dt.date))
    return x.dropna().sort_index()


def controlla(serie: pd.Series, controlli=CONTROLLI, tolleranza: float = TOLLERANZA) -> list[str]:
    """Il controllo della scheda: ogni riga di `controlli` deve tornare con la riga di FRED dello stesso giorno, altrimenti il programma
    si ferma. Restituisce le righe dell'abbinamento (vanno nei risultati)."""
    righe, sbagli = [], []
    for giorno, strette, allargate, tutte, fonte in controlli:
        atteso = 100.0 * (strette - allargate) / tutte
        letto = serie.get(giorno)
        ok = letto is not None and abs(float(letto) - atteso) <= tolleranza
        righe.append(f"riga di FRED del {giorno} = {'—' if letto is None else f'{float(letto):.2f}'} contro {atteso:.2f} della Fed "
                     f"({fonte}): {'torna' if ok else 'NON torna'}")
        if not ok:
            sbagli.append(str(giorno))
    if sbagli:
        raise SystemExit("SLOOS: le righe di FRED non tornano con le tabelle della Fed (" + "; ".join(righe) + "). La scheda della I152 "
                         "(sezione 3) chiede di fermarsi: l'abbinamento fra le righe di FRED e le indagini non è quello scritto.")
    return righe


def tabella(serie: pd.Series, pubblicazioni: dict[tuple[int, int], date] | None = None) -> tuple[pd.DataFrame, dict[str, int]]:
    """Le indagini con la data e l'ora della pubblicazione nell'indice (14 di New York): `indagine` (il primo giorno del mese
    dell'indagine, la data della riga di FRED) e `valore`. Fuori, e contate: le righe di FRED prima della prima data scritta (non
    servono), quelle pubblicate dal 1° gennaio 2025 (il periodo chiuso) e quelle senza una data (il programma si ferma se ce n'è una nel
    periodo delle date scritte)."""
    pub = PUBBLICAZIONI if pubblicazioni is None else pubblicazioni
    prima = min(date(a, m, 1) for a, m in pub)
    ultima = max(date(a, m, 1) for a, m in pub)
    righe, conti = [], {"prima": 0, "chiuso": 0, "senza_data": 0}
    for g, v in serie.items():
        if g < prima:
            conti["prima"] += 1
            continue
        d = pub.get((g.year, g.month))
        if d is None:
            if g <= ultima:
                raise SystemExit(f"SLOOS: la riga di FRED del {g} non ha la data di pubblicazione in sloos.PUBBLICAZIONI")
            conti["senza_data"] += 1
            continue
        if d >= CHIUSO_DAL:
            conti["chiuso"] += 1
            continue
        righe.append((datetime.combine(d, ORA), g, float(v)))
    t = pd.DataFrame(righe, columns=["pubblicata", "indagine", "valore"]).set_index("pubblicata").sort_index()
    t.index = pd.DatetimeIndex(t.index)
    return t, conti


def serie_fred() -> pd.Series:
    """DRTSCILM di FRED (scaricata una volta, fuori dal repository)."""
    try:
        return file_pubblici.scarica_e_leggi(URL_FRED, "fred", "DRTSCILM.csv", lambda b: leggi_fred(b.decode("utf-8", "replace")),
                                           INTESTAZIONI_FRED)
    except ValueError as e:
        raise SystemExit(f"SLOOS: il file DRTSCILM di FRED non si legge ({str(e)[:150]}). Il calcolo non va avanti senza: rilanciare il "
                         "lavoro (il file non letto non resta nella cache).") from e
