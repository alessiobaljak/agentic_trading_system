"""Le correzioni della revisione del 15 dicembre 2026 (`reviews/reports/2026-12-15-conto-vero-gennaio.md`, sezione «Problemi»): il disco
pieno e un Firebase che solleva non fermano le chiusure (C360, demo e conto vero), il prelievo di tutto il saldo (C361), la serie nuova
del massimo dopo un prelievo (C362), la ripresa dello stato perso che non riesce (C363), la copia su Firebase una volta per giro, dopo
le chiusure (C364), gli ordini di una copia che non diventano ordini veri (C366) e il fermo riscritto su Firebase dopo la ripresa (C368).
Ogni test fallisce sul codice di prima (commit dc71024), salvo quello segnato «non regressione»."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import json
import pathlib

import pytest
import requests

from bot.portafoglio import conto_vero as cv
from bot.portafoglio import demo_binance as dm
from tests import test_conto_vero as T
from tests import test_conto_vero_f5 as F
from tests.test_demo_binance import _Demo, _demo_semplice, _post, _rifiutata

T0 = 20750 * 86400.0 + 400                     # la decisione di G1 del demo nei test di `_demo_semplice`


def _disco_pieno(monkeypatch, come="write_text"):
    """Il disco pieno: la scrittura (o la sostituzione) del file temporaneo dello stato solleva; con ``pieno[0] = False`` si libera."""
    pieno = [True]
    vero = getattr(pathlib.Path, come)

    def finto(self, *a, **k):
        if pieno[0] and self.suffix == ".tmp":
            raise OSError(28, "No space left on device")
        return vero(self, *a, **k)
    monkeypatch.setattr(pathlib.Path, come, finto)
    return pieno


def _rompi(fb):
    """Firebase che solleva a ogni lettura e scrittura (il client vero non lo fa mai: dice False; un altro client potrebbe)."""
    def giu(*a, **k):
        raise RuntimeError("firebase giù")
    fb.set_rtdb = fb.get_rtdb = fb.leggi_rtdb_davvero = giu


def _nel_file(tmp_path) -> dict:
    return json.loads((tmp_path / "st.json").read_text(encoding="utf-8"))


# ---- C360: il disco pieno e Firebase che solleva non fermano le chiusure ----
@pytest.mark.parametrize("come", ["write_text", "replace"])
def test_c360_demo_disco_pieno_lo_stop_chiude_lo_stesso_e_il_fermo_resta_in_memoria(tmp_path, monkeypatch, come):
    """Il disco si riempie e il conto scende sotto lo stop: le chiusure partono lo stesso (prima `salva` sollevava prima delle chiusure:
    zero chiusure, sonda G8); il fermo resta in memoria (il file è quello di prima) e il giro dopo richiude quello che resta con lo
    stesso fermo; l'allarme `stato_non_salvato` lo dice; liberato il disco il file prende il fermo e l'allarme si spegne."""
    finto = _Demo()
    finto.posizioni_vive = True
    d, fb = _demo_semplice(tmp_path, finto)
    d.tick(T0)                                         # ribilancio: massimo 10.000
    finto.posizioni = {"AUSDT": 50.0, "BUSDT": -100.0}
    pieno = _disco_pieno(monkeypatch, come)
    finto.guasti[("POST", "/fapi/v1/order", "BUSDT")] = _rifiutata()      # una chiusura rifiutata: la richiude il fermo
    finto.equity = "6400"                              # −36%
    d.tick(T0 + 61)
    assert finto.posizioni == {"AUSDT": 0.0, "BUSDT": -100.0}
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto") and "fermo" not in _nel_file(tmp_path)
    assert "non si scrive" in fb.get_rtdb("/demo_binance/allarmi/stato_non_salvato")["testo"]
    d.tick(T0 + 122)                                   # il giro dopo: lo stesso fermo (dalla memoria) richiude il resto
    assert finto.posizioni["BUSDT"] == 0.0 and d.carica()["fermo"]["ora"] == T0 + 61
    pieno[0] = False
    d.tick(T0 + 183)
    assert _nel_file(tmp_path)["fermo"]["ora"] == T0 + 61 and _nel_file(tmp_path)["fermo"].get("vuoto")
    assert fb.get_rtdb("/demo_binance/allarmi/stato_non_salvato") is None


def test_c360_demo_firebase_che_solleva_lo_stop_chiude_lo_stesso(tmp_path):
    finto = _Demo()
    finto.posizioni_vive = True
    d, fb = _demo_semplice(tmp_path, finto)
    d.tick(T0)
    finto.posizioni = {"AUSDT": 50.0, "BUSDT": -100.0}
    _rompi(fb)
    finto.equity = "6400"
    d.tick(T0 + 61)
    assert finto.posizioni == {"AUSDT": 0.0, "BUSDT": 0.0}
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto")


def test_c360_conto_vero_disco_pieno_lo_stop_e_il_pulsante_da_fermo_chiudono(tmp_path, monkeypatch):
    """Il conto vero (che eredita dal demo): con il disco pieno lo stop chiude; il pulsante premuto da fermo (C350, che salva prima
    delle chiusure del fermo) richiude il resto; liberato il disco il file prende il fermo con il pulsante."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    assert finto.posizioni["AUSDT"] > 0 > finto.posizioni["BUSDT"]
    pieno = _disco_pieno(monkeypatch)
    finto.guasti[("POST", "/fapi/v1/order", "BUSDT")] = _rifiutata()
    t = F._giorno(F.M1 + 2, 10)
    finto.equity, finto.non_realizzato = "600", -400.0  # −40%
    d.tick(t)
    assert finto.posizioni["AUSDT"] == 0.0 and finto.posizioni["BUSDT"] < 0
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto") and "fermo" not in _nel_file(tmp_path)
    assert fb.get_rtdb("/conto_vero/allarmi/stato_non_salvato")["testo"]
    fb.proprietario(cv.COMANDO_CHIUDI, True)
    d.tick(t + 61)
    st = d.carica()
    assert finto.posizioni["BUSDT"] == 0.0 and st["fermo"].get("pulsante") and st["fermo"]["ora"] == t
    pieno[0] = False
    d.tick(t + 122)
    assert _nel_file(tmp_path)["fermo"].get("pulsante") and fb.get_rtdb("/conto_vero/allarmi/stato_non_salvato") is None


def test_c360_conto_vero_firebase_che_solleva_lo_stop_chiude_lo_stesso(tmp_path, monkeypatch):
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    _rompi(fb)
    finto.equity, finto.non_realizzato = "600", -400.0
    d.tick(F._giorno(F.M1 + 2, 10))
    assert finto.posizioni == {"AUSDT": 0.0, "BUSDT": 0.0}
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto")


# ---- C361: il prelievo di tutto il saldo ----
def test_c361_il_motivo_dello_stop_senza_divisione_per_zero():
    assert dm.motivo_dello_stop({"massimo": 0.0, "capitale_iniziale": 0.0}, 0.0).startswith("stop sul conto")
    assert dm.motivo_dello_stop({"massimo": 1000.0, "capitale_iniziale": 1000.0}, 640.0) == "stop sul conto: -36.0% dal massimo"
    assert dm.motivo_dello_stop({"massimo": 100.0, "capitale_iniziale": 1000.0}, 600.0) == (
        "stop sul conto: -40.0% dal capitale di partenza della fase")


def test_c361_prelievo_di_tutto_da_fermo_poi_versamento_e_riparti_compra_di_nuovo(tmp_path, monkeypatch):
    """Sonda G2: il conto fermo e vuoto (pulsante), il proprietario preleva tutto. Prima: capitale, massimo e capitale di partenza a
    zero, lo stop in errore a ogni giro e il conto che non comprava mai più. Ora: niente va a zero (il segno `prelievo` «tutto»), il
    versamento che riporta il saldo toglie il segno, e dopo il «riparti» il lunedì compra."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=True)
    fb.proprietario(cv.COMANDO_CHIUDI, True)
    t = F._giorno(F.M1 + 1, 10)
    d.tick(t)
    d.tick(t + 70)
    assert d.carica()["fermo"].get("vuoto")
    finto.equity = "0"
    finto.entrate.append(F._riga_t("TRANSFER", -1000.0, t + 100))
    for k in range(3):
        d.tick(t + 200 + 60 * k)
    st = d.carica()
    assert st["prelievo"].get("tutto") and st["conto_ridotto"]["capitale"] == 1000.0
    assert float(st["massimo"]) > 0 and float(st["capitale_iniziale"]) > 0
    t2 = F._giorno(F.M1 + 3, 10)
    finto.equity = "1000"
    finto.entrate.append(F._riga_t("TRANSFER", 1000.0, t2 - 120))
    for k in range(3):
        d.tick(t2 + 60 * k)
    assert "prelievo" not in d.carica()
    T._riparti_in_due_passi(fb)
    d.tick(t2 + 400)
    assert "fermo" not in d.carica()
    n = len(_post(finto))
    F._f5(tmp_path, F.M2)
    d.tick(F._giorno(F.M2))
    d.tick(F._giorno(F.M2, 1, 400))
    assert F._limiti(finto, n) and fb.get_rtdb("/conto_vero/errore") is None


def test_c361_dopo_lo_stop_prelievo_di_tutto_niente_errori_e_con_il_versamento_compra(tmp_path, monkeypatch):
    """Sonda G2b: dopo lo stop (conto vuoto) il proprietario preleva tutto; il giorno dopo il conto riparte da solo. Prima: lo stop
    andava in errore a ogni giro («float division by zero»). Ora nessun errore; con il versamento il lunedì compra."""
    d, fb, finto = F._stop_di_mercoledi(tmp_path, monkeypatch)
    finto.equity, finto.non_realizzato = "0", 0.0
    t = F._giorno(F.M1 + 2, 12)
    finto.entrate.append(F._riga_t("TRANSFER", -280.0, t - 120))
    for k in range(3):
        d.tick(t + 60 * k)
    assert d.carica()["prelievo"].get("tutto") and d.carica()["conto_ridotto"]["capitale"] > 0
    for k in range(4):
        d.tick(F._giorno(F.M1 + 3, 0, 120 + 61 * k))
    assert fb.get_rtdb("/conto_vero/errore") is None and "protezioni" not in d._errori_di_fila
    t2 = F._giorno(F.M1 + 4, 10)
    finto.equity = "280"
    finto.entrate.append(F._riga_t("TRANSFER", 280.0, t2 - 120))
    for k in range(3):
        d.tick(t2 + 60 * k)
    n = len(_post(finto))
    F._f5(tmp_path, F.M2)
    d.tick(F._giorno(F.M2))
    assert not d.carica().get("fermo") and F._limiti(finto, n) and fb.get_rtdb("/conto_vero/errore") is None


# ---- C362: dopo un prelievo una serie nuova del massimo ----
def test_c362_il_massimo_di_prima_del_prelievo_non_torna_dopo_il_riavvio(tmp_path, monkeypatch):
    """Sonda G9: il prelievo di 300 da 1.000 abbassa il massimo a 700, ma la scrittura su Firebase si perde. Prima, al riavvio, il
    massimo di 1.000 (stessa serie) tornava e lo stop scattava con il conto a 640; ora la serie è nuova e il massimo resta 700."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    t = F._giorno(F.M1 + 1, 10)
    finto.equity = "700"
    finto.entrate.append(F._riga_t("TRANSFER", -300.0, t - 120))
    vero_set = fb.set_rtdb
    fb.set_rtdb = lambda p, v: False if p == "/conto_vero/massimo" else vero_set(p, v)
    for k in range(3):
        d.tick(t + 60 * k)
    del fb.set_rtdb
    st = d.carica()
    assert float(st["massimo"]) == 700.0 and fb.vero.get_rtdb("/conto_vero/massimo")["valore"] == 1000.0   # la scrittura persa
    d2, fb2 = T._riavvio(tmp_path, monkeypatch, finto, fb, giorno=F.M1)
    F._f5(tmp_path, F.M1)
    (tmp_path / "conto_vero_capitale").unlink()        # `_riavvio` scrive il file del capitale dei test di G1
    finto.equity, finto.non_realizzato = "640", -60.0  # −8,6% dal valore dopo il prelievo
    d2.tick(F._giorno(F.M1 + 2, 10))
    st2 = d2.carica()
    assert not st2.get("fermo") and float(st2["massimo"]) == 700.0
    assert st["massimo_dal"] == st2["massimo_dal"] == t + 120          # la serie nuova, aperta dal prelievo


# ---- C363: la ripresa dello stato perso che non riesce vale il fermo dello stato perso ----
def _riavvio_senza_file(tmp_path, monkeypatch, d, fb, finto, copia="nessuna"):
    if copia == "nessuna":
        fb.vero.set_rtdb("/conto_vero/stato_copia", None)
    elif copia is not None:
        fb.vero.set_rtdb("/conto_vero/stato_copia", copia)
    (tmp_path / "st.json").unlink()
    d2, fb2 = T._riavvio(tmp_path, monkeypatch, finto, fb, giorno=F.M1)
    F._f5(tmp_path, F.M1)
    return d2, fb2


def test_c363_stato_perso_senza_la_riga_usdt_vale_il_fermo_e_le_chiusure(tmp_path, monkeypatch):
    """Sonda G6: file e copia persi, la riga USDT del saldo manca. Prima la ricostruzione sollevava a ogni giro prima del pulsante e
    dello stop (niente fermo, niente chiusure); ora vale il fermo dello stato perso: chiusure fino al conto vuoto."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    finto.saldo_usdt = "manca"
    d2, fb2 = _riavvio_senza_file(tmp_path, monkeypatch, d, fb, finto)
    t = F._giorno(F.M1 + 2, 10)
    for k in range(3):
        d2.tick(t + 61 * k)
    st = d2.carica()
    assert "ripresa non riuscita" in st["fermo"]["motivo"] and st.get("stato_perso")
    assert finto.posizioni == {"AUSDT": 0.0, "BUSDT": 0.0}


@pytest.mark.parametrize("guasto", ["ora", "capitale", "valore_vero_all_avvio"])
def test_c363_copia_malformata_vale_il_fermo_e_le_chiusure(tmp_path, monkeypatch, guasto):
    """Una copia con l'ora o il capitale non numerici, o senza il valore vero all'avvio: prima la ripresa (o il giro subito dopo)
    sollevava a ogni giro prima del pulsante e dello stop; ora vale il fermo dello stato perso, con le chiusure."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    copia = dict(fb.vero.get_rtdb("/conto_vero/stato_copia"))
    stato = json.loads(copia["stato"])
    if guasto == "ora":
        copia["ora"] = "ieri"
    elif guasto == "capitale":
        stato["conto_ridotto"]["capitale"] = "mille"
    else:
        stato["conto_ridotto"].pop("valore_vero_all_avvio")
    copia["stato"] = json.dumps(stato)
    d2, fb2 = _riavvio_senza_file(tmp_path, monkeypatch, d, fb, finto, copia=copia)
    t = F._giorno(F.M1 + 2, 10)
    for k in range(3):
        d2.tick(t + 61 * k)
    st = d2.carica()
    assert "ripresa non riuscita" in st["fermo"]["motivo"] and finto.posizioni == {"AUSDT": 0.0, "BUSDT": 0.0}


def test_c363_non_regressione_binance_che_non_risponde_alla_ripresa_si_riprova_senza_fermo(tmp_path, monkeypatch):
    """Non regressione (passa anche prima): un guasto di rete nella lettura del conto durante la ricostruzione non diventa il fermo
    (si chiuderebbe tutto per un minuto storto): si riprova al giro dopo, e lì lo stato si ricostruisce senza chiudere niente."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    d2, fb2 = _riavvio_senza_file(tmp_path, monkeypatch, d, fb, finto)
    finto.guasti[("GET", "/fapi/v2/account", None)] = requests.ConnectionError("rete giù")
    t = F._giorno(F.M1 + 2, 10)
    d2.tick(t)
    assert not d2.carica().get("fermo") and "rete giù" in fb2.get_rtdb("/conto_vero/errore")["testo"]
    d2.tick(t + 61)
    st = d2.carica()
    assert not st.get("fermo") and st.get("stato_ricostruito") and finto.posizioni["AUSDT"] > 0 > finto.posizioni["BUSDT"]


# ---- C364: la copia su Firebase una volta per giro, dopo le chiusure ----
def test_c364_la_copia_dello_stato_va_su_firebase_dopo_le_chiusure_dello_stop(tmp_path, monkeypatch):
    """Sonda G3: quando scatta lo stop, prima del primo ordine di chiusura c'era anche la scrittura della copia (fino a 120 s in più
    con Firebase lento). Ora la copia si scrive una volta, alla fine del giro, dopo le chiusure."""
    d, fb, finto = F._acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    eventi = []
    vero_set, vero_http = fb.set_rtdb, d._cliente.http

    def set_rtdb(p, v):
        eventi.append(("fb", p))
        return vero_set(p, v)

    def http(metodo, url, headers=None, timeout=None):
        if metodo != "GET":
            eventi.append(("binance", metodo))
        return vero_http(metodo, url, headers, timeout)
    fb.set_rtdb, d._cliente.http = set_rtdb, http
    finto.equity, finto.non_realizzato = "600", -400.0
    d.tick(F._giorno(F.M1 + 2, 10))
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto") and finto.posizioni == {"AUSDT": 0.0, "BUSDT": 0.0}
    primo = next(i for i, e in enumerate(eventi) if e[0] == "binance")
    copie = [i for i, e in enumerate(eventi) if e == ("fb", "/conto_vero/stato_copia")]
    assert len(copie) == 1 and copie[0] > primo
    assert json.loads(fb.get_rtdb("/conto_vero/stato_copia")["stato"]) == d.carica()


# ---- C366: gli ordini di una copia non diventano ordini veri ----
def test_c366_gli_ordini_e_gli_obiettivi_di_una_copia_non_mandano_ordini(tmp_path, monkeypatch):
    """Una copia su Firebase (vecchia, o scritta da chi ha la chiave di amministratore) con un ribilancio piazzato più di un'ora fa e
    obiettivi enormi; il file si perde e il bot riparte. Prima il resto a mercato mandava un acquisto verso quegli obiettivi; ora il
    ribilancio della copia si toglie, gli ordini aperti su Binance si annullano e non parte niente."""
    d, fb, finto = T._acceso_con_posizioni(tmp_path, monkeypatch)
    st = d.carica()
    id_a = next(i for i, o in finto.ordini.items() if o["symbol"] == "AUSDT" and o["type"] == "LIMIT")
    falso = dict(st, ordini={"piazzati": T.DOPO, "chiave": "falso", "decisione": "2026-10-25",
                             "lista": [{"simbolo": "AUSDT", "lato": "BUY", "quantita": 1.0, "limite": 100.0, "riduce": False,
                                        "id": id_a}]},
                 obiettivi={"AUSDT": 500.0, "BUSDT": -500.0})
    fb.vero.set_rtdb("/conto_vero/stato_copia", {"ora": T.DOPO + 3700, "stato": json.dumps(falso, sort_keys=True)})
    finto.ordini[999] = {"symbol": "BUSDT", "type": "LIMIT", "orderId": 999, "side": "SELL", "quantity": "1"}   # ordine aperto
    (tmp_path / "st.json").unlink()
    d2, fb2 = T._riavvio(tmp_path, monkeypatch, finto, fb)
    n, m = len(_post(finto)), len(finto.chiamate)
    d2.tick(T.DOPO + 3800)
    st2 = d2.carica()
    # dal 25 dicembre (C373) la decisione a metà si rifà dal file della strategia: gli obiettivi sono i suoi, non quelli della copia, e
    # qui le posizioni ci sono già: nessun ordine
    assert _post(finto)[n:] == [] and not (st2.get("ordini") or {}).get("lista")
    assert abs(st2["obiettivi"]["AUSDT"]) < 5 and abs(st2["obiettivi"]["BUSDT"]) < 5
    annulli = [q["symbol"] for mm, p, q in finto.chiamate[m:] if mm == "DELETE" and p == "/fapi/v1/allOpenOrders"]
    assert annulli == ["BUSDT"] and finto.ordini[999].get("chiuso")
    assert st2["ripreso_dalla_copia"]["ordini_tolti"] == {"dalla_copia": True, "annullati": ["BUSDT"]}
    assert "tolto" in fb2.get_rtdb("/conto_vero/allarmi/stato_perso")["testo"]


# ---- C368: il fermo ripreso torna su Firebase ----
def test_c368_dopo_la_ripresa_con_un_fermo_il_fermo_torna_su_firebase_e_il_riparti_si_puo_fare(tmp_path, monkeypatch):
    """La copia ha il fermo del pulsante, ma su Firebase il fermo non c'è più; il file si perde e il bot riparte. Prima il conto restava
    fermo e la dashboard, che legge `/conto_vero/fermo`, non poteva dare il «riparti» (nessuna ora da confermare); ora il fermo si
    riscrive e il «riparti» in due passi riaccende."""
    d, fb, finto = T._acceso_con_posizioni(tmp_path, monkeypatch)
    fb.proprietario(cv.COMANDO_CHIUDI, True)
    d.tick(T.DOPO + 3800)
    d.tick(T.DOPO + 3900)
    fermo = d.carica()["fermo"]
    assert fermo.get("vuoto") and json.loads(fb.vero.get_rtdb("/conto_vero/stato_copia")["stato"])["fermo"]["ora"] == fermo["ora"]
    fb.vero.set_rtdb("/conto_vero/fermo", None)
    (tmp_path / "st.json").unlink()
    d2, fb2 = T._riavvio(tmp_path, monkeypatch, finto, fb)
    d2.tick(T.DOPO + 4000)
    assert d2.carica()["fermo"]["ora"] == fermo["ora"] and fb2.vero.get_rtdb("/conto_vero/fermo")["ora"] == fermo["ora"]
    T._riparti_in_due_passi(fb2)
    d2.tick(T.DOPO + 4100)
    assert "fermo" not in d2.carica()
