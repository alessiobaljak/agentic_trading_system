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
    for o in finto.ordini.values():                    # tutti eseguiti (a metà: C449, tests/test_conto_vero_medi_dicembre.py)
        o["eseguito"] = True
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


@pytest.mark.parametrize("sblocco", [0, 3])
def test_p5_blocco_sopra_il_lunedi_la_decisione_si_esegue_appena_finisce(tmp_path, monkeypatch, sblocco):
    """Il proprietario, 13 dicembre 2026 (`docs/da_fare_proprietario.md`, punto 8): «la settimana non si salta mai». Un blocco attivo
    alle 00:05 del lunedì (un commit nuovo non ancora approvato): la decisione della settimana si esegue appena il blocco finisce, il
    lunedì stesso alle 09:00 o il giovedì, e una volta sola; il lunedì dopo, la decisione nuova come sempre. Prima si saltava la
    settimana (14 giorni con la stessa decisione)."""
    codice = [None]
    d, fb, finto = _conto_f5(tmp_path, monkeypatch, codice=lambda: codice[0])
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    n = len(_limiti(finto))
    codice[0] = "file del codice diversi dalla versione approvata (0123abcd): bot/portafoglio/f5.py"
    d.tick(_giorno(M2 - 1, 12))                         # domenica: commit nuovo, non ancora approvato
    _f5(tmp_path, M2, {"AUSDT": 0.4, "BUSDT": -0.4})
    d.tick(_giorno(M2))                                 # lunedì 7 dicembre: bloccato
    for g in range(M2 + 1, M2 + sblocco + 1):
        d.tick(_giorno(g, 9))
    assert len(_limiti(finto)) == n
    codice[0] = None
    d.tick(_giorno(M2 + sblocco, 9, 60))                # il proprietario approva: la decisione del 7 dicembre si esegue adesso
    assert len(_limiti(finto)) == n + 2 and d.carica()["ultimo_giorno"] == M2
    assert fb.get_rtdb("/conto_vero/ribilanciamenti/2026-12-07")["ordini"] == 2
    for g in range(M2 + sblocco + 1, M3):
        d.tick(_giorno(g))
    assert len(_limiti(finto)) == n + 2                 # una volta sola
    _f5(tmp_path, M3)
    d.tick(_giorno(M3))
    assert len(_limiti(finto)) > n + 2


def test_c443_blocco_finito_il_lunedi_dopo_prima_della_decisione_nuova(tmp_path, monkeypatch, capsys):
    """C443 (24 dicembre 2026): bloccato per tutta la settimana, sbloccato il lunedì dopo alle 00:03: la decisione della settimana finita
    non si esegue, quella nuova sì, e una volta sola."""
    codice = [None]
    d, fb, finto = _conto_f5(tmp_path, monkeypatch, codice=lambda: codice[0])
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    n = len(_limiti(finto))
    for o in finto.ordini.values():
        o["eseguito"] = True
    codice[0] = "nessuna versione approvata dal proprietario"
    d.tick(_giorno(M2 - 1, 12))
    _f5(tmp_path, M2, {"AUSDT": 0.4, "BUSDT": -0.4})
    for g in range(M2, M3):
        d.tick(_giorno(g))
    codice[0] = None
    capsys.readouterr()
    d.tick(M3 * 86400.0 + 200)                          # lunedì 14 dicembre alle 00:03: nel file ancora la decisione del 7
    assert len(_limiti(finto)) == n and d.carica()["ultimo_giorno"] == M1
    assert "la settimana della decisione di F5 non eseguita è finita" in capsys.readouterr().out
    assert "non è mai stata eseguita" in fb.get_rtdb("/conto_vero/allarmi/decisione_g1")["testo"]
    _f5(tmp_path, M3, {"AUSDT": 0.3, "BUSDT": -0.3})
    d.tick(_giorno(M3))
    assert len(_limiti(finto)) == n + 2 and d.carica()["ultimo_giorno"] == M3
    assert fb.get_rtdb("/conto_vero/allarmi/decisione_g1") is None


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
    monkeypatch.setattr(_ContoVeroF5, "CAPITALE_MINIMO", 0.0)        # questa prova è a 280 USDT (il minimo ha i suoi test)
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
def test_versamento_piccolo_il_massimo_sale_della_stessa_cifra(tmp_path, monkeypatch):
    """La prova V11 del revisore: il conto sale a 1.300 e scende a 900 (stop a 845, −35% da 1.300); il proprietario versa 10 USDT. Al
    lunedì il versato si aggiunge senza chiudere niente e il massimo sale della stessa cifra (il proprietario, 13 dicembre 2026, punto 4;
    dal 4 dicembre al 13 in proporzione, C300: 1.314,44): 1.310 (nel file e su Firebase, stessa serie), stop 851,5. Con una fase nuova
    il massimo ripartirebbe da 910 e lo stop da 591,5; senza lo spostamento resterebbe 1.300 e lo stop 845."""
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
    assert abs(float(st["massimo"]) - 1310.0) < 0.01 and st["massimo_dal"] == dal
    assert abs(float(st["capitale_iniziale"]) - 1010.0) < 0.01
    assert abs(fb.get_rtdb("/conto_vero/massimo")["valore"] - 1310.0) < 0.01
    assert fb.get_rtdb("/conto_vero/massimo")["dal"] == dal
    d.tick(_giorno(M2, 1, 400))
    assert abs(fb.get_rtdb("/conto_vero/stato")["stop_a"] - 0.65 * 1310.0) < 0.01


def _sale_a_1300_e_scende_a_900(tmp_path, monkeypatch):
    """Conto da 1.000 acceso; il primo lunedì la prima fase; il conto sale a 1.300 (massimo dello stop) e scende a 900 (stop a 845)."""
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
    t = _giorno(M1 + 1, 10)
    finto.equity = "1300"
    finto.entrate.append(_riga_t("REALIZED_PNL", 300.0, t - 600))
    d.tick(t)
    d.tick(t + 3700)
    t2 = _giorno(M1 + 3, 10)
    finto.equity = "900"
    finto.entrate.append(_riga_t("REALIZED_PNL", -400.0, t2 - 600))
    d.tick(t2)
    d.tick(t2 + 3700)
    assert abs(fb.get_rtdb("/conto_vero/stato")["stop_a"] - 845.0) < 0.01
    return d, fb, finto


def test_prelievo_piccolo_capitale_massimo_e_pavimento_scendono_della_stessa_cifra_subito(tmp_path, monkeypatch):
    """Il proprietario, 13 dicembre 2026 (punto 6): il conto sale a 1.300 e scende a 900 (stop a 845); il proprietario preleva 10 USDT.
    Appena il prelievo si vede (tre letture e la riga del movimento), senza chiudere niente e senza aspettare il lunedì: capitale 890,
    massimo dello stop 1.290 e capitale di partenza 990 (meno 10, non in proporzione come dal 3 dicembre: 1.285,6 e 988,9), stop a
    838,5, una serie nuova del massimo (C362, revisione del 15 dicembre 2026: prima la stessa serie, e una scrittura persa riportava al
    riavvio il massimo di prima del prelievo). Il lunedì un ribilancio normale, niente fase nuova."""
    d, fb, finto = _sale_a_1300_e_scende_a_900(tmp_path, monkeypatch)
    dal = d.carica()["massimo_dal"]
    t3 = _giorno(M1 + 5, 10)
    finto.equity = "890"
    finto.entrate.append(_riga_t("TRANSFER", -10.0, t3 - 120))
    n = len(_post(finto))
    for k in range(3):
        d.tick(t3 + 60 * k)
    st = d.carica()
    assert not {"prelievo", "saldo_sotto", "capitale_in_attesa", "fase_nuova"} & set(st) and _post(finto)[n:] == []
    assert st["conto_ridotto"]["capitale"] == 890.0 and st["conto_ridotto"]["prelievi"] == [{"ora": t3 + 120, "usdt": 10.0}]
    assert abs(float(st["massimo"]) - 1290.0) < 1e-6 and st["massimo_dal"] == t3 + 120 != dal
    assert abs(float(st["capitale_iniziale"]) - 990.0) < 1e-6
    assert abs(fb.get_rtdb("/conto_vero/massimo")["valore"] - 1290.0) < 0.01 and fb.get_rtdb("/conto_vero/massimo")["dal"] == t3 + 120
    d.tick(t3 + 3700)
    assert abs(fb.get_rtdb("/conto_vero/stato")["stop_a"] - 0.65 * 1290.0) < 0.01
    dal_fase = fb.get_rtdb("/conto_vero/conto_ridotto")["dal"]
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))                                           # il lunedì: ribilancio normale, la fase resta
    assert fb.get_rtdb("/conto_vero/conto_ridotto")["dal"] == dal_fase and d.carica()["conto_ridotto"]["capitale"] == 890.0
    assert not [q for q in _post(finto)[n:] if q["type"] == "MARKET" and q.get("reduceOnly") == "true"]


def test_due_prelievi_nella_stessa_settimana_contano_tutti_e_due(tmp_path, monkeypatch):
    """Revisione del 3 dicembre, C298 (prova W2), con la regola del 13 dicembre: prelievi di 10 e poi di 100 nella stessa settimana da
    900. Ognuno vale appena si vede: capitale 790, massimo dello stop 1.300 − 110, capitale di partenza 1.000 − 110."""
    d, fb, finto = _sale_a_1300_e_scende_a_900(tmp_path, monkeypatch)
    t3 = _giorno(M1 + 4, 10)
    finto.equity = "890"
    finto.entrate.append(_riga_t("TRANSFER", -10.0, t3 - 120))
    for k in range(3):
        d.tick(t3 + 60 * k)
    assert abs(float(d.carica()["massimo"]) - 1290.0) < 1e-6
    t4 = _giorno(M1 + 5, 10)
    finto.equity = "790"
    finto.entrate.append(_riga_t("TRANSFER", -100.0, t4 - 120))
    for k in range(3):
        d.tick(t4 + 60 * k)
    st = d.carica()
    assert st["conto_ridotto"]["capitale"] == 790.0 and st["conto_ridotto"]["movimenti_aggiunti"] == -110.0
    assert [p["usdt"] for p in st["conto_ridotto"]["prelievi"]] == [10.0, 100.0]
    assert abs(float(st["massimo"]) - 1190.0) < 1e-6 and abs(float(st["capitale_iniziale"]) - 890.0) < 1e-6
    assert not {"prelievo", "capitale_in_attesa"} & set(st)


def test_prelievo_degli_utili_il_capitale_resta_il_saldo_e_niente_si_ferma(tmp_path, monkeypatch):
    """Il proprietario preleva quasi tutto l'utile: 1.000 di capitale, 300 di utile realizzato (saldo 1.300), prelievo di 1.100. Il
    capitale diventa il saldo (200, gli utili entrano nel capitale: non 1.000 − 1.100), il massimo 1.300 − 1.100 = 200, il capitale di
    partenza non sotto zero (0): nessun motivo «capitale fuori dal limite» che fermi le posizioni; stop a 130."""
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
    t = _giorno(M1 + 1, 10)
    finto.equity = "1300"
    finto.entrate.append(_riga_t("REALIZED_PNL", 300.0, t - 600))
    d.tick(t)
    t2 = _giorno(M1 + 2, 10)
    finto.equity = "200"
    finto.entrate.append(_riga_t("TRANSFER", -1100.0, t2 - 120))
    for k in range(3):
        d.tick(t2 + 60 * k)
    st = d.carica()
    assert st["conto_ridotto"]["capitale"] == 200.0 and st["conto_ridotto"]["redditi_nel_capitale"] == 300.0
    assert st["redditi"]["somma"] == 0.0 and float(st["massimo"]) == 200.0 and st["capitale_iniziale"] == 0.0
    d.tick(t2 + 3700)
    assert fb.get_rtdb("/conto_vero/allarmi/ordini_vietati") is None and not d.carica().get("fermo")
    assert abs(fb.get_rtdb("/conto_vero/stato")["stop_a"] - 130.0) < 0.01
    assert abs(fb.get_rtdb("/conto_vero/stato")["equity"] - 200.0) < 0.01


def test_dopo_il_prelievo_lo_stop_guarda_subito_il_valore_nuovo(tmp_path, monkeypatch):
    """Revisione del 12 dicembre, C283 (prelievo con le posizioni aperte), deciso il 13 dicembre: prima, fino al lunedì, lo stop guardava
    il valore del bot senza il prelievo (300 in più del vero). Ora, dopo il prelievo di 300 da 1.000 (capitale 700, massimo 700, stop a
    455), una perdita che porta il conto a 450 fa scattare lo stop subito, il mercoledì; prima il valore del bot era 750 e lo stop a 650
    non scattava."""
    d, fb, finto = _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    t = _giorno(M1 + 1, 10)
    finto.equity = "700"
    finto.entrate.append(_riga_t("TRANSFER", -300.0, t - 120))
    for k in range(3):
        d.tick(t + 60 * k)
    assert d.carica()["conto_ridotto"]["capitale"] == 700.0 and not d.carica().get("fermo")
    t2 = _giorno(M1 + 2, 10)
    finto.equity, finto.non_realizzato = "450", -250.0
    d.tick(t2)
    st = d.carica()
    assert st.get("fermo") and st["fermo"]["motivo"].startswith("stop sul conto")


# ---- 5 dicembre 2026: il capitale minimo (C285, C304, C306), il versamento con gli utili non realizzati (C305), i redditi in errore (C307) ----
def _riga_t(tipo, importo, t):
    return (tipo, int(t * 1000), importo, "USDT")


def _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", capitale=None, minimo=True):
    from tests.test_demo_binance import _attese
    _attese(monkeypatch)
    finto = T._Vero()
    finto.equity, finto.posizioni_vive = equity, True
    d, fb, finto = T._conto(tmp_path, monkeypatch, finto, capitale=capitale)
    if minimo:
        monkeypatch.setattr(cv.ContoVeroG1, "CAPITALE_MINIMO", cv.CAPITALE_MINIMO)   # l'aiuto dei test lo toglie: qui vale
    _f5(tmp_path, M0)
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    d.tick(_giorno(M1, 1, 400))
    return d, fb, finto


def test_minimo_la_prima_accensione_sotto_500_non_parte(tmp_path, monkeypatch):
    d, fb, finto = _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="280")
    assert _limiti(finto) == []
    assert "il conto vero non parte" in fb.get_rtdb("/conto_vero/allarmi/ordini_vietati")["testo"]


def test_minimo_un_file_sotto_il_minimo_non_vale(tmp_path, monkeypatch):
    """C306: con il file a 300 e il saldo a 1.000 F5 non gira a 300: il file non vale e l'allarme lo dice."""
    d, fb, finto = _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", capitale="300")
    assert _limiti(finto) == []
    assert "sotto il minimo" in fb.get_rtdb("/conto_vero/allarmi/capitale")["testo"]


def test_minimo_un_prelievo_sotto_il_minimo_chiude_tutto_resta_vuoto_e_riparte_con_un_versamento(tmp_path, monkeypatch):
    """C304 (prova Z2): conto da 1.000 con le posizioni aperte, prelievo di 600 a metà settimana. Il lunedì la fase nuova chiude tutto e,
    con 400 sotto il minimo, non riapre (prima il minimo bloccava anche le chiusure); l'allarme lo dice. Con un versamento di 200 il
    saldo torna a 600: il lunedì dopo si riparte con tutto."""
    d, fb, finto = _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000")
    assert _limiti(finto)
    t = _giorno(M1 + 3, 10)
    finto.equity = "400"
    finto.entrate.append(_riga_t("TRANSFER", -600.0, t - 120))
    for k in range(3):
        d.tick(t + 60 * k)
    assert d.carica()["prelievo"]["saldo"] == 400.0
    n = len(_post(finto))
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    nuovi = _post(finto)[n:]
    assert [q for q in nuovi if q["type"] == "MARKET" and q.get("reduceOnly") == "true"]      # prima si chiude tutto
    assert not [q for q in nuovi if q["type"] == "LIMIT"]                                     # e non si riapre
    assert fb.get_rtdb("/conto_vero/conto_ridotto")["capitale"] == 400.0
    d.tick(_giorno(M2, 0, 500))
    assert "sotto il minimo" in fb.get_rtdb("/conto_vero/allarmi/ordini_vietati")["testo"]
    t2 = _giorno(M2 + 3, 10)
    finto.equity = "600"
    finto.entrate.append(_riga_t("TRANSFER", 200.0, t2 - 120))
    for k in range(3):
        d.tick(t2 + 60 * k)
    assert d.carica().get("sopra_il_minimo")
    m = len(_post(finto))
    _f5(tmp_path, M3)
    d.tick(_giorno(M3))
    assert [q for q in _post(finto)[m:] if q["type"] == "LIMIT"]                               # si riparte
    cr = fb.get_rtdb("/conto_vero/conto_ridotto")
    assert cr["capitale"] == 600.0 and cr["perche"] == "saldo tornato sopra il minimo"


def test_versamento_con_utili_non_realizzati_sale_del_versato(tmp_path, monkeypatch):
    """C305 (prova Z1) con la regola del 13 dicembre (punto 4, la stessa cifra): 200 di utili non realizzati e 1.000 versati: il
    capitale di partenza sale di 1.000 (prima in proporzione sul valore con gli utili, × 2.200/1.200), qualunque sia l'utile non
    realizzato; il massimo dello stop sale di 1.000."""
    d, fb, finto = _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    iniziale = float(d.carica()["capitale_iniziale"])
    t = _giorno(M1 + 2, 10)
    finto.equity, finto.non_realizzato = "1200", 200.0
    d.tick(t)
    t2 = _giorno(M1 + 4, 10)
    finto.equity = "2200"
    finto.entrate.append(_riga_t("TRANSFER", 1000.0, t2 - 120))
    for k in range(3):
        d.tick(t2 + 60 * k)
    assert d.carica().get("versamento")
    massimo = float(d.carica()["massimo"])
    assert abs(massimo - 1200.0) < 0.01                                  # il massimo con l'utile non realizzato
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    st = d.carica()
    assert abs(float(st["capitale_iniziale"]) - (iniziale + 1000.0)) < 0.01
    assert abs(float(st["massimo"]) - (massimo + 1000.0)) < 0.01


def test_versamento_e_poi_prelievo_della_stessa_somma_riporta_lo_stop_dov_era(tmp_path, monkeypatch):
    """Il proprietario, 13 dicembre 2026 (punti 4 e 6): versamento e prelievo spostano massimo e capitale di partenza della stessa
    cifra, in su e in giù. Il conto a 1.300 dopo un massimo di 1.300, poi a 900; 500 versati (aggiunti il lunedì), poi gli stessi 500
    ripresi: massimo e capitale di partenza tornano quelli di prima (1.300 e 1.000)."""
    d, fb, finto = _sale_a_1300_e_scende_a_900(tmp_path, monkeypatch)
    prima = d.carica()
    t3 = _giorno(M1 + 5, 10)
    finto.equity = "1400"
    finto.entrate.append(_riga_t("TRANSFER", 500.0, t3 - 120))
    for k in range(3):
        d.tick(t3 + 60 * k)
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    st = d.carica()
    assert (float(st["massimo"]), float(st["capitale_iniziale"])) == (1800.0, 1500.0)
    t4 = _giorno(M2 + 2, 10)
    finto.equity = "900"
    finto.entrate.append(_riga_t("TRANSFER", -500.0, t4 - 120))
    for k in range(3):
        d.tick(t4 + 60 * k)
    st = d.carica()
    assert (float(st["massimo"]), float(st["capitale_iniziale"])) == (float(prima["massimo"]), float(prima["capitale_iniziale"]))


def test_prelievo_durante_il_fermo_vale_subito(tmp_path, monkeypatch):
    """Il conto fermo dal pulsante e vuoto; il proprietario preleva 400 da 1.000: il prelievo vale subito anche da fermo (capitale 600,
    massimo dello stop e capitale di partenza 600), così il controllo del «riparti» e lo stop dopo guardano il saldo vero."""
    d, fb, finto = _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    fb.proprietario(cv.COMANDO_CHIUDI, True)
    t = _giorno(M1 + 1, 10)
    d.tick(t)
    d.tick(t + 70)
    assert d.carica()["fermo"].get("vuoto")
    finto.equity = "600"
    finto.entrate.append(_riga_t("TRANSFER", -400.0, t + 100))
    for k in range(3):
        d.tick(t + 200 + 60 * k)
    st = d.carica()
    assert st.get("fermo") and st["conto_ridotto"]["capitale"] == 600.0
    assert (float(st["massimo"]), float(st["capitale_iniziale"])) == (600.0, 600.0)


def test_prelievo_con_i_redditi_in_errore_aspetta_poi_vale_senza_chiudere(tmp_path, monkeypatch):
    """C307 (prova Z5) con la regola del 13 dicembre: con i redditi in errore il prelievo non si misura dai movimenti, e vale la regola
    di prima (niente ordini nuovi; alla decisione la fase nuova aspetta i redditi, niente chiusure). Quando i redditi tornano leggibili
    il prelievo vale subito (capitale 900), la fase nuova si toglie e la decisione del lunedì, bloccata fin lì, si esegue senza
    chiudere niente."""
    d, fb, finto = _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", minimo=False)
    finto.redditi_rotti = True
    t = _giorno(M1 + 3, 10)
    finto.equity = "900"
    finto.entrate.append(_riga_t("TRANSFER", -100.0, t - 120))
    for k in range(3):
        d.tick(t + 60 * k)
    st = d.carica()
    assert st["prelievo"]["saldo"] == 900.0 and st["fase_nuova"]["perche"] == "prelievo" and int(st["redditi"]["errori"]) > 0
    assert "senza un prelievo nei movimenti letti" in fb.get_rtdb("/conto_vero/allarmi/ordini_vietati")["testo"]
    n = len(_post(finto))
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    assert _post(finto)[n:] == []                                                              # aspetta (C307)
    finto.redditi_rotti = False
    d.tick(_giorno(M2) + 120)
    st = d.carica()
    assert st["conto_ridotto"]["capitale"] == 900.0 and not {"prelievo", "capitale_in_attesa", "fase_nuova"} & set(st)
    nuovi = _post(finto)[n:]
    assert not [q for q in nuovi if q["type"] == "MARKET"]                                     # niente chiuso
    assert [q for q in nuovi if q["type"] == "LIMIT"] and st["ultimo_giorno"] == M2            # la decisione del lunedì si esegue


M4 = M0 + 28


def _prelievo_sotto_il_minimo(tmp_path, monkeypatch, capitale=None, preleva=600.0, resta="400"):
    """Conto da 1.000 acceso con il minimo vero; a metà della prima settimana si prelevano `preleva` USDT (saldo `resta`)."""
    d, fb, finto = _acceso_al_primo_lunedi(tmp_path, monkeypatch, equity="1000", capitale=capitale)
    t = _giorno(M1 + 3, 10)
    finto.equity = resta
    finto.entrate.append(_riga_t("TRANSFER", -preleva, t - 120))
    for k in range(3):
        d.tick(t + 60 * k)
    return d, fb, finto


def _versa(d, finto, g, importo, saldo):
    t = _giorno(g, 10)
    finto.equity = saldo
    finto.entrate.append(_riga_t("TRANSFER", importo, t - 120))
    for k in range(3):
        d.tick(t + 60 * k)


def test_minimo_chiusura_rifiutata_alla_fase_sotto_il_minimo_si_richiude(tmp_path, monkeypatch):
    """C309 (prova Z7 del 5 dicembre): alla fase nuova sotto il minimo Binance rifiuta la chiusura di BUSDT. Prima la posizione restava
    aperta per settimane con l'allarme «il conto resta vuoto»; adesso il conto si ferma (chiudi tutto) e la richiude nello stesso giro."""
    from tests.test_demo_binance import _rifiutata
    d, fb, finto = _prelievo_sotto_il_minimo(tmp_path, monkeypatch)
    assert finto.posizioni.get("BUSDT")
    n = len(_post(finto))
    finto.guasti[("POST", "/fapi/v1/order", "BUSDT")] = _rifiutata()
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    st = d.carica()
    assert "sotto il minimo" in (st.get("fermo") or {}).get("motivo", "")
    assert not any(finto.posizioni.values())                                                  # BUSDT chiusa al secondo tentativo
    assert not _limiti(finto, n)                                                              # e niente riaperto


def test_minimo_con_il_file_si_riparte_dopo_un_versamento(tmp_path, monkeypatch):
    """C310 (prova Z8 del 5 dicembre): file a 600 e saldo 1.000; un prelievo di 700 (saldo 300) svuota il conto al lunedì; con un
    versamento di 500 (saldo 800) il lunedì dopo si riparte con il capitale del file. Prima il conto restava vuoto per sempre."""
    d, fb, finto = _prelievo_sotto_il_minimo(tmp_path, monkeypatch, capitale="600", preleva=700.0, resta="300")
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    assert fb.get_rtdb("/conto_vero/conto_ridotto")["capitale"] == 300.0
    _versa(d, finto, M2 + 2, 500.0, "800")
    assert d.carica().get("sopra_il_minimo")
    n = len(_post(finto))
    _f5(tmp_path, M3)
    d.tick(_giorno(M3))
    cr = fb.get_rtdb("/conto_vero/conto_ridotto")
    assert cr["capitale"] == 600.0 and cr["perche"] == "saldo tornato sopra il minimo"
    assert _limiti(finto, n)


def test_minimo_dopo_la_ripartenza_il_lunedi_dopo_niente_fase_nuova(tmp_path, monkeypatch):
    """Prova Z9 del 5 dicembre: dopo la ripartenza (saldo tornato sopra il minimo) il lunedì seguente è un ribilancio normale: nessuna
    fase nuova, nessuna chiusura a mercato (la segnalazione `sopra_il_minimo` si toglie con la fase nuova)."""
    d, fb, finto = _prelievo_sotto_il_minimo(tmp_path, monkeypatch)
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    _versa(d, finto, M2 + 2, 300.0, "700")
    _f5(tmp_path, M3)
    d.tick(_giorno(M3))
    d.tick(_giorno(M3, 1, 400))
    dal = fb.get_rtdb("/conto_vero/conto_ridotto")["dal"]
    assert "sopra_il_minimo" not in d.carica()
    n = len(_post(finto))
    _f5(tmp_path, M4, {"AUSDT": 0.4, "BUSDT": -0.4})
    d.tick(_giorno(M4))
    assert fb.get_rtdb("/conto_vero/conto_ridotto")["dal"] == dal
    assert not [q for q in _post(finto)[n:] if q["type"] == "MARKET" and q.get("reduceOnly") == "true"]
    assert _limiti(finto, n)


def test_minimo_chiusura_rifiutata_e_lettura_fallita_si_ferma_lo_stesso(tmp_path, monkeypatch):
    """C314 (prova Z7d del sesto giro): alla fase sotto il minimo Binance rifiuta la chiusura di BUSDT e la lettura subito dopo fallisce
    (503). Prima l'errore risaliva, dal giro dopo il minimo bloccava prima del controllo e BUSDT restava aperta con l'allarme «vuoto»;
    adesso il conto si ferma e il fermo la richiude entro il minuto dopo."""
    from tests.test_demo_binance import _Risposta, _rifiutata
    d, fb, finto = _prelievo_sotto_il_minimo(tmp_path, monkeypatch)
    n = len(_post(finto))
    finto.guasti[("POST", "/fapi/v1/order", "BUSDT")] = _rifiutata()
    orig = d.parti_da_zero

    def parti_e_poi_guasto(c, st, now):
        r = orig(c, st, now)
        finto.guasti[("GET", "/fapi/v2/account", None)] = _Risposta({"code": -1001, "msg": "Internal error"}, 503)
        return r
    monkeypatch.setattr(d, "parti_da_zero", parti_e_poi_guasto)
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    assert "sotto il minimo" in (d.carica().get("fermo") or {}).get("motivo", "")
    d.tick(_giorno(M2, 0, 360 + 70))
    d.tick(_giorno(M2, 0, 360 + 140))
    assert not any(finto.posizioni.values())
    assert not _limiti(finto, n)
    assert "resta vuoto" not in ((fb.get_rtdb("/conto_vero/allarmi/ordini_vietati") or {}).get("testo") or "")


# ---- la ripartenza da sola dopo lo stop sul conto (il proprietario, 12 dicembre 2026: «va bene il lunedì dopo») ----
def _stop_di_mercoledi(tmp_path, monkeypatch, finale="270", non_realizzato=-10.0):
    """Acceso, ribilancio di lunedì 30 novembre, il conto sale a 430 e mercoledì 2 dicembre scende a ``finale``: lo stop chiude tutto."""
    finto = T._Vero()
    finto.posizioni_vive = True
    d, fb, finto = _conto_f5(tmp_path, monkeypatch, finto)
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))                                 # ribilancio del 30
    d.tick(_giorno(M1, 1, 400))                         # dopo l'ora
    finto.equity, finto.non_realizzato = "430", 150.0   # il conto sale: il massimo dello stop va a 430
    d.tick(_giorno(M1 + 1, 10))
    finto.equity, finto.non_realizzato = finale, non_realizzato
    d.tick(_giorno(M1 + 2, 10))                         # mercoledì: stop sul conto
    st = d.carica()
    assert st.get("fermo") and st["fermo"]["motivo"].startswith("stop sul conto")
    d.tick(_giorno(M1 + 2, 10, 500))                    # conto vuoto
    assert d.carica()["fermo"].get("vuoto")
    return d, fb, finto


def test_dopo_lo_stop_riparte_da_solo_e_compra_il_lunedi_dopo(tmp_path, monkeypatch):
    d, fb, finto = _stop_di_mercoledi(tmp_path, monkeypatch)
    d.tick(_giorno(M1 + 2, 23))                         # lo stesso giorno dello stop: ancora fermo
    assert d.carica().get("fermo")
    d.tick(_giorno(M1 + 3, 0, 120))                     # giovedì: riparte da solo, senza il «riparti» in due passi
    st = d.carica()
    assert not st.get("fermo") and st.get("riparti_attende_g1") and st["ultimo_giorno"] >= M1 + 2
    assert fb.get_rtdb("/conto_vero/ripartenza_da_sola")["compra_alla_decisione_dopo_il"] == "2026-12-02"
    n = len(_limiti(finto))
    for g in range(M1 + 3, M2):
        d.tick(_giorno(g, 12))
    assert len(_limiti(finto)) == n                     # vuoto fino al lunedì
    _f5(tmp_path, M2)
    d.tick(_giorno(M2))
    assert len(_limiti(finto)) > n                      # il lunedì dopo compra


def test_c354_ripartenza_in_ritardo_il_lunedi_compra_la_decisione_di_quel_lunedi(tmp_path, monkeypatch):
    """C354 (revisione del 12 dicembre; il proprietario, 13 dicembre: «la settimana non si salta mai»), prova S2: lo stop di domenica
    sera; a mezzanotte Firebase non scrive per mezz'ora (la ripartenza non può consumare il comando) e F5 decide alle 00:05. La
    ripartenza arriva alle 00:30 e compra la decisione di quel lunedì, il primo dopo il giorno dello stop (prima restava fuori fino al
    lunedì dopo)."""
    finto = T._Vero()
    finto.posizioni_vive = True
    d, fb, finto = _conto_f5(tmp_path, monkeypatch, finto)
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    d.tick(_giorno(M1, 1, 400))
    finto.equity, finto.non_realizzato = "430", 150.0
    d.tick(_giorno(M1 + 1, 10))
    finto.equity, finto.non_realizzato = "270", -10.0
    d.tick(_giorno(M2 - 1, 20))                         # domenica sera: stop sul conto
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto")
    d.tick(_giorno(M2 - 1, 20, 500))                    # conto vuoto
    assert d.carica()["fermo"].get("vuoto")
    n = len(_limiti(finto))
    fb.scritture_ferme = True
    d.tick(_giorno(M2, 0, 30))                          # la ripartenza è dovuta, ma il comando non si consuma
    assert d.carica().get("fermo")
    _f5(tmp_path, M2)
    d.tick(_giorno(M2, 0, 400))                         # F5 ha deciso: ancora fermo
    assert d.carica().get("fermo") and len(_limiti(finto)) == n
    fb.scritture_ferme = False
    d.tick(_giorno(M2, 0, 1800))                        # 00:30: riparte e compra la decisione di questo lunedì
    st = d.carica()
    assert not st.get("fermo") and st["ultimo_giorno"] == M2 and len(_limiti(finto)) > n
    assert fb.get_rtdb("/conto_vero/ripartenza_da_sola")["compra_alla_decisione_dopo_il"] == "2026-12-06"


def test_dopo_il_pulsante_non_riparte_da_solo(tmp_path, monkeypatch):
    d, fb, finto = _conto_f5(tmp_path, monkeypatch)
    d.tick(_giorno(M0 + 2, 12))
    _f5(tmp_path, M1)
    d.tick(_giorno(M1))
    d.tick(_giorno(M1, 1, 400))
    fb.proprietario(cv.COMANDO_CHIUDI, True)
    d.tick(_giorno(M1 + 2, 10))
    d.tick(_giorno(M1 + 2, 10, 500))
    for g in range(M1 + 3, M2 + 2):
        d.tick(_giorno(g, 12))
    assert d.carica().get("fermo")                      # il pulsante è un comando del proprietario: serve il suo «riparti»
    assert fb.get_rtdb("/conto_vero/ripartenza_da_sola") is None


def test_sotto_il_pavimento_la_ripartenza_da_sola_non_riprova(tmp_path, monkeypatch):
    d, fb, finto = _stop_di_mercoledi(tmp_path, monkeypatch, finale="150", non_realizzato=-130.0)   # sotto il 65% dei 280
    d.tick(_giorno(M1 + 3, 0, 120))
    st = d.carica()
    assert st.get("fermo") and st["fermo"].get("ripartenza_da_sola_rifiutata")
    d.tick(_giorno(M1 + 4, 0, 120))
    assert d.carica().get("fermo")                      # resta fermo: serve il proprietario
    assert fb.get_rtdb("/conto_vero/ripartenza_da_sola") is None


def test_la_ripartenza_da_sola_si_puo_spegnere(tmp_path, monkeypatch):
    monkeypatch.setattr(_ContoVeroF5, "RIPARTENZA_DA_SOLA", False)
    d, fb, finto = _stop_di_mercoledi(tmp_path, monkeypatch)
    d.tick(_giorno(M1 + 3, 0, 120))
    assert d.carica().get("fermo")


# ---- revisione del 12 dicembre 2026 (C350, C351) ----
@pytest.mark.parametrize("come", ["dashboard", "file"])
def test_c350_il_pulsante_premuto_da_fermo_tiene_fermo_il_conto(tmp_path, monkeypatch, come):
    d, fb, finto = _stop_di_mercoledi(tmp_path, monkeypatch)
    if come == "dashboard":
        fb.proprietario(cv.COMANDO_CHIUDI, True)
    else:
        (tmp_path / "chiudi").write_text("tienilo fermo, 2 dicembre")
    d.tick(_giorno(M1 + 2, 20))
    assert d.carica()["fermo"].get("pulsante")
    n = len(_limiti(finto))
    for g in range(M1 + 3, M2 + 1):
        d.tick(_giorno(g, 0, 120)); d.tick(_giorno(g, 12))
    _f5(tmp_path, M2)
    d.tick(_giorno(M2, 0, 600))
    assert d.carica().get("fermo") and len(_limiti(finto)) == n     # niente ripartenza da sola, niente acquisti il lunedì
    assert fb.get_rtdb("/conto_vero/ripartenza_da_sola") is None


@pytest.mark.parametrize("capitale", ["250", None])
def test_c351_sotto_il_pavimento_il_file_del_capitale_non_fa_ripartire(tmp_path, monkeypatch, capitale):
    d, fb, finto = _stop_di_mercoledi(tmp_path, monkeypatch, finale="150", non_realizzato=-130.0)   # sotto il 65% dei 280
    f = tmp_path / "conto_vero_capitale"
    if capitale is None:
        f.unlink()
    else:
        f.write_text(capitale)
    d.tick(_giorno(M1 + 2, 20))                         # il bot vede il capitale nuovo (o il file tolto) da fermo
    d.tick(_giorno(M1 + 3, 0, 120))
    st = d.carica()
    assert st.get("fermo") and st["fermo"].get("ripartenza_da_sola_rifiutata")
    n = len(_limiti(finto))
    _f5(tmp_path, M2)
    d.tick(_giorno(M2, 0, 600))
    assert d.carica().get("fermo") and len(_limiti(finto)) == n


def test_l_avviso_dello_stop_dice_che_riparte_da_solo(tmp_path, monkeypatch):
    d, fb, finto = _stop_di_mercoledi(tmp_path, monkeypatch)
    assert "riparte da solo" in d._dopo_il_fermo("stop sul conto: -37.2% dal massimo")
    assert "fino al «riparti»" in d._dopo_il_fermo("pulsante della dashboard")
