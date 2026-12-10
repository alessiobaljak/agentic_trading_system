"""Test dei segnali del lotto 4b del banco di prova (`stock/prove/banco_lotto4b.py`, schede in `stock/prove/banco/SCHEDA_Ixxx.md`): per
ogni idea, su dati finti piccoli, i numeri calcolati a mano, il verso della scheda e niente di quello che è pubblico dopo la decisione;
i lettori dei file dei caricatori nuovi (senza rete); poi ogni idea registrata gira con --finta. Senza rete."""
from __future__ import annotations

import io
import math
import subprocess
import sys
import zipfile
from datetime import date, datetime, time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.dati import file_pubblici, french, margine, sloos, sorprese_fed
from stock.prove import banco
from stock.prove import banco_lotto1 as l1
from stock.prove import banco_lotto4b as l4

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


def dati(cal, extra: dict, spy: pd.Series | None = None) -> banco.Dati:
    spy = serie(cal, [100.0] * len(cal)) if spy is None else spy
    extra, _ = banco.taglia_extra(extra)
    return banco.Dati(cal, {SPY: barre_di(spy)}, {SPY: spy}, extra, None)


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


def dtb3(monkeypatch, tassi: pd.Series) -> dict:
    """Il DTB3 come lo dà il caricatore della I118 (`l1.carica_dtb3`: la data della pubblicazione nell'indice), da una serie data."""
    monkeypatch.setattr(banco, "tassi_dei_buoni", lambda finta=False: (tassi, "prova"))
    return l1.carica_dtb3(False)


def p_di(codice: str, **altro) -> dict:
    return {**dict(banco.SEGNALI[codice].parametri), **altro}


# --- la registrazione ----------------------------------------------------------------------------------------------------------------
ATTESE = {"I120": ("mese", "SPY dentro o fuori"), "I123": ("giorno", "banca centrale"), "I152": ("mese", "SPY dentro o fuori"),
          "I94": ("mese", "SPY dentro o fuori"), "I95": ("mese", "il prezzo della paura"), "I99": ("mese", "tendenza"),
          "I109": ("mese", "il prezzo della paura")}


def test_le_idee_registrate_con_la_forma_b_sullo_spy_il_passo_e_la_scheda():
    assert set(l4.REGISTRATE) == set(ATTESE) and not l4.NON_REGISTRATE
    for codice, (passo, famiglia) in ATTESE.items():
        idea = banco.SEGNALI[codice]
        assert idea.forma == "B" and idea.parametri["passo"] == passo and idea.parametri["famiglia"] == famiglia, codice
        assert (RADICE / "stock" / "prove" / idea.parametri["scheda"]).exists() and idea.carica is not None
        assert not {"fondo", "quota", "soglia", "costi", "prezzi"} & set(idea.parametri)    # la forma B com'è: lo SPY al 98%
        banco.verifica_parametri("B", idea.parametri)
        assert len(l4.ambiguita_di(codice)) >= 3, codice
    assert banco.SEGNALI["I123"].parametri["sedute"] == 15 and banco.SEGNALI["I152"].parametri["trimestri"] == 20
    assert all(banco.SEGNALI[c].parametri["mesi"] == 60 and banco.SEGNALI[c].parametri["minimo"] == 12 for c in ("I94", "I95", "I109"))
    assert not l4.ambiguita_di("I118") and not l4.ambiguita_di("I136")      # le ambiguità del lotto 4b non valgono per gli altri lotti
    assert set(banco.carica_lotti()) >= set(ATTESE)


def test_le_ambiguita_dicono_i_numeri_del_controllo_e_i_limiti_dei_dati():
    for giorno, strette, allargate, tutte, _ in sloos.CONTROLLI:
        testo = f"{100 * (strette - allargate) / tutte:.2f}".replace(".", ",")
        assert any(testo in t for t in l4.ambiguita_di("I152")), testo
    assert any("2002-2015" in t and "non si può fare" in t for t in l4.ambiguita_di("I94"))
    assert any("16 dicembre 2015" in t for t in l4.ambiguita_di("I123"))


# --- gli attrezzi comuni -------------------------------------------------------------------------------------------------------------
def test_gli_attrezzi_comuni():
    assert l4.aggiungi_mesi(2016, 1, -2) == (2015, 11) and l4.aggiungi_mesi(2015, 12, 1) == (2016, 1)
    assert l4.trimestre_di(date(2016, 3, 31)) == (2016, 1) and l4.trimestre_prima(2016, 1) == (2015, 4)
    assert l4.fine_trimestre(2016, 1) == date(2016, 3, 31) and l4.fine_trimestre(2015, 4) == date(2015, 12, 31)
    cal = feriali("2016-01-01", "2016-03-15")
    assert l4.ultimo_del_mese(cal, 2016, 2) == date(2016, 2, 29) and l4.ultimo_del_mese(cal, 2016, 4) is None
    assert l4.mediana_degli_ultimi([9.0, None, 1.0, 2.0, float("nan"), 3.0, 4.0], 3, 3) == 3.0
    assert l4.mediana_degli_ultimi([1.0, 2.0], 60, 3) is None
    s = serie([date(2016, 1, 4), date(2016, 1, 8)], [1.0, 2.0])
    assert l4.chiusura_entro(s, date(2016, 1, 13)) == (2.0, date(2016, 1, 8))
    assert l4.chiusura_entro(s, date(2016, 1, 14)) is None and l4.chiusura_entro(s, date(2016, 1, 3)) is None


def test_i_contanti_composti_a_mano():
    tassi = serie([date(2016, 1, 4), date(2016, 1, 5)], [3.6, 7.2])
    giorni = [date(2016, 1, 4), date(2016, 1, 5), date(2016, 1, 8)]
    # dal 4 al 5: il DTB3 del 4 (3,6%) per 1 giorno; dal 5 all'8: il DTB3 del 5 (7,2%) per 3 giorni di calendario
    assert l4.contanti_composti(tassi, giorni) == pytest.approx((1 + 0.036 / 360) * (1 + 0.072 * 3 / 360) - 1, abs=1e-15)
    assert l4.contanti_composti(tassi, [date(2016, 1, 4)]) == 0.0
    assert l4.contanti_composti(tassi, [date(2016, 1, 1), date(2016, 1, 4)]) is None        # nessun DTB3 prima del 4


# --- I120: i mesi «con notizie» e i mesi «ripetitivi» -------------------------------------------------------------------------------
def french_finto(media: float = 0.01, togli: int = 0) -> pd.DataFrame:
    mesi = [date(*l4.aggiungi_mesi(1926, 7, k), 1) for k in range(l4.FRENCH_MESI)][togli:]
    valori = [media - 0.01 if k % 2 else media + 0.01 for k in range(len(mesi))]             # media esatta: metà sopra e metà sotto
    return pd.DataFrame({"mese": mesi, "valore": valori}, index=pd.DatetimeIndex([l4.FRENCH_PUBBLICO] * len(mesi)))


def dati_i120(monkeypatch, chiusure: dict, tassi: float | dict = 0.0, mercato=None):
    cal = feriali("2015-11-02", "2016-05-31")
    spy = serie(cal, [100.0] * len(cal))
    for g, v in chiusure.items():
        spy.loc[g] = v
    giorni_t = feriali("2015-09-01", "2016-05-31")
    t = serie(giorni_t, [tassi.get(g, 0.0) if isinstance(tassi, dict) else tassi for g in giorni_t])
    return cal, dati(cal, {"mercato_french": french_finto() if mercato is None else mercato, **dtb3(monkeypatch, t)}, spy)


def test_i120_il_verso_dello_studio_nei_tre_mesi_a_mano(monkeypatch):
    p = p_di("I120")
    gen, feb, mar = date(2016, 1, 29), date(2016, 2, 29), date(2016, 3, 31)
    # M = 1%; R(gennaio) = 102/100 − 1 = 2%; R(febbraio) = 101/102 − 1 = −0,98% (contanti a zero)
    _, d = dati_i120(monkeypatch, {date(2015, 12, 31): 100.0, gen: 102.0, feb: 101.0})
    assert l4.media_solita(d.vista(gen)) == pytest.approx(0.01)
    assert l4.rendimento_oltre(d.vista(gen), 2016, 1, l4.dtb3_visibile(d.vista(gen))) == pytest.approx(0.02)
    assert l4.mesi_con_notizie(d.vista(gen), gen, p) is True        # febbraio «ripetitivo»: segue gennaio, 2% ≥ 1%
    assert l4.mesi_con_notizie(d.vista(feb), feb, p) is True        # marzo, il terzo mese: dentro
    assert l4.mesi_con_notizie(d.vista(mar), mar, p) is True        # aprile «con notizie»: corregge febbraio, −0,98% ≤ 1%
    _, d = dati_i120(monkeypatch, {date(2015, 12, 31): 100.0, gen: 100.5, feb: 102.5})
    assert l4.mesi_con_notizie(d.vista(gen), gen, p) is False       # gennaio 0,5% sotto il solito: febbraio fuori
    assert l4.mesi_con_notizie(d.vista(mar), mar, p) is False       # febbraio 1,99% sopra il solito: aprile fuori
    assert l4.mesi_con_notizie(d.vista(feb), feb, p) is True


def test_i120_i_contanti_e_il_dtb3_non_ancora_pubblicato(monkeypatch):
    gen = date(2016, 1, 29)
    # il DTB3 del 28 gennaio (1% al giorno) esce il 29 alle 16:15: alla chiusura del 29 non si vede, e R(gennaio) resta 2%
    cal, d = dati_i120(monkeypatch, {date(2015, 12, 31): 100.0, gen: 102.0}, tassi={date(2016, 1, 28): 360.0})
    assert l4.rendimento_oltre(d.vista(gen), 2016, 1, l4.dtb3_visibile(d.vista(gen))) == pytest.approx(0.02, abs=1e-12)
    assert l4.rendimento_oltre(d.vista(date(2016, 2, 1)), 2016, 1, l4.dtb3_visibile(d.vista(date(2016, 2, 1)))) == pytest.approx(
        0.02 - 0.01, abs=1e-12)                                     # il giorno dopo si vede: un giorno all'1%
    # con il 36% all'anno: i contanti di gennaio (dal 31 dicembre al 29 gennaio) a mano, giorno per giorno
    cal, d = dati_i120(monkeypatch, {date(2015, 12, 31): 100.0, gen: 102.0}, tassi=36.0)
    giorni = [g for g in cal if date(2015, 12, 31) <= g <= gen]
    rf = math.prod(1 + 0.36 / 360 * (b - a).days for a, b in zip(giorni, giorni[1:])) - 1
    assert l4.rendimento_oltre(d.vista(gen), 2016, 1, l4.dtb3_visibile(d.vista(gen))) == pytest.approx(0.02 - rf, abs=1e-12)
    assert l4.mesi_con_notizie(d.vista(gen), gen, p_di("I120")) is False          # 2% − 2,9% sotto l'1%


def test_i120_senza_un_mese_di_french_o_senza_una_chiusura_niente_segnale(monkeypatch):
    gen, feb = date(2016, 1, 29), date(2016, 2, 29)
    _, d = dati_i120(monkeypatch, {date(2015, 12, 31): 100.0, gen: 102.0}, mercato=french_finto(togli=1))
    assert l4.media_solita(d.vista(gen)) is None and l4.mesi_con_notizie(d.vista(gen), gen, p_di("I120")) is None
    assert l4.mesi_con_notizie(d.vista(feb), feb, p_di("I120")) is True               # il terzo mese non guarda niente
    cal = feriali("2015-11-02", "2016-03-31")
    spy = serie(cal, [100.0] * len(cal)).drop(date(2015, 12, 31))
    extra = {"mercato_french": french_finto(), **dtb3(monkeypatch, serie(cal, [0.0] * len(cal)))}
    d = banco.Dati(cal, {SPY: barre_di(spy)}, {SPY: spy}, extra)
    assert l4.mesi_con_notizie(d.vista(gen), gen, p_di("I120")) is None


# --- I123: fuori per 15 sedute dopo una sorpresa restrittiva -------------------------------------------------------------------------
def righe_usmpd(voci: list[tuple]) -> pd.DataFrame:
    """Righe nel formato di `sorprese_fed.leggi`: (giorno, mp1, straordinaria, ora)."""
    return pd.DataFrame([(g, pd.Timestamp(datetime.combine(g, ora)), s, mp1) for g, mp1, s, ora in voci],
                        columns=["giorno", "ora", "straordinaria", "mp1"])


def test_i123_la_tabella_delle_sorprese_e_i_conteggi():
    a, b, c, d, e = date(2016, 1, 27), date(2016, 3, 16), date(2016, 4, 27), date(2016, 6, 15), date(2016, 7, 27)
    righe = righe_usmpd([(a, 0.02, False, time(14)), (b, 0.0, False, time(14)), (c, 0.05, True, time(14)), (d, float("nan"), False,
                                                                                                          time(14))])
    t, conti = l4.tabella_sorprese(righe, [a, b, c, d, e])
    assert conti == {"senza la riga": 1, "segnata straordinaria": 1, "MP1 vuoto": 1}
    assert t.loc[pd.Timestamp(datetime.combine(a, time(14, 20))), "mp1"] == 0.02                 # pubblica 20 minuti dopo
    assert t.loc[pd.Timestamp(datetime.combine(e, time(16))), "comunicato"] == e                # senza la riga: alle 16, MP1 vuoto
    assert t["mp1"].isna().sum() == 3
    assert l4.comunicati_della_scheda()[0] == date(2015, 12, 16) and len(l4.comunicati_della_scheda()) == 72
    assert sum(g >= date(2016, 1, 1) for g in l4.comunicati_della_scheda()) == 71


def test_i123_fuori_alle_chiusure_da_g0_a_g14_a_mano():
    cal = feriali("2015-11-02", "2016-06-30")
    p = p_di("I123")
    g0 = date(2016, 1, 27)
    i0 = cal.index(g0)
    righe = righe_usmpd([(g0, 0.02, False, time(14)), (date(2016, 3, 16), 0.0, False, time(14)), (date(2016, 4, 27), -0.01, False,
                                                                                                time(14))])
    d = dati(cal, {"sorprese": l4.tabella_sorprese(righe, [g0, date(2016, 3, 16), date(2016, 4, 27)])[0]})
    for k in range(-2, 20):
        D = cal[i0 + k]
        assert l4.dopo_la_sorpresa(d.vista(D), D, p) is (not 0 <= k <= 14), (k, D)
    assert cal[i0 + 15] == date(2016, 2, 17)                        # g15: acceso, si ricompra all'apertura di g16
    for D in (date(2016, 3, 16), date(2016, 3, 17), date(2016, 4, 27), date(2016, 4, 28)):   # MP1 zero e sotto zero: dentro
        assert l4.dopo_la_sorpresa(d.vista(D), D, p) is True


def test_i123_una_sorpresa_nuova_fa_ripartire_il_conto_e_una_dopo_le_16_conta_dal_giorno_dopo():
    cal = feriali("2015-11-02", "2016-06-30")
    p = p_di("I123")
    g0, g1 = date(2016, 1, 27), date(2016, 2, 10)                   # la seconda sorpresa è la decima seduta dopo la prima
    i0, i1 = cal.index(g0), cal.index(g1)
    assert i1 - i0 == 10
    d = dati(cal, {"sorprese": l4.tabella_sorprese(righe_usmpd([(g0, 0.01, False, time(14)), (g1, 0.03, False, time(14))]),
                                                   [g0, g1])[0]})
    assert l4.dopo_la_sorpresa(d.vista(cal[i1 + 14]), cal[i1 + 14], p) is False
    assert l4.dopo_la_sorpresa(d.vista(cal[i1 + 15]), cal[i1 + 15], p) is True
    tardi = dati(cal, {"sorprese": l4.tabella_sorprese(righe_usmpd([(g0, 0.01, False, time(15, 50))]), [g0])[0]})
    assert l4.dopo_la_sorpresa(tardi.vista(g0), g0, p) is True      # pubblica alle 16:10: alla chiusura di g0 non si vede
    # g0 è il primo giorno di borsa alla cui chiusura la riga è pubblica (revisione dell'8 dicembre 2026): il giorno dopo, e fuori per
    # tutte le 15 sedute contate da lì (spento alle chiusure da g0 a g14 del nuovo conto)
    for k in range(1, 17):
        assert l4.dopo_la_sorpresa(tardi.vista(cal[i0 + k]), cal[i0 + k], p) is (k == 16), k
    dicembre = dati(cal, {"sorprese": l4.tabella_sorprese(righe_usmpd([(date(2015, 12, 16), 0.01, False, time(14))]),
                                                          [date(2015, 12, 16)])[0]})
    j = cal.index(date(2015, 12, 16))
    assert l4.dopo_la_sorpresa(dicembre.vista(cal[j + 14]), cal[j + 14], p) is False and cal[j + 14] >= date(2016, 1, 1)


# --- I152: l'indagine della Fed sui prestiti alle imprese -----------------------------------------------------------------------------
def tabella_sloos(valori: dict[tuple[int, int], float], pubblicazioni: dict | None = None) -> pd.DataFrame:
    pub = pubblicazioni or {k: date(k[0], k[1] + 1, 3) for k in valori}
    s = serie([date(a, m, 1) for a, m in valori], list(valori.values()))
    return sloos.tabella(s, pub)[0]


def valori_sloos(x: float, y: float = 0.0, z: float = 0.0) -> dict:
    v = {(2014, 1): 1.0, (2014, 4): 2.0, (2014, 7): 3.0, (2014, 10): 4.0, (2015, 1): 5.0, (2015, 4): 6.0, (2015, 7): 7.0}
    return {**v, (2015, 10): x, (2016, 1): y, (2016, 4): z}


def test_i152_il_trimestre_e_la_mediana_a_mano():
    cal = feriali("2015-11-02", "2016-07-29")
    p = p_di("I152")
    gen, feb, mar = date(2016, 1, 29), date(2016, 2, 29), date(2016, 3, 31)
    # febbraio è nel primo trimestre 2016: vale l'indagine di ottobre 2015 (x); prima i 7 trimestri dal 2014Q2 (1 … 7): mediana 4
    for x, atteso in ((4.0, True), (4.5, False), (-10.0, True)):
        d = dati(cal, {"sloos": tabella_sloos(valori_sloos(x))})
        assert l4.prestiti_alle_imprese(d.vista(gen), gen, p) is atteso, x
        assert l4.prestiti_alle_imprese(d.vista(feb), feb, p) is atteso, x              # in mezzo al trimestre non cambia
    # aprile (secondo trimestre): l'indagine di gennaio 2016 (y) contro 1 … 7 e 4,5: mediana 4,25
    for y, atteso in ((4.25, True), (4.3, False)):
        d = dati(cal, {"sloos": tabella_sloos(valori_sloos(4.5, y))})
        assert l4.prestiti_alle_imprese(d.vista(mar), mar, p) is atteso, y
    d = dati(cal, {"sloos": tabella_sloos(valori_sloos(5.5))})
    assert l4.prestiti_alle_imprese(d.vista(gen), gen, {**p, "trimestri": 3, "minimo": 3}) is True   # gli ultimi 3: 5, 6, 7
    assert l4.prestiti_alle_imprese(d.vista(gen), gen, {**p, "trimestri": 1, "minimo": 1}) is True   # l'ultimo: 7
    assert l4.prestiti_alle_imprese(d.vista(gen), gen, {**p, "minimo": 8}) is None                   # 7 trimestri, ne servono 8


def test_i152_l_indagine_conta_se_pubblicata_entro_la_chiusura_dell_ultimo_giorno_del_trimestre():
    cal = feriali("2015-11-02", "2016-07-29")
    p = p_di("I152")
    mar = date(2016, 3, 31)
    v = valori_sloos(4.5, 0.0)
    pub = {k: date(k[0], k[1] + 1, 3) for k in v}
    d = dati(cal, {"sloos": tabella_sloos(v, {**pub, (2016, 1): mar})})          # alle 14 dell'ultimo giorno di borsa: conta (0)
    assert l4.prestiti_alle_imprese(d.vista(mar), mar, p) is True
    d = dati(cal, {"sloos": tabella_sloos(v, {**pub, (2016, 1): date(2016, 4, 1)})})   # il giorno dopo: vale ancora x = 4,5
    assert l4.prestiti_alle_imprese(d.vista(mar), mar, p) is False                 # 4,5 contro la mediana 4,25 di 1 … 7 e 4,5
    assert l4.valore_del_trimestre(tabella_sloos(v, {**pub, (2016, 1): date(2016, 4, 1)}), mar) == 4.5
    assert l4.limite_del_trimestre(cal, 2016, 1) == mar and l4.limite_del_trimestre(cal, 2015, 3) == date(2015, 9, 30)
    poche = {k: x for k, x in valori_sloos(1.0).items() if k >= (2015, 4)}
    d = dati(cal, {"sloos": tabella_sloos(poche)})
    assert l4.prestiti_alle_imprese(d.vista(date(2016, 1, 29)), date(2016, 1, 29), p) is None     # 2 trimestri prima, ne servono 4


def test_sloos_le_date_scritte_a_mano_e_il_controllo_della_scheda():
    pub = sloos.PUBBLICAZIONI
    assert len(pub) == 60 and {m for _, m in pub} == {1, 4, 7, 10} and {a for a, _ in pub} == set(range(2010, 2025))
    for (a, m), d in pub.items():
        assert d.weekday() < 5 and l4.trimestre_di(d) == l4.trimestre_di(date(a, m, 1)), (a, m)
        assert (l4.fine_trimestre(*l4.trimestre_di(d)) - d).days >= 30, (a, m)    # il giorno esatto non cambia il trimestre
    assert pub[(2018, 4)] == date(2018, 5, 8) and pub[(2024, 10)] == date(2024, 11, 12)
    buona = serie([g for g, *_ in sloos.CONTROLLI], [8.2, 41.5, 7.9])
    righe = sloos.controlla(buona)
    assert len(righe) == 3 and all("torna" in r and "NON" not in r for r in righe)
    with pytest.raises(SystemExit, match="non tornano"):
        sloos.controlla(serie([g for g, *_ in sloos.CONTROLLI], [8.2, 41.5, 8.0]))
    with pytest.raises(SystemExit, match="non tornano"):
        sloos.controlla(buona.drop(date(2020, 4, 1)))
    s = serie([date(2009, 10, 1), date(2010, 1, 1), date(2024, 10, 1), date(2025, 1, 1)], [1.0, 2.0, 3.0, 4.0])
    t, conti = sloos.tabella(s)
    assert conti == {"prima": 1, "chiuso": 0, "senza_data": 1} and list(t["valore"]) == [2.0, 3.0]
    assert t.index[0] == pd.Timestamp(2010, 2, 1, 14) and t.index[-1] == pd.Timestamp(2024, 11, 12, 14)
    with pytest.raises(SystemExit, match="data di pubblicazione"):
        sloos.tabella(serie([date(2016, 2, 1)], [1.0]))
    for testa in ("observation_date,DRTSCILM", "DATE,DRTSCILM"):
        x = sloos.leggi_fred(f"{testa}\n2016-01-01,8.2\n2016-04-01,.\n2016-07-01,-1.5\n")
        assert list(x.index) == [date(2016, 1, 1), date(2016, 7, 1)] and list(x) == [8.2, -1.5]


# --- I94: il credito libero nei conti a margine --------------------------------------------------------------------------------------
def dati_i94(credito: dict, annate: dict, cal=None):
    cal = cal or feriali("2015-11-02", "2016-03-31")
    c = pd.Series(credito, dtype=float)
    c.index = pd.Index(list(c.index), dtype=object)
    righe = [(pd.Timestamp(margine.disponibile_dal(a, q)), f"{a % 100:02d}Q{q}", a, q, "", v) for (a, q), v in annate.items()]
    pil = pd.DataFrame(righe, columns=["disponibile_dal", "annata", "anno", "trimestre", "ultimo", "valore"]).set_index("disponibile_dal")
    pil.index = pd.DatetimeIndex(pil.index)
    return dati(cal, {"credito_margine": l4.tabella_credito(c.sort_index()), "pil": pil.sort_index()})


def credito_i94(dicembre: float) -> dict:
    return {date(2015, 6, 1): 90.0, date(2015, 7, 1): 100.0, date(2015, 8, 1): 110.0, date(2015, 9, 1): 120.0, date(2015, 10, 1): 130.0,
            date(2015, 11, 1): 140.0, date(2015, 12, 1): dicembre, date(2016, 1, 1): 1e9}


ANNATE_I94 = {(2015, 2): 100.0, (2015, 3): 100.0, (2015, 4): 50.0}


def test_i94_il_credito_diviso_il_pil_di_allora_e_la_mediana_a_mano():
    gen = date(2016, 1, 29)
    p = {**p_di("I94"), "mesi": 4, "minimo": 3}
    # gennaio 2016: C(dicembre) / l'annata 15Q4 (50). Prima: x di luglio … dicembre 2015 = 0,9; 1,0; 1,1; 1,2; 1,3; 1,4 (le annate
    # 15Q2 e 15Q3 valgono 100); gli ultimi 4: 1,1 … 1,4, mediana 1,25
    for dicembre, atteso in ((62.5, True), (63.0, False), (40.0, True)):
        d = dati_i94(credito_i94(dicembre), ANNATE_I94)
        assert l4.riserva_dei_margini(d.vista(gen), gen, p) is atteso, dicembre
    cr = {k: v for k, v in credito_i94(62.5).items()}
    an = {(2015, 2): 100.0, (2015, 3): 100.0, (2015, 4): 50.0}
    assert l4.x_del_mese(cr, an, 2016, 1) == pytest.approx(1.25) and l4.x_del_mese(cr, an, 2015, 9) == pytest.approx(1.1)
    assert l4.x_del_mese(cr, an, 2015, 6) is None                                   # manca C(maggio)
    d = dati_i94(credito_i94(62.5), ANNATE_I94)
    assert l4.riserva_dei_margini(d.vista(gen), gen, p_di("I94")) is None           # 6 mesi prima, ne servono 12


def test_i94_niente_prima_del_25_e_solo_l_annata_del_trimestre_prima():
    p = {**p_di("I94"), "mesi": 4, "minimo": 3}
    d = dati_i94(credito_i94(62.5), ANNATE_I94)
    assert l4.riserva_dei_margini(d.vista(date(2016, 1, 22)), date(2016, 1, 22), p) is None   # C(dicembre) entra il 25 gennaio
    assert l4.riserva_dei_margini(d.vista(date(2016, 1, 25)), date(2016, 1, 25), p) is True
    d = dati_i94(credito_i94(62.5), {(2015, 2): 100.0, (2015, 3): 100.0})
    assert l4.riserva_dei_margini(d.vista(date(2016, 1, 29)), date(2016, 1, 29), p) is None   # senza l'annata 15Q4, non la 15Q3
    # a fine febbraio: C(gennaio) (entra il 25 febbraio) / l'annata 15Q4 = 2·10⁷, contro la mediana di 1,2; 1,3; 1,4; 1,25: fuori
    d = dati_i94(credito_i94(62.5), ANNATE_I94)
    assert l4.riserva_dei_margini(d.vista(date(2016, 2, 29)), date(2016, 2, 29), p) is False


def test_i94_il_salto_piu_grande_e_le_decisioni_a_cavallo(monkeypatch):
    """Revisione dei lotti 3-5: la variazione mese su mese più grande del credito (scritta, non corretta) e le decisioni dal mese del
    salto in poi con nella mediana mesi di prima (contate)."""
    cr = {k: v for k, v in credito_i94(62.5).items() if k.year == 2015}
    m, x = l4.salto_piu_grande(serie(list(cr), list(cr.values())))
    assert m == date(2015, 12, 1) and x == pytest.approx(62.5 / 140 - 1)               # da 140 a 62,5: −55,4%
    buco = {date(2015, 1, 1): 1.0, date(2015, 3, 1): 100.0, date(2015, 4, 1): 110.0}     # febbraio manca: niente salto da gennaio
    assert l4.salto_piu_grande(serie(list(buco), list(buco.values()))) == (date(2015, 4, 1), pytest.approx(0.1))
    assert l4.salto_piu_grande(serie([date(2015, 1, 1)], [1.0])) is None
    gen, p = date(2016, 1, 29), {**p_di("I94"), "mesi": 4, "minimo": 3}
    d = dati_i94(credito_i94(62.5), ANNATE_I94)
    for salto, contata in ((date(2015, 12, 1), True), (date(2016, 1, 1), False), (date(2015, 8, 1), False)):
        monkeypatch.setattr(l4, "CONTATI", {})
        monkeypatch.setitem(l4.SALTI, "I94", salto)
        assert l4.riserva_dei_margini(d.vista(gen), gen, p) is True                     # il conteggio non cambia il segnale
        assert (gen in l4.CONTATI.get("I94", {}).get("a_cavallo", set())) is contata, salto
    info = l4.carica_i94(finta=True)
    assert "variazione mese su mese più grande del credito" in "; ".join(l4.INFO["I94"]) and "I94" in l4.SALTI and info


# --- I95: la correlazione attesa ------------------------------------------------------------------------------------------------------
def cor3m(giorni, valore_di) -> pd.Series:
    return serie(giorni, [valore_di(g) for g in giorni])


def test_i95_la_mediana_delle_fine_mese_a_mano():
    cal = feriali("2015-11-02", "2016-02-29")
    giorni = feriali("2015-01-01", "2016-02-29")
    p = {**p_di("I95"), "mesi": 6, "minimo": 3}
    gen = date(2016, 1, 29)

    def mese(g):                                         # 1 a gennaio 2015, …, 12 a dicembre 2015, 13 a gennaio 2016
        return float((g.year - 2015) * 12 + g.month)
    d = dati(cal, {"cor3m": cor3m(giorni, mese)})
    assert l4.fine_mese_prima(d.vista(gen).extra("cor3m"), gen) == [float(k) for k in range(1, 13)]
    assert l4.correlazione_attesa(d.vista(gen), gen, p) is True                    # 13 contro la mediana di 7 … 12 (9,5)
    for oggi, atteso in ((9.5, True), (9.0, False)):
        d = dati(cal, {"cor3m": cor3m(giorni, lambda g, o=oggi: o if g == gen else mese(g))})
        assert l4.correlazione_attesa(d.vista(gen), gen, p) is atteso, oggi
    # l'ultimo giorno del mese conta (non la media del mese): dicembre 100 solo il 31
    d = dati(cal, {"cor3m": cor3m(giorni, lambda g: 100.0 if g == date(2015, 12, 31) else mese(g))})
    assert l4.correlazione_attesa(d.vista(gen), gen, {**p, "mesi": 1, "minimo": 1}) is False


def test_i95_una_chiusura_di_un_giorno_prima_al_massimo_5_giorni():
    cal = feriali("2015-11-02", "2016-02-29")
    p = {**p_di("I95"), "mesi": 6, "minimo": 3}
    gen = date(2016, 1, 29)
    giorni = [g for g in feriali("2015-01-01", "2016-02-29") if g != gen]
    d = dati(cal, {"cor3m": cor3m(giorni, lambda g: 13.0 if g.year == 2016 else float(g.month))})
    assert l4.correlazione_attesa(d.vista(gen), gen, p) is True and gen in l4.CONTATI["I95"]["vecchio"]
    giorni = [g for g in giorni if not date(2016, 1, 22) < g <= gen]
    d = dati(cal, {"cor3m": cor3m(giorni, lambda g: 13.0 if g.year == 2016 else float(g.month))})
    assert l4.correlazione_attesa(d.vista(gen), gen, p) is None                     # l'ultima è del 22: 7 giorni prima


def test_i95_le_decisioni_su_cor3m_ricostruito_si_contano(monkeypatch):
    """Revisione dei lotti 3-5: COR3M è pubblicato dal 1° luglio 2021; si contano (senza cambiare il segnale) le decisioni prima e
    quelle dopo con nella mediana fine mese di prima."""
    monkeypatch.setattr(l4, "CONTATI", {})
    cal = feriali("2015-11-02", "2022-02-28")
    giorni = feriali("2015-01-01", "2022-02-28")
    p = {**p_di("I95"), "mesi": 6, "minimo": 3}
    d = dati(cal, {"cor3m": cor3m(giorni, lambda g: float(g.month))})
    for D in (date(2016, 1, 29), date(2021, 6, 30), date(2021, 7, 30), date(2021, 12, 31), date(2022, 1, 31)):
        assert l4.correlazione_attesa(d.vista(D), D, p) is not None
    c = l4.CONTATI["I95"]
    assert c["ricostruito"] == {date(2016, 1, 29), date(2021, 6, 30)}
    assert c["mediana_ricostruita"] == {date(2021, 7, 30), date(2021, 12, 31)}           # a gennaio 2022 le 6 fine mese sono da luglio
    assert any("1° luglio 2021" in t and "ricostruito" in t for t in l4.ambiguita_di("I95"))
    l4.carica_i95(finta=True)
    assert "ricostruiti dopo dalla CBOE" in "; ".join(l4.INFO["I95"]) and "I95" not in l4.CONTATI      # i conteggi ripartono


def test_i95_l_esame_accanto_comincia_dopo_la_prima_decisione_su_un_valore_pubblicato(monkeypatch):
    """Revisione del banco dell'8 dicembre 2026: la posizione di luglio 2021 viene dalla decisione del 30 giugno (COR3M ricostruito);
    l'esame accanto comincia il giorno di borsa dopo la prima decisione dal 1° luglio 2021 (il 2 agosto 2021 con i giorni veri)."""
    cal = feriali("2021-05-03", "2021-09-30")
    decisioni = banco.giorni_della_decisione(cal, "mese", dal=date(2021, 5, 1))
    assert l4.inizio_pubblicato(decisioni) == date(2021, 8, 2)
    assert l4.inizio_pubblicato([d for d in decisioni if d[0] < date(2021, 7, 1)]) is None
    visti = []
    monkeypatch.setattr(banco, "esame_dal", lambda c, tutte, dal: visti.append(dal) or {"passa": True})
    c = {"decisioni": decisioni}
    assert l4.esame_pubblicato(c, {"tutte_o": {}}) == {"passa": True} and visti == [date(2021, 8, 2)]
    assert l4.esame_pubblicato({"decisioni": decisioni[:1]}, {"tutte_o": {}}) is None and visti == [date(2021, 8, 2)]


# --- I99: le obbligazioni e la borsa --------------------------------------------------------------------------------------------------
def dati_i99(monkeypatch, spy_d: float, ief_d: float, tasso: float = 0.0, togli: tuple = ()):
    cal = feriali("2015-11-02", "2016-02-29")
    giorni = feriali("2014-12-01", "2016-02-29")
    spy = serie(giorni, [100.0] * len(giorni))
    ief = serie(giorni, [100.0] * len(giorni))
    spy.loc[date(2016, 1, 29)], ief.loc[date(2016, 1, 29)] = spy_d, ief_d
    ief = ief.drop(list(togli))
    return dati(cal, {"spy_yahoo": spy, "ief_yahoo": ief, **dtb3(monkeypatch, serie(giorni, [tasso] * len(giorni)))})


def test_i99_dentro_solo_se_tutti_e_due_sopra_i_contanti_a_mano(monkeypatch):
    gen, p = date(2016, 1, 29), p_di("I99")
    # dal 30 gennaio 2015 (l'ultimo giorno di gennaio 2015) al 29 gennaio 2016; contanti a zero
    for spy_d, ief_d, atteso in ((105.0, 101.0, True), (105.0, 99.0, False), (105.0, 100.0, False), (95.0, 101.0, False)):
        d = dati_i99(monkeypatch, spy_d, ief_d)
        assert l4.obbligazioni_e_borsa(d.vista(gen), gen, p) is atteso, (spy_d, ief_d)
    # con il 3,6% all'anno i contanti dei 12 mesi sono circa il 3,7%: l'IEF all'1% non basta più, lo SPY al 5% sì
    d = dati_i99(monkeypatch, 105.0, 101.0, tasso=3.6)
    giorni = feriali("2015-01-30", "2016-01-29")
    rf = math.prod(1 + 0.036 / 360 * (b - a).days for a, b in zip(giorni, giorni[1:])) - 1
    v = d.vista(gen)
    assert l4.contanti_composti(l4.dtb3_visibile(v), giorni) == pytest.approx(rf, abs=1e-12) and 0.036 < rf < 0.038
    assert l4.obbligazioni_e_borsa(v, gen, p) is False
    assert l4.obbligazioni_e_borsa(dati_i99(monkeypatch, 105.0, 104.0, tasso=3.6).vista(gen), gen, p) is True
    assert l4.obbligazioni_e_borsa(dati_i99(monkeypatch, 105.0, 101.0, togli=(gen,)).vista(gen), gen, p) is None
    assert l4.obbligazioni_e_borsa(dati_i99(monkeypatch, 105.0, 101.0, togli=(date(2015, 1, 30),)).vista(gen), gen, p) is None


# --- I109: il premio per la paura diviso il rischio ------------------------------------------------------------------------------------
VIX_MESI = {7: 15.0, 8: 16.0, 9: 17.0, 10: 18.0, 11: 19.0, 12: 20.0}


def dati_i109(vix_d: float, togli_vix: tuple = (), spy_costante: bool = False):
    cal = feriali("2015-11-02", "2016-02-29")
    giorni = feriali("2015-01-01", "2016-01-29")
    lr = np.where(np.arange(len(giorni)) % 2 == 0, 0.01, -0.01)                  # rendimenti in logaritmi ±1%: V = 252 × 0,0001
    spy = serie(giorni, [100.0] * len(giorni) if spy_costante else 100.0 * np.exp(np.cumsum(lr)))
    vix = serie(giorni, [vix_d if g.year == 2016 else VIX_MESI.get(g.month, 15.0) for g in giorni]).drop(list(togli_vix))
    return dati(cal, {"spy_yahoo": spy, "vix": vix})


def test_i109_il_rapporto_a_mano_e_la_mediana():
    gen = date(2016, 1, 29)
    p = {**p_di("I109"), "mesi": 6, "minimo": 3}
    v = 252 * 0.01 ** 2
    d = dati_i109(20.0)
    q = l4.rapporti(d.vista(gen).extra("spy_yahoo"), d.vista(gen).extra("vix"), [date(2015, 12, 31)])
    assert q[0] == pytest.approx((0.20 ** 2 - v) / v) and q[0] == pytest.approx(0.5873015873)
    # le fine mese prima: VIX 15 … 20 (luglio … dicembre), mediana fra Q(17) e Q(18) = ((17² + 18²)/2/10⁴ − V)/V; Q è convesso nel VIX:
    # 17,5 sta sotto (17,5² = 306,25 < 306,5), 17,51 sopra
    for vix_d, atteso in ((17.5, False), (17.51, True), (25.0, True), (10.0, False)):
        assert l4.premio_per_rischio(dati_i109(vix_d).vista(gen), gen, p) is atteso, vix_d
    assert l4.premio_per_rischio(dati_i109(20.0, spy_costante=True).vista(gen), gen, p) is None   # V zero: niente valore
    # con le regole della scheda (60 e almeno 12): le fine mese del 2015 con Q sono 12 (V c'è dal 30 gennaio 2015, 22 chiusure)
    assert l4.premio_per_rischio(dati_i109(20.0).vista(gen), gen, p_di("I109")) is True
    assert l4.premio_per_rischio(dati_i109(20.0).vista(gen), gen, {**p_di("I109"), "minimo": 13}) is None


def test_i109_il_vix_di_un_giorno_prima_e_lo_spy_che_manca():
    gen = date(2016, 1, 29)
    p = {**p_di("I109"), "mesi": 6, "minimo": 3}
    assert l4.premio_per_rischio(dati_i109(25.0, togli_vix=(gen,)).vista(gen), gen, p) is True
    assert gen in l4.CONTATI["I109"]["vecchio"]
    togli = tuple(g for g in feriali("2016-01-22", "2016-01-29"))
    assert l4.premio_per_rischio(dati_i109(25.0, togli_vix=togli).vista(gen), gen, p) is None
    d = dati_i109(25.0)
    assert l4.premio_per_rischio(d.vista(date(2016, 2, 1)), date(2016, 2, 1), p) is None   # il 1° febbraio non è fra i giorni di Yahoo


# --- i lettori dei file (senza rete) ------------------------------------------------------------------------------------------------------
def xlsx(fogli: dict[str, pd.DataFrame]) -> bytes:
    b = io.BytesIO()
    with pd.ExcelWriter(b, engine="openpyxl") as w:
        for nome, df in fogli.items():
            df.to_excel(w, sheet_name=nome, index=False)
    return b.getvalue()


def test_il_lettore_di_usmpd_toglie_il_2025():
    st = pd.DataFrame({"Date": pd.to_datetime(["2016-01-27", "2024-12-18", "2025-01-29"]),
                       "date_time": pd.to_datetime(["2016-01-27 14:00", "2024-12-18 14:00", "2025-01-29 14:00"]),
                       "SEP": [0, 1, 0], "Unscheduled": [0, 0, 0], "MP1": [0.01, float("nan"), -0.02], "MP2": [0.0, 0.0, 0.0]})
    t, tolte = sorprese_fed.leggi(xlsx({"README": pd.DataFrame({"a": [1]}), "Statements": st}))
    assert tolte == 1 and list(t["giorno"]) == [date(2016, 1, 27), date(2024, 12, 18)]
    assert t["mp1"].iloc[0] == 0.01 and math.isnan(t["mp1"].iloc[1]) and not t["straordinaria"].any()
    assert t["ora"].iloc[0] == pd.Timestamp(2016, 1, 27, 14)
    with pytest.raises(ValueError, match="MP1"):
        sorprese_fed.leggi(xlsx({"Statements": st.drop(columns=["MP1"])}))


def test_i_lettori_di_finra_e_della_fed_di_filadelfia():
    f = pd.DataFrame({"Year-Month": ["2024-12", "2024-11", "2010-02", "2010-01"],
                      "Debit Balances in Customers' Securities Margin Accounts": [1, 2, 3, 4],
                      "Free Credit Balances in Customers' Cash Accounts": [5, 6, 7, 8],
                      margine.COLONNA_CREDITO: [9.0, 10.0, 11.0, float("nan")]})
    c, tolte = margine.leggi_finra(xlsx({"Customer Margin Balances": f}))
    assert tolte == 1 and list(c.index) == [date(2010, 2, 1), date(2024, 11, 1)] and list(c) == [11.0, 10.0]
    p = pd.DataFrame({"DATE": ["2024:Q1", "2024:Q2", "2024:Q3"], "NOUTPUT24Q2": [1.0, None, None], "NOUTPUT24Q3": [1.5, 2.0, None],
                      "NOUTPUT24Q4": [1.5, 2.0, 3.0], "NOUTPUT99Q4": [7.0, None, None]})
    t, tolte = margine.leggi_pil(xlsx({"NOUTPUT": p}))
    assert tolte == 1                                                               # l'annata 24Q4 varrebbe dal 1° gennaio 2025
    assert list(t["annata"]) == ["99Q4", "24Q2", "24Q3"] and list(t["anno"]) == [1999, 2024, 2024]
    assert list(t["ultimo"]) == ["2024:Q1", "2024:Q1", "2024:Q2"] and list(t["valore"]) == [7.0, 1.0, 2.0]
    assert list(t.index) == [pd.Timestamp(2000, 1, 1), pd.Timestamp(2024, 7, 1), pd.Timestamp(2024, 10, 1)]
    assert margine.disponibile_dal(2016, 2) == date(2016, 7, 1) and margine.disponibile_dal(2015, 4) == date(2016, 1, 1)


def test_il_lettore_di_french_legge_solo_la_tabella_mensile_fino_a_dicembre_2014():
    testo = ("This file was created using the 202609 CRSP database.\nnote\n\n,Mkt-RF,SMB,HML,RF\n192607,   2.89,  -2.42,  -2.75,   0.22\n"
             "201412,   2.00,   1.00,   0.00,   0.00\n201501,  -3.00,   0.00,   0.00,   0.00\n\n Annual Factors: January-December \n"
             ",Mkt-RF,SMB,HML,RF\n  1927,  29.47,  -2.04,  -3.29,   3.12\n")
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("F-F_Research_Data_Factors.csv", testo)
    s, riga = french.leggi(b.getvalue(), date(2014, 12, 1))
    assert list(s.index) == [date(1926, 7, 1), date(2014, 12, 1)] and list(s) == [2.89, 2.0] and "CRSP" in riga


def test_un_file_pubblico_si_scarica_una_volta_e_senza_rete_ci_si_ferma(monkeypatch, tmp_path):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path))
    monkeypatch.setattr(file_pubblici.time, "sleep", lambda s: None)

    def rotta(*a, **k):
        raise file_pubblici.requests.ConnectionError("niente rete")
    monkeypatch.setattr(file_pubblici.requests, "get", rotta)
    with pytest.raises(SystemExit, match="non risponde"):
        file_pubblici.scarica("https://esempio.invalid/x.csv", "prova", "x.csv")
    file_pubblici.percorso("prova", "x.csv").write_bytes(b"gia' qui")
    assert file_pubblici.scarica("https://esempio.invalid/x.csv", "prova", "x.csv") == b"gia' qui"
    assert tmp_path in file_pubblici.percorso("prova", "x.csv").parents


def test_nella_cache_entra_solo_un_file_che_si_legge(monkeypatch, tmp_path):
    """Revisione dei lotti 3-5: una pagina HTML al posto del file non resta nella cache; un file della cache che non si legge si cancella."""
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path))
    monkeypatch.setattr(file_pubblici.time, "sleep", lambda s: None)
    risposte = [b"<html>errore</html>", b"buono"]

    class Risposta:
        def __init__(self, contenuto):
            self.status_code, self.content = 200, contenuto
    monkeypatch.setattr(file_pubblici.requests, "get", lambda *a, **k: Risposta(risposte.pop(0)))

    def lettore(b: bytes) -> str:
        if not b.startswith(b"buono"):
            raise ValueError("non è il file atteso")
        return b.decode()
    f = file_pubblici.percorso("prova", "y.csv")
    with pytest.raises(ValueError, match="non è il file atteso"):
        file_pubblici.scarica_e_leggi("https://esempio.invalid/y.csv", "prova", "y.csv", lettore)
    assert not f.exists()                                                        # la pagina sbagliata non è nella cache
    assert file_pubblici.scarica_e_leggi("https://esempio.invalid/y.csv", "prova", "y.csv", lettore) == "buono"
    assert f.read_bytes() == b"buono" and not risposte
    f.write_bytes(b"rotto")                                                      # una cache rovinata: si cancella, il lancio dopo riscarica
    with pytest.raises(ValueError):
        file_pubblici.scarica_e_leggi("https://esempio.invalid/y.csv", "prova", "y.csv", lettore)
    assert not f.exists()


# --- niente dopo la decisione, sui dati finti di ogni idea ---------------------------------------------------------------------------
def _dati_finti(codice: str):
    f = banco.fonti_finte()
    cal = [g for g in f.giorni() if g <= banco.FINO]
    barre, rett, _, _, _ = banco.carica_prezzi(f, [SPY], cal)
    extra, _ = banco.taglia_extra(banco.SEGNALI[codice].carica(finta=True, simboli=[SPY]))
    return cal, barre, rett, extra


@pytest.mark.parametrize("codice", l4.REGISTRATE)
def test_le_idee_non_vedono_i_dati_dopo_la_decisione(codice):
    cal, barre, rett, extra = _dati_finti(codice)
    idea = banco.SEGNALI[codice]
    decisioni = [g for g, _ in banco.giorni_della_decisione(cal, idea.parametri["passo"])]
    pieno = banco.Dati(cal, barre, rett, extra)
    stati = [idea.funzione(pieno.vista(g), g, idea.parametri) for g in decisioni]
    assert {True, False} <= set(stati), codice                                         # il segnale cambia sui dati finti
    assert sum(x is None for x in stati) <= 2, codice
    altri = {SPY: rett[SPY] * np.where(np.array(list(rett[SPY].index)) > date(2019, 6, 28), 3.0, 1.0)}
    for D in [g for g in decisioni if date(2017, 1, 1) <= g <= date(2023, 12, 31)][:: max(1, len(decisioni) // 25)]:
        corto = banco.Dati(cal, barre, rett, tronca(extra, D))
        assert idea.funzione(corto.vista(D), D, idea.parametri) == idea.funzione(pieno.vista(D), D, idea.parametri), (codice, D)
        if D <= date(2019, 6, 28):                                                     # i prezzi dello SPY dopo D non contano
            diversi = banco.Dati(cal, barre, altri, extra)
            assert idea.funzione(diversi.vista(D), D, idea.parametri) == idea.funzione(pieno.vista(D), D, idea.parametri)


# --- ogni idea registrata gira con --finta -------------------------------------------------------------------------------------
@pytest.mark.parametrize("codice", l4.REGISTRATE)
def test_ogni_idea_registrata_gira_con_la_prova_finta(codice):
    out = banco.esegui(codice, finta=True)
    c = out["c"]
    assert c["forma"] == "B" and c["decisioni"][-1][0] <= banco.FINO
    assert c["g"] is not None and c["g"]["costi"].index.max() == banco.FINO and len(out["testo"]) > 40
    assert any("Letto dai caricatori" in t for t in out["testo"]), codice
    stati = c["piano"]["stati"]
    assert 0 < sum(stati.values()) < len(stati)
    testo = "\n".join(out["testo"])
    accanto = testo[testo.index("## Da leggere accanto"):testo.index("## Esito")]
    if codice == "I95":                         # accanto e vicino all'esito: l'esame sul solo periodo pubblicato di COR3M
        assert "L'esame da sola sul solo periodo pubblicato** (dal 2021-08-02 al 2024-12-31" in accanto      # dopo la decisione del 30 luglio
        assert "decisioni prima del luglio 2021 66 su 107" in accanto
        assert "Sul solo periodo in cui COR3M era pubblicato (dal 2021-08-02" in testo[testo.index("## Esito"):]
        assert "ricostruito dopo dalla CBOE (la decisione resta sul periodo intero): 66" in testo
    if codice == "I94":
        assert "variazione mese su mese più grande del credito" in testo and "dal mese del salto più grande di FINRA" in testo


def test_il_programma_dalla_riga_di_comando_trova_le_idee_del_lotto_4b():
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", "I152", "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "PROVA LOCALE del banco (idea I152, forma B)" in r.stdout
