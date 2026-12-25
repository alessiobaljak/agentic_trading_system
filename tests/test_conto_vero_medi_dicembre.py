"""I punti Medi rimasti aperti per l'accensione del conto vero, chiusi il 25 dicembre 2026: la copia dello stato che dà errore a ogni giro
(C371) e una sola risposta storta di Binance alla ripresa (C372), il ribilancio a metà dopo una ripresa dalla copia (C373), la fase nuova
di un prelievo che aspettava senza limite i redditi illeggibili (C312) e i testi sulla ripartenza dopo lo stop (C353)."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import json

import pytest

from bot.portafoglio import conto_vero as cv
from tests import test_conto_vero as T
from tests import test_conto_vero_f5 as F
from tests.test_demo_binance import _post

VUOTO = {"AUSDT": 0.0, "BUSDT": 0.0}


def _copia_cambiata(tmp_path, monkeypatch, cambia):
    """Il conto acceso con le posizioni di F5; la copia su Firebase cambiata da ``cambia``, il file perso e il bot ripartito."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    copia = dict(fb.vero.get_rtdb("/conto_vero/stato_copia"))
    stato = json.loads(copia["stato"])
    cambia(stato)
    fb.vero.set_rtdb("/conto_vero/stato_copia", dict(copia, stato=json.dumps(stato)))
    (tmp_path / "st.json").unlink()
    d2, fb2 = T._riavvio(tmp_path, monkeypatch, finto, fb, giorno=F.M1)
    F._f5(tmp_path, F.M1)
    return d2, fb2, finto


# ---- C371: la copia che dà errore ----
@pytest.mark.parametrize("nome,cambia", [
    ("manca letto_fino_ms", lambda s: s["redditi"].pop("letto_fino_ms")),
    ("inizio_ms non numerico", lambda s: s["redditi"].update(inizio_ms="ieri")),
    ("visti lista", lambda s: s["redditi"].update(visti=["a"])),
    ("non_contati con un testo", lambda s: s["redditi"].update(non_contati={"TRANSFER USDT": "cento"})),
    ("un campo che nessun controllo guarda", lambda s: s.update(prelievo=5)),
])
def test_c371_una_copia_storta_vale_il_fermo_e_le_chiusure_entro_tre_giri(tmp_path, monkeypatch, nome, cambia):
    """Prima: un errore a ogni giro prima del pulsante e dello stop, senza fine. Ora, al terzo giro di fila, il fermo dello stato perso."""
    d2, fb2, finto = _copia_cambiata(tmp_path, monkeypatch, cambia)
    t = F._giorno(F.M1 + 2, 10)
    for k in range(2):
        d2.tick(t + 61 * k)
        assert not d2.carica().get("fermo"), nome
    assert finto.posizioni != VUOTO
    d2.tick(t + 122)
    st = d2.carica()
    assert st["fermo"]["motivo"].startswith("stato del conto vero perso") and st.get("stato_perso"), nome
    assert finto.posizioni == VUOTO
    d2.tick(t + 183)
    assert d2.carica()["fermo"].get("vuoto") and "fermo" in fb2.get_rtdb("/conto_vero/allarmi/stato_perso")["testo"]


def test_c371_una_copia_buona_dopo_un_giro_non_e_piu_da_provare(tmp_path, monkeypatch):
    """Passato un giro intero, la copia vale come lo stato di sempre: un errore dopo non diventa il fermo dello stato perso."""
    d2, _, finto = _copia_cambiata(tmp_path, monkeypatch, lambda s: None)
    t = F._giorno(F.M1 + 2, 10)
    d2.tick(t)
    st = d2.carica()
    assert st["ripreso_dalla_copia"]["da"].startswith("dalla copia") and "da_provare" not in st["ripreso_dalla_copia"]
    st["prelievo"] = 5
    d2.salva(st)
    for k in range(1, 6):
        d2.tick(t + 61 * k)
    assert not d2.carica().get("fermo") and finto.posizioni != VUOTO


# ---- C372: una risposta storta di Binance alla ripresa ----
@pytest.mark.parametrize("storte,fermo", [(1, False), (2, False), (50, True)])
def test_c372_una_risposta_storta_non_chiude_tutto_ma_tre_giri_di_fila_si(tmp_path, monkeypatch, storte, fermo):
    """Il saldo senza ``totalMarginBalance`` nella lettura della ripresa. Prima bastava una risposta storta per chiudere tutto."""
    d2, _, finto = _copia_cambiata(tmp_path, monkeypatch, lambda s: None)
    vero, resta = finto.__class__.__call__, [storte]

    def chiamata(self, metodo, url, headers=None, timeout=None):
        r = vero(self, metodo, url, headers, timeout)
        if resta[0] and "/fapi/v2/account" in url:
            resta[0] -= 1
            r.dati = {k: v for k, v in r.dati.items() if k != "totalMarginBalance"}
        return r
    monkeypatch.setattr(finto.__class__, "__call__", chiamata)
    t = F._giorno(F.M1 + 2, 10)
    for k in range(3):
        d2.tick(t + 61 * k)
    assert bool(d2.carica().get("fermo")) is fermo


# ---- C373: il ribilancio a metà ----
def _a_meta(tmp_path, monkeypatch, cambia=None):
    """Il lunedì F5 decide, gli ordini limite sono sul libro (niente ancora eseguito), il file si perde e il bot riparte dalla copia."""
    from tests.test_demo_binance import _attese
    _attese(monkeypatch)
    finto = T._Vero()
    finto.equity, finto.posizioni_vive = "1000", True
    d, fb, finto = T._conto(tmp_path, monkeypatch, finto)
    F._f5(tmp_path, F.M0)
    d.tick(F._giorno(F.M0 + 2, 12))
    F._f5(tmp_path, F.M1)
    d.tick(F._giorno(F.M1))
    st = d.carica()
    assert st["ordini"]["lista"] and st["ultimo_giorno"] == F.M1
    if cambia:
        copia = dict(fb.vero.get_rtdb("/conto_vero/stato_copia"))
        stato = json.loads(copia["stato"])
        cambia(stato)
        fb.vero.set_rtdb("/conto_vero/stato_copia", dict(copia, stato=json.dumps(stato)))
    (tmp_path / "st.json").unlink()
    d2, fb2 = T._riavvio(tmp_path, monkeypatch, finto, fb, giorno=F.M1)
    F._f5(tmp_path, F.M1)
    return d2, fb2, finto, st["obiettivi"]


def test_c373_il_ribilancio_a_meta_si_finisce_dal_file_della_strategia(tmp_path, monkeypatch):
    """Sonda H8: prima gli ordini si annullavano e la gamba mancante restava fuori fino al lunedì dopo. Ora la decisione si rifà e dopo
    l'ora le due gambe ci sono; una volta sola."""
    d2, fb2, finto, obiettivi = _a_meta(tmp_path, monkeypatch)
    t = F._giorno(F.M1) + 600
    d2.tick(t)
    st = d2.carica()
    assert st["ripreso_dalla_copia"]["decisione_da_rifare"] == F.M1 and st["ultimo_giorno"] == F.M1
    assert "si rifà dal suo file" in fb2.get_rtdb("/conto_vero/allarmi/stato_perso")["testo"]
    d2.tick(t + 3700)
    for s in ("AUSDT", "BUSDT"):
        assert finto.posizioni[s] == pytest.approx(obiettivi[s], rel=0.01), s
    n = len(_post(finto))
    d2.tick(t + 7400)
    assert len(_post(finto)) == n


def test_c373_gli_obiettivi_della_copia_non_contano(tmp_path, monkeypatch):
    """C366 resta: con obiettivi enormi nella copia si va a quelli del file della strategia."""
    d2, _, finto, obiettivi = _a_meta(tmp_path, monkeypatch, lambda s: s.update(obiettivi={"AUSDT": 500.0, "BUSDT": -500.0}))
    t = F._giorno(F.M1) + 600
    d2.tick(t)
    d2.tick(t + 3700)
    for s in ("AUSDT", "BUSDT"):
        assert finto.posizioni[s] == pytest.approx(obiettivi[s], rel=0.01), s


def test_c373_a_meta_ma_con_una_settimana_finita_non_si_rifa(tmp_path, monkeypatch):
    """La macchina torna il lunedì dopo, con il file della strategia ancora vecchio: la decisione della settimana finita non si rifà."""
    d2, _, finto, _ = _a_meta(tmp_path, monkeypatch)
    n = len(_post(finto))
    d2.tick(F._giorno(F.M1 + 7) + 30)
    assert _post(finto)[n:] == []


# ---- C312: la fase nuova del prelievo con i redditi illeggibili ----
def _prelievo_senza_redditi(tmp_path, monkeypatch):
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    finto.redditi_rotti = True
    t = F._giorno(F.M1 + 3, 10)
    finto.equity = "600"
    for k in range(3):
        d.tick(t + 60 * k)
    assert d.carica()["fase_nuova"]["perche"] == "prelievo"
    F._f5(tmp_path, F.M2)
    return d, fb, finto


def test_c312_dopo_sei_ore_la_fase_parte_e_lo_stop_scende_con_il_saldo(tmp_path, monkeypatch):
    """Prelievo di 400 su 1.000 con i redditi che non si leggono più. Prima la fase non partiva mai; ora, dalla decisione, aspetta sei ore
    e poi riparte con 600, con il massimo dello stop sceso di quanto è sceso il saldo (niente stop subito dopo)."""
    d, fb, finto = _prelievo_senza_redditi(tmp_path, monkeypatch)
    n = len(_post(finto))
    for ore in (0, 1, 3, 5.9):
        d.tick(F._giorno(F.M2) + ore * 3600)
        assert _post(finto)[n:] == [], ore
    assert "al massimo 6 ore" in fb.get_rtdb("/conto_vero/allarmi/redditi")["testo"]
    d.tick(F._giorno(F.M2) + 6 * 3600 + 60)
    st = d.carica()
    assert st["conto_ridotto"]["capitale"] == 600.0 and st["ultimo_giorno"] == F.M2 and not st.get("fermo")
    assert st["massimo"] == pytest.approx(600.0) and st["capitale_iniziale"] == pytest.approx(600.0)
    d.tick(F._giorno(F.M2) + 6 * 3600 + 120)
    assert not d.carica().get("fermo")


def test_c312_redditi_tornati_prima_non_aspetta_piu(tmp_path, monkeypatch):
    d, _, finto = _prelievo_senza_redditi(tmp_path, monkeypatch)
    d.tick(F._giorno(F.M2))
    finto.redditi_rotti = False
    finto.entrate.append(F._riga_t("TRANSFER", -400.0, F._giorno(F.M1 + 3, 10) - 120))
    d.tick(F._giorno(F.M2) + 120)
    st = d.carica()
    assert st["conto_ridotto"]["capitale"] == 600.0 and "fase_nuova" not in st and st["ultimo_giorno"] == F.M2


# ---- C353: cosa succede dopo lo stop, scritto dove il proprietario approva ----
def test_c353_l_avvio_dice_che_dopo_lo_stop_riparte_da_solo(tmp_path, monkeypatch):
    d, _, _ = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    testo = d._ambiente(F._giorno(F.M1 + 2, 10))["dopo_lo_stop_sul_conto"]
    assert testo.startswith("riparte da solo dal giorno dopo") and "Tieni fermo" in testo
    monkeypatch.setattr(cv.ContoVeroG1, "RIPARTENZA_DA_SOLA", False)
    assert "resta fermo" in d._ambiente(F._giorno(F.M1 + 2, 10))["dopo_lo_stop_sul_conto"]
