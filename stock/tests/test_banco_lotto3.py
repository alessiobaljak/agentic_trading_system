"""Test del lotto 3 del banco di prova (`stock/prove/banco_lotto3.py`, scheda `stock/prove/banco/SCHEDA_I127.md`) e del caricatore dei
dividendi con i campi (`stock/dati/dividendi_campi.py`): su dati finti piccoli i numeri calcolati a mano, il verso della scheda, niente
dopo la decisione e niente del periodo chiuso; la I149 (registrata l'8 dicembre 2026 con la forma C all'asta di chiusura): i dividendi
regolari, la notizia tardiva, il giorno dell'asta; la I127 e la I149 girano con --finta. Senza rete."""
from __future__ import annotations

import subprocess
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import pytest

from stock.dati import archivio
from stock.dati import dividendi_campi as dc
from stock.dati import notizie as archivio_notizie
from stock.prove import banco
from stock.prove import banco_lotto3 as l3

RADICE = Path(__file__).resolve().parents[2]
NY = ZoneInfo("America/New_York")


# --- attrezzi ---------------------------------------------------------------------------------------------------------------------
def feriali(a: str, b: str) -> list[date]:
    return [d.date() for d in pd.bdate_range(a, b)]


def ny(g: date, ora: int, minuto: int = 0) -> pd.Timestamp:
    return pd.Timestamp(datetime.combine(g, time(ora, minuto)), tz=NY).tz_convert("UTC")


def tabella_notizie(righe: list[tuple]) -> pd.DataFrame:
    """(ora UTC, simboli, titolo) → la tabella delle notizie come la dà il caricatore."""
    return pd.DataFrame({"simboli": [r[1] for r in righe], "titolo": [r[2] for r in righe]},
                        index=pd.DatetimeIndex([r[0] for r in righe], name="creata")).sort_index()


def riga(s: str, g: date, x: float = 1.0, special=True, foreign=False, sub: str = "") -> dict:
    return {"simbolo": s, "stacco": g, "importo": x, "special": special, "foreign": foreign, "sub_type": sub}


@pytest.fixture(autouse=True)
def conti_puliti():
    l3.CONTATI.clear()
    l3.INFO.clear()
    yield
    l3.CONTATI.clear()
    l3.INFO.clear()


# --- la registrazione ---------------------------------------------------------------------------------------------------------------
def test_la_i127_e_la_i149_sono_registrate_come_dicono_le_schede():
    assert l3.REGISTRATE == ("I127", "I149") and l3.NON_REGISTRATE == {}
    idea = banco.SEGNALI["I127"]
    p = idea.parametri
    assert idea.forma == "C" and p["verso"] == 1 and p["giorni"] == 19 and p["universo"] is None and p["famiglia"] == "dividendi"
    assert idea.carica is not None and p["finestra"] == l3.FINESTRA == 60
    banco.verifica_parametri("C", p)
    scheda = (RADICE / "stock" / "prove" / p["scheda"]).read_text()
    assert "**N = 19**" in scheda and "giorno **+2**" in scheda and "giorno **+21**" in scheda and "60 giorni" in scheda
    # la I149: la scheda chiedeva le aste di chiusura (nessuna forma di prima bastava); la forma C all'asta di BANCO.md dell'8 dicembre
    scheda = (RADICE / "stock" / "prove" / "banco" / "SCHEDA_I149.md").read_text()
    assert "Nessuna delle cinque senza cambiarla" in scheda and "**N = 1**" in scheda and "primi 40 in ordine alfabetico" in scheda
    assert "C, un allargamento (8 dicembre 2026, prima del calcolo, per la scheda I149)" in (RADICE / "stock" / "prove" / "BANCO.md").read_text()
    i149 = banco.SEGNALI["I149"]
    q = i149.parametri
    assert i149.forma == "C" and q["ordini"] == banco.ASTA and q["giorni"] == 1 and q["verso"] == 1 and q["universo"] == "sp500"
    assert q["famiglia"] == "dividendi" and i149.carica is l3.carica_regolari and i149.funzione is l3.stacchi_regolari
    banco.verifica_parametri("C", q)
    assert len(l3.ambiguita_di("I149")) == 6 and l3.ambiguita_di("I80") == []
    assert not set(l3.ambiguita_di("I127")) & set(l3.ambiguita_di("I149"))            # le ambiguità di un'idea non valgono per l'altra
    assert {"I127", "I149"} <= set(banco.carica_lotti())


# --- il caricatore dei dividendi con i campi --------------------------------------------------------------------------------------
def test_il_caricatore_legge_i_tre_campi_e_toglie_il_periodo_chiuso_appena_letto():
    ca = {"cash_dividends": [
        {"symbol": "AAA", "ex_date": "2019-05-10", "rate": 1.5, "special": True, "foreign": False},
        {"symbol": "AAA", "ex_date": "2019-08-09", "rate": 0.4, "special": False, "foreign": False, "sub_type": "return_of_capital"},
        {"symbol": "AAA", "ex_date": "2024-12-31", "rate": 0.4, "special": False, "foreign": True},
        {"symbol": "AAA", "ex_date": "2025-01-02", "rate": 9.0, "special": True, "foreign": False},       # periodo chiuso: tolto
        {"symbol": "BBB", "ex_date": "2019-05-10", "rate": 2.0},                                         # i campi mancano: None
        {"symbol": "BBB", "ex_date": "2019-06-10", "rate": 2.0, "special": "true", "foreign": 0},        # non vero o falso: None
        {"symbol": "BBB", "rate": 2.0, "special": True, "foreign": False},                               # senza stacco: non si usa
        {"symbol": "ZZZ", "ex_date": "2019-05-10", "rate": 2.0, "special": True, "foreign": False},      # simbolo non chiesto
    ]}
    r = dc.righe_della_risposta(ca, ["AAA", "BBB"])
    assert [tuple(x.values()) for x in r] == [
        ("AAA", date(2019, 5, 10), 1.5, True, False, ""), ("AAA", date(2019, 8, 9), 0.4, False, False, "return_of_capital"),
        ("AAA", date(2024, 12, 31), 0.4, False, True, ""), ("BBB", date(2019, 5, 10), 2.0, None, None, ""),
        ("BBB", date(2019, 6, 10), 2.0, None, None, "")]
    assert len(dc.tabella(r + r)) == len(r)                                         # una riga uguale due volte conta una volta
    with pytest.raises(SystemExit, match="periodo chiuso"):
        dc.tabella([riga("AAA", date(2025, 1, 2))])


def test_la_cache_sta_fuori_dal_repository_e_non_si_richiede(tmp_path, monkeypatch):
    chiesti = []

    def scarica_finta(simboli, *a, **k):
        chiesti.append(list(simboli))
        return {s: dc.tabella([riga(s, date(2019, 5, 10), 1.5), riga(s, date(2019, 8, 9), 0.4, False, None, "interest")])
                for s in simboli if s != "RIF"}                                     # RIF: rifiutato da Alpaca
    monkeypatch.setattr(dc, "scarica", scarica_finta)
    d = dc.dividendi(["BBB", "AAA", "RIF"], cartella=tmp_path)
    assert chiesti == [["AAA", "BBB", "RIF"]] and d.attrs["senza"] == ("RIF",)
    assert (tmp_path / "AAA" / "dividendi_campi.csv.gz").exists() and not (tmp_path / "RIF").exists()
    assert [tuple(x) for x in d.itertuples(index=False)] == [
        ("AAA", date(2019, 5, 10), 1.5, True, False, ""), ("AAA", date(2019, 8, 9), 0.4, False, None, "interest"),
        ("BBB", date(2019, 5, 10), 1.5, True, False, ""), ("BBB", date(2019, 8, 9), 0.4, False, None, "interest")]
    d2 = dc.dividendi(["AAA", "BBB"], cartella=tmp_path)                            # dalla cache, senza richieste
    assert len(chiesti) == 1 and d2.equals(d)
    with pytest.raises(archivio.CartellaVietata):
        dc.dividendi(["AAA"], cartella=RADICE / "stock" / "dati_dentro")


def test_le_notizie_solo_il_titolo_i_simboli_e_niente_dal_2025(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path))
    righe = {(2016, 1): [("2016-01-05T13:00:00Z", "AAA", "AAA Declares Special Dividend", ""),
                         ("2016-01-06T13:00:00Z", "AAA", "AAA earnings beat", "special dividend in the summary"),   # solo il riassunto
                         ("2016-01-07T13:00:00Z", "CCC", "CCC special distribution", ""),                           # altro simbolo
                         ("2016-01-08T13:00:00Z", "BBB AAA", "Two firms raise dividends", "")],
             (2024, 12): [("2025-01-01T03:00:00Z", "AAA", "AAA special dividend", ""),          # le 22 del 31 dicembre a New York: resta
                          ("2025-01-01T06:00:00Z", "AAA", "AAA special dividend", "")]}        # l'1 del 1° gennaio a New York: tolta
    for (a, m), rr in righe.items():
        f = archivio_notizie._file(a, m)
        f.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rr, columns=["creata", "simboli", "titolo", "riassunto"]).assign(id=range(len(rr))).to_csv(
            f, index=False, compression="gzip")
    t = dc.titoli_sui_dividendi({"AAA"}, mesi=[(2016, 1), (2024, 12)])
    assert list(t.index) == [pd.Timestamp("2016-01-05T13:00:00Z"), pd.Timestamp("2016-01-08T13:00:00Z"),
                             pd.Timestamp("2025-01-01T03:00:00Z")]
    assert list(t["simboli"]) == [("AAA",), ("BBB", "AAA"), ("AAA",)] and str(t.index.tz) == "UTC"
    with pytest.raises(SystemExit, match="p028b"):
        dc.titoli_sui_dividendi({"AAA"}, mesi=[(2016, 1), (2016, 2)])


# --- I127: gli annunci ------------------------------------------------------------------------------------------------------------
def test_i127_le_parole_del_titolo():
    for sì in ("AAA Declares Special Cash Dividend", "SPECIAL DIVIDENDS ahead", "Board approves special distribution",
               "special-dividend payout", "Special Distributions Announced"):
        assert l3.titolo_speciale(sì), sì
    for no in ("AAA especially strong; dividend raised", "Specialty retailer declares dividend", "AAA special meeting",
               "AAA declares quarterly dividend", "Dividendos especiales"):
        assert not l3.titolo_speciale(no), no


def test_i127_gli_annunci_a_mano():
    div = dc.tabella([
        riga("AAA", date(2019, 6, 14), 2.0),
        riga("AAA", date(2019, 3, 15), 0.5, special=False),                             # regolare: non conta
        riga("BBB", date(2019, 6, 14), 3.0),
        riga("CCC", date(2019, 3, 1), 1.0, foreign=True), riga("CCC", date(2019, 9, 3), 1.0, sub="interest"),
        riga("DDD", date(2019, 5, 1), 1.0), riga("DDD", date(2019, 6, 30), 1.0), riga("DDD", date(2019, 9, 1), 1.0),
        riga("EEE", date(2016, 3, 1), 4.0), riga("FFF", date(2016, 2, 29), 4.0),
        riga("GGG", date(2019, 6, 14), 1.0, special=None), riga("HHH", date(2019, 6, 14), 1.0, foreign=None),
    ])
    nt = tabella_notizie([
        (ny(date(2019, 4, 14), 23), ("AAA",), "AAA Declares Special Dividend"),        # 61 giorni prima a New York (il 15 in UTC)
        (ny(date(2019, 4, 15), 10), ("AAA",), "AAA Declares Special Dividend"),        # 60 giorni prima: la prima
        (ny(date(2019, 5, 2), 8), ("AAA", "SPY"), "AAA special dividend reminder"),
        (ny(date(2019, 5, 2), 8), ("BBB",), "BBB especially strong year, dividend raised"),
        (ny(date(2019, 5, 3), 8), ("CCC",), "BBB SPECIAL DIVIDENDS"),                  # BBB non è fra i simboli
        (ny(date(2019, 6, 14), 8), ("BBB",), "BBB Special Distributions"),             # il giorno dello stacco: non è prima
        (ny(date(2019, 4, 20), 7), ("DDD",), "DDD special dividend"),
        (ny(date(2019, 6, 20), 7), ("DDD",), "DDD special dividend"),
        (ny(date(2019, 8, 20), 18), ("DDD",), "DDD declares special cash distribution"),
        (ny(date(2016, 1, 1), 9), ("EEE",), "EEE special dividend"),
        (ny(date(2016, 1, 4), 9), ("FFF",), "FFF special dividend"),
        (ny(date(2019, 6, 1), 9), ("GGG", "HHH", "CCC"), "GGG, HHH and CCC special dividends"),
    ])
    ann, conti = l3.annunci_speciali(div, nt)
    assert [(t, s, g, x) for t, s, g, x in zip(ann.index, ann["simbolo"], ann["stacco"], ann["importo"])] == [
        (ny(date(2016, 1, 1), 9), "EEE", date(2016, 3, 1), 4.0),                     # i 60 giorni cominciano il 1° gennaio 2016
        (ny(date(2019, 4, 15), 10), "AAA", date(2019, 6, 14), 2.0),
        (ny(date(2019, 4, 20), 7), "DDD", date(2019, 5, 1), 1.0),
        (ny(date(2019, 8, 20), 18), "DDD", date(2019, 9, 1), 1.0)]                   # 63 giorni dopo il 30 giugno: non è un secondo
    assert str(ann.index.tz) == "UTC"
    assert conti["speciali"] == {("AAA", date(2019, 6, 14)), ("BBB", date(2019, 6, 14)), ("DDD", date(2019, 5, 1)),
                                 ("DDD", date(2019, 6, 30)), ("DDD", date(2019, 9, 1)), ("EEE", date(2016, 3, 1)),
                                 ("FFF", date(2016, 2, 29))}
    assert conti["esteri_o_sottotipo"] == {("CCC", date(2019, 3, 1)), ("CCC", date(2019, 9, 3))}
    assert conti["campi_vuoti"] == {("GGG", date(2019, 6, 14)), ("HHH", date(2019, 6, 14))}
    assert conti["secondo_nei_60"] == {("DDD", date(2019, 6, 30))}                    # 60 giorni dopo il 1° maggio: entro
    assert conti["finestra_prima"] == {("FFF", date(2016, 2, 29))}                    # i 60 giorni cominciano il 31 dicembre 2015
    assert conti["senza_notizia"] == {("BBB", date(2019, 6, 14))}


def test_i127_lo_stesso_speciale_due_volte_conta_una_volta():
    div = pd.DataFrame([riga("AAA", date(2019, 6, 14), 2.0), riga("AAA", date(2019, 6, 14), 2.0)])
    speciali, conti = l3.speciali_della_scheda(div)
    assert speciali == [("AAA", date(2019, 6, 14), 2.0)] and conti["speciali"] == {("AAA", date(2019, 6, 14))}


# --- I127: il giorno 0, l'S&P 500 del giorno 0 e i tempi del banco --------------------------------------------------------------------
def _membri(g: date) -> set[str]:
    return {4: {"AAA", "BBB", "CCC", "EEE"}, 5: {"AAA", "BBB", "FFF"}}.get(g.month, {"AAA", "BBB", "GGG"})


def test_i127_il_giorno_0_l_s_p_500_del_giorno_0_e_l_ingresso_al_giorno_piu_2():
    cal = feriali("2019-01-02", "2019-12-31")
    ann = pd.DataFrame({"simbolo": ["AAA", "BBB", "CCC", "EEE", "FFF", "GGG"], "stacco": [date(2019, 6, 14)] * 6, "importo": 1.0},
                       index=pd.DatetimeIndex([ny(date(2019, 4, 12), 8), ny(date(2019, 4, 12), 9, 30), ny(date(2019, 4, 13), 7),
                                               ny(date(2019, 4, 30), 17), ny(date(2019, 5, 30), 10), ny(date(2019, 12, 31), 8)]))
    d = banco.Dati(cal, {}, {}, {"annunci_speciali": ann}, _membri)
    ev = l3.dividendi_speciali(d.vista(cal[-1]), banco.SEGNALI["I127"].parametri)
    # AAA: venerdì 12 aprile prima delle 9:30 → giorno 0 il 12, +1 lunedì 15. BBB alle 9:30 e CCC di sabato → giorno 0 lunedì 15.
    # EEE: dopo la chiusura del 30 aprile → giorno 0 il 1° maggio, quando non è più nell'indice. FFF: giorno 0 il 31 maggio, nell'indice
    # (il giorno +1, il 3 giugno, non lo è più: conta il giorno 0). GGG: giorno 0 il 31 dicembre, senza il giorno +1.
    assert ev == [banco.Evento("AAA", date(2019, 4, 15)), banco.Evento("BBB", date(2019, 4, 16)), banco.Evento("CCC", date(2019, 4, 16)),
                  banco.Evento("FFF", date(2019, 6, 3))]
    c = l3.CONTATI["I127"]
    assert c["fuori_sp500"] == {("EEE", date(2019, 5, 1))} and c["giorno0_fuori"] == {("GGG", date(2019, 12, 31))}
    assert c["eventi"] == {("AAA", date(2019, 4, 12)), ("BBB", date(2019, 4, 15)), ("CCC", date(2019, 4, 15)), ("FFF", date(2019, 5, 31))}
    p = banco.SEGNALI["I127"].parametri
    pronti, fuori = banco.programma_eventi(ev, cal, p["giorni"], _membri, p["universo"], ["AAA", "BBB", "CCC", "FFF"], p["verso"])
    a = pronti[date(2019, 4, 15)][0]
    # i giorni di borsa (finti: tutti i feriali) dopo il 12 aprile: +1 il 15, +2 il 16, ..., +21 il 13 maggio
    assert (a.simbolo, a.verso, a.ingresso, a.uscita) == ("AAA", 1, date(2019, 4, 16), date(2019, 5, 13))
    assert cal.index(a.uscita) - cal.index(date(2019, 4, 12)) == 21 and cal.index(a.ingresso) - cal.index(date(2019, 4, 12)) == 2
    f = pronti[date(2019, 6, 3)][0]
    assert f.ingresso == date(2019, 6, 4) and sum(fuori.values()) == 0                # universo None: l'indice l'ha già guardato la scheda


def test_i127_le_righe_dei_conteggi_e_gli_anni_senza_eventi():
    l3.CONTATI["I127"] = {"speciali": {("A", date(2016, 5, 1)), ("B", date(2018, 1, 2)), ("C", date(2018, 3, 2))},
                          "eventi": {("A", date(2016, 3, 1))}, "senza_notizia": {("B", date(2018, 1, 2))}}
    t = "\n".join(l3.righe_contati("I127"))
    assert "2016: 1; 2017: 0 (anno senza eventi); 2018: 2" in t and "2024: 0 (anno senza eventi)" in t
    assert "nel titolo nei 60 giorni prima dello stacco, saltati: 1" in t
    assert any("2016: 1; 2017: 0 (anno senza eventi)" in x for x in l3.ambiguita_di("I127"))


# --- niente dopo la decisione e niente del periodo chiuso, sui dati finti -------------------------------------------------------------
def _fonti():
    f = banco.fonti_finte()
    cal = [g for g in f.giorni() if g <= banco.FINO]
    fini = [g for g in f.fini if g <= banco.FINO]

    def membri_di(g):
        return banco.membri_al(g, fini, f.membri)
    simboli = sorted(set().union(*[membri_di(g) for g in fini]) | {banco.SPY})
    return cal, membri_di, simboli


def test_i127_i_dati_finti_senza_il_periodo_chiuso_e_ogni_annuncio_prima_del_suo_giorno_0():
    cal, _, simboli = _fonti()
    div, nt = l3._finti(simboli)
    assert max(div["stacco"]) <= banco.FINO and nt.index.max() < pd.Timestamp("2025-01-01", tz=NY)
    ann, conti = l3.annunci_speciali(div, nt)
    assert len(ann) >= 100 and all(len(v) > 0 for k, v in conti.items() if k in ("esteri_o_sottotipo", "finestra_prima", "senza_notizia"))
    for t, s, g in zip(ann.index, ann["simbolo"], ann["stacco"]):
        d = t.tz_convert(NY).date()
        assert g - timedelta(days=60) <= d < g
        stesse = nt[(nt.index == t) & [s in x for x in nt["simboli"]]]
        assert any(l3.titolo_speciale(x) for x in stesse["titolo"])
        g0 = banco.giorno_d_ingresso(t.to_pydatetime(), cal)
        assert g0 is None or t.tz_convert(NY) < pd.Timestamp(datetime.combine(g0, time(9, 30)), tz=NY)


def test_i127_tagliare_le_notizie_dopo_x_non_cambia_gli_annunci_fino_a_x():
    _, _, simboli = _fonti()
    div, nt = l3._finti(simboli)
    X = pd.Timestamp("2019-07-31 16:00", tz=NY)
    pieni, _ = l3.annunci_speciali(div, nt)
    corti, _ = l3.annunci_speciali(div, nt[nt.index <= X])
    assert len(pieni[pieni.index <= X]) >= 40
    pd.testing.assert_frame_equal(pieni[pieni.index <= X], corti[corti.index <= X])


def test_i127_decide_ogni_evento_con_i_dati_del_suo_giorno():
    cal, membri_di, simboli = _fonti()
    ann = l3.carica_speciali(finta=True, simboli=simboli)["annunci_speciali"]
    X = date(2019, 7, 31)
    taglio = pd.Timestamp(datetime.combine(X, time(16)), tz=NY)
    p = banco.SEGNALI["I127"].parametri
    pieno = l3.dividendi_speciali(banco.Dati(cal, {}, {}, {"annunci_speciali": ann}, membri_di).vista(banco.FINO), p)
    corto = l3.dividendi_speciali(banco.Dati(cal, {}, {}, {"annunci_speciali": ann[ann.index <= taglio]}, membri_di).vista(banco.FINO), p)
    # un evento con la data (giorno +1) fino a X ha il giorno 0 fino a X: lo stesso con o senza gli annunci dopo X
    prima = [e for e in pieno if e.pubblicato <= X]
    assert len(prima) >= 40 and prima == [e for e in corto if e.pubblicato <= X]
    assert all(e.verso is None and e.giorni is None and isinstance(e.pubblicato, date) for e in pieno)


# --- I149: il giorno dello stacco del dividendo (forma C all'asta di chiusura) -----------------------------------------------------------
def test_i149_i_dividendi_regolari_a_mano():
    div = dc.tabella([riga("AAA", date(2019, 3, 15), 0.5, special=False),                   # regolare
                      riga("AAA", date(2019, 3, 15), 0.6, special=False),                   # stesso giorno, altro importo: un evento solo
                      riga("AAA", date(2019, 6, 14), 2.0, special=True),                    # speciale: è della I127
                      riga("BBB", date(2019, 3, 15), 0.5, special=False, foreign=True),     # estero
                      riga("BBB", date(2019, 6, 14), 0.5, special=False, sub="return_of_capital"),
                      riga("CCC", date(2019, 3, 15), 0.5, special=None),                    # campo vuoto: non si indovina
                      riga("CCC", date(2019, 6, 14), 0.5, special=False, foreign=None),
                      riga("DDD", date(2019, 6, 14), 0.3, special=False)])
    tab, conti = l3.dividendi_regolari(div)
    assert list(zip(tab["simbolo"], tab.index)) == [("AAA", date(2019, 3, 15)), ("DDD", date(2019, 6, 14))]
    assert tab.loc[tab["simbolo"] == "AAA", "importo"].iloc[0] in (0.5, 0.6)
    assert conti["doppi"] == {("AAA", date(2019, 3, 15))}
    assert conti["esteri_o_sottotipo_reg"] == {("BBB", date(2019, 3, 15)), ("BBB", date(2019, 6, 14))}
    assert conti["campi_vuoti_reg"] == {("CCC", date(2019, 3, 15)), ("CCC", date(2019, 6, 14))}


def _i149(righe_div: list[tuple[str, date]], notizie: list[tuple], cal: list[date] | None = None):
    cal = cal or feriali("2015-11-02", "2019-12-31")
    div = dc.tabella([riga(s, g, 0.5, special=False) for s, g in righe_div])
    tab, _ = l3.dividendi_regolari(div)
    d = banco.Dati(cal, {}, {}, {"dividendi_regolari": tab, "notizie_dividendi": tabella_notizie(notizie)})
    return cal, l3.stacchi_regolari(d.vista(cal[-1]), banco.SEGNALI["I149"].parametri)


def test_i149_l_evento_all_asta_del_giorno_prima_dello_stacco_e_la_notizia_tardiva():
    lun, mar = date(2019, 6, 10), date(2019, 6, 11)                                     # stacchi di lunedì e di martedì
    righe = [("AAA", date(2019, 3, 11)), ("AAA", lun), ("BBB", date(2019, 3, 11)), ("BBB", lun), ("CCC", lun), ("DDD", mar),
             ("EEE", mar), ("FFF", mar), ("GGG", date(2019, 6, 15)), ("HHH", date(2015, 12, 15)), ("HHH", date(2016, 1, 5))]
    notizie = [(ny(date(2019, 3, 5), 8), ("AAA",), "AAA Declares Quarterly Dividend"),        # per giugno fuori finestra (prima di marzo)
               (ny(date(2019, 5, 20), 8), ("AAA",), "AAA Declares Quarterly Dividend"),       # 3 settimane prima: AAA resta
               (ny(date(2019, 6, 7), 9), ("AAA", "BBB"), "Ex-Dividend Reminder: AAA, BBB"),  # BBB: la prima è venerdì 7, giorno prima
               (ny(date(2019, 6, 6), 18), ("CCC",), "CCC raises dividend"),                   # giovedì 6 sera: 2 giorni di borsa prima
               (ny(date(2019, 6, 10), 17), ("DDD",), "DDD dividend news after the close"),    # lunedì sera: dopo l'asta, non conta
               (ny(date(2019, 6, 11), 8), ("EEE",), "EEE goes ex-dividend today"),            # il giorno dello stacco: fuori finestra
               (ny(date(2019, 5, 1), 8), ("FFF",), "FFF Declares Quarterly Distribution")]    # «distribution» non conta
    _, ev = _i149(righe, notizie)
    # ogni evento è pubblico dall'inizio del giorno di borsa prima dello stacco: il banco compra all'asta di chiusura di quel giorno
    assert ev == [banco.Evento("AAA", datetime(2019, 3, 8)), banco.Evento("AAA", datetime(2019, 6, 7)),
                  banco.Evento("BBB", datetime(2019, 3, 8)), banco.Evento("CCC", datetime(2019, 6, 7)),
                  banco.Evento("DDD", datetime(2019, 6, 10)), banco.Evento("EEE", datetime(2019, 6, 10)),
                  banco.Evento("FFF", datetime(2019, 6, 10)), banco.Evento("HHH", datetime(2016, 1, 4))]
    c = l3.CONTATI["I149"]
    # DDD: la notizia di lunedì alle 17 è dopo le 15:50 del giorno d'ingresso: non toglie l'evento (precisazione dell'8 dicembre 2026)
    assert c["notizia_tardi"] == {("BBB", date(2019, 6, 10))} and c.get("notizia_tardi_pomeriggio", set()) == set()
    assert c["notizia_dopo_asta"] == {("DDD", date(2019, 6, 11))} and ("DDD", date(2019, 6, 11)) in c["senza_notizia_reg"]
    assert c["stacco_fuori_calendario"] == {("GGG", date(2019, 6, 15))} and c["fuori_periodo"] == {("HHH", date(2015, 12, 15))}
    assert {("EEE", mar), ("FFF", mar), ("BBB", date(2019, 3, 11))} <= c["senza_notizia_reg"]
    assert ("AAA", date(2019, 3, 11)) not in c["senza_notizia_reg"] and ("AAA", lun) not in c["senza_notizia_reg"]
    # il banco: decisione alla chiusura di due giorni di borsa prima, ingresso all'asta del giorno prima, uscita all'asta dello stacco
    cal = [g for g in feriali("2015-11-02", "2019-12-31") if g != date(2016, 1, 1)]          # il 1° gennaio la borsa è chiusa
    p = banco.SEGNALI["I149"].parametri
    pronti, fuori = banco.programma_eventi(ev, cal, p["giorni"], lambda g: {"AAA", "BBB", "CCC", "EEE", "FFF", "HHH"}, p["universo"],
                                           ["AAA", "BBB", "CCC", "EEE", "FFF", "HHH", "SPY"], p["verso"], asta=True)
    a = [x for x in pronti[date(2019, 6, 6)] if x.simbolo == "AAA"][0]
    assert (a.ingresso, a.uscita) == (date(2019, 6, 7), lun)
    e = pronti[date(2019, 6, 7)][0]
    assert (e.simbolo, e.ingresso, e.uscita) == ("EEE", date(2019, 6, 10), mar)
    assert fuori["decisione prima del 2016"] == 1                                       # HHH: stacco il 5 gennaio 2016, decisione il 31 dic


def test_i149_niente_dopo_la_decisione():
    """Le notizie dopo il giorno di borsa prima dello stacco e i dividendi con lo stacco dopo X non cambiano gli eventi fino a X; la
    funzione non legge prezzi."""
    cal, _, simboli = _fonti()
    dati = l3.carica_regolari(finta=True, simboli=simboli)
    reg, nt = dati["dividendi_regolari"], dati["notizie_dividendi"]
    X = date(2019, 7, 31)
    p = banco.SEGNALI["I149"].parametri

    def eventi(r, n):
        return l3.stacchi_regolari(banco.Dati(cal, {}, {}, {"dividendi_regolari": r, "notizie_dividendi": n}).vista(banco.FINO), p)
    pieni = eventi(reg, nt)
    # gli eventi con lo stacco fino a X: pubblici fino al giorno di borsa prima di X
    corti = eventi(reg[[g <= X for g in reg.index]], nt[nt.index <= pd.Timestamp(datetime.combine(X, time(0)), tz=NY)])
    fino = [e for e in pieni if e.pubblicato.date() < X]
    assert len(fino) > 200 and fino == [e for e in corti if e.pubblicato.date() < X]
    # notizie nuove dopo il giorno prima di ogni stacco (anche il giorno dello stacco) non tolgono niente
    altre = pd.concat([nt, tabella_notizie([(ny(e.pubblicato.date() + timedelta(days=1), 8), (e.simbolo,), "dividend today")
                                            for e in pieni[:50]])]).sort_index()
    assert eventi(reg, altre) == pieni
    # né quelle del giorno d'ingresso dalle 15:50 in poi (dopo l'ordine all'asta: precisazione della scheda dell'8 dicembre 2026)
    sera = pd.concat([nt, tabella_notizie([(ny(e.pubblicato.date(), 16, 10), (e.simbolo,), "dividend declared tonight")
                                           for e in pieni[:50]])]).sort_index()
    assert eventi(reg, sera) == pieni
    # i prezzi non entrano: la vista senza prezzi dà gli stessi eventi
    assert all(e.verso is None and e.giorni is None and e.pubblicato.time() == time(0) for e in pieni)


def test_i149_le_righe_dei_conteggi_ci_sono_anche_a_zero():
    l3.carica_regolari(finta=True, simboli=["T001", "T002"])
    t = "\n".join(l3.righe_contati("I149"))
    assert "meno di 2 giorni di borsa prima dello stacco, tolti (la scheda, punto 7): 0" in t
    assert "Letto dai caricatori** (I149)" in t and "regolari (uno per simbolo e data di stacco)" in t


def test_la_i149_gira_con_la_prova_finta_all_asta_di_chiusura():
    out = banco.esegui("I149", finta=True)
    c = out["c"]
    assert c["forma"] == "C" and c["asta"] and c["g"] is not None and c["g"]["costi"].index.max() == banco.FINO
    es = c["out"]["costi"].esecuzioni
    ingressi, uscite = es[es["etichetta"] == "ingresso"], es[es["etichetta"] == "uscita"]
    assert len(ingressi) > 1000 and (ingressi["quantita"] > 0).all() and (uscite["quantita"] < 0).all()
    # all'asta di chiusura: il prezzo è la chiusura del giorno con metà scarto e slittamento (5 + 2 punti base), mai l'apertura
    f = banco.fonti_finte()
    barre, _, _ = f.prezzi(sorted(set(ingressi["simbolo"].head(30))))
    for _, x in ingressi.head(30).iterrows():
        b = barre[x["simbolo"]]
        chiusura = float(b["close"][[g == x["giorno"] for g in banco.controlli.date_ny(b.index)]].iloc[0])
        assert x["prezzo"] == pytest.approx(chiusura * 1.0007)
    # ogni ingresso è il giorno di borsa prima di uno stacco regolare del titolo, e l'uscita (N = 1) il giorno dello stacco
    cal = [g for g in f.giorni() if g <= banco.FINO]
    dopo = dict(zip(cal, cal[1:]))
    div, _ = l3._finti(sorted(set(ingressi["simbolo"])))
    stacchi = {(s, g) for s, g, sp in zip(div["simbolo"], div["stacco"], div["special"]) if sp is False}
    assert all((s, dopo[g]) in stacchi for s, g in zip(ingressi["simbolo"], ingressi["giorno"]))
    entrati = {(e["simbolo"], e["ingresso"]): e["uscita"] for e in c["registri"]["costi"]["eseguiti"]}
    assert all(u == dopo[g] for (_, g), u in entrati.items())
    testo = "\n".join(out["testo"])
    assert "con l'ingresso e l'uscita all'asta di chiusura" in testo and "L'asta di chiusura** (forma C" in testo
    assert "dalla chiusura dell'ingresso alla chiusura dell'uscita" in testo and "La notizia sul dividendo** (I149" in testo


# --- I127 gira con --finta --------------------------------------------------------------------------------------------------------
def test_la_i127_gira_con_la_prova_finta_e_compra_il_titolo_vendendo_lo_spy():
    out = banco.esegui("I127", finta=True)
    c = out["c"]
    assert c["forma"] == "C" and c["g"] is not None and c["g"]["costi"].index.max() == banco.FINO
    assert c["piano"]["eventi"] > 100 and len(out["testo"]) > 40
    es = c["out"]["costi"].esecuzioni
    ingressi, coperture = es[es["etichetta"] == "ingresso"], es[es["etichetta"] == "copertura"]
    assert len(ingressi) > 100 and (ingressi["simbolo"] != banco.SPY).all() and (ingressi["quantita"] > 0).all()   # il verso: comprato
    assert (coperture["simbolo"] == banco.SPY).all() and coperture["quantita"].iloc[0] < 0                          # lo SPY venduto
    primo = min(c["piano"]["pronti"])
    assert primo >= date(2016, 1, 1)
    testo = "\n".join(out["testo"])
    assert "Gli speciali per anno di stacco" in testo and "Il giorno 0, l'ingresso e l'uscita" in testo and "universo None" in testo


def test_il_programma_dalla_riga_di_comando_trova_la_i127():
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", "I127", "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "PROVA LOCALE del banco (idea I127, forma C)" in r.stdout
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", "I149", "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "PROVA LOCALE del banco (idea I149, forma C)" in r.stdout


# --- I149: le notizie fino alle 15:50 del giorno d'ingresso e il controllo dei dividendi (8 dicembre 2026) -------------------------------
def test_i149_le_notizie_si_guardano_solo_fino_alle_15_50_del_giorno_d_ingresso():
    """Precisazione della scheda dell'8 dicembre 2026: una notizia uscita dalle 15:50 del giorno d'ingresso (il giorno di borsa prima dello
    stacco) in poi non toglie l'evento (sarebbe uno sguardo nel futuro); prima delle 15:50 sì; le notizie fra le 12:50 e le 15:50 che
    tolgono si contano a parte (il limite delle mezze sedute)."""
    lun, mar = date(2019, 6, 10), date(2019, 6, 11)                     # stacchi di martedì (ingresso lunedì) e di lunedì (venerdì)
    righe = [(s, mar) for s in ("AAA", "BBB", "CCC", "DDD", "FFF")] + [("EEE", lun)]
    notizie = [(ny(lun, 16, 10), ("AAA",), "AAA declares quarterly dividend"),      # lunedì alle 16:10: dopo l'asta, resta
               (ny(lun, 15, 49), ("BBB",), "BBB declares quarterly dividend"),      # alle 15:49: prima dell'asta, tolto (pomeriggio)
               (ny(lun, 15, 50), ("CCC",), "CCC declares quarterly dividend"),      # alle 15:50 in punto: già fuori, resta
               (ny(lun, 10, 0), ("DDD",), "DDD declares quarterly dividend"),       # lunedì mattina: tolto, non pomeriggio
               (ny(date(2019, 5, 20), 8), ("FFF",), "FFF declares quarterly dividend"),   # tre settimane prima: resta
               (ny(lun, 16, 10), ("FFF",), "FFF dividend reminder"),                # la seconda dopo l'asta: non cambia niente
               (ny(date(2019, 6, 8), 9), ("EEE",), "EEE declares dividend")]       # sabato, dopo l'asta di venerdì 7: resta
    _, ev = _i149(righe, notizie)
    assert ev == [banco.Evento("AAA", datetime(2019, 6, 10)), banco.Evento("CCC", datetime(2019, 6, 10)),
                  banco.Evento("EEE", datetime(2019, 6, 7)), banco.Evento("FFF", datetime(2019, 6, 10))]
    c = l3.CONTATI["I149"]
    assert c["notizia_tardi"] == {("BBB", mar), ("DDD", mar)} and c["notizia_tardi_pomeriggio"] == {("BBB", mar)}
    assert c["notizia_dopo_asta"] == {("AAA", mar), ("CCC", mar), ("EEE", lun)}
    assert c["notizia_dopo_asta"] <= c["senza_notizia_reg"] and ("FFF", mar) not in c["senza_notizia_reg"]
    # senza le notizie dopo l'asta gli eventi sono gli stessi
    l3.CONTATI.clear()
    _, ev2 = _i149(righe, [n for n in notizie if n[0] < ny(lun, 15, 50) and n[0] != ny(date(2019, 6, 8), 9)])
    assert ev2 == ev


def test_i149_la_finestra_comincia_il_giorno_dopo_lo_stacco_prima():
    """(f) Una notizia del giorno dello stacco regolare prima non conta: la finestra comincia il giorno dopo. Qui la prima notizia della
    finestra è quella tardiva, e lo stacco si toglie; con la finestra dal giorno dello stacco prima resterebbe."""
    righe = [("GGG", date(2019, 3, 11)), ("GGG", date(2019, 6, 11))]
    notizie = [(ny(date(2019, 3, 11), 8), ("GGG",), "GGG goes ex-dividend today"),     # il giorno dello stacco di marzo
               (ny(date(2019, 6, 10), 9), ("GGG",), "GGG dividend reminder")]          # il giorno d'ingresso di giugno, prima delle 15:50
    _, ev = _i149(righe, notizie)
    assert ev == [banco.Evento("GGG", datetime(2019, 3, 8))]                          # marzo resta (la notizia del giorno dello stacco)
    c = l3.CONTATI["I149"]
    assert c["notizia_tardi"] == {("GGG", date(2019, 6, 11))} and ("GGG", date(2019, 3, 11)) in c["senza_notizia_reg"]


def test_i149_il_controllo_dei_dividendi_a_mano():
    """Revisione del banco dell'8 dicembre 2026: fra gli eventi entrati, quelli con il dividendo zero nella barra del giorno dello stacco e
    quelli con un importo diverso di oltre l'1% da `dividendi_campi`; oltre l'1% degli eventi, la riga accanto all'esito."""
    D1, D2, D3, D4 = date(2019, 3, 15), date(2019, 6, 14), date(2019, 9, 13), date(2019, 12, 13)

    def barre(div: dict[date, float]) -> pd.DataFrame:
        giorni = feriali("2019-01-01", "2019-12-31")
        t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in giorni]).tz_localize("UTC")
        return pd.DataFrame({"close": 100.0, "dividendo": [div.get(g, 0.0) for g in giorni]}, index=t)
    l3.IMPORTI_I149.clear()
    l3.IMPORTI_I149.update({("AAA", D1): 0.50, ("AAA", D2): 0.50, ("AAA", D3): 0.50, ("BBB", D1): 0.30, ("BBB", D4): 0.30})
    eseguiti = [{"simbolo": "AAA", "ingresso": D1 - timedelta(days=1), "uscita": D1},    # 0,5 nella barra: giusto
                {"simbolo": "AAA", "ingresso": D2 - timedelta(days=1), "uscita": D2},    # 0,504: entro l'1%
                {"simbolo": "AAA", "ingresso": D3 - timedelta(days=1), "uscita": D3},    # 0,60: diverso
                {"simbolo": "BBB", "ingresso": D1 - timedelta(days=1), "uscita": D1},    # zero nella barra
                {"simbolo": "BBB", "ingresso": D4 - timedelta(days=1), "uscita": D4}]    # 0,30: giusto
    b = {"AAA": barre({D1: 0.50, D2: 0.504, D3: 0.60}), "BBB": barre({D4: 0.30})}
    c = {"g": {}, "registri": {"costi": {"eseguiti": eseguiti}}, "barre": b}
    k = l3.controllo_dei_dividendi(c)
    assert (k["eventi"], k["zero"], k["diversi"], k["senza_importo"]) == (5, 1, 1, 0) and k["quota"] == pytest.approx(0.4) and k["oltre"]
    assert "fra i 5 eventi entrati, 1 con il dividendo zero" in l3.righe_accanto("I149", c, {})[0]
    assert "supera l'1%" in l3.righe_esito("I149", c, {})[0] and l3.righe_esito("I127", c, {}) == []
    # tutto giusto: niente riga accanto all'esito
    giusto = {"g": {}, "registri": {"costi": {"eseguiti": [eseguiti[0], eseguiti[4]]}}, "barre": b}
    assert not l3.controllo_dei_dividendi(giusto)["oltre"] and l3.righe_esito("I149", giusto, {}) == []
    assert l3.righe_accanto("I149", {"g": None}, {}) == [] and l3.righe_esito("I149", {"g": None}, {}) == []
    l3.IMPORTI_I149.clear()


def test_la_i149_finta_i_lati_dalle_chiusure_rettificate_e_il_controllo_dei_dividendi():
    """(a) La lettura «il titolo e lo SPY da soli» della forma C all'asta va da chiusura a chiusura (rettificate), non da apertura ad
    apertura; il controllo dei dividendi è nei risultati (con i dati finti le barre non hanno dividendi: tutti zero, la riga accanto
    all'esito c'è)."""
    out = banco.esegui("I149", finta=True)
    c = out["c"]
    eseguiti = c["registri"]["costi"]["eseguiti"]
    f = banco.fonti_finte()
    _, rett, _ = f.prezzi(sorted({e["simbolo"] for e in eseguiti} | {banco.SPY}))
    attese = []
    for e in eseguiti:
        r_t, r_s, g0, g1 = rett[e["simbolo"]], rett[banco.SPY], e["ingresso"], e["uscita"]
        attese.append((g0, e["verso"] * (r_t[g1] / r_t[g0] - 1), -e["verso"] * (r_s[g1] / r_s[g0] - 1)))
    righe = c["lati"]["righe"]
    assert c["lati"]["senza"] == 0 and len(righe) == len(attese) > 1000
    assert all(a[0] == b[0] for a, b in zip(righe, attese))
    assert np.allclose([x for r in righe for x in r[1:]], [x for a in attese for x in a[1:]], rtol=1e-10, atol=1e-12)
    k = c["controllo_dividendi"]
    assert k["eventi"] == len(eseguiti) and k["zero"] == len(eseguiti) and k["oltre"]
    testo = "\n".join(out["testo"])
    assert "Il dividendo nelle barre** (I149" in testo and "Il controllo dei dividendi supera l'1%" in testo.split("## Esito")[1]
