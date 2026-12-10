"""Test dei segnali del lotto 5 del banco di prova (`stock/prove/banco_lotto5.py`, schede in `stock/prove/banco/SCHEDA_Ixxx.md`): per
ogni idea, su dati finti piccoli, i numeri calcolati a mano, il verso della scheda e niente di quello che è pubblico dopo la decisione; la
I126 e la I97, registrate l'8 dicembre 2026 con i due allargamenti della forma D (k «variabile» e la coppia fissa); poi ogni idea
registrata gira con --finta (con le fonti finte del banco più i fondi delle schede, e come le lancia la riga di comando). Senza rete."""
from __future__ import annotations

import math
import subprocess
import sys
from datetime import date, datetime, time
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.prove import banco
from stock.prove import banco_lotto1 as l1
from stock.prove import banco_lotto4b as l4b
from stock.prove import banco_lotto5 as l5

RADICE = Path(__file__).resolve().parents[2]
SPY = banco.SPY


# --- attrezzi ---------------------------------------------------------------------------------------------------------------------
def feriali(a: str, b: str) -> list[date]:
    return [d.date() for d in pd.bdate_range(a, b)]


def serie(giorni, valori) -> pd.Series:
    return pd.Series(np.asarray(valori, dtype=float), index=pd.Index(list(giorni), dtype=object))


def barre_di(chiusure: pd.Series) -> pd.DataFrame:
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in chiusure.index]).tz_localize("UTC")
    ch = chiusure.to_numpy(float)
    return pd.DataFrame({"open": ch, "high": ch, "low": ch, "close": ch, "dividendo": 0.0, "frazionamento": 1.0}, index=t)


def dati_di(cal, chiusure: dict[str, pd.Series], extra: dict | None = None) -> banco.Dati:
    extra, _ = banco.taglia_extra(extra or {})
    return banco.Dati(cal, {s: barre_di(x) for s, x in chiusure.items()}, chiusure, extra, None)


def a_gradini(cal, gradini: list[tuple[date, float]]) -> pd.Series:
    """Una chiusura che vale il valore dell'ultimo gradino con la data non dopo il giorno (il primo gradino vale anche prima)."""
    return serie(cal, [next((v for g, v in reversed(gradini) if g <= d), gradini[0][1]) for d in cal])


def dtb3(monkeypatch, tassi: pd.Series) -> dict:
    """Il DTB3 come lo dà il caricatore della I118 (`l1.carica_dtb3`: la data della pubblicazione nell'indice), da una serie data."""
    monkeypatch.setattr(banco, "tassi_dei_buoni", lambda finta=False: (tassi, "prova"))
    return l1.carica_dtb3(False)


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


# --- la registrazione e le idee non registrate ---------------------------------------------------------------------------------------
def test_le_idee_registrate_con_la_forma_d_i_fondi_e_la_scheda():
    assert l5.REGISTRATE == ("I139", "I141", "I126", "I97") and l5.NON_REGISTRATE == {}
    tutte = banco.carica_lotti()
    assert set(l5.REGISTRATE) <= set(tutte)
    for codice in l5.REGISTRATE:
        idea = banco.SEGNALI[codice]
        p = idea.parametri
        assert idea.forma == "D" and p["passo"] == "mese", codice
        assert p.get("verso") == (1 if codice in ("I139", "I141") else None), codice     # gli allargamenti della forma D non hanno il verso
        assert (RADICE / "stock" / "prove" / p["scheda"]).exists()
        banco.verifica_parametri("D", p)
        assert len(l5.ambiguita_di(codice)) >= 3, codice
    i139 = banco.SEGNALI["I139"].parametri
    assert len(i139["fondi"]) == 37 == len(set(i139["fondi"])) and i139["k"] == 4 == math.ceil(37 / 10) and i139["mesi"] == 36
    assert {"SPY", "QQQ", "XLRE", "KIE", "XTN"} <= set(i139["fondi"]) and "XLC" not in i139["fondi"]   # XLC nasce nel 2018
    assert i139["famiglia"] == "il momento" and banco.SEGNALI["I139"].carica is None
    i141 = banco.SEGNALI["I141"]
    assert i141.parametri["fondi"] == ("IWC", "SPY") and i141.parametri["k"] == 1 and i141.carica is l1.carica_dtb3
    assert i141.parametri["famiglia"] == "piccole contro grandi"
    # le ambiguità di un lotto non valgono per gli altri
    assert not l5.ambiguita_di("I120") and not l5.ambiguita_di("I127") and not l4b.ambiguita_di("I139") and not l1.ambiguita_di("I141")


def test_le_due_idee_dell_8_dicembre_con_le_forme_nuove():
    # la I126: k «variabile» (3 fondi o tutti e 10, mese per mese); la forma D con k fisso continua a rifiutare 10 fondi su 10
    i126 = banco.SEGNALI["I126"]
    assert i126.parametri["k"] == banco.VARIABILE and i126.parametri["fondi"] == l5.SETTORI and i126.parametri["fondi_scelti"] == 3
    assert i126.funzione is l5.mesi_con_notizie and i126.carica is None and i126.parametri["famiglia"] == "settori"
    with pytest.raises(ValueError):
        banco.registra("I126", "D", lambda *a: {}, {"verso": 1, "k": 10, "fondi": l5.SETTORI}, segnali={})
    # la I97: la coppia fissa ANGL comprato e HYG venduto, nessun segnale; la forma E continua a rifiutare metà del conto per lato
    i97 = banco.SEGNALI["I97"]
    assert i97.parametri["coppia"] == ("ANGL", "HYG") and i97.funzione is banco.nessun_segnale and i97.carica is None
    assert i97.parametri["famiglia"] == "obbligazioni delle aziende" and "fondi" not in i97.parametri and "k" not in i97.parametri
    with pytest.raises(ValueError):
        banco.registra("I97", "E", lambda *a: [], {"quota": 0.5}, segnali={})
    scheda = (RADICE / "stock" / "prove" / "banco" / "SCHEDA_I97.md").read_text()
    assert "**50% del valore del conto**" in scheda and "nessun parametro" in scheda.lower()
    banco_md = (RADICE / "stock" / "prove" / "BANCO.md").read_text()
    assert "D, due allargamenti (8 dicembre 2026, prima del calcolo, per le schede I126 e I97)" in banco_md
    # le ambiguità: la forma di ogni idea, e quelle del lotto non valgono per le altre
    assert any("tutti i 10" in t and "t − 2" in t for t in l5.ambiguita_di("I126"))
    assert any("ANGL comprato e HYG venduto" in t for t in l5.ambiguita_di("I97"))
    # i riporti da gennaio 2016 (revisione del banco dell'8 dicembre 2026: il testo diceva «da gennaio a novembre 2024»)
    assert any("da gennaio 2016 a novembre 2024 (107 riporti)" in t for t in l5.ambiguita_di("I97"))
    assert not any("da gennaio a novembre 2024" in t for t in l5.ambiguita_di("I97"))
    assert not any("I dati** (lotto 5)" in t for t in l5.ambiguita_di("I97"))


def test_le_ambiguita_dicono_il_primo_mese_e_il_dtb3():
    assert any("30 novembre 2018" in t and "fine 2017" in t and "73 decisioni" in t for t in l5.ambiguita_di("I139"))
    assert any("16:15" in t for t in l5.ambiguita_di("I141"))
    assert any("zero o sotto" in t for t in l5.ambiguita_di("I141"))


# --- I139: il momento a tre anni -----------------------------------------------------------------------------------------------------
INIZIO, D_139 = date(2015, 11, 30), date(2018, 11, 30)
BASE = {"A": 100.0, "B": 80.0, "C": 50.0, "D": 100.0, "E": 120.0}
FINE = {"A": 150.0, "B": 96.0, "C": 45.0, "D": 200.0, "E": 120.0}          # +50%, +20%, −10%, +100%, 0


def dati_i139(togli: tuple[str, date] | None = None):
    cal = feriali("2015-11-02", "2019-01-31")
    ch = {}
    for s in BASE:
        x = a_gradini(cal, [(cal[0], BASE[s]), (date(2015, 12, 31), 999.0), (date(2016, 1, 4), BASE[s]), (D_139, FINE[s]),
                            (date(2018, 12, 3), 5.0)])                   # il 31 dicembre 2015 e il dopo D non contano
        ch[s] = x.drop(togli[1]) if togli and togli[0] == s else x
    ch[SPY] = serie(cal, [100.0] * len(cal))
    return cal, dati_di(cal, ch)


def test_i139_il_rendimento_dei_36_mesi_a_mano_e_i_4_migliori():
    _, d = dati_i139()
    v = l5.momento_lungo(d.vista(D_139), D_139, list(BASE), {"mesi": 36})
    assert v == pytest.approx({"A": 0.5, "B": 0.2, "C": -0.1, "D": 1.0, "E": 0.0}, abs=1e-12)
    l5.CONTATI.pop("I139", None)
    assert l5.momento_lungo(d.vista(date(2018, 10, 31)), date(2018, 10, 31), list(BASE), {"mesi": 36}) == {}   # niente ottobre 2015
    assert date(2018, 10, 31) in l5.CONTATI["I139"]["storia_corta"]
    # il verso della scheda (i più alti) e la scelta della forma D: k = 2 → D e A; k = 1 → D; l'ottobre 2018 in contanti
    idea = banco.registra("I139", "D", l5.momento_lungo, {"verso": 1, "k": 2, "fondi": list(BASE), "mesi": 36}, segnali={})
    decisioni = [(date(2018, 10, 31), date(2018, 11, 1)), (D_139, date(2018, 12, 3))]
    piano = banco.piano_d(idea, d, decisioni)
    assert piano["piani"][D_139] == {"A": 0.5, "D": 0.5} and piano["mancanti"] == [date(2018, 10, 31)]
    uno = banco.registra("I139", "D", l5.momento_lungo, {"verso": 1, "k": 1, "fondi": list(BASE), "mesi": 36}, segnali={})
    assert banco.piano_d(uno, d, decisioni[1:])["piani"][D_139] == {"D": 1.0}


def test_i139_un_fondo_senza_una_delle_due_chiusure_mette_il_mese_in_contanti():
    _, d = dati_i139(togli=("C", INIZIO))
    l5.CONTATI.pop("I139", None)
    v = l5.momento_lungo(d.vista(D_139), D_139, list(BASE), {"mesi": 36})
    assert "C" not in v and len(v) == 4 and (D_139, "C") in l5.CONTATI["I139"]["senza_chiusure"]
    idea = banco.registra("I139", "D", l5.momento_lungo, {"verso": 1, "k": 2, "fondi": list(BASE), "mesi": 36}, segnali={})
    piano = banco.piano_d(idea, d, [(D_139, date(2018, 12, 3))])
    assert piano["piani"][D_139] == {} and piano["mancanti"] == [D_139]
    _, d = dati_i139(togli=("B", D_139))                                     # senza la chiusura del giorno della decisione
    assert "B" not in l5.momento_lungo(d.vista(D_139), D_139, list(BASE), {"mesi": 36})


def test_i139_niente_dopo_la_decisione():
    cal, d = dati_i139()
    v = l5.momento_lungo(d.vista(D_139), D_139, list(BASE), {"mesi": 36})
    # i prezzi dopo D cambiati: lo stesso segnale (il 3 dicembre i fondi valgono 5 in tutti e due i casi; qui tutto il dopo ×7)
    altri = {s: x * np.where(np.array(list(x.index)) > D_139, 7.0, 1.0) for s, x in d.chiusure.items()}
    d2 = dati_di(cal, {s: pd.Series(x, index=d.chiusure.index) for s, x in altri.items()})
    assert l5.momento_lungo(d2.vista(D_139), D_139, list(BASE), {"mesi": 36}) == v
    assert l5.rendimento_fra(d.vista(D_139), "A", INIZIO, date(2018, 12, 3)) is None       # il giorno dopo non si vede


# --- I141: le piccolissime dopo un mese buono del mercato --------------------------------------------------------------------------
GEN, FEB, MAR, APR = date(2016, 1, 29), date(2016, 2, 29), date(2016, 3, 31), date(2016, 4, 29)


def dati_i141(monkeypatch, spy_gradini, tassi: float | dict = 0.0, togli: date | None = None):
    cal = feriali("2015-11-02", "2016-05-06")
    spy = a_gradini(cal, spy_gradini)
    if togli is not None:
        spy = spy.drop(togli)
    giorni_t = feriali("2015-09-01", "2016-05-06")
    t = serie(giorni_t, [tassi.get(g, 0.0) if isinstance(tassi, dict) else tassi for g in giorni_t])
    return cal, dati_di(cal, {SPY: spy, "IWC": serie(cal, [50.0] * len(cal))}, dtb3(monkeypatch, t))


SALI_SCENDI = [(date(2015, 11, 2), 100.0), (GEN, 102.0), (FEB, 101.0), (APR, 101.5)]   # gennaio +2%, febbraio −0,98%, marzo 0, aprile +0,5%


def test_i141_il_verso_della_scheda_a_mano(monkeypatch):
    p = p_di("I141")
    cal, d = dati_i141(monkeypatch, SALI_SCENDI)
    l5.CONTATI.pop("I141", None)
    assert l5.piccole_dopo_il_mercato(d.vista(GEN), GEN, ["IWC", SPY], p) == {"IWC": 1.0, SPY: 0.0}   # 102/100 − 1 = +2% > 0
    assert l5.piccole_dopo_il_mercato(d.vista(FEB), FEB, ["IWC", SPY], p) == {"IWC": 0.0, SPY: 1.0}   # 101/102 − 1 < 0
    assert l5.piccole_dopo_il_mercato(d.vista(MAR), MAR, ["IWC", SPY], p) == {"IWC": 0.0, SPY: 1.0}   # 101/101 − 1 = 0: lo SPY
    assert l5.CONTATI["I141"]["alla_pari"] == {MAR}
    assert l5.piccole_dopo_il_mercato(d.vista(APR), APR, ["IWC", SPY], p) == {"IWC": 1.0, SPY: 0.0}
    idea = banco.registra("I141", "D", l5.piccole_dopo_il_mercato, dict(p), segnali={})
    piano = banco.piano_d(idea, d, banco.giorni_della_decisione(cal, "mese"))
    assert piano["piani"] == {GEN: {"IWC": 1.0}, FEB: {SPY: 1.0}, MAR: {SPY: 1.0}, APR: {"IWC": 1.0}} and not piano["mancanti"]


def test_i141_i_contanti_e_il_dtb3_non_ancora_pubblicato(monkeypatch):
    p = p_di("I141")
    # il DTB3 del 28 gennaio (1% al giorno) esce il 29 alle 16:15: alla chiusura del 29 non si vede, R resta +2% e si tengono le piccole
    _, d = dati_i141(monkeypatch, SALI_SCENDI, tassi={date(2016, 1, 28): 360.0})
    assert l5.piccole_dopo_il_mercato(d.vista(GEN), GEN, ["IWC", SPY], p)["IWC"] == 1.0
    # con il 36% all'anno i contanti di gennaio (dal 31 dicembre al 29 gennaio, giorno per giorno) superano il +2% dello SPY: lo SPY
    cal, d = dati_i141(monkeypatch, SALI_SCENDI, tassi=36.0)
    giorni = [g for g in cal if date(2015, 12, 31) <= g <= GEN]
    rf = math.prod(1 + 0.36 / 360 * (b - a).days for a, b in pairwise(giorni)) - 1
    assert rf == pytest.approx(0.0294, abs=2e-4) and 0.02 - rf < 0
    assert l4b.rendimento_oltre(d.vista(GEN), 2016, 1, l4b.dtb3_visibile(d.vista(GEN))) == pytest.approx(0.02 - rf, abs=1e-12)
    assert l5.piccole_dopo_il_mercato(d.vista(GEN), GEN, ["IWC", SPY], p) == {"IWC": 0.0, SPY: 1.0}


def test_i141_senza_una_chiusura_dello_spy_il_mese_in_contanti(monkeypatch):
    p = p_di("I141")
    cal, d = dati_i141(monkeypatch, SALI_SCENDI, togli=date(2015, 12, 31))
    l5.CONTATI.pop("I141", None)
    assert l5.piccole_dopo_il_mercato(d.vista(GEN), GEN, ["IWC", SPY], p) == {} and l5.CONTATI["I141"]["senza_r"] == {GEN}
    idea = banco.registra("I141", "D", l5.piccole_dopo_il_mercato, dict(p), segnali={})
    piano = banco.piano_d(idea, d, banco.giorni_della_decisione(cal, "mese")[:2])
    assert piano["mancanti"] == [GEN] and piano["piani"][FEB] == {SPY: 1.0}


# --- I126 (non registrata): il segnale scritto e provato --------------------------------------------------------------------------
GENNAIO = {"XLB": 105, "XLE": 99, "XLF": 103, "XLI": 101, "XLK": 104, "XLP": 100, "XLU": 98, "XLV": 102, "XLY": 103, "XLRE": 97}
FEBBRAIO = {"XLB": -0.03, "XLE": 0.02, "XLF": -0.01, "XLI": -0.05, "XLK": 0.0, "XLP": 0.01, "XLU": -0.02, "XLV": 0.03, "XLY": -0.04,
            "XLRE": 0.04}


def dati_i126(togli: str | None = None, marzo: float = 1.0):
    cal = feriali("2015-11-02", "2016-05-31")
    ch = {s: a_gradini(cal, [(cal[0], 100.0), (GEN, float(v)), (FEB, v * (1 + FEBBRAIO[s])), (MAR, v * (1 + FEBBRAIO[s]) * marzo),
                             (date(2016, 4, 1), v * (1 + FEBBRAIO[s]))]) for s, v in GENNAIO.items()}
    ch[SPY] = a_gradini(cal, [(cal[0], 100.0), (GEN, 101.0)])               # gennaio +1%, poi fermo
    if togli:
        ch[togli] = ch[togli].drop(GEN)
    return dati_di(cal, ch)


def test_i126_i_tre_mesi_del_trimestre_a_mano():
    d = dati_i126()
    # gennaio oltre il mercato: XLB +4%, XLK +3%, XLF e XLY +2% (alla pari: in ordine alfabetico), …
    x = l5.oltre_il_mercato(d.vista(GEN), l5.SETTORI, 2016, 1)
    assert x["XLB"] == pytest.approx(0.04) and x["XLF"] == x["XLY"] == pytest.approx(0.02) and x["XLRE"] == pytest.approx(-0.04)
    assert l5.scelta_i126(d.vista(GEN), GEN, l5.SETTORI) == ["XLB", "XLF", "XLK"]          # febbraio ripetitivo: i 3 più alti di gennaio
    assert l5.scelta_i126(d.vista(FEB), FEB, l5.SETTORI) == sorted(l5.SETTORI)           # marzo, il terzo mese: tutti e 10
    assert l5.scelta_i126(d.vista(MAR), MAR, l5.SETTORI) == ["XLB", "XLI", "XLY"]          # aprile con notizie: i 3 più bassi di febbraio
    assert l5.scelta_i126(d.vista(APR), APR, l5.SETTORI) == ["XLB", "XLE", "XLF"]          # maggio: aprile tutti a zero, alfabetico
    # il mese di riferimento di aprile è febbraio (t − 2), non marzo: marzo cambiato, la stessa scelta
    assert l5.scelta_i126(dati_i126(marzo=3.0).vista(MAR), MAR, l5.SETTORI) == ["XLB", "XLI", "XLY"]


def test_i126_senza_un_fondo_o_senza_lo_spy_niente():
    assert l5.scelta_i126(dati_i126(togli="XLE").vista(GEN), GEN, l5.SETTORI) is None
    assert l5.scelta_i126(dati_i126(togli=SPY).vista(GEN), GEN, l5.SETTORI) is None
    assert l5.scelta_i126(dati_i126(togli="XLE").vista(FEB), FEB, l5.SETTORI) == sorted(l5.SETTORI)   # il terzo mese non guarda


def test_i126_nel_banco_i_mesi_con_3_fondi_e_con_tutti_e_10():
    """La forma D con k «variabile» sui dati della prova a mano: febbraio i 3 più alti di gennaio, marzo tutti e 10, aprile i 3 più bassi
    di febbraio, a pesi uguali; un fondo senza la chiusura del giorno della decisione: il mese in contanti (anche un terzo mese)."""
    cal = feriali("2015-11-02", "2016-05-31")
    idea = banco.SEGNALI["I126"]
    d = dati_i126()
    decisioni = banco.giorni_della_decisione(cal, "mese")[:4]
    piano = banco.piano_d(idea, d, decisioni)
    assert piano["piani"][GEN] == {s: pytest.approx(1 / 3) for s in ("XLB", "XLF", "XLK")}
    assert piano["piani"][FEB] == {s: pytest.approx(0.1) for s in l5.SETTORI}
    assert piano["piani"][MAR] == {s: pytest.approx(1 / 3) for s in ("XLB", "XLI", "XLY")}
    assert not piano["mancanti"] and [len(piano["scelti"][g]) for g in (GEN, FEB, MAR, APR)] == [3, 10, 3, 3]
    senza = dati_di(cal, {**{s: d.chiusure[s].dropna() for s in d.chiusure.columns}, "XLE": d.chiusure["XLE"].drop(FEB).dropna()})
    p2 = banco.piano_d(idea, senza, decisioni)
    assert p2["senza_chiusura"] == [FEB] and p2["piani"][FEB] == {} and p2["piani"][GEN] == piano["piani"][GEN]


def test_i126_non_vede_i_dati_dopo_la_decisione():
    cal, barre, rett, extra = _dati_finti("I126")
    idea = banco.SEGNALI["I126"]
    fondi = sorted(idea.parametri["fondi"])
    decisioni = [g for g, _ in banco.giorni_della_decisione(cal, "mese")]
    pieno = banco.Dati(cal, barre, rett, extra)
    scelte = {g: idea.funzione(pieno.vista(g), g, fondi, idea.parametri) for g in decisioni}
    assert {len(v) for v in scelte.values() if v} == {3, 10} and len({tuple(v) for v in scelte.values() if v and len(v) == 3}) > 5
    for D in [g for g in decisioni if date(2017, 1, 1) <= g <= date(2023, 12, 31)][::4]:
        altri = {s: x * np.where(np.array([g > D for g in x.index]), 3.0, 1.0) for s, x in rett.items()}   # i prezzi dopo D ×3
        assert idea.funzione(banco.Dati(cal, barre, altri, extra).vista(D), D, fondi, idea.parametri) == scelte[D], D


# --- niente dopo la decisione, sui dati finti di ogni idea -------------------------------------------------------------------------
TUTTI_I_FONDI = [*l5.FONDI_I139, l5.PICCOLE]


def _dati_finti(codice: str):
    f = banco.fonti_finte(titoli=5, fondi=TUTTI_I_FONDI)
    cal = [g for g in f.giorni() if g <= banco.FINO]
    idea = banco.SEGNALI[codice]
    barre, rett, _, _, _ = banco.carica_prezzi(f, sorted(set(idea.parametri["fondi"]) | {SPY}), cal)
    extra, _ = banco.taglia_extra(idea.carica(finta=True, simboli=[SPY]) if idea.carica else {})
    return cal, barre, rett, extra


@pytest.mark.parametrize("codice", ("I139", "I141"))
def test_le_idee_non_vedono_i_dati_dopo_la_decisione(codice):
    cal, barre, rett, extra = _dati_finti(codice)
    idea = banco.SEGNALI[codice]
    p, fondi = idea.parametri, sorted(idea.parametri["fondi"])
    decisioni = [g for g, _ in banco.giorni_della_decisione(cal, "mese")]
    pieno = banco.Dati(cal, barre, rett, extra)
    scelte = {g: idea.funzione(pieno.vista(g), g, fondi, p) for g in decisioni}
    pieni = [g for g, v in scelte.items() if len(v) == len(fondi)]
    assert len(pieni) == (73 if codice == "I139" else 107), codice
    assert len({max(v, key=v.get) for v in scelte.values() if v}) > 1, codice                  # il segnale cambia sui dati finti
    for D in [g for g in decisioni if date(2017, 1, 1) <= g <= date(2023, 12, 31)][::4]:
        corto = banco.Dati(cal, barre, rett, tronca(extra, D))
        assert idea.funzione(corto.vista(D), D, fondi, p) == scelte[D], (codice, D)
        altri = {s: x * np.where(np.array([g > D for g in x.index]), 3.0, 1.0) for s, x in rett.items()}   # i prezzi dopo D ×3
        assert idea.funzione(banco.Dati(cal, barre, altri, extra).vista(D), D, fondi, p) == scelte[D], (codice, D)


# --- ogni idea registrata gira con --finta -------------------------------------------------------------------------------------
@pytest.fixture
def con_i_fondi(monkeypatch):
    """Le fonti finte del banco più i fondi delle schede (il banco le dà solo per lo SPY, F1-F5 e il fondo della forma B)."""
    vera = banco.fonti_finte
    monkeypatch.setattr(banco, "fonti_finte", lambda seme=11, titoli=130, fondi=(): vera(seme, 30, fondi=[*fondi, *TUTTI_I_FONDI]))


def test_i139_gira_con_la_prova_finta(con_i_fondi):
    l5.CONTATI.pop("I139", None)
    out = banco.esegui("I139", finta=True)
    c = out["c"]
    r = c["out"]["costi"]
    assert c["forma"] == "D" and len(c["decisioni"]) == 107 and c["g"]["costi"].index.max() == banco.FINO
    assert len(c["piano"]["mancanti"]) == 34 and max(c["piano"]["mancanti"]) == date(2018, 10, 31)
    assert len(c["piano"]["scelti"]) == 73 and min(c["piano"]["scelti"]) == D_139 and c["inizio"] == date(2018, 12, 3)
    assert all(len(v) == 4 for v in c["piano"]["scelti"].values())
    # i 4 scelti della prima decisione, rifatti a mano dalle chiusure finte
    f = banco.fonti_finte()
    _, rett, _ = f.prezzi(list(l5.FONDI_I139))
    rit = {s: rett[s].loc[D_139] / rett[s].loc[INIZIO] - 1 for s in l5.FONDI_I139}
    assert c["piano"]["scelti"][D_139] == sorted(sorted(rit, key=lambda s: -rit[s])[:4])
    assert set(r.esecuzioni["simbolo"]) <= set(l5.FONDI_I139)
    primo = r.esecuzioni[r.esecuzioni["giorno"] == date(2018, 12, 3)]
    quote = (primo["quantita"] * primo["prezzo"]) / banco.CAPITALE         # 98% / 4 alla chiusura della decisione, eseguiti all'apertura
    assert len(primo) == 4 and quote.between(0.235, 0.255).all() and 0.96 < quote.sum() < 1.0
    testo = "\n".join(out["testo"])
    assert "I fondi scelti meno tutti i fondi" in testo and "Il primo mese" in testo and "Contati nel calcolo" in testo
    assert "2025-" not in testo.split("## I dati")[1]


def test_i141_gira_con_la_prova_finta(con_i_fondi):
    out = banco.esegui("I141", finta=True)
    c = out["c"]
    r = c["out"]["costi"]
    assert c["forma"] == "D" and len(c["decisioni"]) == 107 and not c["piano"]["mancanti"] and c["inizio"] == date(2016, 2, 1)
    scelti = c["piano"]["scelti"]
    assert {tuple(v) for v in scelti.values()} == {("IWC",), (SPY,)}
    assert set(r.esecuzioni["simbolo"]) <= {"IWC", SPY} and c["g"]["costi"].index.max() == banco.FINO
    testo = "\n".join(out["testo"])
    assert "Il rendimento dello SPY oltre i contanti" in testo and "I fondi scelti meno tutti i fondi" in testo


@pytest.mark.parametrize("codice", l5.REGISTRATE)
def test_la_prova_finta_del_banco_com_e_gira(codice):
    """Le fonti finte del banco com'è, come la riga di comando: dall'8 dicembre 2026 hanno i prezzi finti dei fondi della scheda della
    forma D (`banco.fondi_della_scheda`), e ogni idea gira fino in fondo con le posizioni."""
    out = banco.esegui(codice, finta=True)
    c = out["c"]
    assert len(c["decisioni"]) == 107 and c["g"] is not None and not c["senza"], codice


@pytest.mark.parametrize("codice", ("I141", "I126", "I97"))
def test_il_programma_dalla_riga_di_comando_trova_le_idee_del_lotto_5(codice):
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", codice, "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=600, check=False)
    assert r.returncode == 0, r.stderr[-2000:]
    assert f"PROVA LOCALE del banco (idea {codice}, forma D)" in r.stdout and "nessuna posizione" not in r.stdout



def test_i126_gira_con_la_prova_finta():
    out = banco.esegui("I126", finta=True)
    c = out["c"]
    r = c["out"]["costi"]
    assert c["forma"] == "D" and c["inizio"] == date(2016, 2, 1) and not c["piano"]["mancanti"]
    quanti = [len(v) for _, v in sorted(c["piano"]["scelti"].items())]
    # da fine gennaio 2016: febbraio 3 fondi, marzo 10, aprile 3, ...; i terzi mesi (decisioni di fine febbraio, maggio, agosto, novembre)
    assert quanti[:6] == [3, 10, 3, 3, 10, 3] and quanti.count(10) == 36 and quanti.count(3) == 71
    assert set(r.esecuzioni["simbolo"]) <= set(l5.SETTORI) and set(r.esecuzioni["giorno"]) <= {b for _, b in c["decisioni"]}
    marzo = r.esecuzioni[r.esecuzioni["giorno"] == date(2016, 3, 1)]
    testo = "\n".join(out["testo"])
    assert len(marzo) >= 7 and "Il numero dei fondi dal segnale" in testo and "I mesi** (I126" in testo


def test_i97_gira_con_la_prova_finta_la_coppia_all_asta_di_chiusura():
    out = banco.esegui("I97", finta=True)
    c = out["c"]
    r = c["out"]["costi"]
    es = r.esecuzioni
    assert c["forma"] == "D" and c["asta"] and c["inizio"] == date(2016, 1, 4) and set(es["simbolo"]) == {"ANGL", "HYG"}
    f = banco.fonti_finte(fondi=["ANGL", "HYG"])
    barre, _, _ = f.prezzi(["ANGL", "HYG"])

    def prezzo(s, g, colonna):
        b = barre[s]
        return float(b[colonna][[x == g for x in banco.controlli.date_ny(b.index)]].iloc[0])
    primo = es[es["giorno"] == date(2016, 1, 4)].set_index("simbolo")
    # l'ingresso all'apertura del 4 gennaio 2016: metà del conto in ciascuno, con le chiusure del 31 dicembre 2015
    assert primo.loc["ANGL", "quantita"] == int(50_000 / prezzo("ANGL", date(2015, 12, 31), "close"))
    assert primo.loc["HYG", "quantita"] == -int(50_000 / prezzo("HYG", date(2015, 12, 31), "close"))
    assert primo.loc["ANGL", "prezzo"] == pytest.approx(prezzo("ANGL", date(2016, 1, 4), "open") * 1.0007)
    # i riporti all'asta di chiusura dell'ultimo giorno di borsa del mese, al prezzo di chiusura
    gen = es[es["giorno"] == date(2016, 1, 29)].set_index("simbolo")
    for s in gen.index:
        lato = 1.0007 if gen.loc[s, "quantita"] > 0 else 0.9993
        assert gen.loc[s, "prezzo"] == pytest.approx(prezzo(s, date(2016, 1, 29), "close") * lato)
    assert c["registri"]["costi"]["riporti a metà"] == 107 and c["out"]["costi"].fine["azioni"]["HYG"] < 0
    testo = "\n".join(out["testo"])
    assert "coppia fissa di fondi: ANGL comprato e HYG venduto" in testo and "I due fondi della coppia da soli" in testo
    assert "Quello che la coppia non copre** (I97" in testo
