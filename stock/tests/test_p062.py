"""La prova 62 (la fine del silenzio degli analisti) senza rete: il caricatore del calendario del Nasdaq (la forma, i ritentativi, i mesi
in archivio fuori dal repository, i mesi vuoti non salvati), le esclusioni (società vuote, unità e diritti, fondi, parole intere, il
prezzo d'offerta di 10 dollari, le quotazioni dirette), le barre nei 5 giorni prima del prezzo, il calendario di Alpaca dal novembre 2015
(un calendario che parte tardi esclude, senza indici all'indietro), il primo giorno entro 5 giorni di borsa, la scadenza al 25° giorno o il
giorno di borsa dopo, l'ingresso al −3 e l'uscita al +1, i filtri di 5 dollari e 2 milioni, il tetto di 10 con la precedenza per lo
scambiato, la copertura con l'IWM nel simulatore, i costi (e i doppi), le letture (dall'ingresso all'uscita solo le operazioni eseguite),
lo Sharpe dell'esame oltre i contanti, le fermate senza FRED, senza il calendario o con il calendario di Alpaca che comincia tardi, e il
programma intero su dati finti (niente rete, niente prezzi veri: tutti i valori sono inventati)."""
import math
import shutil
from datetime import date

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import quotazioni
from stock.prove import p001, p027, p062
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.p062 import Evento, Quotazione
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import simula_conto

TASSI = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("2014-01-02", "2025-01-31")])
PB = 1e-4


def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


# --- il calendario del Nasdaq ----------------------------------------------------------------------------------------------------------
def risposta_di(righe, codice: int = 200) -> dict:
    """Una risposta finta del calendario, con la forma vista nella chiamata di prova (valori inventati)."""
    return {"data": {"priced": {"asOf": None, "headers": {"proposedTickerSymbol": "Symbol"},
                                "rows": [{"dealID": f"{i}-1", "proposedTickerSymbol": s, "companyName": n, "proposedExchange": "NASDAQ",
                                          "proposedSharePrice": "1.00", "sharesOffered": "1,000", "pricedDate": d,
                                          "dollarValueOfSharesOffered": "$1,000", "dealStatus": "Priced"}
                                         for i, (s, n, d) in enumerate(righe)] if righe is not None else None},
                     "upcoming": None, "filed": None, "withdrawn": None, "month": "1", "year": "2017", "totalResults": len(righe or [])},
            "message": None, "status": {"rCode": codice, "bCodeMessage": None, "developerMessage": None}}


class Risposta:
    def __init__(self, codice: int, dati=None):
        self.status_code, self._dati = codice, dati

    def json(self):
        if self._dati is None:
            raise ValueError("non è JSON")
        return self._dati


class Sessione:
    def __init__(self, risposte: dict):
        self.risposte = {k: list(v) for k, v in risposte.items()}
        self.chiesti = []

    def get(self, url, headers=None, timeout=None):
        self.chiesti.append((url, headers))
        mese = url.split("date=")[1]
        r = self.risposte[mese].pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def test_la_lettura_del_calendario():
    x = quotazioni.leggi(risposta_di([("AAAA", "Prima Inc.", "3/09/2017"), (" bbbb ", None, "12/1/2017")]), "2017-03")
    assert list(x.columns) == quotazioni.COLONNE and list(x["simbolo"]) == ["AAAA", "bbbb"] and list(x["nome"]) == ["Prima Inc.", ""]
    assert set(x["mese"]) == {"2017-03"} and list(x["data"]) == ["3/09/2017", "12/1/2017"]
    assert quotazioni.data_di("3/09/2017") == date(2017, 3, 9) and quotazioni.data_di("12/1/2017") == date(2017, 12, 1)
    assert quotazioni.data_di("") is None and quotazioni.data_di(None) is None and quotazioni.data_di("2017-03-09") is None
    assert quotazioni.leggi(risposta_di(None), "2017-03").empty and quotazioni.leggi(risposta_di([]), "2017-03").empty
    with pytest.raises(quotazioni.CalendarioRotto, match="senza «data»"):
        quotazioni.leggi({"data": None, "status": {"rCode": 200}}, "2017-03")
    with pytest.raises(quotazioni.CalendarioRotto, match="rCode 400"):
        quotazioni.leggi(risposta_di([], codice=400), "2017-03")
    assert quotazioni.mesi("2015-12", "2016-02") == ["2015-12", "2016-01", "2016-02"]
    n = quotazioni.numero
    assert n("10.00") == 10.0 and n("$17.50") == 17.5 and n("10,000,000") == 1e7 and n(" 0 ") == 0.0
    assert n("") is None and n(None) is None and n("-") is None and n("N/A") is None and n("14.00-16.00") is None and n("nan") is None
    assert len(quotazioni.mesi(p062.DAL_MESE, p062.AL_MESE)) == 109


def test_lo_scarico_i_ritentativi_l_archivio_e_i_mesi_vuoti(tmp_path):
    attese = []
    s = Sessione({"2017-01": [Risposta(503), requests.ConnectionError("rete"), Risposta(200),               # 200 senza JSON
                              Risposta(200, risposta_di([], codice=500)), Risposta(200, risposta_di([("AAAA", "A Inc.", "1/10/2017")]))],
                  "2017-02": [Risposta(200, risposta_di(None))],
                  "2017-03": [Risposta(200, risposta_di([("BBBB", "B Inc.", "3/02/2017"), ("CCCC", "C Inc.", "3/03/2017")]))]})
    df, info = quotazioni.calendario("2017-01", "2017-03", dati=tmp_path / "dati", sessione=s, dormi=attese.append)
    assert list(df["simbolo"]) == ["AAAA", "BBBB", "CCCC"]
    assert info["mesi"] == 3 and info["scaricati"] == 3 and info["in archivio"] == 0 and info["vuoti"] == ["2017-02"]
    assert attese[:4] == [2.0, 4.0, 8.0, 16.0]                                      # i ritentativi sempre più lenti
    cartella = tmp_path / "dati" / "nasdaq_quotazioni"
    assert sorted(f.name for f in cartella.iterdir()) == ["2017-01.csv", "2017-03.csv"]           # il mese vuoto non si salva
    ua = s.chiesti[0][1]["User-Agent"]
    assert ua.startswith("Mozilla/5.0") and "@" not in ua and s.chiesti[0][0].endswith("calendar?date=2017-01")
    # la volta dopo: i mesi in archivio non si chiedono, il mese vuoto sì
    s2 = Sessione({"2017-02": [Risposta(200, risposta_di([("DDDD", "D Inc.", "2/15/2017")]))]})
    df2, info2 = quotazioni.calendario("2017-01", "2017-03", dati=tmp_path / "dati", sessione=s2, dormi=lambda x: None)
    assert [u for u, _ in s2.chiesti] == [quotazioni.URL.format(mese="2017-02")]
    assert info2["in archivio"] == 2 and info2["scaricati"] == 1 and sorted(df2["simbolo"]) == ["AAAA", "BBBB", "CCCC", "DDDD"]
    # un mese che non risponde mai: un errore dopo tutti i tentativi, i mesi già salvati restano
    attese.clear()
    s3 = Sessione({"2017-04": [Risposta(503)] * quotazioni.TENTATIVI})
    with pytest.raises(quotazioni.CalendarioRotto, match="2017-04.*HTTP 503"):
        quotazioni.calendario("2017-01", "2017-04", dati=tmp_path / "dati", sessione=s3, dormi=attese.append)
    assert attese == [2.0, 4.0, 8.0, 16.0, 32.0] and len(list(cartella.glob("*.csv"))) == 3


# --- le esclusioni ----------------------------------------------------------------------------------------------------------------------
def test_le_esclusioni_societa_vuote_unita_e_fondi():
    m = p062.motivo_fuori
    for s, n in (("ABCD", "Alfa Acquisition Corp"), ("ABCD", "ALFA ACQUISITIONS CORP. II"), ("ABCD", "Alfa Merger Corp"),
                 ("ABCD", "Alfa SPAC Inc"), ("ABCDU", "Alfa Acquisition Corp")):
        assert m(s, n) == "società vuota", (s, n)
    for s, n in (("ABCDU", "Alfa Holdings Inc."), ("ABCDW", "Alfa"), ("ABCDR", "Alfa"), ("abcdeu", "Alfa"), ("ABC.U", "Alfa Capital"),
                 ("ABCD.WS", "Alfa"), ("ABC RT", "Alfa"), ("ABCD", "Alfa Units"), ("ABCD", "Alfa Unit Trust")):
        assert m(s, n) == "unità o diritti", (s, n)
    for s, n in (("ABCD", "Alfa Income Fund"), ("ABCD", "Alfa Funds Inc."), ("ABCD", "Alfa ETF Trust"), ("ABCD", "alfa etf")):
        assert m(s, n) == "fondo", (s, n)
    # parole intere: «Space», «Unity», «United», «Fundamental», «Mergers» no... «Mergers» sì (plurale)
    for s, n in (("ABCU", "Alfa Inc."), ("ABCW", "Alfa"), ("ABR", "Alfa"), ("ABCD", "Alfa Space Inc."), ("ABCD", "Unity Alfa Inc."),
                 ("ABCD", "United Alfa"), ("ABCD", "Fundamental Alfa"), ("BRK.B", "Alfa"), ("ABC.A", "Alfa"), ("ABCDE", "Alfa"),
                 ("ABCD", "Community Alfa"), ("ABCD", "Spacecraft Alfa")):
        assert m(s, n) is None, (s, n)
    assert m("ABCD", "Alfa Mergers Inc") == "società vuota"
    df = pd.DataFrame({"simbolo": ["AAAA", "AAAA", "", "BBBBU", "CCCC", "DDDD", "EEEE"],
                       "nome": ["A Inc.", "A Inc.", "X", "B Inc.", "C Acquisition Corp", "D Fund", "E Inc."],
                       "data": ["1/04/2017", "1/04/2017", "1/05/2017", "1/05/2017", "1/06/2017", "1/06/2017", "bah"],
                       "prezzo_offerta": ["15.00"] * 7, "azioni_offerte": ["1,000,000"] * 7})
    q, conta = p062.quotazioni_da(df)
    assert q == [Quotazione("AAAA", "A Inc.", date(2017, 1, 4))]
    assert conta["righe del calendario"] == 7 and conta["righe doppie"] == 1 and conta["senza simbolo o senza data"] == 2
    assert conta["società vuota"] == conta["unità o diritti"] == conta["fondo"] == 1 and conta["dentro"] == 1


def test_fuori_il_prezzo_di_10_dollari_e_le_quotazioni_dirette():
    o = p062.motivo_offerta
    assert o("10.00", "20,000,000") == o("$10", "1") == o("10.00", "0") == "prezzo d'offerta di 10 dollari"     # il primo motivo
    assert o("", "1,000,000") == o("N/A", "1,000,000") == o("0.00", "1") == o("12.00", "0") == o("12.00", "0.0") == "quotazione diretta"
    for prezzo, azioni in (("10.01", "1,000"), ("9.99", "1,000"), ("12.00", ""), ("12.00", "-"), ("100.00", "5")):
        assert o(prezzo, azioni) is None, (prezzo, azioni)
    df = pd.DataFrame({"simbolo": ["AAAA", "BBBB", "CCCC", "DDDD", "EEEE", "FFFF"],
                       "nome": ["A Inc.", "B Inc.", "C Inc.", "D Inc.", "E Acquisition Corp", "F Inc."],
                       "data": ["1/04/2017"] * 6,
                       "prezzo_offerta": ["10.00", "", "21.00", "18.00", "10.00", "10.50"],
                       "azioni_offerte": ["5,000,000", "0", "0", "2,000,000", "5,000,000", "1,000,000"]})
    q, conta = p062.quotazioni_da(df)
    assert [x.simbolo for x in q] == ["DDDD", "FFFF"]
    assert conta["prezzo d'offerta di 10 dollari"] == 1 and conta["quotazione diretta"] == 2 and conta["società vuota"] == 1   # E: il nome prima


# --- il primo giorno, la scadenza, l'ingresso e l'uscita -------------------------------------------------------------------------------
def test_il_primo_giorno_entro_5_giorni_di_borsa():
    cal = feriali("2019-01-02", "2019-03-29", senza=[date(2019, 1, 21)])         # una festa: il 21 gennaio
    pg = p062.primo_giorno
    lunedi = date(2019, 1, 14)
    assert pg([date(2019, 1, 10), lunedi], lunedi, cal) == lunedi                 # dal giorno del prezzo compreso
    assert pg([date(2019, 1, 10), date(2019, 1, 15)], lunedi, cal) == date(2019, 1, 15)
    # il 5° giorno di borsa dopo lunedì 14 (senza il 21): 15, 16, 17, 18, 22
    assert pg([date(2019, 1, 22)], lunedi, cal) == date(2019, 1, 22)
    assert pg([date(2019, 1, 23)], lunedi, cal) is None
    assert pg([date(2019, 1, 10)], lunedi, cal) is None                           # solo barre di prima: fuori
    sabato = date(2019, 1, 12)                                                    # un giorno del prezzo senza borsa: 14, 15, 16, 17, 18
    assert pg([date(2019, 1, 18)], sabato, cal) == date(2019, 1, 18) and pg([date(2019, 1, 22)], sabato, cal) is None


def test_la_scadenza_al_25_giorno_e_il_giorno_di_borsa_dopo():
    cal = feriali("2019-01-02", "2019-04-30", senza=[date(2019, 2, 18)])
    assert p062.scadenza(date(2019, 1, 14), cal) == date(2019, 2, 8)              # un venerdì di borsa
    assert p062.scadenza(date(2019, 1, 15), cal) == date(2019, 2, 11)             # sabato 9 → lunedì 11
    assert p062.scadenza(date(2019, 1, 24), cal) == date(2019, 2, 19)             # lunedì 18 festa → martedì 19
    assert p062.scadenza(date(2019, 4, 10), cal) is None                          # oltre il calendario


def test_l_ingresso_al_meno_3_e_l_uscita_al_piu_1():
    cal = feriali("2019-01-02", "2019-03-29", senza=[date(2019, 2, 8)])
    meno5, ing, usc = p062.intorno(date(2019, 2, 12), cal)                        # martedì 12; venerdì 8 senza borsa
    assert (meno5, ing, usc) == (date(2019, 2, 4), date(2019, 2, 6), date(2019, 2, 13))
    # alla fine del calendario: un'uscita che si eseguirebbe dopo resta aperta; il +1 oltre la fine: fuori
    assert p062.intorno(cal[-2], cal)[2] is None and p062.intorno(cal[-3], cal)[2] == cal[-2]
    assert p062.intorno(cal[-1], cal) is None
    # all'inizio: il −5 prima del calendario è fuori, non un indice all'indietro (che tornerebbe alla fine della lista)
    assert p062.intorno(cal[4], cal) is None and p062.intorno(cal[5], cal) == (cal[0], cal[2], cal[6])
    assert p062.intorno(date(2019, 4, 1), cal) is None                                # dopo il calendario


def _un_titolo(cal, g0, chiusura=10.0, dollari=3e6, senza=()):
    giorni = [d for d in cal if d >= g0 and d not in set(senza)]
    return giorni, {d: chiusura for d in giorni}, pd.Series(dollari, index=pd.Index(giorni))


def test_i_filtri_di_5_dollari_e_2_milioni_e_il_periodo():
    cal = feriali("2015-11-02", "2024-12-31")
    q = Quotazione("AAAA", "A Inc.", date(2019, 1, 15))
    giorni, ch, dol = _un_titolo(cal, date(2019, 1, 15))
    ev, st = p062.eventi([q], cal, {"AAAA": giorni}, {"AAAA": ch}, {"AAAA": dol})
    assert st == [(q, "passa i filtri")] and len(ev) == 1
    e = ev[0]
    assert (e.giorno0, e.scadenza, e.meno5, e.ingresso, e.uscita) == (date(2019, 1, 15), date(2019, 2, 11), date(2019, 2, 4),
                                                                      date(2019, 2, 6), date(2019, 2, 12))
    assert e.chiusura == 10.0 and e.dollari == pytest.approx(3e6)

    def stato(chiusura=10.0, dollari=None, senza=(), prezzo=date(2019, 1, 15)):
        g, c, d = _un_titolo(cal, date(2019, 1, 15), chiusura, 3e6, senza)
        if dollari is not None:
            d = dollari
        qq = Quotazione("AAAA", "A Inc.", prezzo)
        return p062.eventi([qq], cal, {"AAAA": g}, {"AAAA": c}, {"AAAA": d})[1][0][1]
    assert stato(chiusura=4.99) == "sotto 5 dollari" and stato(chiusura=5.0) == "passa i filtri"
    assert stato(senza=[date(2019, 2, 6)]) == "senza la barra all'ingresso"
    # lo scambiato medio dal giorno 0 al −3, tutti e due compresi: la media, non la mediana
    g = [d for d in cal if date(2019, 1, 15) <= d]
    dentro = [d for d in g if d <= date(2019, 2, 6)]
    assert len(dentro) == 17
    d1 = pd.Series(0.5e6, index=pd.Index(g))
    d1[date(2019, 1, 15)] = 2e6 * 17 - 0.5e6 * 16                                  # il giorno 0 porta la media a 2 milioni esatti
    assert stato(dollari=d1) == "passa i filtri"
    d1[date(2019, 1, 15)] -= 1.0
    assert stato(dollari=d1) == "sotto 2 milioni"
    d2 = pd.Series(3e6, index=pd.Index(g))
    d2[date(2019, 2, 7)] = 0.0                                                     # dopo il −3: non conta
    assert stato(dollari=d2) == "passa i filtri"
    # il periodo è sulla scadenza: dal 4 gennaio 2016 al 31 dicembre 2024
    assert stato(prezzo=date(2019, 1, 15)) == "passa i filtri"
    for prezzo, atteso in ((date(2015, 12, 7), "scadenza fuori dal periodo"), (date(2015, 12, 8), "passa i filtri"),
                           (date(2024, 12, 5), "passa i filtri"), (date(2024, 12, 6), "fuori dal calendario"),
                           (date(2024, 12, 9), "scadenza fuori dal periodo")):
        g, c, d = _un_titolo(cal, prezzo)
        qq = Quotazione("AAAA", "A Inc.", prezzo)
        ev2, st2 = p062.eventi([qq], cal, {"AAAA": g}, {"AAAA": c}, {"AAAA": d})
        assert st2[0][1] == atteso, prezzo
    assert ev2 == [] and p062.eventi([qq], cal, {}, {}, {})[1][0][1] == "senza prezzi"
    # 5 dicembre 2024 + 25 = 30 dicembre: entra, ma l'uscita si eseguirebbe nel 2025 → aperta alla fine
    g, c, d = _un_titolo(cal, date(2024, 12, 5))
    e = p062.eventi([Quotazione("AAAA", "A", date(2024, 12, 5))], cal, {"AAAA": g}, {"AAAA": c}, {"AAAA": d})[0][0]
    assert e.scadenza == date(2024, 12, 30) and e.uscita is None
    # 6 dicembre 2024 + 25 = 31 dicembre: il +1 è nel 2025, fuori dal calendario → fuori, e si conta
    g, c, d = _un_titolo(cal, date(2024, 12, 6))
    ev3, st3 = p062.eventi([Quotazione("AAAA", "A", date(2024, 12, 6))], cal, {"AAAA": g}, {"AAAA": c}, {"AAAA": d})
    assert ev3 == [] and st3[0][1] == "fuori dal calendario"
    # due quotazioni dello stesso simbolo con lo stesso primo giorno: una sola
    g, c, d = _un_titolo(cal, date(2019, 1, 17))
    qs = [Quotazione("AAAA", "A", date(2019, 1, 15)), Quotazione("AAAA", "A", date(2019, 1, 17))]
    assert [s for _, s in p062.eventi(qs, cal, {"AAAA": g}, {"AAAA": c}, {"AAAA": d})[1]] == ["passa i filtri", "doppione"]


def test_fuori_i_simboli_con_barre_nei_5_giorni_prima_del_prezzo():
    cal = feriali("2015-11-02", "2024-12-31", senza=[date(2019, 1, 21)])
    prezzo = date(2019, 1, 22)                                                    # i 5 giorni prima: 14, 15, 16, 17, 18 (il 21 festa)
    q = Quotazione("AAAA", "A Inc.", prezzo)

    def stato(primo):
        g, c, d = _un_titolo(cal, primo)
        return p062.eventi([q], cal, {"AAAA": g}, {"AAAA": c}, {"AAAA": d})[1][0][1]
    assert stato(date(2019, 1, 14)) == stato(date(2019, 1, 18)) == "barre nei 5 giorni prima del prezzo"
    assert stato(date(2019, 1, 22)) == "passa i filtri"
    # una barra più vecchia (un'altra azienda con lo stesso simbolo, sparita) non esclude: conta solo dal 14
    g, c, d = _un_titolo(cal, date(2019, 1, 22))
    g = [date(2018, 6, 1), date(2019, 1, 11)] + g
    assert p062.eventi([q], cal, {"AAAA": g}, {"AAAA": c}, {"AAAA": d})[1][0][1] == "passa i filtri"
    assert p062.barre_prima([date(2019, 1, 11)], prezzo, cal) is False and p062.barre_prima([date(2019, 1, 14)], prezzo, cal) is True
    with pytest.raises(ValueError, match="escono dal calendario"):
        p062.barre_prima([], date(2015, 11, 5), cal)


def test_un_calendario_che_parte_tardi_esclude_e_non_torna_alla_fine():
    """Il problema delle barre dello SPY (dal 2016-01-04): con le quotazioni del dicembre 2015 un indice all'indietro tornava alla fine
    della lista (ingresso nel dicembre 2024). Ora sono fuori, contate."""
    cal = feriali("2016-01-04", "2024-12-31")
    qs = [Quotazione("AAAA", "A", date(2015, 12, 8)), Quotazione("BBBB", "B", date(2016, 1, 6)),
          Quotazione("CCCC", "C", date(2016, 1, 11)), Quotazione("DDDD", "D", date(2016, 1, 12))]
    titoli = {q.simbolo: _un_titolo(feriali("2015-11-02", "2024-12-31"), q.prezzo_il) for q in qs}
    ev, st = p062.eventi(qs, cal, {s: t[0] for s, t in titoli.items()}, {s: t[1] for s, t in titoli.items()},
                         {s: t[2] for s, t in titoli.items()})
    assert [x for _, x in st] == ["fuori dal calendario", "fuori dal calendario", "passa i filtri", "passa i filtri"]
    # l'11 gennaio ha i 5 giorni prima (4-8 gennaio) nel calendario; la scadenza (5 febbraio) e la finestra anche
    assert [(e.simbolo, e.scadenza, e.meno5, e.ingresso) for e in ev] == [
        ("CCCC", date(2016, 2, 5), date(2016, 1, 29), date(2016, 2, 2)), ("DDDD", date(2016, 2, 8), date(2016, 2, 1), date(2016, 2, 3))]
    assert all(e.ingresso < date(2016, 3, 1) and e.meno5 < e.ingresso < e.scadenza for e in ev)      # niente nel dicembre 2024
    assert not p062.prima_nel_calendario(date(2016, 1, 8), cal) and p062.prima_nel_calendario(date(2016, 1, 11), cal)
    # il programma si ferma con un calendario che comincia dopo il 30 novembre 2015 (o che non arriva al 31 dicembre 2024)
    for c in (cal, feriali("2015-12-01", "2024-12-31"), feriali("2015-11-02", "2024-12-30"), []):
        with pytest.raises(SystemExit, match="deve cominciare entro il 2015-11-30 e arrivare al 2024-12-31"):
            p062.controlla_calendario(c)
    p062.controlla_calendario(feriali("2015-11-30", "2024-12-31"))
    f = p062.fonti_finte()
    tardi = p062.Fonti(f.calendario, lambda simboli: pytest.fail("prima dei prezzi ci si ferma"), lambda: cal, f.spy)
    with pytest.raises(SystemExit, match="va dal 2016-01-04"):
        p062.calcola_con(tardi, TASSI)


def test_i_giorni_di_borsa_sono_il_calendario_di_alpaca(monkeypatch):
    chiesti = []

    def calendario(inizio, fine):
        chiesti.append((inizio, fine))
        giorni = feriali("2015-11-02", "2025-01-10")
        return pd.DataFrame({"apertura": 0, "chiusura": 0}, index=pd.Index(giorni, name="data"))
    monkeypatch.setattr(p062.alpaca, "calendario", calendario)
    g = p062.giorni_di_borsa()
    assert chiesti == [(date(2015, 11, 1), date(2024, 12, 31))]
    assert g[0] == date(2015, 11, 2) and g[-1] == date(2024, 12, 31) and g == sorted(g)

    def rotto(inizio, fine):
        raise ConnectionError("Alpaca non risponde")
    monkeypatch.setattr(p062.alpaca, "calendario", rotto)
    with pytest.raises(SystemExit, match="calendario dei giorni di borsa di Alpaca.*ConnectionError"):
        p062.giorni_di_borsa()


# --- il tetto di 10 --------------------------------------------------------------------------------------------------------------------
def ev_(simbolo, ingresso, uscita, dollari=3e6):
    return Evento(simbolo, simbolo, ingresso, ingresso, ingresso, ingresso, ingresso, uscita, 10.0, dollari)


def test_il_tetto_di_10_con_la_precedenza_per_scambiato():
    g1, g2, g3, g4 = date(2020, 3, 2), date(2020, 3, 3), date(2020, 3, 4), date(2020, 3, 10)
    a = ev_("PRIMA", g1, g2)                                                      # esce alla chiusura di g2: lascia il posto
    b = ev_("SECONDA", g1, g4)                                                    # resta: tiene il posto
    dodici = [ev_(f"T{i:02d}", g2, g4, dollari=1e7 + (i // 2) * 1e6) for i in range(12)]    # a coppie con lo stesso scambiato
    ops, saltati, _, conteggi = p062.programma([a, b, *dodici])
    scelti = [e.simbolo for e in ops if e.ingresso == g2]
    assert len(scelti) == 9                                                       # 10 posti meno SECONDA
    assert scelti == ["T10", "T11", "T08", "T09", "T06", "T07", "T04", "T05", "T02"]         # prima lo scambiato, a parità l'alfabeto
    assert sorted(e.simbolo for e in saltati) == ["T00", "T01", "T03"]
    assert conteggi[1] == (g2, 12, 9, 9, 10)
    # il titolo ancora in mano non rientra; con i posti pieni le nuove si saltano
    c = ev_("T10", g3, date(2020, 3, 20))
    d = ev_("NUOVA", g3, date(2020, 3, 20))
    ops2, saltati2, gia2, _ = p062.programma([a, b, *dodici, c, d])
    assert gia2 == [c] and saltati2[-1] == d and len(ops2) == 11
    # una posizione aperta alla fine tiene il posto per sempre
    tutte = [ev_(f"A{i}", g1, None) for i in range(10)] + [ev_("DOPO", g4, None)]
    assert [e.simbolo for e in p062.programma(tutte)[1]] == ["DOPO"]


# --- la copertura con l'IWM nel simulatore ---------------------------------------------------------------------------------------------
def _barre(giorni, chiusure, aperture=None):
    c = np.asarray(chiusure, float)
    a = c * 0.99 if aperture is None else np.asarray(aperture, float)
    idx = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in giorni]).tz_localize("UTC")
    return pd.DataFrame({"open": a, "high": np.maximum(a, c) * 1.01, "low": np.minimum(a, c) * 0.99, "close": c, "dividendo": 0.0,
                         "frazionamento": 1.0}, index=idx)


def test_la_copertura_con_l_iwm():
    cal = feriali("2019-01-02", "2019-03-29")
    n = len(cal)
    iwm = _barre(cal, 150 + np.arange(n) * 0.1)
    tit = _barre(cal, 20 + np.arange(n) * 0.05)
    e = ev_("ABCD", cal[20], cal[24])
    reg = {}
    r = simula_conto({"ABCD": tit, "IWM": iwm}, p062.strategia([e], reg), Costi(), capitale=100_000, liquida_dopo=5, leva_massima=3.0)
    es = r.esecuzioni
    p, pf = tit["close"].iloc[20], iwm["close"].iloc[20]
    na = int(0.10 * 100_000 / p)
    m = int(na * p / pf)
    assert list(zip(es["giorno"], es["simbolo"], es["quantita"])) == [(cal[21], "IWM", -m), (cal[21], "ABCD", na),
                                                                       (cal[25], "ABCD", -na), (cal[25], "IWM", m)]
    assert es["prezzo"].tolist() == pytest.approx([iwm["open"].iloc[21], tit["open"].iloc[21], tit["open"].iloc[25], iwm["open"].iloc[25]])
    assert reg["coperture tolte"] == 0 and r.rifiutati == 0
    # l'acquisto che non parte (nessuna barra il giorno dopo): l'IWM si ricompra alla chiusura dopo, e si conta
    buco = tit.drop(tit.index[21])
    reg2 = {}
    r2 = simula_conto({"ABCD": buco, "IWM": iwm}, p062.strategia([e], reg2), Costi(), capitale=100_000, liquida_dopo=5, leva_massima=3.0)
    es2 = r2.esecuzioni
    assert list(zip(es2["giorno"], es2["simbolo"], es2["quantita"])) == [(cal[21], "IWM", -m), (cal[22], "IWM", m)]
    assert reg2["coperture tolte"] == 1 and r2.senza_barra == 1
    # un ingresso e un'uscita lo stesso giorno: l'IWM in un solo ordine (la somma); l'IWM scende a 100 dal giorno 22
    f = ev_("EFGH", cal[24], cal[30])
    altro = _barre(cal, 40 + np.arange(n) * 0.02)
    iwm2 = _barre(cal, np.where(np.arange(n) < 22, 150.0, 100.0))
    r3 = simula_conto({"ABCD": tit, "EFGH": altro, "IWM": iwm2}, p062.strategia([e, f]), Costi(), capitale=100_000, liquida_dopo=5,
                      leva_massima=3.0)
    es3 = r3.esecuzioni
    iw = es3[es3["simbolo"] == "IWM"]
    n2 = int(es3[(es3["simbolo"] == "EFGH") & (es3["giorno"] == cal[25])]["quantita"].iloc[0])
    m1, m2 = int(na * p / 150.0), int(n2 * altro["close"].iloc[24] / 100.0)
    assert list(iw["giorno"]) == [cal[21], cal[25], cal[31]] and list(iw["quantita"]) == [-m1, m1 - m2, m2]


def test_i_costi_e_i_costi_doppi():
    c = p062.costi_di(["ABCD", "IWM"], {})
    assert c["ABCD"] == p027.COSTI == Costi(mezzo_scarto=15 * PB, slittamento=5 * PB, per_azione=0.005, minima=1.0,
                                             massima_percentuale=0.01)
    assert c["IWM"] == Costi(mezzo_scarto=1 * PB, slittamento=0.5 * PB, prestito_annuo=0.005, per_azione=0.005, minima=1.0,
                             massima_percentuale=0.01)
    assert p062.costi_di(["IWM"], {"IWM": 0.6 * PB})["IWM"].mezzo_scarto == pytest.approx(0.3 * PB)     # misurato: la metà
    d = c["IWM"].raddoppiati()
    assert (d.mezzo_scarto, d.slittamento, d.prestito_annuo, d.per_azione, d.minima) == pytest.approx((2 * PB, 1 * PB, 0.01, 0.01, 2.0))
    d2 = c["ABCD"].raddoppiati()
    assert (d2.mezzo_scarto, d2.slittamento) == pytest.approx((30 * PB, 10 * PB))
    # nel simulatore: lo scarto pagato con i costi doppi è il doppio (stessi ordini)
    cal = feriali("2019-01-02", "2019-03-29")
    iwm, tit = _barre(cal, np.full(len(cal), 150.0)), _barre(cal, np.full(len(cal), 20.0))
    e = ev_("ABCD", cal[20], cal[24])
    ri = [simula_conto({"ABCD": tit, "IWM": iwm}, p062.strategia([e]), {"ABCD": x["ABCD"], "IWM": x["IWM"]}, capitale=100_000,
                       liquida_dopo=5, leva_massima=3.0) for x in (c, {k: v.raddoppiati() for k, v in c.items()})]
    assert list(ri[0].esecuzioni["quantita"]) == list(ri[1].esecuzioni["quantita"])
    assert ri[1].costo_scarto == pytest.approx(2 * ri[0].costo_scarto) and ri[1].commissioni == pytest.approx(2 * ri[0].commissioni)


def test_le_letture_il_titolo_meno_l_iwm():
    cal = feriali("2019-01-02", "2019-03-29")
    e = Evento("ABCD", "A", cal[0], cal[2], cal[20], cal[15], cal[17], cal[21], 10.0, 3e6)
    pa = {d: 10.0 + i for i, d in enumerate(cal)}
    pc = {d: 20.0 + i for i, d in enumerate(cal)}
    fa = {d: 100.0 for d in cal}
    fc = {d: 100.0 + i for i, d in enumerate(cal)}
    lt = p062.letture([e], [e], cal, {"ABCD": (pa, pc), "IWM": (fa, fc)}, {"ABCD": [cal[3], cal[18]]})
    r = lambda p, f, a, b: (p[cal[b]] / p[cal[a]] - 1) - (f[cal[b]] / f[cal[a]] - 1)
    assert lt["ordini"] == [(cal[20], pytest.approx(r(pa, fa, 18, 22)))]          # dall'apertura del −2 all'apertura del +2
    assert lt["finestra"] == [(cal[20], pytest.approx(r(pc, fc, 17, 21)))]        # dalla chiusura del −3 alla chiusura del +1
    assert lt["meno5"] == [(cal[20], pytest.approx(r(pc, fc, 15, 17)))]
    assert lt["da0"] == [(cal[20], pytest.approx(r(pc, fc, 2, 17)))]
    # «dall'ingresso all'uscita» solo sulle operazioni eseguite davvero: senza l'acquisto nel simulatore fuori, e si conta; le altre
    # letture restano (tutte le quotazioni che passano i filtri)
    for entrate in ({}, {"ABCD": [cal[3]]}, {"ABCD": [cal[22]]}, {"EFGH": [cal[18]]}):
        lt3 = p062.letture([e], [e], cal, {"ABCD": (pa, pc), "IWM": (fa, fc)}, entrate)
        assert lt3["ordini"] == [] and lt3["fuori"]["ordini: non eseguite"] == 1, entrate
        assert len(lt3["finestra"]) == len(lt3["meno5"]) == len(lt3["da0"]) == 1
    assert p062.eseguita(e, {"ABCD": [cal[19]]}) == cal[19] and p062.eseguita(e, {"ABCD": [cal[21]]}) == cal[21]
    assert p062.entrate(pd.DataFrame({"giorno": [cal[5], cal[3], cal[4], cal[6]], "simbolo": ["A", "A", "IWM", "A"],
                                      "quantita": [5, 3, -2, -8], "etichetta": ["ingresso", "ingresso", "copertura", "uscita"]})) == {
        "A": [cal[3], cal[5]]}
    aperta = Evento("ABCD", "A", cal[0], cal[2], cal[-1], cal[-6], cal[-4], None, 10.0, 3e6)
    lt2 = p062.letture([aperta], [aperta], cal, {"ABCD": (pa, pc), "IWM": (fa, fc)}, {"ABCD": [cal[-3]]})
    assert lt2["ordini"] == [] and lt2["finestra"] == [] and len(lt2["meno5"]) == 1
    assert lt2["fuori"]["ordini: aperte alla fine"] == 1 and lt2["fuori"]["finestra: senza prezzi o oltre la fine"] == 1


# --- l'esame ---------------------------------------------------------------------------------------------------------------------------
def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    cal = [d.date() for d in pd.bdate_range("2016-01-04", "2024-12-31")]
    cassa = contanti(cal, TASSI)
    rng = np.random.default_rng(62)
    rumore = rng.normal(0, 1e-5, len(cassa))
    g = cassa + (rumore - rumore.mean())                               # i soli contanti, con un rumore piccolo e a media zero
    spy_r = cassa + 0.0008 + rng.normal(0, 0.01, len(cassa))
    miscela = pd.Series(rng.normal(3e-4, 0.005, len(cassa)), index=cassa.index)
    miscela = miscela[miscela.index >= date(2016, 11, 1)]
    tutte = {"P025_miscela": miscela, "X": pd.Series(rng.normal(0, 0.01, len(cassa)), index=cassa.index), p062.NOME: g}
    c = {"g": {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}, "spy": spy_r}
    e, mi = p062.esami(c, tutte, TASSI)
    assert sr(g) > 10 > sr(spy_r)                                      # sui rendimenti grezzi i contanti passerebbero
    assert not e["condizioni"][0] and not e["passa"]                   # oltre i contanti no
    o = oltre_i_contanti(g, TASSI)
    assert e["go"]["costi"].equals(o) and e["spy_o"].equals(oltre_i_contanti(spy_r, TASSI))
    assert e["ast"]["t_sharpe"] == pytest.approx(asticella.sharpe(o) * math.sqrt(len(o)))
    assert mi["sr_miscela"] == pytest.approx(sr(oltre_i_contanti(miscela, TASSI)))
    assert mi["corr"] == pytest.approx(float(np.corrcoef(miscela, g.loc[miscela.index])[0, 1])) and mi["entra"] == all(mi["condizioni"])


# --- le fermate ------------------------------------------------------------------------------------------------------------------------
def test_senza_fred_o_senza_il_calendario_ci_si_ferma(tmp_path, monkeypatch):
    monkeypatch.setattr(p062, "RISULTATI", tmp_path / "P062_risultati.md")

    def rotta(chi):
        def f(*a, **k):
            raise ConnectionError(f"{chi} non risponde")
        return f
    monkeypatch.setattr(p062, "dtb3", rotta("FRED"))
    monkeypatch.setattr(quotazioni, "calendario", lambda *a, **k: pytest.fail("prima del calendario ci si ferma"))
    monkeypatch.setattr(p062, "scarica", lambda *a, **k: pytest.fail("prima di Alpaca ci si ferma"))
    monkeypatch.setattr(p062.alpaca, "calendario", lambda *a, **k: pytest.fail("prima di Alpaca ci si ferma"))
    with pytest.raises(SystemExit, match="DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p062.main()
    monkeypatch.setattr(p062, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))           # non copre il 2015-2024
    with pytest.raises(SystemExit, match="non copre"):
        p062.main()
    monkeypatch.setattr(p062, "dtb3", lambda: TASSI)
    monkeypatch.setattr(quotazioni, "calendario", rotta("Nasdaq"))
    with pytest.raises(SystemExit, match="calendario delle quotazioni del Nasdaq.*Nasdaq non risponde"):
        p062.main()

    def mai(mese, sessione=None, dormi=None):
        raise quotazioni.CalendarioRotto(f"il calendario del Nasdaq non risponde per {mese}")
    monkeypatch.setattr(quotazioni, "calendario", TUTTO_IL_CALENDARIO)
    monkeypatch.setattr(quotazioni, "chiedi", mai)
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    with pytest.raises(SystemExit, match="CalendarioRotto.*2015-12"):
        p062.main()
    vuoti = [f"2016-{m:02d}" for m in range(1, 5)]
    monkeypatch.setattr(quotazioni, "calendario",
                        lambda *a, **k: (pd.DataFrame(columns=quotazioni.COLONNE), {"mesi": 109, "in archivio": 0, "scaricati": 109,
                                                                                   "vuoti": vuoti, "cartella": "-"}))
    with pytest.raises(SystemExit, match="4 mesi senza quotazioni"):
        p062.main()
    monkeypatch.setattr(quotazioni, "calendario", lambda *a, **k: p062.fonti_finte().calendario())
    monkeypatch.setattr(p062.alpaca, "calendario", rotta("il calendario di Alpaca"))          # prima dei prezzi
    with pytest.raises(SystemExit, match="calendario dei giorni di borsa di Alpaca.*il calendario di Alpaca non risponde"):
        p062.main()
    monkeypatch.setattr(p062.alpaca, "calendario", lambda *a, **k: pd.DataFrame(
        {"apertura": 0, "chiusura": 0}, index=pd.Index(feriali("2016-01-04", "2024-12-31"))))     # comincia tardi: ci si ferma
    with pytest.raises(SystemExit, match="deve cominciare entro il 2015-11-30"):
        p062.main()
    monkeypatch.setattr(p062.alpaca, "calendario", lambda *a, **k: pd.DataFrame(
        {"apertura": 0, "chiusura": 0}, index=pd.Index(feriali("2015-11-02", "2024-12-31"))))
    monkeypatch.setattr(p062, "scarica", rotta("Alpaca"))
    with pytest.raises(SystemExit, match="Alpaca \\(le barre al giorno\\)"):
        p062.main()
    monkeypatch.setattr(p062, "scarica", lambda *a, **k: ["QAAB"])                                  # un errore passeggero
    with pytest.raises(SystemExit, match="errori passeggeri di Alpaca per 1 titoli \\(QAAB\\)"):
        p062.main()
    assert not (tmp_path / "P062_risultati.md").exists()
    finti, fonte = p062.tassi_dei_buoni(finta=True)                                                 # la prova locale: niente FRED
    assert (finti == 2.0).all() and "finto" in fonte


TUTTO_IL_CALENDARIO = quotazioni.calendario


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P062_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)                         # carica_serie e salva_serie: nella cartella finta
    monkeypatch.setattr(p062, "RISULTATI", tmp_path / "P062_risultati.md")
    monkeypatch.setattr(p062, "fonti_vere", p062.fonti_finte)
    monkeypatch.setattr(p062, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p062.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p062, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p062.main()

    c = tenuto["c"]
    gc = c["g"]["costi"]
    salvata = pd.read_csv(tmp_path / "serie" / f"{p062.NOME}.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy())
    misc = p001.carica_serie()["P025_miscela"]
    comuni = misc.index.intersection(gc.index)
    m = pd.read_csv(tmp_path / "serie" / f"{p062.NOME_MISCELA}.csv", index_col=0)["rendimento"]
    assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    d = gc - c["zero"]["costi"]
    assert (d >= -1e-15).all() and d.mean() > 0                        # i contanti al tasso, non oltre i contanti
    assert len(viste) == 1 and set(viste[0][1]) == prima | {p062.NOME, p062.NOME_MISCELA}
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(gc, TASSI).to_numpy())
    # le righe speciali del calendario finto
    co = c["conta"]
    assert co["società vuota"] == 3 and co["unità o diritti"] == 5 and co["fondo"] == 2 and co["righe doppie"] == 1
    assert co["senza simbolo o senza data"] == 1 and co["prezzo d'offerta di 10 dollari"] == 1 and co["quotazione diretta"] == 2
    stato = {q.simbolo: s for q, s in c["stati"]}
    assert stato["MANC"] == "senza prezzi" and stato["TARD"] == "nessuna barra entro 5 giorni di borsa"
    assert stato["BASS"] == "sotto 5 dollari" and stato["POCO"] == "sotto 2 milioni" and stato["BUCO"] == "senza la barra all'ingresso"
    assert stato["SPAZ"] == stato["UNTY"] == "passa i filtri" and not {"DIEC", "DIRE", "NOPR"} & set(stato)
    assert stato["PRIM"] == "barre nei 5 giorni prima del prezzo" and stato["FINE"] == "fuori dal calendario"
    assert c["dirette"]["dentro"] == ["SPOT"] and c["cal"][0] == date(2015, 11, 2) and c["cal"][-1] == date(2024, 12, 31)
    assert sum(c["per_anno_cal"].values()) == co["righe del calendario"]               # tutte le righe finte hanno la data
    assert all(date(2016, 1, 4) <= e.scadenza <= date(2024, 12, 31) and e.meno5 < e.ingresso < e.scadenza for e in c["eventi"])
    assert c["senza"] == ["MANC (FileNotFoundError)"]
    tt = [e for e in c["eventi"] if e.simbolo.startswith("TT")]
    assert len({e.ingresso for e in tt}) == 1 and len(tt) == 12
    saltati_tt = sorted(e.simbolo for e in c["saltati"] if e.simbolo.startswith("TT"))
    assert saltati_tt and saltati_tt == [f"TT{i:02d}" for i in range(1, len(saltati_tt) + 1)]      # i meno scambiati
    # la copertura: SPAR non si compra (sparisce al −3), LIQD si compra e sparisce; nessun ordine rifiutato
    r = c["out"]["costi"]
    es = r.esecuzioni
    assert c["registro"]["coperture tolte"] >= 1 and "LIQD" in r.liquidati and r.rifiutati == 0
    assert not len(es[es["simbolo"] == "SPAR"]) and (es["simbolo"] == p062.FONDO).any()
    # «dall'ingresso all'uscita»: le sole operazioni con l'acquisto partito nel simulatore con i costi (SPAR no)
    lt = c["letture"]
    fatte = sum(p062.eseguita(op, p062.entrate(es)) is not None for op in c["ops"])
    assert fatte == int(((es["etichetta"] == "ingresso") & (es["quantita"] > 0)).sum()) < len(c["ops"])
    assert lt["fuori"]["ordini: non eseguite"] == len(c["ops"]) - fatte >= 1
    assert len(lt["ordini"]) + sum(v for k, v in lt["fuori"].items() if k.startswith("ordini: ") and k != "ordini: non eseguite") == fatte
    assert es["giorno"].min() >= date(2015, 12, 1) and r.valore.index.max() <= date(2024, 12, 31)
    unitario = [x.costo_scarto / float((x.esecuzioni["quantita"].abs() * x.esecuzioni["prezzo"]).sum())
                for x in (r, c["out"]["costi doppi"])]                 # lo scarto per dollaro scambiato: il doppio
    assert 1.9 < unitario[1] / unitario[0] < 2.1
    testo = (tmp_path / "P062_risultati.md").read_text()
    assert "DA CHIUDERE" not in testo and "Ambiguità chiuse il 4 dicembre 2026" in testo
    for pezzo in ("# Prova 62 — risultati", "ambiguità chiuse così", "## I dati", "## L'esame da sola",
                  "**Esito da sola**", "Esito della miscela", "L'alfa contro lo SPY", "Sharpe contro quello dello SPY come differenza",
                  "Senza il mese migliore", "Il titolo meno l'IWM dall'ingresso all'uscita", "dalla chiusura del −3 alla chiusura del +1",
                  "Se il guadagno arriva prima del nostro ingresso", "Fino al 2019", "Il tetto dei 10", "I costi pagati",
                  "Fuori per le regole", "MANC (FileNotFoundError)", "## Esito", "Nel conto: 2 prove",
                  "Le quotazioni del calendario per anno", "prezzo d'offerta di 10 dollari 1", "quotazione diretta 2",
                  "fuori dal calendario 1", "barre nei 5 giorni prima del prezzo 1", "Le quotazioni dirette note rimaste dentro",
                  "ordini: non eseguite", "le sole operazioni eseguite davvero"):
        assert pezzo in testo, pezzo
    # le letture dal −5 e dal giorno 0 con le stesse divisioni: per anno della scadenza, fino al 2019 e dal 2020
    for inizio in ("* **Se il guadagno arriva prima del nostro ingresso, dalla chiusura del −5", "* **Dalla chiusura del giorno 0",
                   "* **Il titolo meno l'IWM dall'ingresso all'uscita", "* **Lo stesso dalla chiusura del −3"):
        riga = next(r for r in testo.split("\n") if r.startswith(inizio))
        assert "Per anno della scadenza: 2016:" in riga and "Fino al 2019:" in riga and "dal 2020:" in riga, inizio
    riga = next(r for r in testo.split("\n") if r.startswith("* **Le quotazioni del calendario per anno"))
    assert all(f"{y}: " in riga for y in range(2015, 2025))
    esame = testo.split("## L'esame da sola")[1].split("## Da leggere")[0]
    assert "nan" not in esame


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p062, "RISULTATI", tmp_path / "P062_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "scarica", "prepara_titolo", "fonti_vere", "comprare_e_tenere"):
        monkeypatch.setattr(p062, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(p062.alpaca, "calendario", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(quotazioni, "calendario", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p062.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P062_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
