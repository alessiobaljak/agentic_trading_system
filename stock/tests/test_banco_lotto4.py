"""Test del lotto 4 del banco di prova (`stock/prove/banco_lotto4.py`, schede in `stock/prove/banco/SCHEDA_Ixxx.md`) e degli allargamenti
della forma B in `stock/prove/banco.py` (`BANCO.md`: un fondo diverso dallo SPY, la quota che cambia con il segnale, il passo «notte»):
su dati finti piccoli i numeri calcolati a mano, il verso della scheda e nessuno sguardo dopo la decisione; i due caricatori nuovi senza
rete; poi ogni idea registrata gira con --finta."""
from __future__ import annotations

import math
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.dati import aste_tesoro, proshares
from stock.prove import banco
from stock.prove import banco_lotto4 as l4
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import simula_conto

RADICE = Path(__file__).resolve().parents[2]
NY = banco.NY


# --- attrezzi ---------------------------------------------------------------------------------------------------------------------
def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


def serie(giorni, valori) -> pd.Series:
    return pd.Series(np.asarray(valori, dtype=float), index=pd.Index(list(giorni), dtype=object))


def barre_di(chiusure: pd.Series, aperture: pd.Series | None = None) -> pd.DataFrame:
    """Barre al giorno finte con l'indice di tempo di Alpaca (le 5 di mattina UTC)."""
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in chiusure.index]).tz_localize("UTC")
    ap = (aperture if aperture is not None else chiusure).to_numpy(float)
    ch = chiusure.to_numpy(float)
    return pd.DataFrame({"open": ap, "high": np.maximum(ap, ch) * 1.01, "low": np.minimum(ap, ch) * 0.99, "close": ch,
                         "dividendo": 0.0, "frazionamento": 1.0}, index=t)


def dati(cal, chiusure: dict[str, pd.Series], extra: dict | None = None) -> banco.Dati:
    return banco.Dati(cal, {s: barre_di(x) for s, x in chiusure.items()}, chiusure, extra or {}, None)


def p_di(codice: str, **altro) -> dict:
    return {**dict(banco.SEGNALI[codice].parametri), **altro}


# --- la registrazione -------------------------------------------------------------------------------------------------------------
ATTESE = {"I9": (banco.NOTTE, "SPY", 0.98), "I119": ("giorno", "SVXY", banco.VARIABILE), "I105": ("mese", "IWM", 0.98),
          "I48": ("giorno", "SHY", 0.98), "I104": ("giorno", "SPY", 0.98)}


def test_le_idee_registrate_con_la_forma_il_fondo_e_la_scheda():
    assert set(l4.REGISTRATE) == set(ATTESE) and not l4.NON_REGISTRATE
    for codice, (passo, fondo, quota) in ATTESE.items():
        idea = banco.SEGNALI[codice]
        p = idea.parametri
        assert idea.forma == "B" and p["passo"] == passo and p.get("fondo", "SPY") == fondo and p.get("quota", 0.98) == quota
        assert p["famiglia"] and (RADICE / "stock" / "prove" / p["scheda"]).exists() and idea.carica is not None
        banco.verifica_parametri("B", p)
        assert l4.ambiguita_di(codice), codice
    i9 = banco.SEGNALI["I9"].parametri
    assert dict(i9["costi"]) == {"mezzo_scarto": 0.0, "slittamento": 2e-4} and i9["prezzi"] == "ufficiali_SPY"
    with pytest.raises(TypeError):
        i9["costi"]["slittamento"] = 0.0                                  # i costi della scheda non si cambiano dopo
    assert banco.SEGNALI["I105"].parametri["al_rialzo"] == ("QLD", "SSO", "DDM")
    assert banco.SEGNALI["I105"].parametri["al_ribasso"] == ("QID", "SDS", "DXD")
    assert banco.SEGNALI["I104"].parametri["fattore"] == 0.3 and banco.SEGNALI["I104"].parametri["soglia_vix"] == 3.0
    assert banco.SEGNALI["I48"].parametri["sedute"] == 10 and banco.SEGNALI["I119"].parametri["soglia_esposizione"] == 0.02
    assert not l4.ambiguita_di("I117")                                     # le ambiguità «tutte» del lotto 4 non valgono per gli altri
    assert set(banco.carica_lotti()) >= set(ATTESE)


# --- gli allargamenti della forma B nel banco -------------------------------------------------------------------------------------
def test_i_parametri_della_forma_b_allargata():
    mie: dict = {}
    f = banco.finto_sopra_la_media
    assert banco.registra("I801", "B", f, {"fondo": "IWM"}, segnali=mie).parametri["fondo"] == "IWM"
    assert banco.registra("I802", "B", f, {"quota": banco.VARIABILE, "soglia": 0.03}, segnali=mie).parametri["soglia"] == 0.03
    n = banco.registra("I803", "B", f, {"passo": banco.NOTTE, "costi": {"slittamento": 1e-4}, "prezzi": "x"}, segnali=mie)
    assert n.parametri["passo"] == "notte" and dict(n.parametri["costi"]) == {"slittamento": 1e-4}
    sbagliate = [
        {"fondo": ""}, {"fondo": 3}, {"quota": 0.99}, {"quota": 0}, {"quota": "metà"}, {"quota": True},
        {"soglia": 0.02},                                                   # la soglia solo con la quota variabile
        {"quota": banco.VARIABILE, "soglia": -0.01},
        {"costi": {"slittamento": 1e-4}},                                   # i costi d'asta solo con il passo notte
        {"prezzi": "x"},
        {"passo": banco.NOTTE, "costi": {"commissione": 1.0}},
        {"passo": banco.NOTTE, "costi": {"slittamento": -1e-4}},
        {"passo": banco.NOTTE, "costi": {}},
        {"passo": banco.NOTTE, "prezzi": ""},
        {"passo": "anno"},
    ]
    for i, p in enumerate(sbagliate):
        with pytest.raises(ValueError):
            banco.registra(f"I81{i}", "B", f, p, segnali=mie)
    with pytest.raises(ValueError):
        banco.registra("I830", "C", f, {"verso": 1, "giorni": 2, "passo": banco.NOTTE}, segnali=mie)   # la notte è solo della forma B
    cal = feriali("2016-01-04", "2016-01-15")
    assert banco.giorni_della_decisione(cal, banco.NOTTE) == banco.giorni_della_decisione(cal, "giorno")


def test_la_quota_voluta_dal_segnale():
    v, q = banco.VARIABILE, banco.quota_voluta
    assert q(True, 0.98, 0.0) == (0.98, 0.0, False) and q(False, 0.98, 0.0) == (0.0, 0.0, False)
    assert q(None, 0.98, 0.0)[0] is None and q(float("nan"), 0.98, 0.0)[0] is None
    assert q(0.25, v, 0.01) == (0.25, 0.01, False)
    assert q(banco.Quota(0.4, 0.04), v, 0.01) == (0.4, 0.04, False)          # la soglia del giorno dal segnale
    assert q(banco.Quota(0.4), v, 0.01) == (0.4, 0.01, False)                # senza: quella della scheda
    assert q(1.3, v, 0.0) == (0.98, 0.0, True)                               # oltre il 98%: ridotta e contata
    assert q(None, v, 0.0)[0] is None and q("x", v, 0.0)[0] is None and q(float("inf"), v, 0.0)[0] is None
    assert q(True, v, 0.0)[0] is None                                        # un vero/falso non è una quota
    with pytest.raises(ValueError):
        q(-0.1, v, 0.0)


def test_la_quota_variabile_ordini_solo_oltre_la_soglia():
    cal = feriali("2020-03-02", "2020-03-13")
    ch = serie(cal, [50.0] * len(cal))
    quote = {cal[0]: 0.2, cal[1]: 0.22, cal[2]: 0.25, cal[3]: 0.25, cal[4]: 0.0, cal[5]: 0.0, cal[6]: 0.1}
    soglie = dict.fromkeys(quote, 0.02)
    r = simula_conto({"SVXY": barre_di(ch), "SPY": barre_di(serie(cal, [300.0] * len(cal)))},
                     banco.strategia_quota(quote, soglie, "SVXY"), Costi())
    e = r.esecuzioni
    # 0,2 del conto a 50 dollari: 400 azioni; 0,22 non supera la soglia di 2 punti (uguale); 0,25 sì: 500 − 400; 0: tutto venduto; 0,1
    assert list(zip(e["giorno"], e["simbolo"], e["quantita"])) == [(cal[1], "SVXY", 400), (cal[3], "SVXY", 100), (cal[5], "SVXY", -500),
                                                                     (cal[7], "SVXY", 200)]


def test_la_forma_b_con_un_fondo_diverso_dallo_spy():
    cal = feriali("2020-03-02", "2020-03-31")
    ch = serie(cal, np.linspace(100, 110, len(cal)))
    stati = {cal[2]: True, cal[5]: False}
    r = simula_conto({"IWM": barre_di(ch), "SPY": barre_di(ch * 3)}, banco.strategia_dentro_fuori(stati, "IWM"), Costi())
    e = r.esecuzioni
    assert list(e["simbolo"]) == ["IWM", "IWM"] and list(e["giorno"]) == [cal[3], cal[6]]
    assert e["quantita"].iloc[0] == int(0.98 * 100_000 / ch[cal[2]]) and e["quantita"].iloc[1] == -e["quantita"].iloc[0]


def test_il_passo_notte_a_mano():
    cal = feriali("2020-03-02", "2020-03-06")                         # lunedì-venerdì
    t = pd.DatetimeIndex([pd.Timestamp(d) for d in cal]).tz_localize(NY)   # l'indice di Yahoo
    pr = pd.DataFrame({"open": [99.0, 101.0, 98.0, np.nan, 103.0], "close": [100.0, 99.0, 97.0, 102.0, 104.0],
                       "dividendo": [0.0, 0.0, 0.5, 0.0, 0.0]}, index=t)
    c = Costi(per_azione=0.005, minima=1.0, massima_percentuale=0.01, slittamento=2e-4)
    quote = {cal[0]: 0.98, cal[1]: 0.98, cal[2]: 0.98, cal[3]: 0.98}     # l'ultimo giorno non si compra
    r = banco.simula_notte(pr, "SPY", quote, c, cal, 100_000.0)

    def comm(n, prezzo):
        return min(max(1.0, 0.005 * n), 0.01 * n * prezzo)
    # lunedì: all'asta di chiusura 980 azioni a 100 × 1,0002
    n0 = int(0.98 * 100_000 / 100)
    cassa = 100_000 - n0 * 100 * 1.0002 - comm(n0, 100 * 1.0002)
    v0 = cassa + n0 * 100
    # martedì: vendute all'apertura a 101 × 0,9998, ricomprate alla chiusura a 99 × 1,0002
    cassa += n0 * 101 * 0.9998 - comm(n0, 101 * 0.9998)
    n1 = int(0.98 * cassa / 99)
    cassa -= n1 * 99 * 1.0002 + comm(n1, 99 * 1.0002)
    v1 = cassa + n1 * 99
    # mercoledì: il dividendo di 0,50 a chi ha tenuto la notte, poi la vendita a 98; ricomprate a 97
    cassa += n1 * 0.5 + n1 * 98 * 0.9998 - comm(n1, 98 * 0.9998)
    n2 = int(0.98 * cassa / 97)
    cassa -= n2 * 97 * 1.0002 + comm(n2, 97 * 1.0002)
    v2 = cassa + n2 * 97
    # giovedì senza l'apertura: la vendita aspetta, niente acquisto; venerdì venduto all'apertura, niente acquisto (l'ultimo giorno)
    v3 = cassa + n2 * 102
    cassa += n2 * 103 * 0.9998 - comm(n2, 103 * 0.9998)
    assert list(r.valore) == pytest.approx([v0, v1, v2, v3, cassa])
    e = r.esecuzioni
    assert list(e["quantita"]) == [n0, -n0, n1, -n1, n2, -n2]
    assert list(e["giorno"]) == [cal[0], cal[1], cal[1], cal[2], cal[2], cal[4]]
    assert list(e["tipo"]) == ["asta di chiusura", "asta di apertura"] * 3
    assert e["prezzo"].iloc[0] == pytest.approx(100.02) and e["prezzo"].iloc[1] == pytest.approx(101 * 0.9998)
    assert r.dividendi == pytest.approx(n1 * 0.5) and r.uscite_rimandate == 1 and r.notti["ancora in mano"] == 1
    assert r.notti["tenute"] == 3 and r.fine == {"giorno": cal[4], "azioni": {}, "prezzi": {"SPY": 104.0}}
    assert r.cassa[cal[0]] == pytest.approx((v0 - n0 * 100) / v0) and r.cassa[cal[4]] == pytest.approx(1.0)
    assert r.commissioni == pytest.approx(sum(e["commissione"]))
    # senza la chiusura di un giorno quella notte non si compra
    pr2 = pr.copy()
    pr2.iloc[1, pr2.columns.get_loc("close")] = np.nan
    r2 = banco.simula_notte(pr2, "SPY", quote, c, cal, 100_000.0)
    assert r2.senza_barra == 1 and cal[1] not in set(r2.esecuzioni.loc[r2.esecuzioni["tipo"] == "asta di chiusura", "giorno"])


def test_il_passo_notte_legge_il_segnale_della_chiusura_prima():
    cal = feriali("2015-12-28", "2016-01-15", senza=[date(2016, 1, 1)])
    letti = []

    def segnale(vista, giorno, p):
        letti.append((giorno, vista.giorno, vista.giorni[-1]))
        return giorno != date(2016, 1, 6)
    mie: dict = {}
    idea = banco.registra("I840", "B", segnale, {"passo": banco.NOTTE}, segnali=mie)
    d = dati(cal, {"SPY": serie(cal, np.linspace(200, 210, len(cal)))})
    dec = banco.giorni_della_decisione(cal, banco.NOTTE)
    piano = banco.piano_b(idea, d, dec)
    assert dec[0] == (date(2016, 1, 4), date(2016, 1, 5))
    assert letti[0] == (date(2015, 12, 31), date(2015, 12, 31), date(2015, 12, 31))   # la notte del 4 gennaio: il segnale del 31 dicembre
    assert all(g == v == u for g, v, u in letti)
    assert piano["quote"][date(2016, 1, 7)] == 0.0 and piano["quote"][date(2016, 1, 6)] == 0.98   # spento il 6: la notte del 7 fuori


def test_i_prezzi_per_giorno_da_alpaca_da_yahoo_e_da_date():
    g = feriali("2020-01-06", "2020-01-08")
    a = barre_di(serie(g, [1.0, 2.0, 3.0]))
    y = pd.DataFrame({"open": [1.0, 2.0, 3.0], "close": [1.5, 2.5, 3.5]}, index=pd.DatetimeIndex([pd.Timestamp(d) for d in g]).tz_localize(NY))
    for df in (a, y, y.set_axis(pd.Index(g, dtype=object))):
        out = banco.prezzi_per_giorno(df)
        assert list(out.index) == g and set(out.columns) == {"open", "close", "dividendo", "frazionamento"}
    assert list(banco.prezzi_per_giorno(y)["dividendo"]) == [0.0] * 3 and list(banco.prezzi_per_giorno(y)["frazionamento"]) == [1.0] * 3


def test_le_ambiguita_della_forma_b_secondo_i_parametri():
    base = banco.ambiguita_di("B")
    assert base == banco.ambiguita_di("B", {"passo": "giorno", "giorni": 50})        # la forma B di prima: le stesse
    assert not any("allargamento" in x for x in base)
    assert len(banco.ambiguita_di("B", {"passo": "giorno", "fondo": "IWM"})) == len(base) + 1
    tutte = banco.ambiguita_di("B", {"passo": banco.NOTTE, "fondo": "SVXY", "quota": banco.VARIABILE})
    assert len(tutte) == len(base) + 3 and any("«notte»" in x for x in tutte)
    assert banco.nome_della_forma("B", {"passo": "giorno"}) == "lo SPY dentro o fuori"
    assert "IWM" in banco.nome_della_forma("B", {"fondo": "IWM", "passo": "mese"})


def test_una_forma_b_allargata_gira_su_dati_finti():
    """Un segnale finto con il fondo, la quota variabile e la notte insieme: gira tutto il banco, con le righe degli allargamenti."""
    def quota_finta(vista, giorno, p):
        x = vista.chiusura("SPY")
        if len(x) < 20:
            return None
        return banco.Quota(0.5 if x.iloc[-1] > x.iloc[-20:].mean() else 0.25, 0.05)
    banco.registra("FINTA_B_NOTTE", "B", quota_finta, {"passo": banco.NOTTE, "fondo": "SVXY", "quota": banco.VARIABILE,
                                                       "costi": {"mezzo_scarto": 0.0, "slittamento": 2e-4},
                                                       "famiglia": "finta (solo prove locali)"})
    out = banco.esegui("FINTA_B_NOTTE", finta=True)
    c = out["c"]
    r = c["out"]["costi"]
    assert set(r.esecuzioni["simbolo"]) == {"SVXY"} and r.notti["tenute"] > 1000
    assert set(r.esecuzioni["tipo"]) == {"asta di chiusura", "asta di apertura"}
    assert c["base"]["SVXY"].mezzo_scarto == 0.0 and c["base"]["SVXY"].slittamento == 2e-4
    assert c["notte"]["mercato"]["costi"].mezzo_scarto == pytest.approx(5e-4)             # accanto: i costi di un ordine a mercato
    testo = "\n".join(out["testo"])
    for parte in ("Il passo «notte»", "La quota che cambia con il segnale", "Un fondo diverso dallo SPY", "La notte e la seduta di SVXY",
                  "Con i costi di un ordine a mercato del banco", "Le notti", "solo di notte"):
        assert parte in testo, parte


# --- I9: lo SPY solo di notte -----------------------------------------------------------------------------------------------------
def test_i9_sempre_acceso_e_i_prezzi_ufficiali_finti():
    assert l4.sempre_acceso(None, date(2016, 1, 4), {}) is True
    u = l4.carica_ufficiali(finta=True)["ufficiali_SPY"]
    giorni = banco.prezzi_per_giorno(u).index
    assert max(giorni) == date(2024, 12, 31) and min(giorni) == date(2015, 11, 2)      # il 2025 finto tolto appena letto
    assert (u["dividendo"] > 0).sum() > 30 and {"open", "close"} <= set(u.columns)


# --- I119: vendere la paura -------------------------------------------------------------------------------------------------------
def test_i119_erv_evrp_e_la_quota_a_mano():
    cal = feriali("2016-01-04", "2016-01-29")
    spy = serie(cal, 100 * np.cumprod([1.01 if i % 2 else 0.995 for i in range(len(cal))]))
    d = cal[12]
    ch = spy.reindex(cal[2:13]).to_numpy()
    r = ch[1:] / ch[:-1] - 1
    erv = math.sqrt(sum((x - r.mean()) ** 2 for x in r) / 9) * math.sqrt(252) * 100     # n − 1 = 9
    assert l4.volatilita_attesa(dati(cal, {"SPY": spy}).vista(d), d) == pytest.approx(erv)

    def con(vix, tre, giorno=d, cal_=cal, spy_=spy):
        extra = {"vix": serie([giorno], [vix]), "vix3m": serie([giorno], [tre])}
        return l4.vendere_la_paura(dati(cal_, {"SPY": spy_}, extra).vista(giorno), giorno, p_di("I119"))
    alto = erv + 5
    assert con(alto, alto + 1) == banco.Quota(alto / 100, 0.02)                         # eVRP > 0, curva normale: E = VIX
    basso = erv - 1
    assert con(basso, basso + 1) == banco.Quota(0.5 * basso / 100, 0.02)                # eVRP ≤ 0, curva normale: metà
    assert con(alto, alto) == banco.Quota(0.0, 0.02) and con(alto, alto - 1) == banco.Quota(0.0, 0.02)   # curva non normale: zero
    assert con(erv, erv + 1).quota == pytest.approx(0.5 * erv / 100)                     # eVRP = 0 va con «≤ 0»
    # la leva: 1 fino al 27 febbraio 2018, 0,5 dal 28: la quota di SVXY raddoppia e la soglia dei 2 punti di esposizione diventa 4
    cal18 = feriali("2018-02-01", "2018-03-02")
    spy18 = serie(cal18, 100 * np.cumprod([1.01 if i % 2 else 0.995 for i in range(len(cal18))]))
    q27 = con(30.0, 31.0, date(2018, 2, 27), cal18, spy18)
    q28 = con(30.0, 31.0, date(2018, 2, 28), cal18, spy18)
    assert q28.quota == pytest.approx(2 * q27.quota) and (q27.soglia, q28.soglia) == (0.02, 0.04)
    assert (l4.leva_svxy(date(2018, 2, 27)), l4.leva_svxy(date(2018, 2, 28))) == (1.0, 0.5)


def test_i119_senza_il_vix_del_giorno_o_le_chiusure_e_niente_dopo():
    cal = feriali("2016-01-04", "2016-02-12")
    spy = serie(cal, np.linspace(200, 190, len(cal)))
    d = cal[15]
    vix = serie(cal, np.linspace(15, 30, len(cal)))
    tre = serie(cal, np.linspace(17, 31, len(cal)))
    p = p_di("I119")
    q = l4.vendere_la_paura(dati(cal, {"SPY": spy}, {"vix": vix, "vix3m": tre}).vista(d), d, p)
    # i dati dopo la decisione cambiati: niente cambia
    dopo = [g > d for g in cal]
    spy2, vix2, tre2 = spy.where(~np.array(dopo), 999.0), vix.where(~np.array(dopo), 80.0), tre.where(~np.array(dopo), 5.0)
    assert l4.vendere_la_paura(dati(cal, {"SPY": spy2}, {"vix": vix2, "vix3m": tre2}).vista(d), d, p) == q
    # senza il VIX a tre mesi del giorno: senza il segnale (non quello del giorno prima)
    assert l4.vendere_la_paura(dati(cal, {"SPY": spy}, {"vix": vix, "vix3m": tre.drop(d)}).vista(d), d, p) is None
    # una chiusura dello SPY che manca negli 11 giorni: senza il segnale
    assert l4.vendere_la_paura(dati(cal, {"SPY": spy.drop(cal[10])}, {"vix": vix, "vix3m": tre}).vista(d), d, p) is None
    assert d in l4.CONTATI["I119"]["senza_vix"] and d in l4.CONTATI["I119"]["senza_chiusure"]


# --- I105: il sentimento della speculazione ----------------------------------------------------------------------------------------
def tabella_proshares(mesi: list[tuple[int, int]], valore) -> pd.DataFrame:
    """Le quote dei sei fondi, costanti dentro il mese: `valore(fondo, k)` con k il numero del mese."""
    righe = {}
    for k, (y, m) in enumerate(mesi):
        for g in pd.bdate_range(date(y, m, 1), pd.Timestamp(date(y, m, 1)) + pd.offsets.MonthEnd(0)):
            righe[g.date()] = {s: valore(s, k) for s in (*l4.AL_RIALZO, *l4.AL_RIBASSO)}
    return pd.DataFrame.from_dict(righe, orient="index").set_axis(pd.Index(list(righe), dtype=object))


def test_i105_ssi_a_mano_la_mediana_e_il_verso():
    mesi = [l4.mese_prima((2016, 1), n) for n in range(14, -1, -1)]          # dal novembre 2014 al gennaio 2016
    crescita = {"QLD": 0.02, "SSO": 0.01, "DDM": 0.0, "QID": 0.01, "SDS": -0.01, "DXD": 0.0}

    def valore(s, k):
        extra = 0.05 if (s == "SSO" and k == len(mesi) - 1) else 0.0           # nell'ultimo mese SSO cresce del 5% in più
        return 1000 * (1 + crescita[s]) ** k * (1 + extra)
    tab = tabella_proshares(mesi, valore)
    ssi, senza = l4.ssi_dei_mesi(tab, l4.AL_RIALZO, l4.AL_RIBASSO)
    # SSI di un mese normale: 0,02 + 0,01 + 0 − 0,01 − (−0,01) − 0 = 0,03
    assert ssi[(2015, 6)] == pytest.approx(0.03) and senza == {(2014, 11)}
    ultimo = (1.01 * 1.05 - 1) + 0.02 + 0.0 - 0.01 + 0.01 - 0.0
    assert ssi[(2016, 1)] == pytest.approx(ultimo)
    cal = feriali("2015-11-02", "2016-01-29")
    d = date(2016, 1, 29)
    p = p_di("I105")
    vista = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"quote_proshares": tab}).vista(d)
    # SSI alto (più domanda per i fondi al rialzo) sopra la mediana (0,03 nei 13 mesi prima, più di 12): fuori
    assert l4.sentimento_della_speculazione(vista, d, p) is False
    tab2 = tabella_proshares(mesi, lambda s, k: 1000 * (1 + crescita[s]) ** k * (0.9 if (s == "QLD" and k == len(mesi) - 1) else 1.0))
    vista2 = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"quote_proshares": tab2}).vista(d)
    assert l4.sentimento_della_speculazione(vista2, d, p) is True                  # SSI basso: dentro
    # meno di 12 mesi di SSI prima: senza il segnale
    corta = tab[[g >= date(2015, 3, 1) for g in tab.index]]
    vista3 = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"quote_proshares": corta}).vista(d)
    assert l4.sentimento_della_speculazione(vista3, d, p) is None


def test_i105_un_fondo_senza_la_riga_di_fine_mese_e_niente_dopo():
    mesi = [l4.mese_prima((2016, 1), n) for n in range(20, -1, -1)]
    tab = tabella_proshares(mesi, lambda s, k: 1000 + 10 * k + (5 * k * k if s == "QLD" else 0))
    tab.loc[date(2015, 12, 31), "QID"] = np.nan                                     # a QID manca l'ultima riga di dicembre
    ssi, senza = l4.ssi_dei_mesi(tab, l4.AL_RIALZO, l4.AL_RIBASSO)
    assert (2015, 12) in senza and (2016, 1) in senza and (2015, 11) in ssi
    cal = feriali("2015-11-02", "2016-02-29")
    d = date(2016, 1, 29)
    p = p_di("I105")
    tab_tutta = tabella_proshares([*mesi, (2016, 2)], lambda s, k: 1000 + 10 * k)
    tab_tutta.loc[date(2015, 12, 31), "QID"] = np.nan
    v = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"quote_proshares": tab_tutta}).vista(d)
    assert l4.sentimento_della_speculazione(v, d, p) is None                       # SSI di gennaio non c'è (dicembre senza QID)
    # i dati di febbraio (dopo la decisione) cambiati: niente cambia per la decisione di fine dicembre... e di novembre
    d2 = date(2015, 11, 30)
    t2 = tab_tutta.copy()
    t2.loc[[g > d2 for g in t2.index]] = 1.0
    a = l4.sentimento_della_speculazione(dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"quote_proshares": tab_tutta}).vista(d2), d2, p)
    b = l4.sentimento_della_speculazione(dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"quote_proshares": t2}).vista(d2), d2, p)
    assert a == b and a is not None


# --- I48: dopo le aste ------------------------------------------------------------------------------------------------------------
def test_i48_le_aste_della_scheda_e_le_dieci_sedute_a_mano():
    d = pd.DataFrame([
        {"auction_date": date(2016, 1, 26), "floating_rate": "No", "inflation_index_security": "No", "reopening": "No", "cusip": "A"},
        {"auction_date": date(2016, 1, 27), "floating_rate": "Yes", "inflation_index_security": "No", "reopening": "No", "cusip": "F"},
        {"auction_date": date(2016, 2, 15), "floating_rate": "No", "inflation_index_security": "No", "reopening": "Yes", "cusip": "B"},
        {"auction_date": date(2016, 2, 15), "floating_rate": "No", "inflation_index_security": "No", "reopening": "No", "cusip": "C"},
        {"auction_date": date(2025, 1, 28), "floating_rate": "No", "inflation_index_security": "No", "reopening": "No", "cusip": "Z"},
    ])
    aste = l4.aste_della_scheda(d)
    assert list(aste["asta"]) == [date(2016, 1, 26), date(2016, 2, 15)]           # fuori il tasso variabile e il 2025; una per data
    assert aste.index[0] == pd.Timestamp(2016, 1, 26, 13)
    assert ("2016-01-27", "F") in {(str(a), b) for a, b in l4.CONTATI["I48"]["a_tasso_variabile"]}
    assert date(2016, 2, 15) in l4.CONTATI["I48"]["doppie"]
    cal = feriali("2016-01-04", "2016-03-31", senza=[date(2016, 2, 15)])          # il 15 febbraio la borsa è chiusa
    v = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"aste": aste})
    p = p_di("I48")
    accesi = [g for g in cal if l4.dopo_l_asta(v.vista(g), g, p)]
    i0 = cal.index(date(2016, 1, 26))
    j0 = cal.index(date(2016, 2, 16))                                               # l'asta del 15: g0 il primo giorno di borsa dopo
    assert accesi == cal[i0:i0 + 10] + cal[j0:j0 + 10]
    assert date(2016, 2, 15) in l4.CONTATI["I48"]["asta_non_di_borsa"]
    # un'asta nuova dentro le 10 sedute fa ripartire il conto
    vicine = pd.DataFrame({"asta": [date(2016, 1, 26), date(2016, 2, 2)]},
                          index=pd.DatetimeIndex([datetime(2016, 1, 26, 13), datetime(2016, 2, 2, 13)]))
    v2 = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"aste": vicine})
    accesi2 = [g for g in cal if l4.dopo_l_asta(v2.vista(g), g, p)]
    k = cal.index(date(2016, 2, 2))
    assert accesi2 == cal[i0:k + 10]


def test_i48_un_asta_si_vede_dal_suo_giorno_non_prima():
    cal = feriali("2016-01-04", "2016-02-29")
    aste = pd.DataFrame({"asta": [date(2016, 1, 26)]}, index=pd.DatetimeIndex([datetime(2016, 1, 26, 13)]))
    v = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"aste": aste})
    assert l4.dopo_l_asta(v.vista(date(2016, 1, 25)), date(2016, 1, 25), p_di("I48")) is False
    assert l4.dopo_l_asta(v.vista(date(2016, 1, 26)), date(2016, 1, 26), p_di("I48")) is True


# --- I104: il salto della paura ---------------------------------------------------------------------------------------------------
def test_i104_la_media_esponenziale_a_mano():
    assert l4.media_della_paura(np.array([20.0, 20.0, 20.0])) == pytest.approx(0.7 * (20 + 0.3 * 20 + 0.09 * 20))
    x = np.array([18.0, 25.0, 16.0, 30.0, 21.0])
    mu = 0.0
    for v in x:                                                                     # la stessa media, giorno per giorno
        mu = 0.7 * v + 0.3 * mu
    assert l4.media_della_paura(x) == pytest.approx(mu)
    cal = feriali("2016-01-04", "2016-01-15")
    p = p_di("I104")
    mu3 = 0.7 * (20 + 0.3 * 20 + 0.09 * 20)                                         # 19,46

    def segnale(oggi):
        vix = serie(cal[:4], [20.0, 20.0, 20.0, oggi])
        return l4.salto_della_paura(dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"vix": vix}).vista(cal[3]), cal[3], p)
    assert segnale(mu3 + 3.01) is True and segnale(mu3 + 2.99) is False


def test_i104_due_salti_di_fila_si_resta_dentro_e_niente_dopo():
    cal = feriali("2016-01-04", "2016-02-12")
    storia = feriali("2015-11-02", "2016-02-12")                                    # il VIX ha la sua storia prima delle decisioni
    v = [15.0] * len(storia)
    for g, x in ((cal[10], 22.0), (cal[11], 27.0), (cal[12], 26.0)):               # due salti di fila, poi il VIX resta alto
        v[storia.index(g)] = x
    vix = serie(storia, v)
    d = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"vix": vix})
    mie: dict = {}
    idea = banco.registra("I850", "B", l4.salto_della_paura, p_di("I104"), segnali=mie)
    piano = banco.piano_b(idea, d, banco.giorni_della_decisione(cal, "giorno", dal=cal[0]))
    accesi = [g for g, s in piano["stati"].items() if s]
    assert accesi == [cal[10], cal[11]]                                             # 26 − μ(27, 22, 15...) è sotto 3: spento
    # i dati dopo la decisione cambiati: niente cambia
    vix2 = vix.copy()
    vix2.loc[[g > cal[10] for g in vix2.index]] = 80.0
    d2 = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"vix": vix2})
    assert l4.salto_della_paura(d2.vista(cal[10]), cal[10], p_di("I104")) is True
    # senza il VIX del giorno: senza il segnale (non quello del giorno prima)
    d3 = dati(cal, {"SPY": serie(cal, np.ones(len(cal)))}, {"vix": vix.drop(cal[10])})
    assert l4.salto_della_paura(d3.vista(cal[10]), cal[10], p_di("I104")) is None


# --- i due caricatori nuovi, senza rete -------------------------------------------------------------------------------------------
def test_proshares_legge_il_file_e_toglie_il_2025_appena_letto():
    testo = ("Date,ProShares Name,Ticker,NAV,Prior NAV,NAV Change (%),NAV Change ($),Shares Outstanding (000),Assets Under Management\n"
             "01/02/2025,ProShares Ultra S&P500,SSO,90.1,89.0,1.2,1.1,\"1,200.5\",1\n"
             "12/31/2024,ProShares Ultra S&P500,SSO,89.0,90.0,-1.1,-1.0,\"1,150.0\",1\n"
             "12/30/2024,ProShares Ultra S&P500,SSO,90.0,91.0,-1.1,-1.0,1100,1\n")
    x = proshares.leggi(testo, "SSO")
    assert list(x.index) == [date(2024, 12, 30), date(2024, 12, 31)] and list(x) == [1100.0, 1150.0]
    with pytest.raises(ValueError, match="intestazione"):
        proshares.leggi("Data,Quote\n12/31/2024,1\n", "SSO")
    with pytest.raises(ValueError, match="date illeggibili"):
        proshares.leggi(testo.replace("12/30/2024", "2024-12-30"), "SSO")


def test_proshares_la_cache_fuori_dal_repository(tmp_path, monkeypatch):
    testo = "Date,Shares Outstanding (000)\n01/03/2025,9\n12/31/2024,7\n12/30/2024,5\n"
    monkeypatch.setattr(proshares, "scarica", lambda s: testo)
    x = proshares.quote_in_circolazione("SSO", cartella=tmp_path)
    assert list(x) == [5.0, 7.0] and (tmp_path / "proshares" / "SSO.csv.gz").exists()
    monkeypatch.setattr(proshares, "scarica", lambda s: pytest.fail("dalla cache, niente rete"))
    assert list(proshares.quote_in_circolazione("SSO", cartella=tmp_path)) == [5.0, 7.0]
    with pytest.raises(Exception):
        proshares.quote_in_circolazione("SSO", cartella=RADICE / "stock")         # mai una cache dentro il repository


def test_aste_tesoro_le_pagine_e_niente_dopo_il_2024(monkeypatch, tmp_path):
    chiesti = []

    class Risposta:
        status_code = 200

        def __init__(self, js):
            self._js = js

        def json(self):
            return self._js

    def finto_get(url, params=None, timeout=None):
        chiesti.append(dict(params))
        n = params["page[number]"]
        riga = {"auction_date": f"2016-0{n}-26", "announcemt_date": f"2016-0{n}-21", "issue_date": f"2016-0{n}-29",
                "security_type": "Note", "security_term": "2-Year", "floating_rate": "No", "inflation_index_security": "No",
                "reopening": "No", "cusip": f"X{n}"}
        return Risposta({"data": [riga], "meta": {"total-pages": 2}})
    monkeypatch.setattr(aste_tesoro.requests, "get", finto_get)
    d = aste_tesoro.aste(cartella=tmp_path)
    assert list(d["auction_date"]) == [date(2016, 1, 26), date(2016, 2, 26)] and len(chiesti) == 2
    assert "auction_date:lte:2024-12-31" in chiesti[0]["filter"] and "security_term:eq:2-Year" in chiesti[0]["filter"]
    assert "security_type:eq:Note" in chiesti[0]["filter"]
    monkeypatch.setattr(aste_tesoro.requests, "get", lambda *a, **k: pytest.fail("dalla cache, niente rete"))
    assert list(aste_tesoro.aste(cartella=tmp_path)["cusip"]) == ["X1", "X2"]
    with pytest.raises(ValueError, match="periodo chiuso"):
        aste_tesoro.scarica("Note", "2-Year", date(2015, 1, 1), date(2025, 1, 2))
    t = aste_tesoro.tabella([{"auction_date": "2025-01-28", "cusip": "Z"}, {"auction_date": "2024-12-23", "cusip": "Y"}])
    assert list(t["cusip"]) == ["Y"]


def test_i_dati_finti_dei_caricatori_senza_il_2025():
    for codice in l4.REGISTRATE:
        extra = banco.SEGNALI[codice].carica(finta=True, simboli=["SPY"])
        tagliati, tolte = banco.taglia_extra(extra)
        assert tolte == 0, codice                                                  # già tolto appena letto, nel caricatore
        for k, x in tagliati.items():
            assert len(x) > 0, (codice, k)


# --- ogni idea registrata gira con --finta -----------------------------------------------------------------------------------------
@pytest.mark.parametrize("codice", l4.REGISTRATE)
def test_ogni_idea_registrata_gira_con_la_prova_finta(codice):
    out = banco.esegui(codice, finta=True)
    c = out["c"]
    fondo = banco.SEGNALI[codice].parametri.get("fondo", "SPY")
    assert c["forma"] == "B" and c["decisioni"][-1][0] <= banco.FINO
    assert c["g"] is not None and c["g"]["costi"].index.max() == banco.FINO and len(out["testo"]) > 40
    assert set(c["out"]["costi"].esecuzioni["simbolo"]) == {fondo}
    testo = "\n".join(out["testo"])
    assert "## Esito" in testo and "nan" not in testo[testo.index("## L'esame da sola"):testo.index("## Da leggere accanto")]
    for t in l4.ambiguita_di(codice):
        assert t in out["testo"]
    if codice == "I105":
        assert c["decisioni"][0][0] == date(2016, 1, 29)
    else:
        assert c["decisioni"][0][0] == date(2016, 1, 4)


def test_il_programma_dalla_riga_di_comando_trova_le_idee_del_lotto_4():
    """Con `python -m` il banco gira come `__main__` (un'altra copia del modulo): la `Quota` della I119 deve valere lo stesso."""
    r = subprocess.run([sys.executable, "-m", "stock.prove.banco", "--idea", "I119", "--finta"], cwd=RADICE, capture_output=True,
                       text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    assert "PROVA LOCALE del banco (idea I119, forma B)" in r.stdout and "nessuna posizione" not in r.stdout
