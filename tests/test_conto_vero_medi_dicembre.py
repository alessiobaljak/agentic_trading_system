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


# ==== secondo gruppo del 25 dicembre: C449-C454 e «da 500 USDT in su» (reviews/reports/2026-12-25-conto-vero-medi.md) ====
# ---- C449: un blocco dentro l'ora del ribilancio ----
def _lunedi_con_ordini(tmp_path, monkeypatch, codice=None):
    """Il lunedì alle 00:06 gli ordini di F5 sono piazzati: quello di AUSDT si esegue, quello di BUSDT resta sul libro."""
    from tests.test_demo_binance import _attese
    _attese(monkeypatch)
    finto = T._Vero()
    finto.equity, finto.posizioni_vive = "1000", True
    d, fb, finto = T._conto(tmp_path, monkeypatch, finto, capitale=None, **({"codice": codice} if codice else {}))
    F._f5(tmp_path, F.M0)
    d.tick(F._giorno(F.M0 + 2, 12))
    F._f5(tmp_path, F.M1)
    d.tick(F._giorno(F.M1))
    assert d.carica()["ordini"]["lista"] and finto.posizioni["AUSDT"] > 0 and finto.posizioni["BUSDT"] == 0
    return d, fb, finto, d.carica()["obiettivi"]


def _come_voluto(finto, obiettivi):
    for s in ("AUSDT", "BUSDT"):
        assert finto.posizioni[s] == pytest.approx(obiettivi[s], rel=0.01), s


def test_c449_versione_non_approvata_nell_ora_il_ribilancio_si_finisce_dopo(tmp_path, monkeypatch):
    """Sonda K1: blocco dalle 00:10 alle 02:00 del lunedì. Prima la gamba di BUSDT mancava per una settimana."""
    codice = [None]
    d, _, finto, obiettivi = _lunedi_con_ordini(tmp_path, monkeypatch, codice=lambda: codice[0])
    t = F._giorno(F.M1)
    codice[0] = "nessuna versione approvata dal proprietario"
    d.tick(t + 300)
    d.tick(t + 3700)
    st = d.carica()
    assert "ordini" not in st and st["ultimo_giorno"] == F.M1 - 1 and finto.posizioni["BUSDT"] == 0      # bloccato: niente a mercato
    codice[0] = None
    d.tick(t + 7200)
    d.tick(t + 7200 + 3700)
    _come_voluto(finto, obiettivi)
    n = len(_post(finto))
    for g in range(F.M1 + 1, F.M2):                      # una volta sola in tutta la settimana
        d.tick(F._giorno(g))
    assert len(_post(finto)) == n and d.carica()["ultimo_giorno"] == F.M1


def test_c449_redditi_illeggibili_nell_ora_con_una_perdita_realizzata(tmp_path, monkeypatch):
    """Sonda K6: i redditi non si leggono fra le 00:05 e le 03:00 e il ribilancio realizza −3%: il saldo sembra un prelievo e il resto a
    mercato non parte. Quando i redditi tornano, il ribilancio si finisce senza chiudere niente."""
    d, _, finto, obiettivi = _lunedi_con_ordini(tmp_path, monkeypatch)
    t = F._giorno(F.M1)
    finto.redditi_rotti, finto.equity = True, "970"
    finto.entrate.append(F._riga_t("REALIZED_PNL", -30.0, t + 60))
    for k in range(3, 70):
        d.tick(t + 60 * k)
    st = d.carica()
    assert st["fase_nuova"]["perche"] == "prelievo" and "ordini" not in st and st["ultimo_giorno"] == F.M1 - 1
    finto.redditi_rotti = False
    d.tick(t + 3 * 3600)
    d.tick(t + 3 * 3600 + 60)
    d.tick(t + 4 * 3600 + 300)
    st = d.carica()
    assert "fase_nuova" not in st and st["conto_ridotto"]["capitale"] == 1000.0 and st["ultimo_giorno"] == F.M1
    assert finto.posizioni["AUSDT"] > 0 > finto.posizioni["BUSDT"]
    assert finto.posizioni["BUSDT"] == pytest.approx(obiettivi["BUSDT"], rel=0.05)


def test_c449_ordini_tutti_eseguiti_la_decisione_resta_fatta(tmp_path, monkeypatch):
    codice = [None]
    d, _, finto, _ = _lunedi_con_ordini(tmp_path, monkeypatch, codice=lambda: codice[0])
    for o in finto.ordini.values():
        o["eseguito"] = True
    codice[0] = "nessuna versione approvata dal proprietario"
    d.tick(F._giorno(F.M1) + 3700)
    assert d.carica()["ultimo_giorno"] == F.M1


# ---- C450: lo stop sceso senza leggere i movimenti si riconta ----
def _fase_alla_cieca(tmp_path, monkeypatch, movimenti, saldo):
    """Con i redditi illeggibili dal mercoledì il saldo scende da 1.000 a ``saldo`` per i ``movimenti`` (tipo, importo); il lunedì dopo, passate
    sei ore, la fase nuova parte misurando dal saldo."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    t = F._giorno(F.M1 + 2, 10)
    d.tick(t)
    finto.redditi_rotti, finto.equity = True, saldo
    finto.entrate += [F._riga_t(tipo, v, t + 600 + k) for k, (tipo, v) in enumerate(movimenti)]
    for k in range(20, 24):
        d.tick(t + 60 * k)
    F._f5(tmp_path, F.M2)
    d.tick(F._giorno(F.M2))
    d.tick(F._giorno(F.M2) + 6 * 3600 + 60)
    st = d.carica()
    assert st["ultimo_giorno"] == F.M2 and st["massimo"] == pytest.approx(float(saldo)) and st["stop_da_ricontare"]["massimo"] == 1000.0
    return d, fb, finto, F._giorno(F.M2) + 6 * 3600 + 60


def test_c450_una_perdita_scambiata_per_prelievo_torna_nello_stop(tmp_path, monkeypatch):
    """Sonda Y1 (−20%): lo stop scende da 650 a 520 con un avviso; quando i movimenti si leggono torna a 650."""
    d, fb, finto, t = _fase_alla_cieca(tmp_path, monkeypatch, [("REALIZED_PNL", -200.0)], "800")
    assert "sceso di 200.00 USDT" in fb.get_rtdb("/conto_vero/allarmi/stop_sceso")["testo"]
    finto.redditi_rotti = False
    d.tick(t + 120)
    st = d.carica()
    assert st["massimo"] == pytest.approx(1000.0) and st["capitale_iniziale"] == pytest.approx(1000.0)
    assert "stop_da_ricontare" not in st and fb.get_rtdb("/conto_vero/allarmi/stop_sceso") is None and not st.get("fermo")


def test_c450_una_perdita_oltre_il_limite_fa_scattare_lo_stop_appena_si_legge(tmp_path, monkeypatch):
    """Sonda Y11: da 1.000 a 600 per perdite mai lette. Appena si leggono lo stop scatta e il conto si chiude."""
    d, _, finto, t = _fase_alla_cieca(tmp_path, monkeypatch, [("REALIZED_PNL", -400.0)], "600")
    finto.redditi_rotti = False
    d.tick(t + 120)
    st = d.carica()
    assert st["fermo"]["motivo"].startswith("stop sul conto") and finto.posizioni == VUOTO


def test_c450_un_prelievo_vero_resta_un_prelievo(tmp_path, monkeypatch):
    d, fb, finto, t = _fase_alla_cieca(tmp_path, monkeypatch, [("TRANSFER", -400.0)], "600")
    finto.redditi_rotti = False
    d.tick(t + 120)
    st = d.carica()
    assert st["massimo"] == pytest.approx(600.0) and not st.get("fermo") and "stop_da_ricontare" not in st
    assert fb.get_rtdb("/conto_vero/allarmi/stop_sceso") is None


def test_c450_prelievo_e_perdita_insieme(tmp_path, monkeypatch):
    """300 prelevati e 100 persi: il massimo giusto è 1.000 − 300 = 700."""
    d, _, finto, t = _fase_alla_cieca(tmp_path, monkeypatch, [("TRANSFER", -300.0), ("REALIZED_PNL", -100.0)], "600")
    finto.redditi_rotti = False
    d.tick(t + 120)
    st = d.carica()
    assert st["massimo"] == pytest.approx(700.0) and st["capitale_iniziale"] == pytest.approx(700.0) and not st.get("fermo")


def test_c450_due_settimane_alla_cieca_vale_il_massimo_della_prima(tmp_path, monkeypatch):
    """Sonda Y2: una perdita a settimana, tutte non lette: alla fine conta il massimo di prima della prima."""
    d, _, finto, t = _fase_alla_cieca(tmp_path, monkeypatch, [("REALIZED_PNL", -100.0)], "900")
    finto.equity = "800"
    finto.entrate.append(F._riga_t("REALIZED_PNL", -100.0, t + 86400))
    for k in range(4):
        d.tick(t + 2 * 86400 + 60 * k)
    F._f5(tmp_path, F.M3)
    d.tick(F._giorno(F.M3))
    d.tick(F._giorno(F.M3) + 6 * 3600 + 60)
    st = d.carica()
    assert st["massimo"] == pytest.approx(800.0) and st["stop_da_ricontare"]["massimo"] == 1000.0
    finto.redditi_rotti = False
    d.tick(F._giorno(F.M3) + 6 * 3600 + 180)
    assert d.carica()["massimo"] == pytest.approx(1000.0)


def test_redditi_dopo_una_macchina_ferma_a_lungo_finestre_sotto_i_sette_giorni(tmp_path, monkeypatch):
    """Venti giorni fermi: una finestra sola sarebbe rifiutata a ogni lettura; ora le righe si leggono tutte, una volta sola."""
    d, _, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    t = F._giorno(F.M1 + 2, 10)
    d.tick(t)
    finto.entrate += [F._riga_t("FUNDING_FEE", 1.0, t + 86400 * k + 5000) for k in range(20)]
    finto.equity = "1020"
    n = len(finto.chiamate)
    d.tick(t + 86400 * 20)
    finestre = [int(q["endTime"]) - int(q["startTime"]) for _, p, q in finto.chiamate[n:] if p == "/fapi/v1/income" and "incomeType" not in q]
    assert len(finestre) >= 4 and max(finestre) < 7 * 86400 * 1000
    assert d.carica()["redditi"]["somma"] == pytest.approx(20.0)


# ---- C452: l'attesa è di errori di fila ----
def test_c452_l_attesa_dei_redditi_riparte_quando_si_leggono(tmp_path, monkeypatch):
    d, _, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    st = d.carica()
    st["fase_nuova"], st["capitale_in_attesa"], st["prelievo"] = {"perche": "prelievo", "aspetta_i_redditi_dal": 1.0}, 1e7, {"visto": 1.0}
    d._redditi_letti = 0.0
    d._aggiorna_redditi(d._cliente, st, F._giorno(F.M1 + 2, 10))
    assert st["redditi"]["errori"] == 0 and "aspetta_i_redditi_dal" not in st["fase_nuova"]


# ---- C451: i rami senza test ----
def test_c451_una_copia_che_rompe_il_capitale_vale_il_fermo(tmp_path, monkeypatch):
    """Sonda W4: ``conto_ridotto.dal`` è un testo: passa il controllo della copia e rompe `conto_ridotto` a ogni giro."""
    d2, _, finto = _copia_cambiata(tmp_path, monkeypatch, lambda s: (s["conto_ridotto"].update(dal="ieri"), s["redditi"].update(fase="x")))
    t = F._giorno(F.M1 + 2, 10)
    for k in range(3):
        d2.tick(t + 61 * k)
    assert d2.carica()["fermo"]["motivo"].startswith("stato del conto vero perso") and finto.posizioni == VUOTO


def test_c451_binance_che_non_risponde_dopo_la_ripresa_non_chiude_niente(tmp_path, monkeypatch):
    """Sonda W1: dieci giri di rete giù non contano come giri storti."""
    import requests
    d2, _, finto = _copia_cambiata(tmp_path, monkeypatch, lambda s: None)
    vero, giu, letture = finto.__class__.__call__, [True], [0]

    def chiamata(self, metodo, url, headers=None, timeout=None):
        if "/fapi/v2/account" in url:
            letture[0] += 1
            if giu[0] and letture[0] > 1:                       # la prima, quella della ripresa, riesce
                raise requests.ConnectionError("rete giù")
        return vero(self, metodo, url, headers, timeout)
    monkeypatch.setattr(finto.__class__, "__call__", chiamata)
    t = F._giorno(F.M1 + 2, 10)
    for k in range(10):
        d2.tick(t + 61 * k)
    assert d2.carica()["ripreso_dalla_copia"]["da_provare"] and not d2.carica().get("fermo")
    giu[0] = False
    d2.tick(t + 61 * 11)
    assert not d2.carica().get("fermo") and finto.posizioni["AUSDT"] > 0 > finto.posizioni["BUSDT"]


def test_c451_senza_un_ribilancio_a_meta_la_decisione_non_si_rifa(tmp_path, monkeypatch):
    d2, _, finto = _copia_cambiata(tmp_path, monkeypatch, lambda s: None)
    n = len(_post(finto))
    d2.tick(F._giorno(F.M1 + 2, 10))
    st = d2.carica()
    assert "decisione_da_rifare" not in st["ripreso_dalla_copia"] and st["ultimo_giorno"] == F.M1 and len(_post(finto)) == n


# ---- C454: una copia con l'ora del controllo nel futuro ----
def test_c454_lo_stop_si_controlla_subito_dopo_la_ripresa(tmp_path, monkeypatch):
    d2, _, finto = _copia_cambiata(tmp_path, monkeypatch, lambda s: s.update(ultimo_controllo_stop=9e9, ultima_valutazione=F._giorno(F.M1 + 2, 10) - 60))
    finto.equity, finto.non_realizzato = "600", -400.0
    d2.tick(F._giorno(F.M1 + 2, 10))
    assert d2.carica()["fermo"]["motivo"].startswith("stop sul conto") and finto.posizioni == VUOTO


# ---- il proprietario, 13 dicembre 2026: dopo lo stop si riparte «da 500 USDT in su» ----
@pytest.mark.parametrize("resta,riparte", [("480", False), ("520", True)])
def test_dopo_lo_stop_si_riparte_da_500_in_su(tmp_path, monkeypatch, resta, riparte):
    """Conto partito con 720 (pavimento 468), salito e poi fermato dallo stop: con 480 resta fermo e vuoto, con 520 riparte."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="720")
    finto.equity, finto.non_realizzato = "820", 100.0
    d.tick(F._giorno(F.M1 + 1, 10))
    finto.equity, finto.non_realizzato = resta, float(resta) - 720.0
    d.tick(F._giorno(F.M1 + 2, 10))
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto") and finto.posizioni == VUOTO
    finto.non_realizzato = 0.0
    finto.entrate.append(F._riga_t("REALIZED_PNL", float(resta) - 720.0, F._giorno(F.M1 + 2, 10) + 5))
    for k in range(1, 4):
        d.tick(F._giorno(F.M1 + 2, 10) + 120 * k)
    d.tick(F._giorno(F.M1 + 3, 1))
    st = d.carica()
    assert bool(st.get("fermo")) is not riparte
    if not riparte:
        assert "sotto il minimo di 500" in fb.get_rtdb("/conto_vero/allarmi/riparti")["testo"] and st["fermo"]["ripartenza_da_sola_rifiutata"]


# ---- C455: il riconto dello stop non ferma mai pulsante e stop ----
def test_c455_un_periodo_storto_non_ferma_lo_stop(tmp_path, monkeypatch):
    d, _, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    st = d.carica()
    st["stop_da_ricontare"] = {"massimo": 1000.0}
    d.salva(st)
    finto.equity, finto.non_realizzato = "600", -400.0
    d.tick(F._giorno(F.M1 + 2, 10))
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto") and finto.posizioni == VUOTO


# ---- C459: le pagine piene dei redditi ----
@pytest.mark.parametrize("righe,letture", [(2500, 1), (12000, 2)])
def test_c459_pagine_piene_dei_redditi_tutte_contate_una_volta(tmp_path, monkeypatch, righe, letture):
    """Più di 1.000 righe per pagina, e più di dieci pagine: il resto alla lettura dopo, senza saltare niente."""
    d, _, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    t = F._giorno(F.M1 + 2, 10)
    d.tick(t)
    finto.entrate += [F._riga_t("FUNDING_FEE", 0.01, t + 10 + 3 * k) for k in range(righe)]
    finto.equity = f"{1000 + righe / 100:.2f}"
    for k in range(letture):
        assert (d.carica()["redditi"]["somma"] < righe / 100 - 1e-6)
        d.tick(t + 3 * righe + 200 + 61 * k)
    assert d.carica()["redditi"]["somma"] == pytest.approx(righe / 100)
