"""Test dei segnali del lotto 5b del banco di prova (`stock/prove/banco_lotto5b.py`, schede in `stock/prove/banco/SCHEDA_Ixxx.md`) e
dei due caricatori nuovi (`stock/dati/cftc.py`, `stock/dati/proshares_storico.py`): per ogni idea, su dati piccoli, i numeri calcolati a
mano, il verso della scheda e niente di quello che è pubblico dopo la decisione; le idee non registrate con il perché; poi ogni idea
registrata gira con --finta (anche dalla riga di comando). Senza rete."""
from __future__ import annotations

import math
import re
import subprocess
import sys
from datetime import date, datetime, time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.dati import cftc, proshares_storico
from stock.prove import banco
from stock.prove import banco_lotto5b as l5b

RADICE = Path(__file__).resolve().parents[2]
SPY = banco.SPY


# --- attrezzi ---------------------------------------------------------------------------------------------------------------------
def feriali(a: str, b: str) -> list[date]:
    return [d.date() for d in pd.bdate_range(a, b)]


def barre_di(chiusure: pd.Series) -> pd.DataFrame:
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in chiusure.index]).tz_localize("UTC")
    ch = chiusure.to_numpy(float)
    return pd.DataFrame({"open": ch, "high": ch, "low": ch, "close": ch, "dividendo": 0.0, "frazionamento": 1.0}, index=t)


def dati_di(cal, extra: dict, fondi=(SPY,)) -> banco.Dati:
    extra, _ = banco.taglia_extra(extra)
    ch = {s: pd.Series(100.0, index=pd.Index(cal, dtype=object)) for s in fondi}
    return banco.Dati(cal, {s: barre_di(x) for s, x in ch.items()}, ch, extra, None)


def tronca(extra: dict, giorno: date) -> dict:
    """I dati in più senza le righe pubbliche dopo la chiusura di `giorno`."""
    out = {}
    for k, x in extra.items():
        if isinstance(x, (pd.Series, pd.DataFrame)):
            t = banco._tempi_ny(x.index)
            if t is not None:
                x = x[t <= np.datetime64(datetime.combine(giorno, time(16)), "ns")]
        out[k] = x
    return out


def p_di(codice: str, **altro) -> dict:
    return {**dict(banco.SEGNALI[codice].parametri), **altro}


def riga_cot(data: date, codice: str, l: float, s: float, aperti: float = 1000.0, cl: float = 0.0, cs: float = 0.0) -> dict:
    return {"data": data, "codice": codice, "nome": "X", "aperti": aperti, "spec_lunghe": l, "spec_corte": s, "cop_lunghe": cl,
            "cop_corte": cs, "uscita": cftc.uscita(data)}


# --- la registrazione e le idee non registrate ---------------------------------------------------------------------------------------
def test_le_tre_idee_registrate_con_la_forma_d_e_la_scheda():
    for codice, k, verso, n in (("I93", 7, 1, 21), ("I106", 2, -1, 4), ("I107", banco.VARIABILE, None, 34)):
        idea = banco.SEGNALI[codice]
        p = idea.parametri
        assert idea.forma == "D" and p["passo"] == "mese" and p["k"] == k and p.get("verso") == verso, codice
        assert len(p["fondi"]) == n and len(set(p["fondi"])) == n and idea.carica is not None, codice
        assert (banco.CARTELLA / Path(p["scheda"]).name).exists(), codice
    assert banco.SEGNALI["I107"].parametri["scelti"] == 6
    assert banco.SEGNALI["I93"].parametri["famiglia"] == "posizioni nei future (CFTC)"
    assert {banco.SEGNALI[c].parametri["famiglia"] for c in ("I106", "I107")} == {"flussi dei fondi a leva"}
    # i fondi della I93 per classe, come la scheda: 7 indici, 8 materie prime, 6 valute; IWM con i due Russell
    assert [len(m) for _, m in l5b.CLASSI_I93] == [7, 8, 6] and dict(l5b.INDICI_I93)["IWM"] == ("23977A", "239742")


def test_le_idee_non_registrate_dicono_l_allargamento_che_serve():
    assert set(l5b.NON_REGISTRATE) == {"I98", "I130", "I137"}
    assert not set(l5b.NON_REGISTRATE) & set(banco.SEGNALI)
    assert "passo «settimana»" in l5b.NON_REGISTRATE["I98"] and "nessun cambio" in l5b.NON_REGISTRATE["I98"]
    assert "vale zero" in l5b.NON_REGISTRATE["I130"] and "14 dei 31 paesi" in l5b.NON_REGISTRATE["I130"]
    assert "in giornata" in l5b.NON_REGISTRATE["I137"] and "barre da 1 minuto" in l5b.NON_REGISTRATE["I137"]
    assert all(l5b.ambiguita_di(c) == [] for c in l5b.NON_REGISTRATE)
    # il passo settimanale della forma D non c'è davvero nel banco (se un giorno ci sarà, la I98 va registrata)
    with pytest.raises(ValueError, match="passo"):
        banco.registra("I98", "D", l5b.chi_si_copre, {"verso": 1, "k": 2, "fondi": ("GLD", "SLV", "USO"), "passo": "settimana"},
                       segnali={})


def test_le_ambiguita_e_le_verifiche():
    for codice in l5b.REGISTRATE:
        testi = banco.ambiguita_idea(codice)
        assert any("lotto 5b" in t for t in testi) and len(testi) >= 3, codice
    assert any("7864-19" in t for t in l5b.ambiguita_di("I93")) and any("ION" in t for t in l5b.ambiguita_di("I93"))
    assert any("allargamento" in t and "k" in t for t in l5b.ambiguita_di("I107"))
    assert all("8 dicembre 2026" in v for v in l5b.VERIFICHE.values())


def _sezione(testo: str, n: int) -> str:
    """La sezione `n` di una scheda (dal titolo «## n.» al titolo dopo), con gli a capo e gli spazi in più come uno spazio solo (una
    coppia può andare a capo dentro la parentesi)."""
    i = testo.index(f"## {n}.")
    j = testo.find("\n## ", i + 1)
    return " ".join((testo[i:] if j < 0 else testo[i:j]).split())


def test_gli_elenchi_e_i_parametri_sono_quelli_delle_schede():
    """Revisione del lotto 5b (8 dicembre 2026): gli elenchi e i parametri del programma confrontati con il testo delle schede, così una
    coppia invertita, due codici della CFTC scambiati, un fondo nella classe sbagliata o un numero cambiato si vedono."""
    def leggi(codice: str) -> str:
        return (banco.CARTELLA / f"SCHEDA_{codice}.md").read_text()
    # I93: le tre classi, i fondi in ordine e i loro codici (IWM con i due Russell), 52 rapporti, k = 7, il più alto
    s93 = leggi("I93")
    sez = _sezione(s93, 3)
    classi = []
    for nome in ("indici", "materie prime", "valute"):
        riga = re.search(rf"\* {nome}:(.*?)(?= \* |\Z)", sez).group(1)               # il punto intero, fino al punto dopo
        membri = tuple((f, tuple(c for c in (c1, c2) if c)) for f, c1, c2 in
                       re.findall(r"\b([A-Z]{2,4}) ([0-9][0-9A-Z]{5})(?: o ([0-9][0-9A-Z]{5}))?", riga))
        classi.append((nome, membri))
    assert tuple(classi) == l5b.CLASSI_I93
    assert "**k = 7**" in _sezione(s93, 2) and "ultimi 52 rapporti" in sez and "i **7 con il valore standardizzato più alto**" in sez
    p93 = banco.SEGNALI["I93"].parametri
    assert (p93["k"], p93["rapporti"], p93["verso"], p93["classi"]) == (7, 52, 1, l5b.CLASSI_I93) == (7, l5b.RAPPORTI_I93, 1, p93["classi"])
    # I106: le quattro coppie (indice, al rialzo, al ribasso), k = 2, il più basso
    s106 = leggi("I106")
    sez = _sezione(s106, 3)
    coppie = tuple(re.findall(r"\b([A-Z]{2,4}) \(([A-Z]{3,4})(?: al rialzo)?, ([A-Z]{3,4})(?: al ribasso)?\)", sez))
    assert coppie == l5b.COPPIE_I106 and "(SSO al rialzo, SDS al ribasso)" in sez
    assert "**k = 2**" in _sezione(s106, 2) and "i **2 indici con il segnale più basso**" in sez
    p106 = banco.SEGNALI["I106"].parametri
    assert (p106["k"], p106["verso"], p106["coppie"], p106["fondi"]) == (2, -1, l5b.COPPIE_I106, tuple(x for x, *_ in coppie))
    # I107: le 23 coppie della sezione 3 più le 9 della precisazione dell'8 dicembre 2026 e le 2 del 10 dicembre (sezione 7), k = 6
    s107 = leggi("I107")
    trova = r"\b([A-Z]{2,4}) \(([A-Z]{3,5}), ([A-Z]{3,5})\)"
    elenco, aggiunte = re.findall(trova, _sezione(s107, 3)), re.findall(trova, _sezione(s107, 7))
    assert len(elenco) == 23 and len(aggiunte) == 11 and "(al rialzo, al ribasso)" in _sezione(s107, 3)
    assert tuple(elenco + aggiunte) == l5b.COPPIE_I107 and len({x for c in l5b.COPPIE_I107 for x in c}) == 3 * 34
    assert "**k = 5**" in _sezione(s107, 2) and "**5 sottostanti con il segnale più basso**" in _sezione(s107, 3)
    assert "**k = 6**" in _sezione(s107, 7)
    p107 = banco.SEGNALI["I107"].parametri
    assert (p107["scelti"], p107["coppie"], p107["fondi"]) == (6, l5b.COPPIE_I107, tuple(x for x, *_ in l5b.COPPIE_I107))
    # i lati per il controllo dei nomi nei file di ProShares: il secondo al rialzo, il terzo al ribasso
    lati = l5b.lati_dei_fondi(l5b.COPPIE_I107)
    assert lati["SSO"] == lati["BOIL"] == proshares_storico.RIALZO and lati["SDS"] == lati["KOLD"] == proshares_storico.RIBASSO
    assert len(lati) == 68                                   # 34 sottostanti (decisione del 10 dicembre 2026)
    with pytest.raises(SystemExit, match="una volta al rialzo e una al ribasso"):
        l5b.lati_dei_fondi((("SPY", "SSO", "SDS"), ("QQQ", "SDS", "QID")))


# --- il caricatore della CFTC ---------------------------------------------------------------------------------------------------------
def test_cftc_il_giorno_dell_uscita():
    assert cftc.uscita(date(2016, 3, 1)) == date(2016, 3, 4)                    # il martedì: il venerdì dopo
    assert cftc.uscita(date(2017, 7, 3)) == date(2017, 7, 7)                    # un lunedì (festa il martedì): il venerdì
    assert cftc.uscita(date(2018, 12, 18)) == date(2018, 12, 21)                # l'ultimo prima della chiusura del governo
    assert cftc.uscita(date(2018, 12, 24)) == date(2019, 2, 1)                  # il primo recupero (comunicato 7864-19)
    assert cftc.uscita(date(2019, 2, 26)) == date(2019, 3, 5) and cftc.uscita(date(2019, 3, 5)) == date(2019, 3, 8)
    assert cftc.uscita(date(2023, 1, 31)) == date(2023, 2, 24) and cftc.uscita(date(2023, 3, 14)) == date(2023, 3, 21)   # ION
    assert cftc.uscita(date(2023, 1, 24)) == date(2023, 1, 27)
    # i recuperi della chiusura: uno il martedì e uno il venerdì, in ordine
    rec = [v for k, v in sorted(cftc.USCITE_SPECIALI.items()) if k.year < 2020]
    assert rec == sorted(rec) and {d.weekday() for d in rec[1:]} == {1, 4}


def _csv_cftc(righe: list[tuple]) -> bytes:
    testa = ",".join(cftc.COLONNE)
    return (testa + "\n" + "\n".join(",".join(str(x) for x in r) for r in righe) + "\n").encode()


def test_cftc_la_lettura_taglia_il_periodo_chiuso_e_controlla():
    righe = [("2024-12-17T00:00:00.000", "088691", "GOLD - COMMODITY EXCHANGE INC.", 500, 300, 100, 50, 260),
             ("2024-12-24T00:00:00.000", "088691", "GOLD - COMMODITY EXCHANGE INC.", 510, 310, 100, 50, 270),
             ("2024-12-31T00:00:00.000", "088691", "GOLD - COMMODITY EXCHANGE INC.", 520, 320, 100, 50, 280),   # esce nel 2025
             ("2025-01-07T00:00:00.000", "088691", "GOLD - COMMODITY EXCHANGE INC.", 530, 330, 100, 50, 290)]
    d = cftc.leggi(_csv_cftc(righe))
    assert list(d["data"]) == [date(2024, 12, 17), date(2024, 12, 24)] and list(d["uscita"]) == [date(2024, 12, 20), date(2024, 12, 27)]
    assert d["spec_lunghe"].tolist() == [300, 310] and d["aperti"].dtype.kind in "if"
    with pytest.raises(ValueError, match="due volte"):
        cftc.leggi(_csv_cftc(righe[:1] * 2))
    with pytest.raises(ValueError, match="nomi di mercato inattesi"):
        cftc.leggi(_csv_cftc([("2020-01-07T00:00:00.000", "088691", "SILVER - COMMODITY EXCHANGE INC.", 1, 1, 1, 1, 1)]))
    with pytest.raises(ValueError, match="mancano le colonne"):
        cftc.leggi(b"report_date_as_yyyy_mm_dd,cftc_contract_market_code\n2020-01-07,088691\n")
    u = cftc.url(["088691", "13874A"], date(2014, 1, 1))
    assert u.startswith(cftc.BASE) and "2024-12-31T23%3A59%3A59" in u and "2025" not in u


# --- il caricatore di ProShares ------------------------------------------------------------------------------------------------------
TESTA_PS = "Date,ProShares Name,Ticker,NAV,Prior NAV,NAV Change (%),NAV Change ($),Shares Outstanding (000),Assets Under Management\n"


def _csv_ps(righe: list[tuple]) -> str:
    return TESTA_PS + "".join(f"{g},Finto,QQQ,{n},{n},0,0,{q},{a}\n" for g, n, q, a in righe)


def test_proshares_le_quote_dal_patrimonio_e_il_periodo_chiuso():
    testo = _csv_ps([("01/02/2025", 10.0, 100.0, 1_000_000.0),                 # nel periodo chiuso: tolta appena letta
                     ("12/31/2024", 10.0, 100.0, 1_000_000.0),
                     ("12/30/2024", 448000.0, 0.02, 10_500_000.0),               # 0,0234 dal patrimonio, 0,02 nel file
                     ("12/27/2024", 10.0, 50.0, 900_000.0)])                     # 90 dal patrimonio: fuori arrotondamento, il file
    tab, incoerenti = proshares_storico.leggi(testo, "FINTO")
    assert list(tab.index) == [date(2024, 12, 27), date(2024, 12, 30), date(2024, 12, 31)]
    assert tab.loc[date(2024, 12, 30), "quote"] == pytest.approx(10_500_000 / 448_000 / 1000)
    assert tab.loc[date(2024, 12, 27), "quote"] == 50.0 and incoerenti == 1 == proshares_storico.incoerenti_di(tab)
    assert tab.loc[date(2024, 12, 31), "quote"] == pytest.approx(100.0)


def test_proshares_un_frazionamento_non_rettificato_ferma_la_lettura():
    # le quote raddoppiano e il valore netto si dimezza con il patrimonio fermo: la firma di un frazionamento 2:1 non rettificato
    testo = _csv_ps([("03/02/2020", 50.0, 200.0, 10_000_000.0), ("02/28/2020", 100.0, 100.0, 10_000_000.0)])
    with pytest.raises(SystemExit, match="frazionamento non rettificato"):
        proshares_storico.leggi(testo, "FINTO")
    # un salto vero del valore netto con un flusso che non è un rapporto solito (SCO, aprile 2020) non la ferma
    vero = _csv_ps([("04/02/2020", 2021.2, 44.25, 89_435_000.0), ("04/01/2020", 3990.3, 25.50, 101_752_000.0)])
    tab, _ = proshares_storico.leggi(vero, "SCO")
    assert len(tab) == 2
    with pytest.raises(ValueError, match="date doppie"):
        proshares_storico.leggi(_csv_ps([("02/28/2020", 1.0, 1.0, 1000.0)] * 2), "FINTO")


def _csv_nomi(righe: list[tuple]) -> str:
    return TESTA_PS + "".join(f"{g},{nome},X,{n},{n},0,0,{q},{a}\n" for g, nome, n, q, a in righe)


def test_proshares_il_nome_del_fondo_deve_essere_quello_del_lato(tmp_path, monkeypatch):
    """Revisione del lotto 5b: il fondo al rialzo si chiama «ProShares Ultra …», quello al ribasso «ProShares UltraShort …»; se no il
    programma si ferma (una coppia invertita cambierebbe il segno del segnale). Il controllo vale anche sulla cache, e una cache senza la
    colonna del nome si richiede. Le righe del periodo chiuso non contano."""
    su = _csv_nomi([("01/02/2025", "ProShares UltraPro QQQ", 10.0, 100.0, 1_000_000.0),       # nel periodo chiuso: non conta
                    ("12/31/2024", "ProShares Ultra QQQ", 10.0, 100.0, 1_000_000.0),
                    ("12/30/2024", "ProShares  Ultra QQQ ", 10.0, 100.0, 1_000_000.0)])       # spazi in più: lo stesso nome
    tab, _ = proshares_storico.leggi(su, "QLD", proshares_storico.RIALZO)
    assert list(tab["nome"]) == ["ProShares  Ultra QQQ ", "ProShares Ultra QQQ"]
    with pytest.raises(SystemExit, match="al ribasso deve chiamarsi «ProShares UltraShort …»"):
        proshares_storico.leggi(su, "QLD", proshares_storico.RIBASSO)
    giu = _csv_nomi([("12/31/2024", "ProShares UltraShort QQQ", 10.0, 100.0, 1_000_000.0)])
    proshares_storico.leggi(giu, "QID", proshares_storico.RIBASSO)
    with pytest.raises(SystemExit, match="al rialzo deve chiamarsi «ProShares Ultra …»"):
        proshares_storico.leggi(giu, "QID", proshares_storico.RIALZO)                      # «UltraShort» non è «Ultra »
    with pytest.raises(SystemExit, match="nessun nome"):
        proshares_storico.leggi(_csv_nomi([("12/31/2024", "", 10.0, 100.0, 1_000_000.0)]), "QLD", proshares_storico.RIALZO)
    with pytest.raises(ValueError, match="intestazione inattesa"):                          # senza la colonna del nome
        proshares_storico.leggi("Date,NAV,Shares Outstanding (000),Assets Under Management\n12/31/2024,10,100,1000000\n", "QLD",
                                proshares_storico.RIALZO)
    proshares_storico.leggi(_csv_ps([("12/31/2024", 10.0, 100.0, 1_000_000.0)]), "FINTO")     # senza lato: nessun controllo
    # la cache: senza la colonna del nome (di prima) si richiede; con il nome si controlla
    chiesti = []
    monkeypatch.setattr(proshares_storico.proshares, "scarica", lambda s: chiesti.append(s) or su)
    cartella = tmp_path / "proshares_storico"
    cartella.mkdir()
    pd.DataFrame({"quote": [1.0], "quote_file": [1.0], "nav": [1.0], "patrimonio": [1000.0]},
                 index=pd.Index(["2024-12-31"], name="giorno")).to_csv(cartella / "QLD.csv.gz", compression="gzip")
    tab, _ = proshares_storico.storico("QLD", tmp_path, proshares_storico.RIALZO)
    assert chiesti == ["QLD"] and tab.loc[date(2024, 12, 31), "quote"] == pytest.approx(100.0)
    tab2, _ = proshares_storico.storico("QLD", tmp_path, proshares_storico.RIALZO)              # dalla cache nuova, senza chiedere
    assert chiesti == ["QLD"] and list(tab2["nome"]) == list(tab["nome"])
    with pytest.raises(SystemExit, match="al ribasso"):
        proshares_storico.storico("QLD", tmp_path, proshares_storico.RIBASSO)


# --- I93: la pressione degli speculatori ------------------------------------------------------------------------------------------
def _cot_a_mano() -> pd.DataFrame:
    """Tre settimane (posizioni dei martedì 5, 12 e 19 gennaio 2016) più una che esce dopo la decisione del 29 gennaio (il 26)."""
    t1, t2, t3, t4 = date(2016, 1, 5), date(2016, 1, 12), date(2016, 1, 19), date(2016, 1, 26)
    r = [riga_cot(t1, "A1", 95, 5), riga_cot(t2, "A1", 50, 50), riga_cot(t3, "A1", 60, 40),          # ultimi 2: 0,0 e 0,2 → 0,1
         riga_cot(t2, "A2", 60, 40), riga_cot(t3, "A2", 60, 40),                                       # 0,2 e 0,2 → 0,2
         riga_cot(t2, "A3", 80, 20), riga_cot(t3, "A3", 80, 20), riga_cot(t4, "A3", 0, 100),           # 0,6 (t4 esce il 29: dopo)
         riga_cot(t2, "B1", 75, 25, aperti=500), riga_cot(t2, "B1x", 25, 75, aperti=900),              # B1: il codice con più aperti
         riga_cot(t3, "B1", 75, 25, aperti=900), riga_cot(t3, "B1x", 25, 75, aperti=500),              # t2: −0,5; t3: +0,5 → 0,0
         riga_cot(t2, "B2", 30, 70), riga_cot(t3, "B2", 10, 90),                                       # −0,4 e −0,8 → −0,6
         riga_cot(t3, "C1", 70, 30)]                                                                   # una sola settimana: niente
    return l5b.tabella_cot(pd.DataFrame(r))


def test_i93_la_media_e_lo_standard_della_classe_a_mano():
    D = date(2016, 1, 29)                                    # venerdì: le posizioni del 26 escono quel giorno, si vedono dal lunedì
    cal = feriali("2016-01-04", "2016-02-05")
    dati = dati_di(cal, {"cot": _cot_a_mano()})
    classi = (("A", (("FA1", ("A1",)), ("FA2", ("A2",)), ("FA3", ("A3",)))), ("B", (("FB1", ("B1", "B1x")), ("FB2", ("B2",)))),
              ("C", (("FC1", ("C1",)),)))
    p = {"classi": classi, "rapporti": 2}
    fondi = ["FA1", "FA2", "FA3", "FB1", "FB2", "FC1"]
    v = l5b.pressione_degli_speculatori(dati.vista(D), D, fondi, p)
    # classe A: 0,1 0,2 0,6 → media 0,3, deviazione campionaria √0,07
    s = math.sqrt(0.07)
    assert v["FA1"] == pytest.approx(-0.2 / s) and v["FA2"] == pytest.approx(-0.1 / s) and v["FA3"] == pytest.approx(0.3 / s)
    # classe B: FB1 0,0 (−0,5 dal codice B1x il 12, +0,5 da B1 il 19), FB2 −0,6 → ±1/√2
    assert v["FB1"] == pytest.approx(1 / math.sqrt(2)) and v["FB2"] == pytest.approx(-1 / math.sqrt(2))
    assert "FC1" not in v                                    # un solo rapporto: niente segnale (e la classe C non si standardizza)
    # lunedì 1° febbraio il rapporto del 26 si vede: FA3 passa a (0,6 + (−1,0)) / 2 = −0,2
    v2 = l5b.pressione_degli_speculatori(dati.vista(date(2016, 2, 1)), date(2016, 2, 1), fondi, p)
    m = np.mean([0.1, 0.2, -0.2])
    assert v2["FA3"] == pytest.approx((-0.2 - m) / np.std([0.1, 0.2, -0.2], ddof=1))


def test_i93_la_chiusura_del_governo_e_ion_con_le_date_vere():
    cot = l5b.carica_cot(finta=True)["cot"]
    cal = feriali("2018-11-01", "2023-03-31")
    dati = dati_di(cal, {"cot": cot})

    def ultima(g: date) -> date:
        x = dati.vista(g).extra("cot")
        return max(x.loc[x["codice"] == "088691", "data"])
    assert ultima(date(2018, 12, 31)) == date(2018, 12, 18)  # nessun recupero ancora
    assert ultima(date(2019, 1, 31)) == date(2018, 12, 18)
    assert ultima(date(2019, 2, 28)) == date(2019, 2, 12)    # uscito martedì 26 febbraio, visto dal 27
    assert ultima(date(2019, 3, 29)) == date(2019, 3, 19)
    assert ultima(date(2023, 2, 28)) == date(2023, 1, 31)    # ION: le posizioni del 31 gennaio uscite il 24 febbraio
    assert ultima(date(2023, 3, 31)) == date(2023, 3, 21)
    # il Nikkei senza qualche settimana: i 52 rapporti vanno più indietro, il segnale c'è lo stesso
    D = date(2022, 6, 30)
    v, usate, _ = l5b.media_della_pressione(dati.vista(D).extra("cot"), ("240741",), 52)
    assert v is not None and len(usate) == 52 and (max(usate["data"]) - min(usate["data"])).days > 51 * 7


def test_i93_il_russell_della_settimana_e_quello_con_piu_contratti_aperti():
    cot = l5b.carica_cot(finta=True)["cot"]
    x = l5b.settimane_del_fondo(cot, ("23977A", "239742"))
    assert not x["data"].duplicated().any()
    entrambi = cot[cot["codice"].isin(["23977A", "239742"])]
    for g, gruppo in entrambi.groupby("data"):
        assert x.loc[x["data"] == g, "aperti"].iloc[0] == gruppo["aperti"].max(), g
    assert set(x.loc[x["data"] < date(2017, 8, 15), "codice"]) == {"23977A"}
    assert set(x.loc[x["data"] > date(2018, 6, 5), "codice"]) == {"239742"}


# --- I106 e I107: i flussi dei fondi a leva -------------------------------------------------------------------------------------------
def test_i106_i_penultimi_giorni_e_il_flusso_netto_a_mano():
    giorni = [date(2016, 1, 27), date(2016, 1, 28), date(2016, 1, 29), date(2016, 2, 25), date(2016, 2, 26), date(2016, 2, 29)]
    pen = l5b.penultimi_giorni(giorni)
    assert pen == {(2016, 1): date(2016, 1, 28), (2016, 2): date(2016, 2, 26)}
    tab = pd.DataFrame({"SU": [100.0, 100.0, 999.0, 110.0, 110.0, 999.0], "GIU": [200.0, 200.0, 1.0, 180.0, 180.0, 1.0]},
                       index=pd.Index(giorni, dtype=object))
    netti = l5b.flussi_netti(tab, (("IDX", "SU", "GIU"),), pen)["IDX"]
    assert list(netti) == [(2016, 2)] and netti[(2016, 2)] == pytest.approx(0.10 - (-0.10))   # le righe dell'ultimo giorno non contano


def test_i106_la_sorpresa_dei_minimi_quadrati_a_mano():
    mesi = [(2010, m) for m in range(1, 13)] + [(2011, m) for m in range(1, 5)]
    rng = np.random.default_rng(3)
    netti = {m: float(x) for m, x in zip(mesi, rng.normal(0, 0.05, len(mesi)))}
    M = (2011, 4)
    x = np.array([netti[l5b.mese_prima(t)] for t in mesi[1:]])
    y = np.array([netti[t] for t in mesi[1:]])
    gamma, a = np.polyfit(x, y, 1)
    v, motivo = l5b.sorpresa(netti, M, minimo=12)
    assert motivo == "" and v == pytest.approx(netti[M] - (a + gamma * netti[(2011, 3)]))
    # una retta esatta: la sorpresa è zero; con 11 coppie: niente; senza il mese prima: niente
    retta = {(2010, 1): 0.10}
    for t in mesi[1:]:
        retta[t] = 0.01 + 0.5 * retta[l5b.mese_prima(t)]
    assert l5b.sorpresa(retta, M, 12)[0] == pytest.approx(0.0, abs=1e-12)
    assert l5b.sorpresa(netti, (2011, 3), 15) == (None, "pochi_mesi")
    assert l5b.sorpresa({k: v for k, v in netti.items() if k != (2011, 3)}, M, 12) == (None, "senza_netto")
    # solo i mesi fino a M: un mese dopo non cambia niente
    assert l5b.sorpresa({**netti, (2011, 5): 9.9}, M, 12)[0] == pytest.approx(v)


def _dati_flussi(codice: str):
    idea = banco.SEGNALI[codice]
    f = banco.fonti_finte(titoli=5, fondi=list(idea.parametri["fondi"]))
    cal = [g for g in f.giorni() if g <= banco.FINO]
    barre, rett, _, _, _ = banco.carica_prezzi(f, sorted(set(idea.parametri["fondi"]) | {SPY}), cal)
    extra, _ = banco.taglia_extra(idea.carica(finta=True, simboli=[SPY]))
    return cal, barre, rett, extra


def test_i106_il_segnale_sulle_quote_finte_rifatto_a_mano():
    cal, barre, rett, extra = _dati_flussi("I106")
    D = date(2018, 3, 30)
    p = p_di("I106")
    v = l5b.flussi_degli_indici(banco.Dati(cal, barre, rett, extra).vista(D), D, list(p["fondi"]), p)
    tab = extra["quote_leva"]
    giorni = sorted({g for g in tab.index if g < cal[0]} | {g for g in cal if g <= D})
    pen = {m: g for m, g in l5b.penultimi_giorni(giorni).items() if m <= (2018, 3)}
    assert pen[(2018, 3)] == date(2018, 3, 29) and pen[(2006, 7)] == date(2006, 7, 28)
    for sott, su, giu in l5b.COPPIE_I106:
        netti = {}
        for m in sorted(pen):
            pm = l5b.mese_prima(m)
            if pm in pen:
                a1, b1 = tab.at[pen[pm], su], tab.at[pen[m], su]
                a2, b2 = tab.at[pen[pm], giu], tab.at[pen[m], giu]
                netti[m] = (b1 / a1 - 1) - (b2 / a2 - 1)
        x = np.array([netti[l5b.mese_prima(t)] for t in netti if l5b.mese_prima(t) in netti])
        y = np.array([netti[t] for t in netti if l5b.mese_prima(t) in netti])
        gamma, a = np.polyfit(x, y, 1)
        assert v[sott] == pytest.approx(netti[(2018, 3)] - (a + gamma * netti[(2018, 2)])), sott
    # la forma D compra i 2 con il valore più basso (verso −1)
    assert banco.SEGNALI["I106"].parametri["verso"] == -1


def test_i107_i_cinque_piu_bassi_e_il_sottostante_senza_i_dati_fuori():
    cal, barre, rett, extra = _dati_flussi("I107")
    p = p_di("I107")
    dati = banco.Dati(cal, barre, rett, extra)
    D = date(2019, 5, 31)                                    # manca la riga di EZJ del 30 maggio (finta): EWJ fuori, gli altri dentro
    v = l5b.segnali_dei_flussi(dati.vista(D), D, p, "TEST")
    assert "EWJ" not in v and len(v) == 33                  # 34 sottostanti (scheda, sezione 7: 8 e 10 dicembre 2026)
    scelti = l5b.flussi_di_tutte_le_classi(dati.vista(D), D, list(p["fondi"]), p)
    assert scelti == sorted(sorted(v, key=lambda s: (v[s], s))[:l5b.K_I107]) and len(scelti) == l5b.K_I107 == 6
    # con meno di k sottostanti con il segnale: None (il mese in contanti)
    pochi = {**p, "coppie": p["coppie"][:4]}
    assert l5b.flussi_di_tutte_le_classi(dati.vista(D), D, list(p["fondi"]), pochi) is None


@pytest.mark.parametrize("codice", ("I93", "I106", "I107"))
def test_le_idee_non_vedono_i_dati_dopo_la_decisione(codice):
    idea = banco.SEGNALI[codice]
    p, fondi = idea.parametri, sorted(idea.parametri["fondi"])
    f = banco.fonti_finte(titoli=5, fondi=fondi)
    cal = [g for g in f.giorni() if g <= banco.FINO]
    barre, rett, _, _, _ = banco.carica_prezzi(f, sorted(set(fondi) | {SPY}), cal)
    extra, _ = banco.taglia_extra(idea.carica(finta=True, simboli=[SPY]))
    pieno = banco.Dati(cal, barre, rett, extra)
    decisioni = [g for g, _ in banco.giorni_della_decisione(cal, "mese")]
    for D in [g for g in decisioni if date(2016, 6, 1) <= g <= date(2024, 6, 30)][::9]:
        prima = idea.funzione(pieno.vista(D), D, fondi, p)
        assert prima, (codice, D)
        corto = banco.Dati(cal, barre, rett, tronca(extra, D))
        assert idea.funzione(corto.vista(D), D, fondi, p) == prima, (codice, D)
        # i dati in più pubblici dopo D cambiati (×3 o il segno), e i prezzi dopo D ×3: niente cambia
        altri = {}
        for k, x in extra.items():
            dopo = banco._tempi_ny(x.index) > np.datetime64(datetime.combine(D, time(16)), "ns")
            x = x.copy()
            if k == "cot":
                x.loc[dopo, "spec_lunghe"] = x.loc[dopo, "spec_corte"] * 3 + 1
            else:
                x.loc[dopo] = x.loc[dopo] * 3
            altri[k] = x
        ch = {s: x * np.where(np.array([g > D for g in x.index]), 3.0, 1.0) for s, x in rett.items()}
        assert idea.funzione(banco.Dati(cal, barre, ch, altri).vista(D), D, fondi, p) == prima, (codice, D)


def test_i106_la_riga_dell_ultimo_giorno_non_conta():
    cal, barre, rett, extra = _dati_flussi("I106")
    D = date(2020, 4, 30)
    p = p_di("I106")
    prima = l5b.flussi_degli_indici(banco.Dati(cal, barre, rett, extra).vista(D), D, list(p["fondi"]), p)
    x = extra["quote_leva"].copy()
    x.loc[D] = x.loc[D] * 5                                  # la riga di D (pubblicata la sera): non entra
    dopo = l5b.flussi_degli_indici(banco.Dati(cal, barre, rett, {"quote_leva": x}).vista(D), D, list(p["fondi"]), p)
    assert dopo == prima


# --- I98 (non registrata): il segnale c'è -----------------------------------------------------------------------------------------
def test_i98_q_di_chi_si_copre_a_mano_e_la_settimana_senza_rapporto():
    t1, t2 = date(2016, 3, 1), date(2016, 3, 8)
    righe = pd.DataFrame([riga_cot(t1, "088691", 0, 0, aperti=1000, cl=300, cs=500),          # netto −200
                          riga_cot(t2, "088691", 0, 0, aperti=1100, cl=400, cs=450),          # netto −50 → Q = 150 / 1000
                          riga_cot(t1, "084691", 0, 0, aperti=400, cl=100, cs=100),
                          riga_cot(t2, "084691", 0, 0, aperti=500, cl=100, cs=180)])          # Q = −80 / 400
    cot = l5b.tabella_cot_all_uscita(righe)
    assert l5b.q_di_chi_si_copre(cot, "088691") == pytest.approx(0.15)
    assert l5b.q_di_chi_si_copre(cot, "084691") == pytest.approx(-0.2)
    assert l5b.q_di_chi_si_copre(cot, "075651") is None
    cal = feriali("2016-02-29", "2016-03-25")
    dati = dati_di(cal, {"cot": cot})
    p = {"mercati": (("GLD", "088691"), ("SLV", "084691"))}
    # venerdì 11 marzo alle 15:30 esce il rapporto dell'8: alla chiusura si vede
    assert l5b.chi_si_copre(dati.vista(date(2016, 3, 11)), date(2016, 3, 11), ["GLD", "SLV"], p) == pytest.approx(
        {"GLD": 0.15, "SLV": -0.2})
    assert l5b.chi_si_copre(dati.vista(date(2016, 3, 10)), date(2016, 3, 10), ["GLD", "SLV"], p) is None   # giovedì: non uscito
    assert l5b.chi_si_copre(dati.vista(date(2016, 3, 18)), date(2016, 3, 18), ["GLD", "SLV"], p) is None   # nessun rapporto nuovo


# --- ogni idea registrata gira con --finta --------------------------------------------------------------------------------------------
@pytest.mark.parametrize("codice", l5b.REGISTRATE)
def test_la_prova_finta_del_banco_gira_fino_in_fondo(codice):
    l5b.CONTATI.pop(codice, None)
    out = banco.esegui(codice, finta=True)
    c = out["c"]
    r = c["out"]["costi"]
    assert c["forma"] == "D" and len(c["decisioni"]) == 107 and c["g"] is not None and not c["senza"], codice
    assert not c["piano"]["mancanti"] and c["inizio"] == date(2016, 2, 1), codice
    fondi = set(banco.SEGNALI[codice].parametri["fondi"])
    assert set(r.esecuzioni["simbolo"]) <= fondi and c["g"]["costi"].index.max() == banco.FINO, codice
    quanti = {len(v) for v in c["piano"]["scelti"].values()}
    assert quanti == {{"I93": 7, "I106": 2, "I107": 6}[codice]}, codice
    testo = "\n".join(out["testo"])
    assert "lotto 5b" in testo and "Contati nel calcolo" in testo and "2025-" not in testo.split("## I dati")[1], codice
    if codice == "I107":
        assert "senza la riga del penultimo giorno" in testo


@pytest.mark.parametrize("codice", ("I93", "I107"))
def test_il_programma_dalla_riga_di_comando_trova_le_idee_del_lotto_5b(codice):
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", codice, "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=600, check=False)
    assert r.returncode == 0, r.stderr[-2000:]
    assert f"PROVA LOCALE del banco (idea {codice}, forma D)" in r.stdout and "nessuna posizione" not in r.stdout


def test_i_dati_finti_senza_il_periodo_chiuso():
    cot = l5b.carica_cot(finta=True)["cot"]
    assert max(cot.index) <= banco.FINO and max(cot["data"]) <= banco.FINO and max(cot["uscita"]) <= banco.FINO
    assert max(cot["data"]) == date(2024, 12, 24)            # le posizioni del 31 dicembre 2024 escono nel 2025: tolte
    for carica in (l5b.carica_i106, l5b.carica_i107):
        q = carica(finta=True)["quote_leva"]
        assert max(q.index) == date(2024, 12, 31) and q.notna().sum().min() > 4000


# --- I130 e I137 (non registrate): le parti del segnale che non dipendono dalla forma -------------------------------------------------
def test_i130_la_variazione_nell_ultima_edizione_a_mano():
    righe = [("201601", "USA", (2015, 10), 99.0), ("201601", "USA", (2015, 11), 99.5),
             ("201602", "USA", (2015, 11), 99.4), ("201602", "USA", (2015, 12), 99.1),     # ultima edizione: 99,1 − 99,4 = −0,3
             ("201602", "AUT", (2015, 11), 100.0), ("201602", "AUT", (2015, 12), 100.2),   # +0,2
             ("201601", "RUS", (2015, 10), 98.0), ("201601", "RUS", (2015, 11), 98.4),     # solo nell'edizione vecchia: niente
             ("201602", "BRA", (2015, 10), 97.0), ("201602", "BRA", (2015, 12), 97.5)]     # due mesi non di fila: niente
    v = pd.DataFrame(righe, columns=["edizione", "paese", "mese", "valore"])
    out = l5b.variazione_del_cli(v, l5b.PAESI_I130)
    assert out == pytest.approx({"SPY": -0.3, "EWO": 0.2}) and "ERUS" not in out and "EWZ" not in out
    assert l5b.variazione_del_cli(v.iloc[:0], l5b.PAESI_I130) == {}
    assert len(l5b.PAESI_I130) == 31 and len({f for f, _ in l5b.PAESI_I130}) == 31 and l5b.K_I130 == 6


def test_i137_la_finestra_intorno_al_dato():
    g = date(2016, 1, 7)
    assert l5b.finestra_del_dato(datetime.combine(g, time(10, 30))) == (datetime.combine(g, time(9, 30)), datetime.combine(g, time(11)))
    assert l5b.finestra_del_dato(datetime.combine(g, time(12))) == (datetime.combine(g, time(10, 30)), datetime.combine(g, time(12, 30)))
    assert l5b.finestra_del_dato(datetime.combine(g, time(9, 0))) is None
    assert l5b.finestra_del_dato(datetime.combine(g, time(15, 45))) is None
