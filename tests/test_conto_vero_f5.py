"""Il conto vero con una strategia decisa il lunedì (F5): il ciclo del lunedì, l'età della decisione, il file letto e il passaggio dal
vero PaperF5 al conto vero. Dalle prove di live-path-reviewer del 25 novembre (`reviews/reports/2026-11-25-conto-vero-F5.md`).

Dal 28 novembre al 3 dicembre 2026 il conto vero eseguiva G1; dal 3 dicembre esegue di nuovo F5 (decisione del proprietario,
`docs/decisioni_del_proprietario.md`): la sottoclasse `_ContoVeroF5` ha gli stessi valori del codice di serie, e i test di G1 la provano
con una sottoclasse loro (`tests/test_conto_vero_g1.py`)."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import json
import time

import pytest

from bot.portafoglio import conto_vero as cv
from bot.portafoglio import demo_binance as dm
from bot.portafoglio import f5
from tests import test_conto_vero as T
from tests.test_demo_binance import _post
from tests.test_paper_f5 import _Finto

M0 = 20780                                    # lunedì 23 novembre 2026
M1, M2, M3 = M0 + 7, M0 + 14, M0 + 21
assert f5.lunedi_di(M0) == M0 and f5.lunedi_di(M0 + 3) == M0
_ORIGINALE = cv.ContoVeroG1


class _ContoVeroF5(_ORIGINALE):
    """Il conto vero come era dal 25 al 28 novembre 2026: F5, decisa il lunedì alle 00:05 UTC, letta da data/paper_f5.json."""
    STRATEGIA = "F5"
    ETA_MASSIMA_DECISIONE_S = 8 * 86400 + 2 * 3600   # oltre 8 giorni e 2 ore il paper di F5 si è fermato
    QUANDO_DECIDE = "il lunedì alle 00:05 UTC"


FILE_F5 = f5.FILE_STATO                        # data/paper_f5.json, il file del paper di F5
ETA = _ContoVeroF5.ETA_MASSIMA_DECISIONE_S


def _f5(tmp_path, lunedi, pesi=None):
    """Lo stato del paper di F5 con le sole chiavi che il conto vero legge (`ultimo_lunedi`, `pesi`)."""
    (tmp_path / "g1.json").write_text(json.dumps({"ultimo_lunedi": lunedi, "pesi": pesi or {"AUSDT": 0.5, "BUSDT": -0.5},
                                                  "quantita": {}, "lunghi": ["AUSDT"], "corti": ["BUSDT"]}))


def _limiti(finto, da=0):
    return [q for q in _post(finto)[da:] if q.get("type") == "LIMIT"]


def _conto_f5(tmp_path, monkeypatch, finto=None, codice=None, lunedi_nel_file=M0):
    monkeypatch.setattr(cv, "ContoVeroG1", _ContoVeroF5)      # `T._conto` costruisce la sottoclasse di F5
    d, fb, finto = T._conto(tmp_path, monkeypatch, finto, codice=codice)
    assert isinstance(d, _ContoVeroF5)
    _f5(tmp_path, lunedi_nel_file)                      # _conto scrive la decisione di G1 del 24 ottobre: la si sostituisce
    return d, fb, finto


def _giorno(g, ore=0.0, sec=360):
    return g * 86400.0 + ore * 3600 + sec


# ---- P1: accensione a metà settimana, niente fino al lunedì dopo, poi ordini; niente allarmi in settimana ----
def test_p1_accensione_di_mercoledi_aspetta_il_lunedi(tmp_path, monkeypatch):
    d, fb, finto = _conto_f5(tmp_path, monkeypatch)
    d.tick(_giorno(M0 + 2, 12))                         # mercoledì 25, mezzogiorno
    assert T._scritture(finto) == []
    assert fb.get_rtdb("/conto_vero/acceso_dal")["compra_alla_decisione_di_g1_dopo_il"] == "2026-11-23"
    for g in range(M0 + 3, M1):                         # giovedì..domenica alle 00:06 e a mezzogiorno
        d.tick(_giorno(g)); d.tick(_giorno(g, 12))
        assert T._scritture(finto) == []
        assert fb.get_rtdb("/conto_vero/allarmi/decisione_g1") is None
        assert fb.get_rtdb("/conto_vero/allarmi/ordini_vietati") is None
    d.tick(M1 * 86400.0 + 200)                          # lunedì 30 alle 00:03: F5 non ha ancora deciso
    assert T._scritture(finto) == []
    _f5(tmp_path, M1)                                   # F5 decide alle 00:05
    d.tick(_giorno(M1))
    assert {(q["symbol"], q["side"]) for q in _limiti(finto)} == {("AUSDT", "BUY"), ("BUSDT", "SELL")}
    assert fb.get_rtdb("/conto_vero/ribilanciamenti/2026-11-30")["ordini"] == 2


# ---- P2: l'età della decisione: in settimana nessun allarme, oltre 8 giorni e 2 ore allarme e niente ordini nuovi ----
def test_p2_eta_della_decisione_settimanale(tmp_path, monkeypatch):
    d, fb, finto = _conto_f5(tmp_path, monkeypatch, lunedi_nel_file=M0 - 7)
    d.tick(_giorno(M0 - 1, 12))                         # acceso domenica 22
    _f5(tmp_path, M0)
    d.tick(_giorno(M0))                                 # lunedì 23: ribilancio
    n = len(_limiti(finto))
    assert n == 2
    d.tick(_giorno(M0 + 1, 2, 60))                      # martedì 02:01: con le 26 ore di G1 qui ci sarebbe l'allarme
    assert fb.get_rtdb("/conto_vero/allarmi/decisione_g1") is None
    t_limite = M0 * 86400.0 + ETA
    d.tick(t_limite - 60)
    assert fb.get_rtdb("/conto_vero/allarmi/decisione_g1") is None
    d.tick(t_limite + 120)                              # martedì 1° dicembre alle 02:02 senza decisione nuova
    testo = fb.get_rtdb("/conto_vero/allarmi/decisione_g1")["testo"]
    assert "194" in testo and "F5" in testo and "G1" not in testo
    _f5(tmp_path, M1)                                   # F5 riparte e decide (in ritardo): si esegue e l'allarme si toglie
    d.tick(t_limite + 600)
    assert fb.get_rtdb("/conto_vero/allarmi/decisione_g1") is None
    assert len(_limiti(finto)) == n + 2


def test_p2b_decisione_del_lunedi_in_ritardo_di_tre_ore_si_esegue(tmp_path, monkeypatch):
    d, fb, finto = _conto_f5(tmp_path, monkeypatch)
    d.tick(_giorno(M0 + 2, 12))
    d.tick(_giorno(M1, 3))                              # lunedì 30 alle 03:00, F5 non ha ancora deciso (regolamento in ritardo)
    assert fb.get_rtdb("/conto_vero/allarmi/decisione_g1") is None and T._scritture(finto) == []
    _f5(tmp_path, M1)
    d.tick(_giorno(M1, 3, 600))
    assert len(_limiti(finto)) == 2


# ---- P3: «riparti» a metà settimana: conto vuoto fino al lunedì dopo ----
def test_p3_riparti_di_mercoledi_riapre_il_lunedi_dopo(tmp_path, monkeypatch):
    d, fb, finto = _conto_f5(tmp_path, monkeypatch)
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))                                 # ribilancio del 30
    d.tick(_giorno(M1, 1, 400))                         # dopo l'ora
    fb.proprietario(cv.COMANDO_CHIUDI, True)
    d.tick(_giorno(M1 + 2, 10))                         # mercoledì 2 dicembre: chiudi tutto
    assert d.carica().get("fermo")
    d.tick(_giorno(M1 + 2, 10, 500))                    # conto vuoto
    T._riparti_in_due_passi(fb)
    d.tick(_giorno(M1 + 2, 11))
    st = d.carica()
    assert not st.get("fermo") and st.get("riparti_attende_g1") and st["ultimo_giorno"] == M1
    n = len(_limiti(finto))
    for g in range(M1 + 3, M2):
        d.tick(_giorno(g)); d.tick(_giorno(g, 12))
    assert len(_limiti(finto)) == n                     # vuoto da mercoledì a domenica (con G1: fino alla mezzanotte)
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    assert len(_limiti(finto)) == n + 2


# ---- P4 e P5: un blocco (versione non approvata) ----
def test_p4_blocco_tolto_a_meta_settimana_si_aspetta_il_lunedi(tmp_path, monkeypatch):
    codice = [None]
    d, fb, finto = _conto_f5(tmp_path, monkeypatch, codice=lambda: codice[0])
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    n = len(_limiti(finto))
    codice[0] = "nessuna versione approvata dal proprietario"
    d.tick(_giorno(M1 + 1, 10))
    codice[0] = None
    d.tick(_giorno(M1 + 2, 10))
    for g in range(M1 + 3, M2):
        d.tick(_giorno(g))
    assert len(_limiti(finto)) == n
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    assert len(_limiti(finto)) == n + 2


def test_p5_blocco_sopra_il_lunedi_salta_la_settimana(tmp_path, monkeypatch):
    """Un blocco attivo alle 00:05 del lunedì: la decisione della settimana non si esegue nemmeno dopo lo sblocco; le posizioni
    della settimana prima restano fino al lunedì dopo (14 giorni con la stessa decisione)."""
    codice = [None]
    d, fb, finto = _conto_f5(tmp_path, monkeypatch, codice=lambda: codice[0])
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    n = len(_limiti(finto))
    codice[0] = "file del codice diversi dalla versione approvata (0123abcd): bot/portafoglio/f5.py"
    d.tick(_giorno(M2 - 1, 12))                         # domenica: commit nuovo, non ancora approvato
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))                                 # lunedì 7 dicembre: bloccato
    codice[0] = None
    d.tick(_giorno(M2, 9))                              # lunedì alle 09:00 il proprietario approva
    for g in range(M2 + 1, M3):
        d.tick(_giorno(g))
    assert len(_limiti(finto)) == n                     # la decisione del 7 dicembre non si esegue mai
    _f5(tmp_path, M3)
    d.tick(_giorno(M3))
    assert len(_limiti(finto)) == n + 2


# ---- P6: di serie il conto vero legge F5 (di nuovo dal 3 dicembre 2026), il demo G1; il log d'avvio dice la strategia ----
def test_p6_file_di_serie(tmp_path, monkeypatch):
    assert _ORIGINALE(T._Fb(), verifica_codice=lambda: None).file_g1 == cv.FILE_STRATEGIA == FILE_F5
    assert cv.FILE_STRATEGIA.name == "paper_f5.json" and cv.FILE_STRATEGIA != dm.FILE_G1   # il file che scrive PaperF5
    assert dm.DemoG1(T._Fb()).file_g1.name == "paper_g1.json" and dm.FILE_G1 == f5.PaperG1.FILE_DI_SERIE
    assert dm.DemoG1.STRATEGIA == "G1" and _ORIGINALE.STRATEGIA == "F5"
    assert _ORIGINALE.ETA_MASSIMA_DECISIONE_S == _ContoVeroF5.ETA_MASSIMA_DECISIONE_S == 8 * 86400 + 2 * 3600
    d, fb, finto = _conto_f5(tmp_path, monkeypatch)
    d.tick(_giorno(M0 + 2, 12))
    avvio = fb.get_rtdb("/conto_vero/avvio")
    assert avvio["strategia"] == "F5" and avvio["file_della_decisione"] == "g1.json"   # il file della prova (tmp)
    assert avvio["eta_massima_decisione_ore"] == 194


# ---- P8: dal vero PaperF5 (Binance finto dei suoi test) al conto vero ----
class _VeroF5(T._Vero):
    PREZZI = {f"C{i:02d}USDT": str(10.0 + i) for i in range(30)}


def test_p8_dal_paper_di_f5_vero_al_conto_vero(tmp_path, monkeypatch):
    finto_f5 = _Finto(M0)
    acceso = tmp_path / "paper_f5_acceso"
    acceso.write_text("si")
    p = f5.PaperF5(None, chiedi=finto_f5, file_stato=tmp_path / "g1.json", interruttore=acceso, pausa_s=0.0)
    now = _giorno(M0, 0, 400)
    finto_f5.adesso_ms = int(now * 1000)
    p.tick(now)
    assert p.carica()["ultimo_lunedi"] == M0
    vero = _VeroF5(simboli=tuple(_VeroF5.PREZZI))
    monkeypatch.setenv("DRY_RUN", "false")
    (tmp_path / "conto_vero_acceso").write_text("si")
    (tmp_path / "conto_vero_capitale").write_text("280")
    fb = T._Fb()
    d = _ContoVeroF5(fb, cliente=cv.ClienteVero("chiave", "segreto", http=vero), file_stato=tmp_path / "st.json",
                       file_g1=tmp_path / "g1.json", interruttore=tmp_path / "conto_vero_acceso", file_chiudi=tmp_path / "chiudi",
                       file_capitale=tmp_path / "conto_vero_capitale", verifica_codice=lambda: None)
    T._orologio_del_giro(d)
    d.tick(_giorno(M0 + 2, 12))                         # mercoledì: niente
    assert T._scritture(vero) == []
    # lunedì dopo: il paper decide con il segnale nuovo (funding cambiati), poi il conto vero
    finto_f5.m = M1
    for i, s in enumerate(sorted(finto_f5.funding)):
        finto_f5.funding[s] = 0.0001 * (15 - i)         # segnale capovolto: la banda cambia lato
    p._ultimo_tentativo = 0.0
    now = _giorno(M1, 0, 400)
    finto_f5.adesso_ms = int(now * 1000)
    p.tick(now)
    st_f5 = p.carica()
    assert st_f5["ultimo_lunedi"] == M1
    pesi = st_f5["pesi"]
    assert dm.pesi_fuori_dai_limiti(pesi, somma_massima=cv.SOMMA_PESI_MASSIMA, peso_massimo=cv.PESO_MASSIMO_MONETA) is None
    d.tick(now + 60)
    lati = {q["symbol"]: q["side"] for q in _limiti(vero)}
    attesi = {s: ("BUY" if w > 0 else "SELL") for s, w in pesi.items() if abs(w) * 280 >= 5}
    assert lati == attesi, (lati, attesi)


# ---- 3 dicembre 2026: il versamento con il ciclo del lunedì non sposta lo stop dal massimo vero (revisione, C287 e C294) ----
def test_versamento_piccolo_il_massimo_cresce_in_proporzione(tmp_path, monkeypatch):
    """La prova V11 del revisore: il conto sale a 1.300 e scende a 900 (stop a 845, −35% da 1.300); il proprietario versa 10 USDT. Al
    lunedì il versato si aggiunge senza chiudere niente e il massimo cresce quanto il conto (C300, 4 dicembre: in proporzione, come il
    prelievo): 1.300 × 910/900 = 1.314,44 (nel file e su Firebase, stessa serie), stop 854,39. Con una fase nuova il massimo
    ripartirebbe da 910 e lo stop da 591,5; senza lo spostamento resterebbe 1.300 e lo stop 845."""
    from tests.test_demo_binance import _attese
    _attese(monkeypatch)
    finto = T._Vero()
    finto.equity, finto.posizioni_vive = "1000", True
    d, fb, finto = T._conto(tmp_path, monkeypatch, finto, capitale=None)
    assert type(d) is cv.ContoVeroG1 and d.STRATEGIA == "F5"
    _f5(tmp_path, M0)
    d.tick(_giorno(M0 + 2, 12))                                   # acceso di mercoledì
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))                                           # il primo lunedì: la prima fase, 1.000
    d.tick(_giorno(M1, 1, 400))

    def riga(tipo, importo, t):
        return (tipo, int(t * 1000), importo, "USDT")
    t = _giorno(M1 + 1, 10)
    finto.equity = "1300"
    finto.entrate.append(riga("REALIZED_PNL", 300.0, t - 600))
    d.tick(t)
    d.tick(t + 3700)
    t2 = _giorno(M1 + 3, 10)
    finto.equity = "900"
    finto.entrate.append(riga("REALIZED_PNL", -400.0, t2 - 600))
    d.tick(t2)
    d.tick(t2 + 3700)
    assert abs(fb.get_rtdb("/conto_vero/stato")["stop_a"] - 845.0) < 0.01
    dal = d.carica()["massimo_dal"]
    t3 = _giorno(M1 + 5, 10)
    finto.equity = "910"
    finto.entrate.append(riga("TRANSFER", 10.0, t3 - 120))
    for k in range(3):
        d.tick(t3 + 60 * k)
    assert d.carica()["versamento"]["saldo"] == 910.0
    n = len(_post(finto))
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))                                           # il lunedì: il versato entra
    assert not [q for q in _post(finto)[n:] if q["type"] == "MARKET" and q.get("reduceOnly") == "true"]   # nessuna chiusura
    st = d.carica()
    assert abs(float(st["massimo"]) - 1300.0 * 910 / 900) < 0.01 and st["massimo_dal"] == dal
    assert abs(fb.get_rtdb("/conto_vero/massimo")["valore"] - 1300.0 * 910 / 900) < 0.01
    assert fb.get_rtdb("/conto_vero/massimo")["dal"] == dal
    d.tick(_giorno(M2, 1, 400))
    assert abs(fb.get_rtdb("/conto_vero/stato")["stop_a"] - 0.65 * 1300.0 * 910 / 900) < 0.01


def test_prelievo_piccolo_lo_stop_resta_alla_stessa_distanza(tmp_path, monkeypatch):
    """Revisione del 3 dicembre 2026, C287 per il prelievo (prova V16): il conto sale a 1.300 e scende a 900 (stop a 845); il
    proprietario preleva 10 USDT. Il lunedì la fase nuova chiude tutto e riparte da 890, ma il massimo dello stop e il capitale di
    partenza restano quelli di prima ridotti di 890/900: massimo circa 1.285,6, stop circa 835,6 (prima del 3 dicembre il massimo
    ripartiva da 890 e lo stop da 578,5)."""
    from tests.test_demo_binance import _attese
    _attese(monkeypatch)
    finto = T._Vero()
    finto.equity, finto.posizioni_vive = "1000", True
    d, fb, finto = T._conto(tmp_path, monkeypatch, finto, capitale=None)
    _f5(tmp_path, M0)
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    d.tick(_giorno(M1, 1, 400))

    def riga(tipo, importo, t):
        return (tipo, int(t * 1000), importo, "USDT")
    t = _giorno(M1 + 1, 10)
    finto.equity = "1300"
    finto.entrate.append(riga("REALIZED_PNL", 300.0, t - 600))
    d.tick(t)
    d.tick(t + 3700)
    t2 = _giorno(M1 + 3, 10)
    finto.equity = "900"
    finto.entrate.append(riga("REALIZED_PNL", -400.0, t2 - 600))
    d.tick(t2)
    d.tick(t2 + 3700)
    dal = d.carica()["massimo_dal"]
    t3 = _giorno(M1 + 5, 10)
    finto.equity = "890"
    finto.entrate.append(riga("TRANSFER", -10.0, t3 - 120))
    for k in range(3):
        d.tick(t3 + 60 * k)
    assert d.carica()["prelievo"]["saldo"] == 890.0
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))                                           # il lunedì: fase nuova del prelievo
    st = d.carica()
    cr = fb.get_rtdb("/conto_vero/conto_ridotto")
    assert cr["perche"] == "prelievo" and cr["capitale"] == 890.0
    assert abs(float(st["massimo"]) - 1300.0 * 890 / 900) < 0.05 and st["massimo_dal"] == dal
    assert abs(float(st["capitale_iniziale"]) - 1000.0 * 890 / 900) < 0.05
    assert abs(fb.get_rtdb("/conto_vero/massimo")["valore"] - 1300.0 * 890 / 900) < 0.05
    d.tick(_giorno(M2, 1, 400))
    assert abs(fb.get_rtdb("/conto_vero/stato")["stop_a"] - 0.65 * 1300.0 * 890 / 900) < 0.05


def test_due_prelievi_nella_stessa_settimana_contano_tutti_e_due(tmp_path, monkeypatch):
    """Revisione del 3 dicembre, C298 (prova W2): prelievi di 10 e poi di 100 nella stessa settimana da 900. Il prelevato si misura
    alla decisione (110), non alla prima lettura (10): massimo dello stop 1.300 × 790/900, non 1.300 × 890/900."""
    from tests.test_demo_binance import _attese
    _attese(monkeypatch)
    finto = T._Vero()
    finto.equity, finto.posizioni_vive = "1000", True
    d, fb, finto = T._conto(tmp_path, monkeypatch, finto, capitale=None)
    _f5(tmp_path, M0)
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    d.tick(_giorno(M1, 1, 400))

    def riga(tipo, importo, t):
        return (tipo, int(t * 1000), importo, "USDT")
    t = _giorno(M1 + 1, 10)
    finto.equity = "1300"
    finto.entrate.append(riga("REALIZED_PNL", 300.0, t - 600))
    d.tick(t)
    d.tick(t + 3700)
    t2 = _giorno(M1 + 3, 10)
    finto.equity = "900"
    finto.entrate.append(riga("REALIZED_PNL", -400.0, t2 - 600))
    d.tick(t2)
    d.tick(t2 + 3700)
    t3 = _giorno(M1 + 4, 10)
    finto.equity = "890"
    finto.entrate.append(riga("TRANSFER", -10.0, t3 - 120))
    for k in range(3):
        d.tick(t3 + 60 * k)
    t4 = _giorno(M1 + 5, 10)
    finto.equity = "790"
    finto.entrate.append(riga("TRANSFER", -100.0, t4 - 120))
    for k in range(3):
        d.tick(t4 + 60 * k)
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    cr = fb.get_rtdb("/conto_vero/conto_ridotto")
    assert cr["perche"] == "prelievo" and cr["capitale"] == 790.0
    assert abs(cr["prelievo_portato_avanti"]["prelevato"] - 110.0) < 0.01
    assert abs(float(d.carica()["massimo"]) - 1300.0 * 790 / 900) < 0.05
