"""Test del lotto 6 del banco di prova (`stock/prove/banco_lotto6.py`, schede I90, I122, I145, I108; non registrate I92 e I51) e dei
caricatori nuovi (`stock/dati/wikipedia.py`, `scissioni.py`, `riacquisti.py`, `volumi.py`): numeri calcolati a mano su dati piccoli, il
verso delle schede, niente dopo la decisione, niente del periodo chiuso, la rete della I108 controllata con le derivate fatte a mano, e
le prove finte del banco che girano. Senza rete."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from stock.dati import archivio, riacquisti, scissioni, volumi, wikipedia
from stock.dati import notizie as archivio_notizie
from stock.prove import banco
from stock.prove import banco_lotto6 as l6

RADICE = Path(__file__).resolve().parents[2]
NY = ZoneInfo("America/New_York")
SPY = banco.SPY


@pytest.fixture(autouse=True)
def conti_puliti():
    l6.CONTATI.clear()
    l6.INFO.clear()
    yield
    l6.CONTATI.clear()
    l6.INFO.clear()


def feriali(a: str, b: str) -> list[date]:
    return [d.date() for d in pd.bdate_range(a, b)]


def ny(g: date, ora: int, minuto: int = 0) -> pd.Timestamp:
    return pd.Timestamp(datetime.combine(g, time(ora, minuto)), tz=NY).tz_convert("UTC")


def _fonti():
    f = banco.fonti_finte()
    cal = [g for g in f.giorni() if g <= banco.FINO]
    fini = [g for g in f.fini if g <= banco.FINO]

    def membri_di(g):
        return banco.membri_al(g, fini, f.membri)
    simboli = sorted(set().union(*[membri_di(g) for g in fini]) | {SPY})
    return f, cal, membri_di, simboli


def _dati_finti(codice: str, p_extra=None):
    f, cal, membri_di, simboli = _fonti()
    idea = banco.SEGNALI[codice]
    barre, rett, _, _, _ = banco.carica_prezzi(f, simboli, cal)
    extra, _ = banco.taglia_extra(idea.carica(finta=True, simboli=simboli))
    return cal, membri_di, simboli, barre, rett, extra


# --- la registrazione e le idee non registrate ---------------------------------------------------------------------------------------
def test_le_quattro_idee_registrate_come_dicono_le_schede():
    assert l6.REGISTRATE == ("I90", "I122", "I145", "I108")
    attese = {"I90": ("C", "entrate e uscite dagli indici"), "I122": ("C", "comunicato"), "I145": ("A", "volume insolito"),
              "I108": ("A", "apprendimento automatico (nuova)")}
    for codice, (forma, famiglia) in attese.items():
        idea = banco.SEGNALI[codice]
        p = idea.parametri
        assert idea.forma == forma and p["verso"] == 1 and p["famiglia"] == famiglia and idea.carica is not None, codice
        assert (banco.CARTELLA / Path(p["scheda"]).name).exists(), codice
        banco.verifica_parametri(forma, p)
    p90 = banco.SEGNALI["I90"].parametri
    assert p90["giorni"] == 756 and p90["universo"] is None and p90["prezzo_minimo"] == 5.0
    scheda = (banco.CARTELLA / "SCHEDA_I90.md").read_text()
    assert "**N = 756**" in scheda and "almeno 5 dollari" in scheda
    p122 = banco.SEGNALI["I122"].parametri
    assert p122["universo"] == "sp500" and p122["soglia"] == 0.05 and p122["finestra"] == (6, 30) and p122["dopo_la_data"] == 16
    scheda = (banco.CARTELLA / "SCHEDA_I122.md").read_text()
    assert "**almeno il 5%**" in scheda and "**da 6 a 30 giorni di" in scheda and "**16° giorno di borsa dopo la data prevista**" in scheda
    assert banco.SEGNALI["I145"].parametri["passo"] == "settimana"
    p108 = banco.SEGNALI["I108"].parametri
    assert p108["passo"] == "mese" and p108["strati"] == (32, 16, 8) and p108["reti"] == 10 and p108["epoche"] == 100
    assert p108["pazienza"] == 5 and p108["lotto"] == 10000 and p108["l1"] == (1e-5, 1e-4, 1e-3) and p108["passi"] == (0.001, 0.01)
    assert len(l6.CARATTERISTICHE) == p108["caratteristiche"] == 20
    scheda = (banco.CARTELLA / "SCHEDA_I108.md").read_text()
    for c in l6.CARATTERISTICHE:
        assert c in scheda, c
    # il file è uno di quelli che `banco.carica_lotti` importa (le prove dalla riga di comando, sotto, lo confermano); qui non si chiama,
    # per non registrare nello stesso processo le idee degli altri lotti
    assert Path(l6.__file__).name.startswith("banco_lotto") and Path(l6.__file__).parent == Path(banco.__file__).parent


def test_le_idee_non_registrate_dicono_l_allargamento_che_serve():
    assert set(l6.NON_REGISTRATE) == {"I92", "I51"} and not set(l6.NON_REGISTRATE) & set(banco.SEGNALI)
    assert "16:15" in l6.NON_REGISTRATE["I92"] and "asta d'apertura" in l6.NON_REGISTRATE["I92"]
    assert "valore assoluto dello scarto" in l6.NON_REGISTRATE["I92"]
    assert "asta d'apertura del giorno di borsa dopo" in l6.NON_REGISTRATE["I51"] and "SEC_CONTATTO" in l6.NON_REGISTRATE["I51"]
    for codice in ("I92", "I51"):
        assert "nessuna delle cinque senza cambiarla" in l6.NON_REGISTRATE[codice].lower()
        assert "Nessuna delle cinque senza cambiarla" in (banco.CARTELLA / f"SCHEDA_{codice}.md").read_text()
        assert l6.ambiguita_di(codice) == []
    # il banco non ha davvero un'uscita all'apertura per la forma C all'asta: con N = 1 l'uscita è l'asta di chiusura del giorno dopo
    cal = feriali("2019-06-03", "2019-06-14")
    pronti, _ = banco.programma_eventi([banco.Evento("AAA", datetime(2019, 6, 5, 15, 0))], cal, 1, lambda g: {"AAA"}, "sp500",
                                       ["AAA", SPY], 1, asta=True)
    (x,) = pronti[date(2019, 6, 4)]
    assert (x.ingresso, x.uscita) == (date(2019, 6, 5), date(2019, 6, 6)) and banco.PASSI_AMMESSI["C"] == ("giorno",)


def test_le_ambiguita_e_le_verifiche():
    for codice in l6.REGISTRATE:
        testi = banco.ambiguita_idea(codice)
        assert any("lotto 6" in t for t in testi) and any("La verifica delle fonti" in t for t in testi) and len(testi) >= 4, codice
        assert "8 dicembre 2026" in l6.VERIFICHE[codice]
    assert any("fine del mese dello stacco" in t for t in l6.ambiguita_di("I90"))
    assert any("Tre errori del codice pubblico" in t for t in l6.ambiguita_di("I108"))
    assert not set(l6.ambiguita_di("I90")[1:-1]) & set(l6.ambiguita_di("I145"))
    for testo in [t for _, t in l6.AMBIGUITA] + list(l6.NON_REGISTRATE.values()) + list(l6.VERIFICHE.values()):
        assert "@" not in testo                                                    # nessun indirizzo email nei file


# --- il caricatore di Wikipedia ------------------------------------------------------------------------------------------------------
def _risposta_wikidata(righe) -> bytes:
    b = []
    for item, ticker, exch, article in righe:
        x = {"item": {"type": "uri", "value": f"http://www.wikidata.org/entity/{item}"},
             "ticker": {"type": "literal", "value": ticker}, "exch": {"type": "uri", "value": f"http://www.wikidata.org/entity/{exch}"}}
        if article:
            x["article"] = {"type": "uri", "value": article}
        b.append(x)
    return json.dumps({"head": {"vars": ["item", "ticker", "exch", "article"]}, "results": {"bindings": b}}).encode()


def test_wikipedia_le_pagine_una_sola_per_simbolo(tmp_path):
    r = _risposta_wikidata([("Q312", "AAPL", "Q82059", "https://en.wikipedia.org/wiki/Apple_Inc."),
                            ("Q35476", "T", "Q13677", "https://en.wikipedia.org/wiki/AT%26T"),
                            ("Q95", "GOOGL", "Q82059", "https://en.wikipedia.org/wiki/Google"),
                            ("Q20800404", "GOOGL", "Q82059", "https://en.wikipedia.org/wiki/Alphabet_Inc."),
                            ("Q1", "NOPG", "Q13677", None),
                            ("Q380", "META", "Q82059", "https://en.wikipedia.org/wiki/Meta_Platforms"),
                            ("Q380", "FB", "Q82059", "https://en.wikipedia.org/wiki/Meta_Platforms")])
    tab = wikipedia.pagine(radice=tmp_path, contenuto=r)
    assert tab.attrs["letto"] and (tmp_path / "wikipedia" / "pagine.csv.gz").exists()
    per, conti = wikipedia.pagina_per_simbolo(tab, ["AAPL", "T", "GOOGL", "NOPG", "FB", "META", "ZZZ"])
    assert per == {"AAPL": "Apple_Inc.", "T": "AT&T", "FB": "Meta_Platforms", "META": "Meta_Platforms"}
    assert conti == {"una pagina": 4, "senza pagina": 2, "più di una pagina": 1}
    again = wikipedia.pagine(radice=tmp_path)                                    # dalla cartella dei dati, con la data della lettura
    assert again.attrs["letto"] == tab.attrs["letto"] and len(again) == len(tab)
    with pytest.raises(ValueError, match="colonne"):
        wikipedia.leggi_pagine(json.dumps({"head": {"vars": ["x"]}, "results": {"bindings": []}}).encode())
    with pytest.raises(archivio.CartellaVietata):
        wikipedia.pagine(radice=RADICE / "stock" / "dati_dentro", contenuto=r)


def test_wikipedia_le_visite_i_giorni_mancanti_a_zero_e_niente_dal_2025(tmp_path):
    items = [{"project": "en.wikipedia", "article": "X", "granularity": "daily", "timestamp": f"{g:%Y%m%d}00", "access": "all-access",
              "agent": "user", "views": v} for g, v in [(date(2015, 7, 1), 10), (date(2015, 7, 3), 30), (date(2025, 1, 1), 999)]]
    s = wikipedia.leggi_visite(json.dumps({"items": items}).encode())
    assert dict(s) == {date(2015, 7, 1): 10, date(2015, 7, 3): 30}
    tab = wikipedia.tabella_da_csv("simbolo,elemento,borsa,pagina\nAAA,Q1,NYSE,Pagina_A\nBBB,Q2,NYSE,Pagina_A\nCCC,Q3,NYSE,\n")
    v, info = wikipedia.tabella_visite(["AAA", "BBB", "CCC"], radice=tmp_path, tab=tab, leggi=lambda pg: s)
    assert list(v.columns) == ["AAA", "BBB"] and v.index[0] == pd.Timestamp("2015-07-02", tz="UTC")     # pubblico il giorno dopo
    assert v.index[-1] == pd.Timestamp("2025-01-01", tz="UTC") and len(v) == (date(2024, 12, 31) - date(2015, 7, 1)).days + 1
    assert list(v["AAA"].iloc[:4]) == [10, 0, 30, 0] and info["senza pagina"] == 1 and info["pagine lette"] == 1


def test_wikipedia_le_richieste_429_e_404(monkeypatch):
    class R:
        def __init__(self, codice, testo=b"", attesa=None):
            self.status_code, self.content, self.headers = codice, testo, ({"Retry-After": attesa} if attesa else {})
    attese = []
    monkeypatch.setattr(wikipedia.time, "sleep", lambda x: attese.append(x))
    monkeypatch.setattr(wikipedia.requests, "get", lambda *a, **k: R(429, attesa="7"))
    with pytest.raises(wikipedia.Rifiutato, match="contatto per il User-Agent"):
        wikipedia._chiedi("https://wikimedia.org/x")
    assert attese == [7.0] * wikipedia.TENTATIVI
    risposte = iter([R(429), R(200, b'{"items": []}')])
    monkeypatch.setattr(wikipedia.requests, "get", lambda *a, **k: next(risposte))
    assert wikipedia._chiedi("https://wikimedia.org/x") == b'{"items": []}'
    monkeypatch.setattr(wikipedia.requests, "get", lambda *a, **k: R(404))
    assert wikipedia._chiedi("https://wikimedia.org/x", vuoto_se_404=True) is None
    with pytest.raises(SystemExit, match="non risponde"):
        wikipedia._chiedi("https://wikimedia.org/x")


# --- i caricatori delle scissioni, dei riacquisti e dei volumi -------------------------------------------------------------------------
def test_scissioni_dall_archivio_e_la_chiusura_del_primo_giorno():
    az = {"AAA": pd.DataFrame({"data": [date(2017, 3, 1), date(2019, 5, 2), date(2025, 1, 6), date(2019, 6, 3)],
                               "tipo": ["dividendo", "scissione", "scissione", "scissione"], "rapporto": [1.0, 0.5, 1.0, 0.2],
                               "importo": [0.3, 0.0, 0.0, 0.0], "nuovo": ["", "NEWA", "NEWX", ""]}),
          "BBB": pd.DataFrame({"data": [date(2019, 5, 2)], "tipo": ["scissione"], "rapporto": [0.25], "importo": [0.0],
                               "nuovo": ["NEWB"]})}
    t = scissioni.dall_archivio(["AAA", "BBB", "CCC"], leggi=az.get)
    assert [tuple(x) for x in t.itertuples(index=False)] == [("AAA", "NEWA", date(2019, 5, 2), 0.5), ("BBB", "NEWB", date(2019, 5, 2), 0.25)]
    barre = pd.DataFrame({"open": [9.0, 10.0], "close": [9.5, 4.0]},
                         index=pd.DatetimeIndex(["2019-05-01T04:00:00Z", "2019-05-02T04:00:00Z"]))
    assert scissioni.chiusura_del_giorno(barre, date(2019, 5, 2)) == 4.0
    assert math.isnan(scissioni.chiusura_del_giorno(barre, date(2019, 5, 3))) and math.isnan(scissioni.chiusura_del_giorno(None, date(2019, 5, 2)))
    tab = scissioni.tabella(["AAA", "BBB"], scarica=False, leggi_azioni=az.get, leggi_barre={"NEWA": barre}.get)
    assert tab.index[0] == pd.Timestamp("2019-05-02 16:00", tz=NY) and tab["chiusura"].iloc[0] == 4.0 and math.isnan(tab["chiusura"].iloc[1])


def test_riacquisti_le_parole_e_l_archivio(tmp_path, monkeypatch):
    for sì in ("AAPL Board Authorizes $90B Buyback", "XYZ announces share repurchase", "Board approved a stock buy-back; repurchase plan",
               "BUYBACK ANNOUNCED"):
        assert riacquisti.titolo_di_riacquisto(sì), sì
    for no in ("XYZ completes buyback", "Repurchase agreement rates rise", "Board authorizes dividend"):
        assert not riacquisti.titolo_di_riacquisto(no), no
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path))
    righe = {(2019, 5): [("2019-05-01T12:00:00Z", "AAA", "AAA authorizes $2 billion buyback", "about 5% of shares"),
                         ("2019-05-02T12:00:00Z", "AAA BBB", "AAA earnings beat", "buyback authorized in the summary"),
                         ("2019-05-03T12:00:00Z", "CCC", "CCC approves repurchase", "")],
             (2024, 12): [("2025-01-01T03:00:00Z", "AAA", "AAA announces buyback", ""),        # le 22 del 31 dicembre a New York: resta
                          ("2025-01-01T06:00:00Z", "AAA", "AAA announces buyback", "")]}       # l'1 del 1° gennaio a New York: tolta
    for (a, m), rr in righe.items():
        f = archivio_notizie._file(a, m)
        f.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rr, columns=["creata", "simboli", "titolo", "riassunto"]).assign(id=range(len(rr))).to_csv(f, index=False,
                                                                                                                compression="gzip")
    t = riacquisti.notizie({"AAA"}, mesi=[(2019, 5), (2024, 12)])
    assert list(t.index) == [pd.Timestamp("2019-05-01T12:00:00Z"), pd.Timestamp("2025-01-01T03:00:00Z")]
    assert t["riassunto"].iloc[0] == "about 5% of shares" and t["simboli"].iloc[0] == ("AAA",)
    with pytest.raises(SystemExit, match="p028b"):
        riacquisti.notizie({"AAA"}, mesi=[(2019, 5), (2019, 6)])


def test_volumi_e_settori():
    b = pd.DataFrame({"close": [1.0, 2.0, 3.0], "volume": [100.0, 0.0, 50.0]},
                     index=pd.DatetimeIndex(["2024-12-30T05:00:00Z", "2024-12-31T05:00:00Z", "2025-01-02T05:00:00Z"]))
    v = volumi.volumi(["AAA", "BBB"], leggi={"AAA": b}.get)
    assert list(v.columns) == ["AAA"] and dict(v["AAA"]) == {date(2024, 12, 30): 100.0, date(2024, 12, 31): 0.0}
    sic = volumi.settori()
    assert sic[1800] == 2834 and len(sic) > 5000                                     # ABT (cik 1800) nella prova 31: 2834


# --- I90: le società staccate che restano fuori dall'indice -------------------------------------------------------------------------
def _membri_90(g: date) -> set[str]:
    base = {"ORA", "ORB", "ORC", "ORD", "ORE", "ORF", "ORG"}
    if g >= date(2019, 5, 31):
        base |= {"NEWB"}                                                             # NEWB entra nell'indice il mese dello stacco
    return base if g >= date(2016, 1, 29) else set()


def _tab_90(righe):
    t = pd.DataFrame(righe, columns=["origine", "nuovo", "stacco", "rapporto", "chiusura"])
    t.index = pd.DatetimeIndex([pd.Timestamp(datetime.combine(g, time(16)), tz=NY) for g in t["stacco"]]).tz_convert("UTC")
    return t


def test_i90_gli_eventi_a_mano():
    cal = feriali("2015-11-02", "2024-12-31")
    fini = l6.fine_dei_mesi(cal)

    def membri(g):
        k = [x for x in fini if x <= g]
        return _membri_90(k[-1]) if k else set()
    t = _tab_90([("ORA", "NEWA", date(2019, 5, 2), 0.5, 12.0),          # evento
                 ("ORB", "NEWB", date(2019, 5, 2), 0.5, 30.0),          # nell'indice a fine maggio: salta
                 ("XXX", "NEWC", date(2019, 5, 2), 0.5, 30.0),          # l'origine non è nell'indice
                 ("ORC", "NEWD", date(2019, 5, 3), 0.5, 4.99),          # sotto i 5 dollari
                 ("ORD", "NEWE", date(2019, 5, 6), 0.5, float("nan")),  # senza il primo giorno
                 ("ORE", "NEWF", date(2016, 1, 5), 0.5, 20.0),          # prima della prima composizione (29 gennaio 2016)
                 ("ORF", "NEWG", date(2019, 5, 4), 0.5, 20.0),          # sabato: non è un giorno di borsa
                 ("ORG", "NEWA", date(2019, 5, 2), 0.5, 12.0),          # lo stesso titolo nuovo lo stesso giorno: uno solo
                 ("ORA", "NEWH", date(2015, 12, 15), 0.5, 20.0)])       # prima del 4 gennaio 2016
    d = banco.Dati(cal, {}, {}, {"scissioni": t}, membri)
    p = banco.SEGNALI["I90"].parametri
    ev = l6.scissioni_fuori_indice(d.vista(banco.FINO), p)
    assert ev == [banco.Evento("NEWA", date(2019, 5, 2))]
    c = {k: v for k, v in l6.CONTATI["I90"].items() if v}
    assert c == {"scissioni": {("NEWA", date(2019, 5, 2))}, "nuovo_nell_indice": {("NEWB", date(2019, 5, 2))},
                 "origine_fuori": {("NEWC", date(2019, 5, 2)), ("NEWF", date(2016, 1, 5))}, "sotto_5": {("NEWD", date(2019, 5, 3))},
                 "senza_primo_giorno": {("NEWE", date(2019, 5, 6))}, "stacco_fuori_calendario": {("NEWG", date(2019, 5, 4))},
                 "doppie": {("NEWA", date(2019, 5, 2))}, "fuori_periodo": {("NEWH", date(2015, 12, 15))}}
    # il banco: la sola data, quindi l'ingresso all'apertura del giorno di borsa dopo (venerdì 3 maggio) e l'uscita 756 giorni di borsa dopo
    pronti, fuori = banco.programma_eventi(ev, cal, p["giorni"], membri, p["universo"], ["NEWA"], p["verso"])
    (x,) = pronti[date(2019, 5, 2)]
    assert x.ingresso == date(2019, 5, 3) and x.uscita == cal[cal.index(date(2019, 5, 3)) + 756] and sum(fuori.values()) == 0
    tardi = l6.scissioni_fuori_indice(banco.Dati(cal, {}, {}, {"scissioni": _tab_90([("ORA", "NEWZ", date(2023, 3, 1), 1.0, 9.0)])},
                                                 membri).vista(banco.FINO), p)
    pronti, _ = banco.programma_eventi(tardi, cal, p["giorni"], membri, p["universo"], ["NEWZ"], p["verso"])
    assert pronti[date(2023, 3, 1)][0].uscita is None                                # tre anni dopo il 2024: aperto fino alla fine


def test_i90_niente_dopo_la_fine_del_mese_dello_stacco():
    _, cal, membri_di, simboli = _fonti()
    t = l6.carica_scissioni(finta=True, simboli=simboli)["scissioni"]
    p = banco.SEGNALI["I90"].parametri
    X = date(2019, 7, 31)                                                            # una fine mese
    pieni = l6.scissioni_fuori_indice(banco.Dati(cal, {}, {}, {"scissioni": t}, membri_di).vista(banco.FINO), p)
    # le scissioni dopo X tolte, le chiusure del primo giorno dopo X cambiate, la composizione dopo X vuota: fino a X niente cambia
    t2 = t[[g <= X for g in t["stacco"]]].copy()
    corti = l6.scissioni_fuori_indice(banco.Dati(cal, {}, {}, {"scissioni": t2}, lambda g: membri_di(g) if g <= X else set()).vista(
        banco.FINO), p)
    prima = [e for e in pieni if e.pubblicato <= X]
    assert len(prima) >= 10 and prima == corti
    assert all(e.verso is None and e.giorni is None and isinstance(e.pubblicato, date) for e in pieni)


# --- I122: i riacquisti prima dei conti ------------------------------------------------------------------------------------------------
def test_i122_gli_importi_e_le_azioni():
    assert l6.primo_importo("Board Authorizes $1.5 Billion Buyback") == 1.5e9
    assert l6.primo_importo("approves $500M repurchase, adds $2B later") == 5e8
    assert l6.primo_importo("a $1,000 million program") == 1e9 and l6.primo_importo("$5B") == 5e9
    assert l6.primo_importo("$5 May 2019 buyback") is None and l6.primo_importo("$2.5bn buyback") is None
    assert l6.prime_azioni("to buy back 10.5 million shares") == 10.5e6 and l6.prime_azioni("10 shares") is None
    assert l6.taglia_del_riacquisto("XYZ buyback", "up to $3 billion; 20 million shares") == ("dollari", 3e9)
    assert l6.taglia_del_riacquisto("XYZ to buy 20 million shares", "worth $3 billion") == ("dollari", 3e9)
    assert l6.taglia_del_riacquisto("XYZ to buy 20 million shares", "") == ("azioni", 2e7)
    assert l6.taglia_del_riacquisto("XYZ buyback", "no amount") is None


def test_i122_la_data_prevista_a_mano():
    cal = [g for g in feriali("2016-01-04", "2024-12-31") if g != date(2018, 1, 1)]
    # deposito 3 gennaio 2017 + 364 = 2 gennaio 2018 (martedì); la notizia 20 dicembre 2017: 13 giorni prima → conta
    assert l6.data_prevista([date(2017, 1, 3), date(2017, 4, 25)], date(2017, 12, 20), cal) == date(2018, 1, 2)
    # deposito 2 gennaio 2017 + 364 = 1° gennaio 2018 (festa nel calendario): il giorno di borsa dopo, il 2 gennaio
    assert l6.data_prevista([date(2017, 1, 2)], date(2017, 12, 20), cal) == date(2018, 1, 2)
    # 5 giorni prima, o 31: non conta; 30 giorni prima sì (il deposito del 1° dicembre dà il 30 novembre 2018: fuori)
    assert l6.data_prevista([date(2017, 1, 3)], date(2017, 12, 28), cal) is None
    assert l6.data_prevista([date(2017, 1, 3)], date(2017, 12, 2), cal) is None
    assert l6.data_prevista([date(2017, 1, 3), date(2017, 12, 1)], date(2017, 12, 3), cal) == date(2018, 1, 2)
    # oltre il calendario: la data com'è (gennaio 2025)
    assert l6.data_prevista([date(2024, 1, 10)], date(2024, 12, 20), cal) == date(2025, 1, 8)


def _dati_122(notizie, barre_aaa, cal):
    com = l6._con_indice(pd.DataFrame({"simbolo": ["AAA", "AAA", "BBB"], "deposito": [date(2018, 1, 25), date(2018, 4, 26),
                                                                                      date(2018, 1, 25)]}),
                         [date(2018, 1, 26), date(2018, 4, 27), date(2018, 1, 26)])
    cod = l6._con_indice(pd.DataFrame({"simbolo": ["AAA", "BBB"], "cik": [11, 22], "giorno": [date(2018, 12, 1)] * 2}),
                         [date(2018, 12, 2)] * 2)
    az = l6._con_indice(pd.DataFrame({"cik": [11, 11, 22], "deposito": [date(2018, 11, 1), date(2019, 1, 10), date(2018, 11, 1)],
                                      "azioni": [1e8, 2e8, 1e9]}), [date(2018, 11, 2), date(2019, 1, 11), date(2018, 11, 2)])
    nt = pd.DataFrame({"simboli": [r[1] for r in notizie], "titolo": [r[2] for r in notizie], "riassunto": [r[3] for r in notizie]},
                      index=pd.DatetimeIndex([r[0] for r in notizie], name="creata")).sort_index(kind="stable")
    membri = lambda g: {"AAA", "BBB", "CCC"}                                        
    return banco.Dati(cal, {"AAA": barre_aaa}, {}, {"notizie_riacquisti": nt, "comunicati": com, "codici": cod, "azioni": az}, membri)


def test_i122_gli_eventi_a_mano():
    cal = feriali("2018-11-01", "2019-03-29")
    t = pd.DatetimeIndex([pd.Timestamp(datetime.combine(g, time(9, 30)), tz=NY) for g in cal]).tz_convert("UTC")
    chiusure = np.full(len(cal), 20.0)
    fraz = np.ones(len(cal))
    i_split = cal.index(date(2019, 1, 8))
    chiusure[i_split:] = 10.0                                                        # frazionamento 2:1 l'8 gennaio 2019
    fraz[i_split] = 2.0
    b = pd.DataFrame({"open": chiusure, "high": chiusure, "low": chiusure, "close": chiusure, "dividendo": 0.0, "frazionamento": fraz},
                     index=t)
    g1 = date(2019, 1, 9)            # mercoledì: data prevista 25 gennaio 2018 + 364 = 24 gennaio 2019 (15 giorni dopo): conta
    notizie = [(ny(g1, 8), ("AAA",), "AAA Board Authorizes $120 Million Buyback", ""),       # capitalizzazione ieri: 2e8 × 10 = 2e9 → 6%
               (ny(g1, 12), ("AAA",), "AAA repurchase announced: $9 billion", ""),           # ripetizione
               (ny(date(2019, 1, 9), 13), ("AAA", "BBB"), "AAA and BBB approve buybacks $5B", ""),   # due membri
               (ny(date(2019, 1, 10), 9), ("ZZZ",), "ZZZ announces buyback $1B", ""),         # nessun membro
               (ny(date(2019, 1, 10), 10), ("BBB",), "BBB authorizes $100 million buyback", ""),  # BBB: senza la barra di ieri
               (ny(date(2019, 2, 8), 17), ("AAA",), "AAA approves $50 million repurchase", ""),   # 30 giorni dopo la prima: ripetizione
               (ny(date(2019, 2, 9), 10), ("AAA",), "AAA approves 20 million shares buyback", "")]  # 31 giorni dopo: nuova, 10% ma senza data
    d = _dati_122(notizie, b, cal)
    ev = l6.riacquisti_prima_dei_conti(d.vista(cal[-1]), banco.SEGNALI["I122"].parametri)
    # l'ingresso: mercoledì 9 gennaio prima delle 9:30 (la stessa mattina); la data prevista giovedì 24 gennaio; l'uscita all'apertura del
    # 16° giorno di borsa dopo (venerdì 15 febbraio nel calendario dei feriali): N = posizione(24 gen) + 16 − posizione(9 gen) = 11 + 16 = 27
    assert ev == [banco.Evento("AAA", ny(g1, 8).to_pydatetime(), None, 27)]
    c = {k: v for k, v in l6.CONTATI["I122"].items() if v}
    assert {k: len(v) for k, v in c.items()} == {"riacquisti": 1, "ripetizioni": 2, "piu_membri": 1, "nessun_membro": 1,
                                                  "senza_capitalizzazione": 1, "senza_data_prevista": 1}
    pronti, _ = banco.programma_eventi(ev, cal, 16, lambda g: {"AAA"}, "sp500", ["AAA", SPY], 1)
    (x,) = pronti[date(2019, 1, 8)]
    assert x.ingresso == g1 and x.uscita == cal[cal.index(date(2019, 1, 24)) + 16] == date(2019, 2, 15)
    # sotto il 5%: la stessa notizia con $90 milioni (4,5% di 2e8 azioni dopo il frazionamento × 10 dollari) non è un evento
    d = _dati_122([(ny(g1, 8), ("AAA",), "AAA Board Authorizes $90 Million Buyback", "")], b, cal)
    assert l6.riacquisti_prima_dei_conti(d.vista(cal[-1]), banco.SEGNALI["I122"].parametri) == []
    assert len(l6.CONTATI["I122"]["sotto_soglia"]) == 1


def test_i122_niente_dopo_la_notizia():
    cal, membri_di, _, barre, rett, extra = _dati_finti("I122")
    p = banco.SEGNALI["I122"].parametri
    pieni = l6.riacquisti_prima_dei_conti(banco.Dati(cal, barre, rett, extra, membri_di).vista(banco.FINO), p)
    X = date(2020, 6, 30)
    taglio = pd.Timestamp(datetime.combine(X, time(16)), tz=NY)
    corto = {**extra, "notizie_riacquisti": extra["notizie_riacquisti"][extra["notizie_riacquisti"].index <= taglio]}
    for k in ("comunicati", "codici", "azioni"):                                     # i depositi dopo X: tolti
        corto[k] = extra[k][extra[k].index <= pd.Timestamp(X)]
    b3 = {s: x.assign(close=np.where(np.array([g > X for g in banco.controlli.date_ny(x.index)]), x["close"] * 3, x["close"]))
          for s, x in barre.items()}
    corti = l6.riacquisti_prima_dei_conti(banco.Dati(cal, b3, rett, corto, membri_di).vista(banco.FINO), p)
    prima = [e for e in pieni if e.pubblicato.date() <= X]
    assert len(prima) >= 100 and prima == corti
    # N almeno 16; meno solo se la data prevista cade dopo il calendario (l'evento resta aperto fino al 31 dicembre 2024)
    assert all(e.giorni >= 16 for e in pieni if e.pubblicato.date() < date(2024, 11, 1)) and all(e.verso is None for e in pieni)


# --- I145: le visite a Wikipedia ---------------------------------------------------------------------------------------------------
def test_i145_il_giovedi_e_il_segnale_a_mano():
    assert l6.giovedi_prima(date(2019, 6, 14)) == date(2019, 6, 13)                 # venerdì → il giorno prima
    assert l6.giovedi_prima(date(2019, 6, 13)) == date(2019, 6, 6)                  # giovedì (venerdì chiuso) → la settimana prima
    assert l6.giovedi_prima(date(2019, 6, 17)) == date(2019, 6, 13)
    giorni = [date(2019, 5, 1) + timedelta(days=k) for k in range(60)]
    idx = pd.DatetimeIndex([pd.Timestamp(g) + pd.Timedelta(days=1) for g in giorni], tz="UTC")
    a = np.array([100.0 if g <= date(2019, 6, 6) else 300.0 for g in giorni])     # dal 7 giugno le visite triplicano
    v = pd.DataFrame({"AAA": a, "BBB": 0.0, "CCC": 50.0}, index=idx)
    cal = feriali("2019-05-01", "2019-06-30")
    d = banco.Dati(cal, {}, {}, {"visite": v})
    p = banco.SEGNALI["I145"].parametri
    s = l6.visite_della_settimana(d.vista(date(2019, 6, 14)), date(2019, 6, 14), ["AAA", "BBB", "CCC", "DDD"], p)
    # T = giovedì 13 giugno: V1 = 7-13 giugno = 7 × 300; V0 = 31 maggio - 6 giugno = 7 × 100
    assert s["AAA"] == pytest.approx(math.log(2101) - math.log(701)) and s["BBB"] == 0.0 and s["CCC"] == 0.0 and "DDD" not in s
    # il venerdì le visite di venerdì non si vedono ancora, e cambiarle non cambia niente
    v2 = v.copy()
    v2.loc[v2.index >= pd.Timestamp("2019-06-15", tz="UTC"), "AAA"] = 1e9
    s2 = l6.visite_della_settimana(banco.Dati(cal, {}, {}, {"visite": v2}).vista(date(2019, 6, 14)), date(2019, 6, 14),
                                   ["AAA", "BBB", "CCC"], p)
    assert s2 == {k: s[k] for k in ("AAA", "BBB", "CCC")}
    # senza il giovedì nella vista (le visite finiscono prima): niente segnale
    corto = banco.Dati(cal, {}, {}, {"visite": v[v.index <= pd.Timestamp("2019-06-10", tz="UTC")]})
    assert l6.visite_della_settimana(corto.vista(date(2019, 6, 14)), date(2019, 6, 14), ["AAA"], p) == {}


def test_i145_niente_dopo_la_decisione_sui_dati_finti():
    cal, membri_di, _, barre, rett, extra = _dati_finti("I145")
    p = banco.SEGNALI["I145"].parametri
    pieno = banco.Dati(cal, barre, rett, extra, membri_di)
    decisioni = [g for g, _ in banco.giorni_della_decisione(cal, "settimana")]
    for D in [g for g in decisioni if date(2016, 3, 1) <= g <= date(2024, 6, 30)][::40]:
        titoli = sorted(membri_di(D))
        prima = l6.visite_della_settimana(pieno.vista(D), D, titoli, p)
        assert len(prima) >= 100, D
        v = extra["visite"].copy()
        dopo = v.index > pd.Timestamp(datetime.combine(D, time(16)), tz=NY)
        v.loc[dopo] = v.loc[dopo] * 7 + 3
        ch = {s: x * np.where(np.array([g > D for g in x.index]), 3.0, 1.0) for s, x in rett.items()}
        assert l6.visite_della_settimana(banco.Dati(cal, barre, ch, {"visite": v}, membri_di).vista(D), D, titoli, p) == prima, D


# --- I108: la rete --------------------------------------------------------------------------------------------------------------------
def test_i108_le_derivate_della_rete_fatte_a_mano():
    rng = np.random.default_rng(3)
    rete = l6.nuova_rete(rng, 3, (4, 3), tipo=np.float64)
    X, y, l1 = rng.normal(size=(7, 3)), rng.normal(size=7), 1e-3
    copia = l6._copia(rete)
    p, memo = l6.avanti(copia, X, True)
    gr = l6.indietro(copia, memo, p, y, l1)
    h = 1e-6
    for k in ("W", "b", "g", "be"):
        for i, a in enumerate(rete[k]):
            for j in np.ndindex(a.shape):
                piu, meno = l6._copia(rete), l6._copia(rete)
                piu[k][i][j] += h
                meno[k][i][j] -= h
                num = (l6.perdita(piu, X, y, l1) - l6.perdita(meno, X, y, l1)) / (2 * h)
                assert gr[k][i][j] == pytest.approx(num, rel=1e-4, abs=1e-7), (k, i, j)


def test_i108_la_rete_impara_si_ferma_e_si_ripete():
    rng = np.random.default_rng(5)
    X = rng.uniform(-1, 1, (3000, 20))
    y = 0.05 * X[:, 0] - 0.03 * X[:, 1] + rng.normal(0, 0.005, 3000)
    Xa, ya, Xv, yv = X[:2000], y[:2000], X[2000:], y[2000:]
    r, e, fatte = l6.allena_rete(Xa, ya, Xv, yv, 1e-5, 0.01, np.random.default_rng(1), epoche=60, pazienza=5, lotto=500)
    assert e < 0.25 * float(np.var(yv))                                              # impara la regola
    # le statistiche della normalizzazione per prevedere sono quelle di tutte le righe dell'addestramento (con i pesi tenuti)
    h = Xa.astype(np.float32)
    z = h @ r["W"][0] + r["b"][0]
    assert np.allclose(r["rm"][0], z.mean(axis=0), atol=1e-6) and np.allclose(r["rv"][0], z.var(axis=0, ddof=1), rtol=1e-4)
    assert e == pytest.approx(float(((l6.prevedi([r], Xv) - yv) ** 2).mean()), rel=1e-5)   # i pesi dell'epoca migliore
    r2, e2, f2 = l6.allena_rete(Xa, ya, Xv, yv, 1e-5, 0.01, np.random.default_rng(1), epoche=60, pazienza=5, lotto=500)
    assert (e2, f2) == (e, fatte) and np.array_equal(l6.prevedi([r2], Xv), l6.prevedi([r], Xv))
    _, _, poche = l6.allena_rete(Xa, ya, Xv, yv, 1e-5, 0.5, np.random.default_rng(1), epoche=60, pazienza=2, lotto=500)
    assert poche < 60                                                                # l'arresto dopo 2 epoche senza miglioramento
    scelta = l6.scegli_e_allena(Xa, ya, Xv, yv, 2019, {"l1": (1e-5, 1e-3), "passi": (0.01,), "reti": 2, "strati": (32, 16, 8),
                                                         "epoche": 30, "pazienza": 5, "lotto": 250})
    assert len(scelta["reti"]) == 2 and scelta["l1"] in (1e-5, 1e-3) and scelta["mse"] < float(np.var(yv))


def test_i108_l_ordinamento_come_il_codice_pubblico():
    df = pd.DataFrame({"a": [3.0, 1.0, 3.0, np.nan, 2.0], "b": [5.0, 5.0, np.nan, 5.0, 5.0], "c": [np.inf, 1.0, 2.0, 1.0, 0.0]},
                      index=list("VWXYZ"))
    r = l6.in_rango(df)
    assert list(r["a"]) == [1.0, -1.0, 1.0, 0.0, 0.0]                                # ranghi densi 3, 1, 3, -, 2 su 3 valori diversi
    assert list(r["b"]) == [0.0] * 5                                                 # un solo valore: tutto a 0
    assert list(r["c"]) == [0.0, 0.0, 1.0, 0.0, -1.0]                                # l'infinito è mancante


def test_i108_pricedelay_a_mano():
    rng = np.random.default_rng(8)
    m = rng.normal(0, 0.01, 400)
    giorni = np.repeat(np.arange(80), 5)                                             # 80 settimane di 5 giorni
    sett_m = np.array([np.prod(1 + m[giorni == w]) - 1 for w in range(80)])
    # un titolo che segue il mercato della settimana prima (tutto in ritardo) e uno che lo segue nella stessa settimana
    r_ritardo = np.zeros(400)
    r_subito = m.copy()
    for w in range(1, 80):
        r_ritardo[giorni == w] = 0.0
        r_ritardo[np.flatnonzero(giorni == w)[0]] = sett_m[w - 1]
    pd_ = l6.pricedelay(np.column_stack([r_ritardo, r_subito]), m, giorni)
    assert pd_[0] > 0.9 and pd_[1] == pytest.approx(0.0, abs=1e-9)
    assert np.isnan(l6.pricedelay(np.column_stack([r_subito[:200]]), m[:200], giorni[:200])[0])   # 40 settimane: meno di 52


def _dati_108_a_mano():
    """Tre titoli e lo SPY su giorni feriali dal novembre 2015 al giugno 2019, senza dividendi né frazionamenti (rettificate = non
    rettificate): AAA = 2 volte lo SPY ogni giorno; BBB e CCC a caso; massimo e minimo ±1% della chiusura; volumi fissi con due giorni a
    zero per AAA; 1e8 azioni depositate ogni trimestre."""
    cal = [g for g in feriali("2015-11-02", "2019-06-28") if (g.month, g.day) not in {(1, 1), (12, 25), (7, 4)}]
    rng = np.random.default_rng(108)
    r_spy = rng.normal(0.0004, 0.01, len(cal))
    r = {"AAA": 2 * r_spy, "BBB": rng.normal(0.0003, 0.015, len(cal)), "CCC": rng.normal(0.0, 0.02, len(cal)), SPY: r_spy}
    r = {s: np.concatenate([[0.0], x[1:]]) for s, x in r.items()}
    tt = pd.DatetimeIndex([pd.Timestamp(datetime.combine(g, time(16)), tz=NY) for g in cal]).tz_convert("UTC")
    barre, rett = {}, {}
    for s, x in r.items():
        c = 50.0 * np.cumprod(1 + x)
        barre[s] = pd.DataFrame({"open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "dividendo": 0.0, "frazionamento": 1.0},
                                index=tt)
        rett[s] = pd.Series(c, index=pd.Index(cal, dtype=object))
    vol = {"AAA": np.full(len(cal), 1e6), "BBB": np.full(len(cal), 3e6), "CCC": np.full(len(cal), 5e5)}
    vol["AAA"][[cal.index(date(2019, 5, 15)), cal.index(date(2019, 6, 3))]] = 0.0
    v = pd.DataFrame(vol, index=pd.DatetimeIndex([pd.Timestamp(datetime.combine(g, time(16)), tz=NY) for g in cal]))
    moduli = list(pd.date_range("2015-10-01", "2019-06-01", freq="MS").date)                 # un modulo dei dirigenti al mese
    cod = l6._con_indice(pd.DataFrame({"simbolo": [s for s in ("AAA", "BBB", "CCC") for _ in moduli],
                                       "cik": [k for k in (1, 2, 3) for _ in moduli], "giorno": moduli * 3}),
                         [g + timedelta(days=1) for g in moduli * 3])
    depositi = list(pd.date_range("2015-08-03", "2019-05-01", freq="QS-FEB").date)
    az = l6._con_indice(pd.DataFrame({"cik": [k for k in (1, 2, 3) for _ in depositi], "deposito": depositi * 3, "azioni": 1e8}),
                        [g + timedelta(days=1) for g in depositi * 3])
    dtb3 = l6.lotto1.carica_dtb3(True)["dtb3"].assign(dtb3=0.0)                          # i contanti a zero: AAA è esattamente 2 × SPY
    extra = {"volumi": v, "codici": cod, "azioni": az, "settori": {1: 2834, 2: 2836, 3: 7372}, "dtb3": dtb3, l6.MEMORIA: {}}
    return cal, barre, rett, extra, vol


def test_i108_le_caratteristiche_a_mano():
    cal, barre, rett, extra, vol = _dati_108_a_mano()
    d = banco.Dati(cal, barre, rett, extra, lambda g: {"AAA", "BBB", "CCC"})
    t = date(2019, 6, 28)
    X = l6.caratteristiche(d.vista(t), t, ["AAA", "BBB", "CCC", "ZZZ"])
    assert list(X.index) == ["AAA", "BBB", "CCC"] and list(X.columns) == list(l6.CARATTERISTICHE)
    c = pd.DataFrame(rett)
    fini = l6.fine_dei_mesi(cal)
    cm = c.loc[fini]
    k = len(fini) - 1
    for s in ("AAA", "BBB", "CCC"):
        mens = cm[s].to_numpy()
        assert X.loc[s, "mom1m"] == pytest.approx(mens[k] / mens[k - 1] - 1)
        assert X.loc[s, "mom6m"] == pytest.approx(mens[k - 1] / mens[k - 6] - 1)
        assert X.loc[s, "mom12m"] == pytest.approx(mens[k - 1] / mens[k - 12] - 1)
        assert X.loc[s, "mom36m"] == pytest.approx(mens[k - 1] / mens[k - 36] - 1)
        assert X.loc[s, "chmom"] == pytest.approx((mens[k - 1] / mens[k - 7] - 1) - (mens[k - 7] / mens[k - 13] - 1))
        tre = [g for g in cal if g > fini[k - 3]]                                    # aprile, maggio e giugno 2019
        rd = (c[s] / c[s].shift(1) - 1).loc[tre]
        assert X.loc[s, "maxret"] == pytest.approx(rd.max()) and X.loc[s, "retvol"] == pytest.approx(rd.std(ddof=1))
        assert X.loc[s, "baspread"] == pytest.approx(0.02)                           # (1,01 − 0,99) / 1
        v = pd.Series(vol[s], index=pd.Index(cal, dtype=object))
        dentro = v.loc[tre] > 0
        assert X.loc[s, "ill"] == pytest.approx((rd.abs() / (c[s].loc[tre] * v.loc[tre]))[dentro].mean())
        assert X.loc[s, "std_dolvol"] == pytest.approx(np.log((v * c[s]).loc[tre][dentro]).std(ddof=1))
        assert X.loc[s, "std_turn"] == pytest.approx((v.loc[tre] / 1e8).std(ddof=1))
        zeri = int((v.loc[tre] == 0).sum())
        assert X.loc[s, "zerotrade"] == pytest.approx((zeri + 1 / (v.loc[tre] / 1e8).sum() / 480000) * 21 / len(tre))
        mesi = {m: v[[g.year * 12 + g.month == 2019 * 12 + m for g in cal]].sum() for m in (3, 4, 5)}
        assert X.loc[s, "turn"] == pytest.approx((mesi[3] + mesi[4] + mesi[5]) / 3 / 1e8)
        fine_aprile = fini[k - 2]
        assert X.loc[s, "dolvol"] == pytest.approx(math.log(mesi[4] * c[s].loc[fine_aprile]))
        assert X.loc[s, "mvel1"] == pytest.approx(math.log(c[s].loc[t] * 1e8))
    assert X.loc["AAA", "beta"] == pytest.approx(2.0) and X.loc["AAA", "idiovol"] == pytest.approx(0.0, abs=1e-10)
    assert X.loc["AAA", "betasq"] == pytest.approx(4.0) and abs(X.loc["BBB", "beta"]) < 1.5
    assert X.loc["AAA", "zerotrade"] > X.loc["BBB", "zerotrade"]                     # i due giorni senza scambi
    assert X.loc["AAA", "indmom"] == pytest.approx((X.loc["AAA", "mom12m"] + X.loc["BBB", "mom12m"]) / 2)   # settore 28
    assert X.loc["CCC", "indmom"] == pytest.approx(X.loc["CCC", "mom12m"])
    assert X.loc["AAA", "pricedelay"] == pytest.approx(0.0, abs=1e-3)                # tutto nella stessa settimana del mercato
    # prima del novembre 2018 mom36m manca (i dati partono il 2 novembre 2015)
    t0 = date(2018, 10, 31)
    assert X.notna().all().all() and np.isnan(l6.caratteristiche(d.vista(t0), t0, ["AAA"]).loc["AAA", "mom36m"])
    t1 = date(2018, 11, 30)
    assert np.isfinite(l6.caratteristiche(d.vista(t1), t1, ["AAA"]).loc["AAA", "mom36m"])


def test_i108_le_caratteristiche_non_vedono_il_dopo():
    cal, membri_di, _, barre, rett, extra = _dati_finti("I108")
    t = next(g for g in l6.fine_dei_mesi(cal) if (g.year, g.month) == (2019, 9))
    X = l6.caratteristiche(banco.Dati(cal, barre, rett, extra, membri_di).vista(t), t, membri_di(t))
    assert len(X) >= 100 and X.notna().mean().min() > 0.9
    dopo = lambda idx: np.array([g > t for g in idx])                              
    ch = {s: x * np.where(dopo(x.index), 3.0, 1.0) for s, x in rett.items()}
    b3 = {s: x.assign(close=np.where(dopo(banco.controlli.date_ny(x.index)), x["close"] * 3, x["close"])) for s, x in barre.items()}
    v = extra["volumi"].copy()
    v.loc[v.index > pd.Timestamp(datetime.combine(t, time(16)), tz=NY)] *= 5
    altri = {**extra, "volumi": v, l6.MEMORIA: {}}
    X2 = l6.caratteristiche(banco.Dati(cal, b3, ch, altri, membri_di).vista(t), t, membri_di(t))
    pd.testing.assert_frame_equal(X, X2)


def _i108_piccola() -> dict:
    """La I108 con una rete piccola (2 reti, 4 epoche, una combinazione): solo per i test, per non aspettare minuti."""
    d: dict = {}
    p = dict(banco.SEGNALI["I108"].parametri)
    p.update(reti=2, epoche=4, l1=(1e-4,), passi=(0.01,))
    banco.registra("I108", "A", l6.rete_neurale, p, carica=l6.carica_rete, segnali=d)
    return d


def test_i108_la_previsione_non_vede_il_dopo_e_comincia_a_fine_2018():
    cal, membri_di, _, barre, rett, extra = _dati_finti("I108")
    p = _i108_piccola()["I108"].parametri
    fini = l6.fine_dei_mesi(cal)
    nov18, gen19 = [g for g in fini if (g.year, g.month) in ((2018, 11), (2019, 1))]
    pieno = banco.Dati(cal, barre, rett, {**extra, l6.MEMORIA: {}}, membri_di)
    assert l6.rete_neurale(pieno.vista(nov18), nov18, sorted(membri_di(nov18)), p) == {}      # prima di fine dicembre 2018: niente
    prima = l6.rete_neurale(pieno.vista(gen19), gen19, sorted(membri_di(gen19)), p)
    assert len(prima) >= 100
    rete = l6._memoria(pieno.vista(gen19))["reti"][2018]
    assert rete["dal"] == next(g for g in fini if (g.year, g.month) == (2016, 11)) and rete["al"].month == 11 and rete["al"].year == 2018
    dopo = lambda idx: np.array([g > gen19 for g in idx])                          
    ch = {s: x * np.where(dopo(x.index), 0.5, 1.0) for s, x in rett.items()}
    b2 = {s: x.assign(close=np.where(dopo(banco.controlli.date_ny(x.index)), x["close"] * 0.5, x["close"])) for s, x in barre.items()}
    altro = banco.Dati(cal, b2, ch, {**extra, l6.MEMORIA: {}}, membri_di)
    assert l6.rete_neurale(altro.vista(gen19), gen19, sorted(membri_di(gen19)), p) == prima


# --- le prove finte del banco ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("codice", ("I90", "I122", "I145"))
def test_la_prova_finta_del_banco_gira_fino_in_fondo(codice):
    out = banco.esegui(codice, finta=True)
    c = out["c"]
    assert c["g"] is not None and c["g"]["costi"].index.max() == banco.FINO and len(out["testo"]) > 40
    es = c["out"]["costi"].esecuzioni
    testo = "\n".join(out["testo"])
    assert f"La verifica delle fonti** ({codice})" in testo and f"Letto dai caricatori** ({codice})" in testo
    if c["forma"] == "C":
        ingressi, coperture = es[es["etichetta"] == "ingresso"], es[es["etichetta"] == "copertura"]
        assert len(ingressi) > 30 and (ingressi["quantita"] > 0).all() and (coperture["simbolo"] == SPY).all()   # comprati, SPY venduto
        assert coperture["quantita"].iloc[0] < 0 and min(c["piano"]["pronti"]) >= date(2016, 1, 1)
    else:
        assert c["decisioni"][1][0] - c["decisioni"][0][0] <= timedelta(days=7)    # il passo settimanale
        assert len(es) > 1000


def test_la_prova_finta_della_i108_gira_con_la_rete_piccola():
    out = banco.esegui("I108", finta=True, segnali=_i108_piccola())
    c = out["c"]
    assert c["g"] is not None and c["inizio"] >= date(2019, 1, 1) and c["inizio"] <= date(2019, 1, 10)   # dal gennaio 2019
    assert c["g"]["costi"].index.max() == banco.FINO
    righe = [x for x in l6.INFO["I108"] if x.startswith("rete di fine dicembre")]
    assert [int(x.split()[4].rstrip(":")) for x in righe] == [2018, 2019, 2020, 2021, 2022, 2023]


@pytest.mark.parametrize("codice", ("I90", "I122", "I145"))
def test_il_programma_dalla_riga_di_comando_trova_le_idee_del_lotto_6(codice):
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", codice, "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=900, check=False)
    assert r.returncode == 0, r.stderr[-2000:]
    assert f"PROVA LOCALE del banco (idea {codice}, forma {banco.SEGNALI[codice].forma})" in r.stdout


def test_i_dati_finti_senza_il_periodo_chiuso():
    _, _, _, simboli = _fonti()
    fine = pd.Timestamp("2025-01-01", tz=NY)
    assert max(l6.carica_scissioni(True, simboli)["scissioni"]["stacco"]) <= banco.FINO
    r = l6.carica_riacquisti(True, simboli)
    assert r["notizie_riacquisti"].index.max() < fine and max(r["comunicati"]["deposito"]) <= banco.FINO
    v = l6.carica_visite(True, simboli)["visite"]
    assert v.index.max() <= pd.Timestamp("2025-01-01", tz="UTC")
    x = l6.carica_rete(True, simboli)
    assert x["volumi"].index.max() < fine and max(x["azioni"]["deposito"]) <= banco.FINO
