"""Il secondo conto demo di Binance con F5 con la tendenza e il tetto (bot/portafoglio/demo_binance_2.py, `DemoF5TC`).

Il proprietario, 20 dicembre 2026: «appena revisore termina se è ok mettila in paper / demo» (revisione PASS tecnico,
`audits/reports/2026-12-20-PROVA282.md`), poi il secondo conto demo con le sue chiavi. Qui: solo `demo-fapi.binance.com`, le chiavi
con i nomi nuovi, file, rami, interruttori e comandi suoi (diversi dal primo demo e dal conto vero), la decisione del paper F5TC, la
settimana di F5 (una decisione di 3 giorni fa vale, una di 9 giorni no), lo stop e la ripartenza da sola il lunedì dopo, un giro
completo con il Binance finto dei test del primo demo (che rifiuta ogni indirizzo diverso da demo-fapi)."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import hashlib
import hmac
import json
import re
from pathlib import Path
from urllib.parse import urlparse

import pytest

from bot.core.firebase_client import _InMemoryStore
from bot.main import TradingBot
from bot.portafoglio import conto_vero as cv
from bot.portafoglio import demo_binance as dm
from bot.portafoglio import demo_binance_2 as d2
from bot.portafoglio import f5
from tests.test_demo_binance import _Demo, _post

RADICE = Path(__file__).resolve().parents[1]
M0 = 20808                                    # lunedì 21 dicembre 2026
M1, M2 = M0 + 7, M0 + 14
assert f5.lunedi_di(M0) == M0
PESI = {"AUSDT": 0.30, "BUSDT": -0.30}        # come il paper F5TC: al 300%, nessuna moneta sopra il 30% del capitale


def _giorno(g, ore=0.0, sec=360):
    return g * 86400.0 + ore * 3600 + sec


def _decisione(tmp_path, lunedi, pesi=None):
    """Lo stato del paper F5TC con le chiavi che il conto legge (`ultimo_lunedi`, `pesi`), come lo scrive `PaperF5.ribilancia`."""
    (tmp_path / "paper_f5tb.json").write_text(json.dumps({"ultimo_lunedi": lunedi, "pesi": pesi or PESI, "quantita": {},
                                                          "lunghi": ["AUSDT"], "corti": ["BUSDT"]}))


def _demo2(tmp_path, finto=None, lunedi=M0, capitale=None):
    fb = _InMemoryStore()
    finto = finto or _Demo()
    (tmp_path / "acceso").write_text("si")
    if capitale is not None:
        (tmp_path / "capitale").write_text(capitale)
    _decisione(tmp_path, lunedi)
    avvisi: list = []
    d = d2.DemoF5TC(fb, cliente=d2.ClienteDemo2("chiave", "segreto", http=finto), file_stato=tmp_path / "st.json",
                    file_decisione=tmp_path / "paper_f5tb.json", interruttore=tmp_path / "acceso", file_chiudi=tmp_path / "chiudi",
                    file_riparti=tmp_path / "riparti", file_capitale=tmp_path / "capitale", avvisa=avvisi.append)
    d.avvisi = avvisi
    return d, fb, finto


def _limiti(finto, da=0):
    return [q for q in _post(finto)[da:] if q.get("type") == "LIMIT"]


# ---- solo demo-fapi.binance.com, solo il suo cliente ----
def test_solo_demo_fapi_e_solo_il_suo_cliente(tmp_path, monkeypatch):
    assert urlparse(d2.ClienteDemo2._url("/fapi/v1/order")).hostname == "demo-fapi.binance.com"
    monkeypatch.setattr(dm, "DEMO", "https://fapi.binance.com")       # anche se qualcuno cambiasse l'indirizzo del demo
    with pytest.raises(ValueError):
        d2.ClienteDemo2._url("/fapi/v1/order")
    monkeypatch.undo()
    for altro in (cv.ClienteVero("k", "s"), dm.ClienteDemo("k", "s")):  # né il cliente del conto vero né quello del primo demo
        with pytest.raises(TypeError):
            d2.DemoF5TC(None, cliente=altro)
    d, fb, finto = _demo2(tmp_path)                     # il finto rifiuta ogni indirizzo diverso da demo-fapi
    d.tick(_giorno(M0))
    d.tick(_giorno(M0, 1, 400))
    assert finto.chiamate and {p for _, p, _ in finto.chiamate} >= {"/fapi/v2/account", "/fapi/v1/order"}


def test_le_chiavi_solo_con_i_nomi_nuovi(tmp_path, monkeypatch):
    for nome in ("BINANCE_DEMO_API_KEY", "BINANCE_DEMO_API_SECRET", "BINANCE_API_KEY", "BINANCE_API_SECRET"):
        monkeypatch.setenv(nome, "di_un_altro_conto")
    monkeypatch.setenv("BINANCE_DEMO_PRIVATE_KEY_PATH", str(tmp_path / "chiave.pem"))
    for nome in (d2.CHIAVE_ENV, d2.SEGRETO_ENV):
        monkeypatch.delenv(nome, raising=False)
    fb = _InMemoryStore()
    (tmp_path / "acceso").write_text("si")
    d = d2.DemoF5TC(fb, file_stato=tmp_path / "st.json", file_decisione=tmp_path / "f.json", interruttore=tmp_path / "acceso")
    d.tick(_giorno(M0))                                 # con le chiavi degli altri conti: nessun cliente, nessuna richiesta
    assert d._cliente is None
    assert fb.get_rtdb("/demo_binance_2/stato")["stato"] == (
        "manca la chiave del secondo conto demo (BINANCE_DEMO2_API_KEY e BINANCE_DEMO2_API_SECRET nel .env)")
    monkeypatch.setenv("BINANCE_DEMO2_API_KEY", "chiave2")
    assert d.cliente() is None                          # la chiave senza il segreto non basta
    monkeypatch.setenv("BINANCE_DEMO2_API_SECRET", "segreto2")
    c = d.cliente()
    assert isinstance(c, d2.ClienteDemo2) and c.chiave == "chiave2"
    assert c.firma("a=1") == hmac.new(b"segreto2", b"a=1", hashlib.sha256).hexdigest()
    # nel codice del secondo demo nessun altro nome di chiave, salvo le due degli altri conti per il solo confronto (C414)
    testo = (RADICE / "bot" / "portafoglio" / "demo_binance_2.py").read_text(encoding="utf-8")
    assert set(re.findall(r'"(BINANCE_[A-Z0-9_]+)"', testo)) == {"BINANCE_DEMO2_API_KEY", "BINANCE_DEMO2_API_SECRET",
                                                                  "BINANCE_DEMO_API_KEY", "BINANCE_API_KEY"}
    righe = [r for r in testo.splitlines() if '"BINANCE_DEMO_API_KEY"' in r or '"BINANCE_API_KEY"' in r]
    assert righe == ['CHIAVI_DEGLI_ALTRI = ("BINANCE_DEMO_API_KEY", "BINANCE_API_KEY")']


# ---- tutto suo: file, ramo, interruttore, capitale, comandi; niente eventi; i limiti del demo ----
def test_file_rami_interruttori_e_comandi_suoi():
    d, g = d2.DemoF5TC(None), dm.DemoG1(None)
    assert d.NOME == "demo_binance_2" and g.NOME == "demo_binance" and cv.ContoVeroG1.NOME == "conto_vero"
    assert d.file_stato == RADICE / "data" / "demo_binance_2.json"
    assert d.interruttore == RADICE / "ops" / "demo_binance_2_acceso" == d2.DemoF5TC.INTERRUTTORE_DI_SERIE
    assert d.file_capitale == RADICE / "ops" / "demo_binance_2_capitale" == d2.DemoF5TC.FILE_CAPITALE_DI_SERIE
    assert (d.file_chiudi, d.file_riparti) == d2.DemoF5TC.FILE_COMANDI_DI_SERIE == (
        RADICE / "ops" / "demo_binance_2_chiudi_tutto", RADICE / "ops" / "demo_binance_2_riparti")
    del_primo = {g.file_stato, g.interruttore, g.file_capitale, g.file_chiudi, g.file_riparti, g.file_g1, g.interruttore_eventi}
    del_vero = {cv.FILE_STATO, cv.INTERRUTTORE, cv.FILE_CAPITALE, cv.FILE_CHIUDI, cv.FILE_STRATEGIA, cv.FILE_PAPER_F5}
    for f in (d.file_stato, d.interruttore, d.file_capitale, d.file_chiudi, d.file_riparti, d.file_g1, d.interruttore_eventi):
        assert f not in del_primo | del_vero, f
    assert (d.COMANDO_CHIUDI, d.COMANDO_RIPARTI) == ("/commands/demo_binance_2_chiudi_tutto", "/commands/demo_binance_2_riparti")
    assert not {d.COMANDO_CHIUDI, d.COMANDO_RIPARTI} & {dm.COMANDO_CHIUDI, dm.COMANDO_RIPARTI, cv.COMANDO_CHIUDI, cv.COMANDO_RIPARTI,
                                                        cv.COMANDO_RIPARTI_CONFERMA, cv.COMANDO_VERSIONE}
    assert d.CHI_AL_TELEFONO == "Demo 2 di Binance" != g.CHI_AL_TELEFONO
    assert d.eventi_accesi() is False and d.eventi_aperti() == {}
    with pytest.raises(RuntimeError):
        d.ribilancia(None, {}, {}, M0, _giorno(M0), solo={"BTCUSDT"})
    # durante i test l'interruttore e il capitale veri del repository non contano (come per il primo demo)
    assert d.acceso() is False and d.capitale_voluto() is None
    # i limiti del primo demo, la settimana di F5 del conto vero
    assert (d.STOP_CONTO, d.PAVIMENTO_RIPARTI, d.SOMMA_PESI_MASSIMA, d.PESO_MASSIMO_MONETA, d.CAPITALE_MASSIMO, d.LEVA) == (
        g.STOP_CONTO, g.PAVIMENTO_RIPARTI, g.SOMMA_PESI_MASSIMA, 0.51, g.CAPITALE_MASSIMO, g.LEVA) == (
        0.35, 0.65, 3.5, 0.51, 10_000.0, 5) and g.PESO_MASSIMO_MONETA == 0.90            # C445: il tetto al 50% del suo paper
    assert d.DECIDE_IL_LUNEDI is True and g.DECIDE_IL_LUNEDI is False                      # C443
    assert d.ETA_MASSIMA_DECISIONE_S == cv.STRATEGIE["F5"]["eta_s"] == 8 * 86400 + 2 * 3600
    # il primo demo non cambia
    assert (dm.DemoG1.NOME, dm.DemoG1.STRATEGIA, dm.DemoG1.ETA_MASSIMA_DECISIONE_S) == ("demo_binance", "G1", 26 * 3600)
    assert not hasattr(dm.DemoG1, "RIPARTENZA_DA_SOLA")
    # i file del repository: il capitale (1.000 come il primo demo), lo stato fuori da git; l'interruttore entra solo con l'ok del
    # proprietario al riavvio (revisione del 20 dicembre 2026, C414)
    assert (RADICE / "ops" / "demo_binance_2_capitale").read_text(encoding="utf-8").strip() == "1000"
    ignorati = (RADICE / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "data/demo_binance_2.json" in ignorati and "data/demo_binance_2.tmp" in ignorati


def test_la_decisione_e_quella_del_paper_f5tb():
    assert d2.FILE_DECISIONE == f5.PaperF5TB.FILE_DI_SERIE == d2.DemoF5TC(None).file_g1
    assert d2.FILE_DECISIONE not in (dm.FILE_G1, cv.FILE_PAPER_F5, f5.PaperF5T.FILE_DI_SERIE, f5.PaperF5.FILE_DI_SERIE,
                                     f5.PaperF5TC.FILE_DI_SERIE)
    # i pesi del paper (tetto del 50% sul peso di capitale, poi al 300%) stanno nei limiti del demo
    grezzi = {"AUSDT": 0.6, "BUSDT": 0.3, "CUSDT": 0.1, "DUSDT": -0.5, "EUSDT": -0.5}
    con_tetto, _ = f5.tetto_per_moneta(grezzi, f5.PaperF5TB.TETTO, f5.PaperF5TB.ESPOSIZIONE)
    pesi = {s: w * f5.PaperF5TB.ESPOSIZIONE for s, w in con_tetto.items()}
    assert max(abs(w) for w in pesi.values()) <= 0.50 + 1e-9
    assert dm.pesi_fuori_dai_limiti(pesi, {}, somma_massima=d2.DemoF5TC.SOMMA_PESI_MASSIMA,
                                    peso_massimo=d2.DemoF5TC.PESO_MASSIMO_MONETA) is None


# ---- un giro completo con il cliente finto ----
def test_giro_completo_con_il_cliente_finto(tmp_path, monkeypatch):
    monkeypatch.setattr(dm, "ATTESA_DOPO_CHIUSURA_S", 0.0)
    monkeypatch.setattr(dm, "filtri_veri", lambda: {})  # le monete finte non sono nella copia dei filtri del conto vero
    finto = _Demo()
    finto.posizioni_vive = True                         # come Binance: un ordine eseguito muove la posizione
    d, fb, finto = _demo2(tmp_path, finto, capitale="1000")
    d.tick(_giorno(M0))                                 # lunedì 21 alle 00:06, dopo la decisione del paper F5TC
    st = d.carica()
    assert st["ultimo_giorno"] == M0 and st["conto_ridotto"]["capitale"] == 1000.0 and st["capitale_iniziale"] == 1000.0
    assert {q["symbol"]: (q["side"], q["type"], q["quantity"], q["price"]) for q in _post(finto)} == {
        "AUSDT": ("BUY", "LIMIT", "2.999", "100"), "BUSDT": ("SELL", "LIMIT", "5.999", "50.01")}
    rib = fb.get_rtdb("/demo_binance_2/ribilanciamenti/2026-12-21")
    assert rib["ordini"] == 2 and rib["entrate"] == 2
    avvio = fb.get_rtdb("/demo_binance_2/avvio")
    assert avvio["strategia"] == "F5 con la tendenza e il tetto al 50%" and avvio["file_della_decisione"] == "paper_f5tb.json"
    assert avvio["indirizzo"] == "demo-fapi.binance.com" and avvio["eventi_accesi"] is False and avvio["ripartenza_da_sola"] is True
    assert avvio["eta_massima_decisione_ore"] == 194 and avvio["somma_pesi_massima"] == 3.5
    assert fb.get_rtdb("/demo_binance_2/stato")["equity"] == 1000.0
    # funding e commissioni solo dal primo giorno di questo conto, non dal 24 ottobre del primo demo
    assert st["entrate_chiuse_fino"] == M0 - 1
    assert all(int(q["startTime"]) >= M0 * 86400_000 for m, p, q in finto.chiamate if p == "/fapi/v1/income")
    d.tick(_giorno(M0, 1, 400))                         # dopo l'ora: AUSDT eseguito a limite, BUSDT a mercato
    st = d.carica()
    assert "ordini" not in st and st["limite_eseguiti"] == 1 and st["a_mercato"] == 1
    assert [(q["symbol"], q["type"]) for q in _post(finto) if q["type"] == "MARKET"] == [("BUSDT", "MARKET")]
    # solo il suo ramo su Firebase: niente del primo demo, del conto vero o dei paper
    assert fb._rtdb and all(k.startswith(("/demo_binance_2/", "/commands/demo_binance_2_")) for k in fb._rtdb), sorted(fb._rtdb)
    assert d.avvisi == []                               # nessun allarme


# ---- la settimana di F5: compra il lunedì, una decisione di 3 giorni fa vale, una di 9 giorni no ----
def test_acceso_a_meta_settimana_compra_subito_la_decisione_del_lunedi(tmp_path):
    d, fb, finto = _demo2(tmp_path)
    d.tick(_giorno(M0 + 3, 12))                         # giovedì a mezzogiorno, la decisione di lunedì (3 giorni e mezzo fa)
    assert d.carica()["ultimo_giorno"] == M0
    assert {(q["symbol"], q["side"]) for q in _limiti(finto)} == {("AUSDT", "BUY"), ("BUSDT", "SELL")}
    assert fb.get_rtdb("/demo_binance_2/allarmi/decisione_g1") is None


def test_una_decisione_di_9_giorni_fa_non_si_esegue(tmp_path):
    d, fb, finto = _demo2(tmp_path)
    d.tick(_giorno(M0 + 9, 12))                         # mercoledì della settimana dopo: il paper non ha deciso il lunedì
    assert _post(finto) == [] and not d.carica().get("ultimo_giorno")
    allarme = fb.get_rtdb("/demo_binance_2/allarmi/decisione_g1")
    assert "F5 con la tendenza e il tetto al 50%" in allarme["testo"] and "oltre 194" in allarme["testo"]
    assert any("Demo 2 di Binance" in a for a in d.avvisi)
    _decisione(tmp_path, M1)                            # il paper riparte: la decisione di lunedì 28 (2 giorni e mezzo fa) vale
    d.tick(_giorno(M0 + 9, 13))
    assert d.carica()["ultimo_giorno"] == M1 and len(_limiti(finto)) == 2
    assert fb.get_rtdb("/demo_binance_2/allarmi/decisione_g1") is None


def test_c443_una_decisione_mai_eseguita_non_passa_al_lunedi_dopo(tmp_path):
    """C443 (24 dicembre 2026), prova V7 del revisore: il conto si sblocca il lunedì alle 00:03, prima che il paper decida. La decisione
    di sette giorni prima non si esegue (sarebbero due ribilanci in un'ora); quella nuova sì. La domenica alle 23:59 si esegue ancora."""
    d, fb, finto = _demo2(tmp_path)
    d.tick(M1 * 86400.0 + 200)                          # lunedì 28 alle 00:03: nel file la decisione del 21, mai eseguita
    assert _post(finto) == [] and not d.carica().get("ultimo_giorno")
    allarme = fb.get_rtdb("/demo_binance_2/allarmi/decisione_g1")
    assert "non è mai stata eseguita" in allarme["testo"] and "2026-12-21" in allarme["testo"]
    _decisione(tmp_path, M1)
    d.tick(_giorno(M1))
    assert d.carica()["ultimo_giorno"] == M1 and len(_limiti(finto)) == 2
    assert fb.get_rtdb("/demo_binance_2/allarmi/decisione_g1") is None


def test_c443_la_domenica_sera_la_decisione_della_settimana_si_esegue(tmp_path):
    d, fb, finto = _demo2(tmp_path)
    d.tick(M1 * 86400.0 - 60)                           # domenica 27 alle 23:59: «la settimana non si salta mai»
    assert d.carica()["ultimo_giorno"] == M0 and len(_limiti(finto)) == 2


def test_la_decisione_vale_la_settimana_e_il_lunedi_dopo_si_ribilancia(tmp_path):
    d, fb, finto = _demo2(tmp_path)
    d.tick(_giorno(M0))
    d.tick(_giorno(M0, 1, 400))
    n = len(_post(finto))
    for g in range(M0 + 1, M1):                         # martedì..domenica: niente ordini nuovi, niente allarmi
        for ore in (0, 6, 12, 18):
            d.tick(_giorno(g, ore))
    assert len(_post(finto)) == n and fb.get_rtdb("/demo_binance_2/allarmi/decisione_g1") is None
    d.tick(M1 * 86400.0 + 200)                          # lunedì 28 alle 00:03: il paper non ha ancora deciso
    assert len(_post(finto)) == n
    _decisione(tmp_path, M1, {"AUSDT": 0.30, "BUSDT": -0.20})
    d.tick(_giorno(M1))
    assert d.carica()["ultimo_giorno"] == M1 and len(_limiti(finto, n)) == 2
    assert fb.get_rtdb("/demo_binance_2/ribilanciamenti/2026-12-28")["ordini"] == 2


# ---- lo stop sul conto e la ripartenza da sola il lunedì dopo, come il conto vero ----
def _stop_di_mercoledi(tmp_path, finale="7700"):
    """Ribilancio di lunedì 21, il conto sale a 12.000 martedì e mercoledì 23 scende a ``finale``: lo stop chiude tutto."""
    finto = _Demo()
    finto.posizioni_vive = True
    d, fb, finto = _demo2(tmp_path, finto)
    d.tick(_giorno(M0))
    d.tick(_giorno(M0, 1, 400))
    finto.equity = "12000"                              # il massimo dello stop sale a 12.000
    d.tick(_giorno(M0 + 1, 10))
    finto.equity = finale
    d.tick(_giorno(M0 + 2, 10))                         # mercoledì: stop sul conto
    st = d.carica()
    assert st["fermo"]["motivo"].startswith("stop sul conto")
    d.tick(_giorno(M0 + 2, 10, 500))                    # le chiusure hanno svuotato il conto
    assert d.carica()["fermo"].get("vuoto")
    return d, fb, finto


def test_dopo_lo_stop_riparte_da_solo_e_compra_il_lunedi_dopo(tmp_path):
    d, fb, finto = _stop_di_mercoledi(tmp_path)         # 7.700: −35,8% dal massimo, sopra il pavimento (6.500)
    assert d.carica()["fermo"]["motivo"] == "stop sul conto: -35.8% dal massimo"
    assert any("riparte da solo" in a for a in d.avvisi)
    d.tick(_giorno(M0 + 2, 23))                         # lo stesso giorno dello stop: ancora fermo
    assert d.carica().get("fermo")
    d.tick(_giorno(M0 + 3, 0, 120))                     # giovedì: riparte da solo, senza «riparti»
    st = d.carica()
    assert not st.get("fermo") and st["ultimo_giorno"] == M0 + 2
    assert fb.get_rtdb("/demo_binance_2/ripartenza_da_sola")["compra_alla_decisione_dopo_il"] == "2026-12-23"
    assert any("ripartito da solo" in a for a in d.avvisi)
    n = len(_limiti(finto))
    for g in range(M0 + 3, M1):
        d.tick(_giorno(g, 12))
    assert len(_limiti(finto)) == n                     # vuoto fino al lunedì
    _decisione(tmp_path, M1)
    d.tick(_giorno(M1))
    assert len(_limiti(finto)) > n and d.carica()["ultimo_giorno"] == M1   # il lunedì dopo compra


def test_ripartenza_in_ritardo_il_lunedi_compra_la_decisione_di_quel_lunedi(tmp_path):
    """C354, come il conto vero: lo stop di domenica, la ripartenza arriva dopo la decisione del lunedì e la esegue."""
    finto = _Demo()
    finto.posizioni_vive = True
    d, fb, finto = _demo2(tmp_path, finto)
    d.tick(_giorno(M0))
    d.tick(_giorno(M0, 1, 400))
    finto.equity = "12000"
    d.tick(_giorno(M0 + 1, 10))
    finto.equity = "7700"
    d.tick(_giorno(M1 - 1, 20))                         # domenica sera: stop
    d.tick(_giorno(M1 - 1, 20, 500))
    assert d.carica()["fermo"].get("vuoto")
    _decisione(tmp_path, M1)
    n = len(_limiti(finto))
    d.tick(_giorno(M1, 0, 1800))                        # lunedì alle 00:30: riparte e compra la decisione di questo lunedì
    st = d.carica()
    assert not st.get("fermo") and st["ultimo_giorno"] == M1 and len(_limiti(finto)) > n


@pytest.mark.parametrize("come", ["dashboard", "file"])
def test_il_pulsante_premuto_da_fermo_tiene_fermo(tmp_path, come):
    d, fb, finto = _stop_di_mercoledi(tmp_path)
    if come == "dashboard":
        fb.set_rtdb(d2.COMANDO_CHIUDI, True)
    else:
        (tmp_path / "chiudi").write_text("tienilo fermo, 23 dicembre")
    d.tick(_giorno(M0 + 2, 20))
    assert d.carica()["fermo"].get("pulsante")
    n = len(_limiti(finto))
    for g in range(M0 + 3, M1 + 1):
        d.tick(_giorno(g, 0, 120)); d.tick(_giorno(g, 12))
    _decisione(tmp_path, M1)
    d.tick(_giorno(M1, 0, 600))
    assert d.carica().get("fermo") and len(_limiti(finto)) == n
    assert fb.get_rtdb("/demo_binance_2/ripartenza_da_sola") is None
    fb.set_rtdb(dm.COMANDO_RIPARTI, True)               # il «riparti» del primo demo non tocca questo conto
    d.tick(_giorno(M1, 1))
    assert d.carica().get("fermo")
    fb.set_rtdb(d2.COMANDO_RIPARTI, True)               # il suo sì: riparte e compra alla decisione dopo
    d.tick(_giorno(M1, 2))
    assert not d.carica().get("fermo") and fb.get_rtdb(d2.COMANDO_RIPARTI) is False and fb.get_rtdb(dm.COMANDO_RIPARTI) is True


def test_dopo_il_pulsante_non_riparte_da_solo(tmp_path):
    d, fb, finto = _demo2(tmp_path)
    d.tick(_giorno(M0))
    d.tick(_giorno(M0, 1, 400))
    fb.set_rtdb(d2.COMANDO_CHIUDI, True)
    d.tick(_giorno(M0 + 2, 10))
    assert d.carica()["fermo"]["motivo"] == "pulsante della dashboard"
    finto.posizioni = {s: 0.0 for s in finto.posizioni}
    for g in range(M0 + 2, M1 + 2):
        d.tick(_giorno(g, 12))
    assert d.carica().get("fermo") and fb.get_rtdb("/demo_binance_2/ripartenza_da_sola") is None


@pytest.mark.parametrize("capitale", [None, "5000"])
def test_sotto_il_pavimento_la_ripartenza_da_sola_non_riprova(tmp_path, capitale):
    d, fb, finto = _stop_di_mercoledi(tmp_path, finale="6000")   # sotto il 65% dei 10.000 di partenza
    if capitale:                                        # C351: nemmeno un capitale nuovo nel file la fa ripartire da sola
        (tmp_path / "capitale").write_text(capitale)
        d.tick(_giorno(M0 + 2, 20))
    d.tick(_giorno(M0 + 3, 0, 120))
    st = d.carica()
    assert st.get("fermo") and st["fermo"].get("ripartenza_da_sola_rifiutata")
    d.tick(_giorno(M0 + 4, 0, 120))
    _decisione(tmp_path, M1)
    n = len(_limiti(finto))
    d.tick(_giorno(M1))
    assert d.carica().get("fermo") and len(_limiti(finto)) == n      # resta fermo: serve il proprietario
    assert fb.get_rtdb("/demo_binance_2/ripartenza_da_sola") is None


def test_l_avviso_dello_stop_dice_che_riparte_da_solo():
    d = d2.DemoF5TC(None)
    assert "riparte da solo" in d._dopo_il_fermo("stop sul conto: -36.0% dal massimo")
    assert "demo_binance_2_chiudi_tutto" in d._dopo_il_fermo("stop sul conto: -36.0% dal massimo")
    assert d._dopo_il_fermo("pulsante della dashboard") == dm.DemoG1(None)._dopo_il_fermo("pulsante della dashboard")


# ---- nel bot: creato accanto agli altri, gira subito dopo il paper F5TC; un suo errore non ferma il giro ----
def test_nel_bot_un_errore_del_secondo_demo_non_ferma_il_giro(monkeypatch):
    from tests.test_main_audit import _bot_run

    class _Rotto:
        def tick(self, now):
            raise RuntimeError("guasto finto")

    b = _bot_run(monkeypatch, fermo=True)
    b.demo_f5tc = _Rotto()
    TradingBot.run(b, max_iterations=1, sleep_s=0)
    assert b.ordine == ["paper_f5", "paper_f5t", "paper_f5tc", "paper_f5tb", "conto_vero", "paper_f5tl", "paper_g1", "demo_g1", "paper_g1t",
                        "paper_g1tm", "paper_g11", "paper_g1n", "paper_eventi"]
    testo = (RADICE / "bot" / "main.py").read_text(encoding="utf-8")
    assert "self.demo_f5tc = DemoF5TC(self.fb)" in testo


# ---- C414 (revisione del 20 dicembre 2026): il secondo demo deve lavorare su un altro conto ----
def _due_demo_sullo_stesso_conto(tmp_path):
    """Il primo demo (G1) e il secondo sullo STESSO Binance finto, come con le chiavi del primo conto: G1 compra lunedì 21."""
    finto = _Demo()
    finto.posizioni_vive = True
    d, fb, finto = _demo2(tmp_path, finto)
    (tmp_path / "acceso1").write_text("si")
    (tmp_path / "g1.json").write_text(json.dumps({"ultimo_lunedi": M0, "pesi": {"AUSDT": 0.5, "BUSDT": -0.5}}))
    g1 = dm.DemoG1(fb, cliente=dm.ClienteDemo("chiave", "segreto", http=finto), file_stato=tmp_path / "st1.json",
                   file_g1=tmp_path / "g1.json", interruttore=tmp_path / "acceso1", file_chiudi=tmp_path / "chiudi1",
                   file_riparti=tmp_path / "riparti1", file_capitale=tmp_path / "capitale1", avvisa=lambda m: None)
    g1.tick(_giorno(M0, 0, 300))                        # G1 compra: AUSDT eseguito a limite, BUSDT in attesa
    assert finto.posizioni["AUSDT"] > 0 and finto.ordini
    return d, fb, finto, g1


def _solo_letture(finto, da):
    return [(m, p) for m, p, _ in finto.chiamate[da:] if m != "GET"]


def test_c414_sullo_stesso_conto_del_primo_demo_il_secondo_non_tocca_niente(tmp_path):
    d, fb, finto, g1 = _due_demo_sullo_stesso_conto(tmp_path)
    posizioni = dict(finto.posizioni)
    n = len(finto.chiamate)
    d.tick(_giorno(M0))                                 # la decisione di F5TC: niente ordini e niente chiusure
    assert _solo_letture(finto, n) == []
    allarme = fb.get_rtdb("/demo_binance_2/allarmi/conto_non_vuoto")
    assert "non è vuoto alla prima accensione" in allarme["testo"] and "AUSDT" in allarme["testo"]
    assert any("Demo 2 di Binance" in a and "conto non vuoto" in a for a in d.avvisi)
    assert fb.get_rtdb("/demo_binance_2/stato")["stato"].startswith("fermo: il conto non è vuoto")
    assert fb.get_rtdb("/demo_binance_2/acceso_dal") is None and not d.carica().get("acceso_dal")
    # né il pulsante del secondo demo, né lo stop, né il controllo del margine chiudono le posizioni di G1
    fb.set_rtdb(d2.COMANDO_CHIUDI, True)
    (tmp_path / "chiudi").write_text("chiudi tutto, 21 dicembre")
    finto.equity = "3000"
    finto.separati = {"AUSDT"}
    n = len(finto.chiamate)
    for ore in (1, 2, 3, 5):
        d.tick(_giorno(M0, ore, 900))
    assert _solo_letture(finto, n) == [] and finto.posizioni == posizioni and not d.carica().get("fermo")
    assert fb.get_rtdb("/demo_binance_2/margine") is None
    assert sum("conto non vuoto" in a for a in d.avvisi) == 1          # al telefono una volta sola
    # il primo demo intanto lavora come sempre
    g1.tick(_giorno(M0, 1, 400))
    assert fb.get_rtdb("/demo_binance/ribilanciamenti/2026-12-21")


def test_c414_conto_vuoto_si_sblocca_e_parte_normale(tmp_path):
    finto = _Demo()
    finto.posizioni["AUSDT"] = 4.0                      # qualcosa sul conto alla prima accensione
    d, fb, finto = _demo2(tmp_path, finto)
    d.tick(_giorno(M0))
    assert _post(finto) == [] and fb.get_rtdb("/demo_binance_2/allarmi/conto_non_vuoto")
    finto.posizioni["AUSDT"] = 0.0                      # il conto è vuoto: si sblocca da solo
    d.tick(_giorno(M0, 0, 600))
    st = d.carica()
    assert st["acceso_dal"] == _giorno(M0, 0, 600) and st["ultimo_giorno"] == M0 and len(_limiti(finto)) == 2
    assert fb.get_rtdb("/demo_binance_2/allarmi/conto_non_vuoto") is None
    assert fb.get_rtdb("/demo_binance_2/acceso_dal")["ora"] == _giorno(M0, 0, 600)


def test_c414_dopo_il_primo_acquisto_le_posizioni_sono_sue_anche_con_lo_stato_perso(tmp_path):
    finto = _Demo()
    finto.posizioni_vive = True
    d, fb, finto = _demo2(tmp_path, finto)
    d.tick(_giorno(M0))
    d.tick(_giorno(M0, 1, 400))
    assert d.carica().get("acceso_dal") and any(finto.posizioni.values())
    (tmp_path / "st.json").unlink()                     # il file di stato perso: l'accensione si riprende da Firebase
    d.tick(_giorno(M0, 2))
    st = d.carica()
    assert st.get("acceso_dal") and fb.get_rtdb("/demo_binance_2/allarmi/conto_non_vuoto") is None
    finto.equity = "6000"                               # e lo stop resta acceso: −40% dal massimo
    d.tick(_giorno(M0, 3))
    assert d.carica()["fermo"]["motivo"].startswith("stop sul conto")


@pytest.mark.parametrize("altra", ["BINANCE_DEMO_API_KEY", "BINANCE_API_KEY"])
def test_c414_la_chiave_di_un_altro_conto_si_rifiuta(tmp_path, monkeypatch, capsys, altra):
    for nome in ("BINANCE_DEMO_API_KEY", "BINANCE_API_KEY"):
        monkeypatch.setenv(nome, f"chiave-diversa-di-{nome}")
    monkeypatch.setenv(altra, "Kq9-chiave-del-primo-conto")
    monkeypatch.setenv(d2.CHIAVE_ENV, "Kq9-chiave-del-primo-conto")
    monkeypatch.setenv(d2.SEGRETO_ENV, "segreto2")
    fb = _InMemoryStore()
    (tmp_path / "acceso").write_text("si")
    _decisione(tmp_path, M0)
    avvisi: list = []
    d = d2.DemoF5TC(fb, file_stato=tmp_path / "st.json", file_decisione=tmp_path / "paper_f5tb.json",
                    interruttore=tmp_path / "acceso", avvisa=avvisi.append)
    d.tick(_giorno(M0))
    d.tick(_giorno(M0, 1))
    assert d.cliente() is None and d._cliente is None   # nessun cliente, nessuna richiesta a Binance
    allarme = fb.get_rtdb("/demo_binance_2/allarmi/chiave_di_un_altro_conto")
    assert altra in allarme["testo"] and fb.get_rtdb("/demo_binance_2/stato")["stato"].startswith("fermo: la chiave")
    assert len(avvisi) == 1 and "Demo 2 di Binance" in avvisi[0]
    # la chiave non si scrive mai: né su Firebase, né nel log, né al telefono
    assert "Kq9" not in json.dumps(fb._rtdb, ensure_ascii=False) and "Kq9" not in capsys.readouterr().out
    assert not any("Kq9" in a for a in avvisi)
    monkeypatch.setenv(altra, "un'altra-chiave")       # con la chiave del secondo conto (dopo un riavvio) si parte
    assert d2.DemoF5TC.chiave_di_un_altro_conto() is None
    assert isinstance(d.cliente(), d2.ClienteDemo2)


def test_c414_prima_del_primo_acquisto_niente_stop(tmp_path):
    """Con il conto vuoto e nessun acquisto ancora (la decisione non c'è), il saldo che scende non fa scattare lo stop: niente è suo."""
    d, fb, finto = _demo2(tmp_path, lunedi=0)
    d.tick(_giorno(M0 - 1, 12))
    finto.equity = "1000"                               # per esempio il saldo del demo rimesso a mano: −90%
    d.tick(_giorno(M0 - 1, 14))
    st = d.carica()
    assert not st.get("fermo") and not st.get("acceso_dal") and _post(finto) == []
