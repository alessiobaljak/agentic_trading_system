"""La borsa finta e i conti paper che si comportano come il demo (27 dicembre 2026, richiesta del proprietario: «basta terzi conti demo»)."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import json
from urllib.parse import parse_qs, urlparse

import pytest

from bot.core.firebase_client import _InMemoryStore
from bot.portafoglio import borsa_finta as bf
from bot.portafoglio import demo_binance as dm
from bot.portafoglio import f5
from bot.portafoglio import paper_come_demo as pc

M0 = 20815                                     # lunedì 28 dicembre 2026
T0 = M0 * 86400.0 + 600                        # le 00:10
FILTRI = [{"filterType": "PRICE_FILTER", "tickSize": "0.01"}, {"filterType": "LOT_SIZE", "stepSize": "0.001", "minQty": "0.001", "maxQty": "1000"},
          {"filterType": "MARKET_LOT_SIZE", "stepSize": "0.001", "minQty": "0.001", "maxQty": "500"}, {"filterType": "MIN_NOTIONAL", "notional": "5"},
          {"filterType": "PERCENT_PRICE", "multiplierUp": "1.15", "multiplierDown": "0.85"}]


class Risposta:
    def __init__(self, dati, codice=200):
        self.dati, self.status_code, self.text, self.headers = dati, codice, json.dumps(dati), {}

    def json(self):
        return self.dati


class Mercato:
    """Le letture pubbliche di demo-fapi, con prezzi scelti dal test. Rifiuta tutto il resto."""

    def __init__(self):
        self.ora = T0
        self.mark = {"AUSDT": 100.0, "BUSDT": 50.0, "ZUSDT": 10.0}
        self.scarto = 0.0002                    # metà della forbice fra compratore e venditore
        self.stati = {"ZUSDT": "PENDING_TRADING"}
        self.candele, self.tassi, self.chiamate = {}, [], []
        self.esposta = 1e6

    def __call__(self, metodo, url, headers=None, timeout=None):
        u = urlparse(url)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        assert metodo == "GET" and u.hostname == "demo-fapi.binance.com" and u.path in bf.PERCORSI_PUBBLICI and "signature" not in q
        self.chiamate.append(u.path)
        if u.path.endswith("exchangeInfo"):
            return Risposta({"symbols": [{"symbol": s, "status": self.stati.get(s, "TRADING"), "filters": FILTRI} for s in self.mark]})
        if u.path.endswith("premiumIndex"):
            return Risposta([{"symbol": s, "markPrice": str(p)} for s, p in self.mark.items()])
        if u.path.endswith("bookTicker"):
            return Risposta([{"symbol": s, "bidPrice": str(p * (1 - self.scarto)), "bidQty": str(self.esposta), "askPrice": str(p * (1 + self.scarto)), "askQty": str(self.esposta)}
                             for s, p in self.mark.items()])
        if u.path.endswith("klines"):
            return Risposta([[t, "0", str(a), str(b), "0"] for t, a, b in self.candele.get(q["symbol"], []) if int(q["startTime"]) <= t <= int(q["endTime"])])
        return Risposta([{"symbol": s, "fundingTime": t, "fundingRate": str(r), "markPrice": str(m)} for t, s, r, m in self.tassi if int(q["startTime"]) <= t <= int(q["endTime"])])


def _cliente(tmp_path, m=None, saldo=1000.0):
    m = m or Mercato()
    c = bf.ClienteFinto("prova", tmp_path / "borsa.json", bf.MercatoDemo(http=m, orologio=lambda: m.ora), saldo)
    return c, m


def _ordine(c, s="AUSDT", lato="BUY", q="1", tipo="LIMIT", prezzo="100", **k):
    p = {"symbol": s, "side": lato, "type": tipo, "quantity": q, **k}
    if tipo == "LIMIT":
        p.update({"price": prezzo, "timeInForce": "GTC"})
    return c.chiedi("POST", "/fapi/v1/order", p, firmata=True)


def _conto(c):
    a = c.chiedi("GET", "/fapi/v2/account", firmata=True)
    return float(a["totalMarginBalance"]), float(a["totalWalletBalance"]), {x["symbol"]: float(x["positionAmt"]) for x in a["positions"] if float(x["positionAmt"])}


# ---- niente esce dalla macchina ----
def test_la_borsa_finta_fa_solo_letture_pubbliche_del_demo(tmp_path):
    c, m = _cliente(tmp_path)
    with pytest.raises(ValueError):
        c.mercato._leggi("/fapi/v1/order")
    with pytest.raises(RuntimeError, match="non manda richieste"):
        c.http("POST", "https://demo-fapi.binance.com/fapi/v1/order")
    with pytest.raises(RuntimeError, match="non conosce"):
        c.chiedi("POST", "/fapi/v1/batchOrders", {})
    with pytest.raises(RuntimeError, match="non conosce"):
        c.chiedi("POST", "/sapi/v1/capital/withdraw/apply", {})
    _ordine(c)
    _ordine(c, tipo="MARKET")
    assert set(m.chiamate) <= set(bf.PERCORSI_PUBBLICI)      # e il mercato finto rifiuta ogni metodo diverso da GET


# ---- gli ordini ----
def test_un_limite_che_attraversa_paga_da_mercato_e_uno_in_attesa_paga_meno(tmp_path):
    c, m = _cliente(tmp_path)
    assert _ordine(c, prezzo="100.02")["status"] == "FILLED"         # il venditore è a 100,02
    _, saldo, pos = _conto(c)
    assert pos == {"AUSDT": 1.0} and saldo == pytest.approx(1000 - 100.02 * bf.TAKER)
    r = _ordine(c, prezzo="99.5")
    assert r["status"] == "NEW" and len(c.chiedi("GET", "/fapi/v1/openOrders", firmata=True)) == 1
    m.candele["AUSDT"] = [(int(T0 * 1000) + 60_000, 100.1, 99.4)]
    m.ora += 180
    o = c.chiedi("GET", "/fapi/v1/order", {"symbol": "AUSDT", "orderId": r["orderId"]}, firmata=True)
    assert o["status"] == "FILLED" and float(o["avgPrice"]) == 99.5
    assert _conto(c)[1] == pytest.approx(1000 - 100.02 * bf.TAKER - 99.5 * bf.MAKER)


def test_toccare_il_prezzo_non_basta_e_l_annullo_di_un_ordine_eseguito_e_rifiutato(tmp_path):
    c, m = _cliente(tmp_path)
    r = _ordine(c, prezzo="99.5")
    m.candele["AUSDT"] = [(int(T0 * 1000) + 60_000, 100.1, 99.5)]
    m.ora += 180
    chiave = {"symbol": "AUSDT", "orderId": r["orderId"]}
    assert c.chiedi("GET", "/fapi/v1/order", chiave)["status"] == "NEW"
    m.candele["AUSDT"].append((int(T0 * 1000) + 240_000, 100.1, 99.49))
    m.ora += 180
    with pytest.raises(RuntimeError) as e:
        c.chiedi("DELETE", "/fapi/v1/order", chiave)
    assert dm.codice_d_errore(e.value) == -2011
    assert c.chiedi("GET", "/fapi/v1/order", chiave)["status"] == "FILLED"


@pytest.mark.parametrize("campi, codice", [
    (dict(s="QUSDT"), -1121), (dict(s="ZUSDT", prezzo="10"), -4140), (dict(q="0.0001"), -4003), (dict(q="0.0105"), -1111), (dict(q="2000"), -4005),
    (dict(q="0.04"), -4164), (dict(prezzo="100.005"), -4014), (dict(prezzo="116"), -4016), (dict(lato="SELL", prezzo="80"), -4024),
    (dict(q="1", reduceOnly="true"), -2022), (dict(q="300", prezzo="99"), -2019)])
def test_i_rifiuti_hanno_i_codici_di_binance_e_non_cambiano_il_conto(tmp_path, campi, codice):
    c, _ = _cliente(tmp_path)
    prima = _conto(c)
    with pytest.raises(RuntimeError) as e:
        _ordine(c, **campi)
    assert dm.codice_d_errore(e.value) == codice and _conto(c) == prima


def test_un_acquisto_molto_sotto_il_prezzo_e_ammesso(tmp_path):
    """Il limite in basso del filtro dei prezzi vale solo per le vendite (documentazione dei future di Binance)."""
    c, _ = _cliente(tmp_path)
    assert _ordine(c, prezzo="70")["status"] == "NEW"


def test_la_chiusura_sotto_il_minimo_passa_e_la_sola_riduzione_non_gira_la_posizione(tmp_path):
    c, _ = _cliente(tmp_path)
    _ordine(c, tipo="MARKET", q="0.06")
    r = _ordine(c, tipo="MARKET", lato="SELL", q="0.08", reduceOnly="true")
    assert r["status"] == "FILLED" and float(r["executedQty"]) == 0.06 and _conto(c)[2] == {}


def test_un_ordine_piu_grande_del_libro_paga_di_piu(tmp_path):
    c, m = _cliente(tmp_path)
    m.esposta = 0.5
    p = float(_ordine(c, tipo="MARKET", q="1")["avgPrice"])
    assert p == pytest.approx(100.02 * (1 + bf.OLTRE_IL_LIBRO / 2))


def test_margine_utile_e_inversione_della_posizione(tmp_path):
    c, m = _cliente(tmp_path)
    c.chiedi("POST", "/fapi/v1/leverage", {"symbol": "AUSDT", "leverage": 5})
    _ordine(c, tipo="MARKET", q="10")
    m.mark["AUSDT"] = 110.0
    m.ora += 60
    valore, saldo, _ = _conto(c)
    assert valore - saldo == pytest.approx(10 * (110 - 100.02))
    _ordine(c, tipo="MARKET", lato="SELL", q="15")
    valore, saldo, pos = _conto(c)
    vendita = 110 * (1 - m.scarto)
    assert pos == {"AUSDT": -5.0}
    assert saldo == pytest.approx(1000 - 10 * 100.02 * bf.TAKER + 10 * (vendita - 100.02) - 15 * vendita * bf.TAKER)
    assert valore == pytest.approx(saldo - 5 * (110 - vendita))


# ---- il funding ----
def test_il_funding_si_paga_sulla_posizione_dell_ora_piena(tmp_path):
    c, m = _cliente(tmp_path)
    _ordine(c, tipo="MARKET", q="2")
    prima = _conto(c)[1]
    otto = (M0 * 86400 + 8 * 3600) * 1000
    m.tassi = [(otto + 4, "AUSDT", 0.001, 101.0), (otto, "BUSDT", 0.5, 50.0)]
    m.ora = otto / 1000 + 20                                   # la prima richiesta dopo le 08:00: la foto
    assert _conto(c)[1] == pytest.approx(prima)
    _ordine(c, tipo="MARKET", lato="SELL", q="2")              # si chiude prima che il tasso sia leggibile
    chiuso = _conto(c)[1]
    m.ora = otto / 1000 + 200
    assert _conto(c)[1] == pytest.approx(chiuso - 2 * 101.0 * 0.001)
    for minuti in (6, 11, 25, 70, 200, 400):
        m.ora = otto / 1000 + 60 * minuti
        assert _conto(c)[1] == pytest.approx(chiuso - 2 * 101.0 * 0.001)      # una volta sola
    assert c._carica()["ore_funding"] == {}
    e = dm.entrate_del_conto(c, M0 * 86400_000, (M0 + 1) * 86400_000 - 1)
    assert e["funding_incassato"] == pytest.approx(-0.202) and e["commissioni_pagate"] > 0


@pytest.mark.parametrize("ritardo", [3, 10, 35, 150])
def test_un_tasso_pubblicato_in_ritardo_non_si_perde(tmp_path, ritardo):
    """C465: Binance pubblica i tassi anche molti minuti dopo l'ora, e non tutte le monete insieme."""
    c, m = _cliente(tmp_path)
    _ordine(c, tipo="MARKET", q="2")
    _ordine(c, s="BUSDT", lato="SELL", tipo="MARKET", q="4")
    prima = _conto(c)[1]
    otto = (M0 * 86400 + 8 * 3600) * 1000
    m.ora = otto / 1000 + 10
    _conto(c)
    m.tassi = [(otto, "BUSDT", 0.002, 50.0)]
    for minuto in range(1, 170):
        if minuto == ritardo:
            m.tassi.append((otto, "AUSDT", 0.001, 100.0))
        m.ora = otto / 1000 + 60 * minuto + 10
        _conto(c)
    assert _conto(c)[1] == pytest.approx(prima + 4 * 50 * 0.002 - 2 * 100 * 0.001)


def test_il_bot_fermo_dieci_ore_recupera_i_regolamenti(tmp_path):
    c, m = _cliente(tmp_path)
    _ordine(c, tipo="MARKET", q="1")
    prima = _conto(c)[1]
    m.tassi = [((M0 * 86400 + h * 3600) * 1000, "AUSDT", 0.001, 100.0) for h in (4, 8)]
    m.ora = M0 * 86400 + 10 * 3600 + 900
    assert _conto(c)[1] == pytest.approx(prima - 0.2)


def test_leggere_il_conto_non_riscrive_il_file(tmp_path):
    c, m = _cliente(tmp_path)
    _ordine(c, tipo="MARKET", q="1")
    prima = (tmp_path / "borsa.json").stat().st_mtime_ns
    for _ in range(5):
        m.ora += 60
        _conto(c)
    assert (tmp_path / "borsa.json").stat().st_mtime_ns == prima


def test_una_moneta_tolta_dal_listino_si_chiude_all_ultimo_prezzo(tmp_path):
    c, m = _cliente(tmp_path)
    _ordine(c, tipo="MARKET", q="1")
    m.mark["AUSDT"] = 120.0
    m.ora += 3600
    _conto(c)
    del m.mark["AUSDT"]
    m.ora += 700
    valore, saldo, pos = _conto(c)
    assert pos == {} and valore == saldo == pytest.approx(1000 - 100.02 * bf.TAKER + (120 - 100.02) - 120 * bf.TAKER)


def test_la_liquidazione_svuota_il_conto_e_il_saldo_non_va_sotto_zero(tmp_path):
    c, m = _cliente(tmp_path)
    c.chiedi("POST", "/fapi/v1/leverage", {"symbol": "AUSDT", "leverage": 20})
    _ordine(c, tipo="MARKET", q="150")
    m.mark["AUSDT"] = 90.0
    m.ora += 60
    valore, saldo, pos = _conto(c)
    assert pos == {} and valore == saldo == 0.0


def test_il_conto_si_ritrova_dopo_un_riavvio_e_un_file_rotto_non_diventa_un_conto_nuovo(tmp_path):
    c, m = _cliente(tmp_path)
    _ordine(c, tipo="MARKET", q="1")
    c2 = bf.ClienteFinto("prova", tmp_path / "borsa.json", c.mercato)
    assert _conto(c2) == _conto(c)
    (tmp_path / "borsa.json").write_text("{rotto")
    with pytest.raises(ValueError):
        _conto(bf.ClienteFinto("prova", tmp_path / "borsa.json", c.mercato))


# ---- i conti paper ----
class _FirebaseVero(_InMemoryStore):
    """Come il client vero: dice vero o falso, e rifiuta un percorso vuoto (C464)."""

    def set_rtdb(self, path, data):
        if not path or not str(path).strip("/"):
            return False
        super().set_rtdb(path, data)
        return True


def _conti(tmp_path, m, pesi=None, capitale="1000"):
    fb = _FirebaseVero()
    (tmp_path / "acceso").write_text("si")
    (tmp_path / "capitale").write_text(capitale)
    for n, (_, f, lunedi, _) in pc.STRATEGIE.items():
        (tmp_path / f).write_text(json.dumps({"ultimo_lunedi": M0, "pesi": pesi or {"AUSDT": 0.30, "BUSDT": -0.30}}))
    p = pc.ContiPaper(fb, bf.MercatoDemo(http=m, orologio=lambda: m.ora), cartella=tmp_path / "c", decisioni=tmp_path, interruttore=tmp_path / "acceso",
                      file_capitale=tmp_path / "capitale", ops=tmp_path)
    return p, fb


def _giri(p, m, minuti, *nomi):
    for _ in range(minuti):
        p.tick(m.ora, *nomi)
        m.ora += 60


def test_ogni_strategia_del_paper_ha_il_suo_conto_con_il_file_giusto():
    veri = {"f5": f5.PaperF5, "f5t": f5.PaperF5T, "f5tc": f5.PaperF5TC, "f5tb": f5.PaperF5TB, "f5tl": f5.PaperF5TL, "g1": f5.PaperG1, "g1t": f5.PaperG1T, "g1tm": f5.PaperG1TM,
            "g11": f5.PaperG11, "g1n": f5.PaperG1N}
    assert set(veri) == set(pc.STRATEGIE)
    for n, k in veri.items():
        assert pc.RADICE / "data" / pc.STRATEGIE[n][1] == k.FILE_DI_SERIE
        assert pc.STRATEGIE[n][2] == (not issubclass(k, f5.PaperG1))


def test_un_ribilancio_intero_come_sul_demo(tmp_path):
    """Alle 00:10 gli ordini limite da 300 USDT per moneta; dopo l'ora il resto a mercato; il conto torna con le spese."""
    m = Mercato()
    m.scarto = 0.001
    p, fb = _conti(tmp_path, m)
    m.candele["AUSDT"] = [(int(T0 * 1000) + 600_000, 100.0, 99.0)]        # A si esegue a limite, B resta e va a mercato
    _giri(p, m, 3, "f5tb")
    c = p.conti["f5tb"]._cliente
    ordini = c.chiedi("GET", "/fapi/v1/openOrders")
    assert {(o["symbol"], o["side"], float(o["origQty"])) for o in ordini} == {("AUSDT", "BUY", 3.0), ("BUSDT", "SELL", 6.0)}
    assert all(c._carica()["leve"][s] == 5 for s in ("AUSDT", "BUSDT"))
    _giri(p, m, 62, "f5tb")
    valore, saldo, pos = _conto(c)
    assert pos == {"AUSDT": 3.0, "BUSDT": -6.0} and c.chiedi("GET", "/fapi/v1/openOrders") == []
    st = fb.get_rtdb("/paper_come_demo/f5tb/stato")
    assert st["stato"] == "acceso" and st["capitale_iniziale"] == 1000 and st["limite_totali"] in (0, 2)
    assert st["conto_ridotto"] == 1000 and saldo == pytest.approx(5000 - 300 * bf.MAKER - 6 * 50 * (1 - m.scarto) * bf.TAKER, abs=1e-6)
    rib = fb.get_rtdb("/paper_come_demo/f5tb/ribilanciamenti/2026-12-28")
    lim = fb.get_rtdb("/paper_come_demo/f5tb/ribilanciamenti/2026-12-28/limite")
    assert rib["ordini"] == 2 and rib["rifiutati"] == [] and lim["eseguiti_a_limite"] == 1 and lim["a_mercato"] == 1


def test_gli_stessi_ordini_del_secondo_demo_vero(tmp_path):
    """La stessa decisione: gli ordini del conto finto sono quelli che `DemoF5TC` manda a Binance."""
    from bot.portafoglio import demo_binance_2 as d2
    from tests.test_demo_binance import _Demo, _post
    pesi = {"AUSDT": 0.2137, "BUSDT": -0.4411}
    finto = _Demo()
    finto.PREZZI = {"AUSDT": "100.0", "BUSDT": "50.0"}
    finto.equity = "1000"
    (tmp_path / "d2").mkdir()
    (tmp_path / "d2" / "p.json").write_text(json.dumps({"ultimo_lunedi": M0, "pesi": pesi}))
    (tmp_path / "d2" / "acceso").write_text("si")
    (tmp_path / "d2" / "capitale").write_text("1000")
    d = d2.DemoF5TC(_InMemoryStore(), cliente=d2.ClienteDemo2("k", "s", http=finto), file_stato=tmp_path / "d2" / "st.json", file_decisione=tmp_path / "d2" / "p.json",
                    interruttore=tmp_path / "d2" / "acceso", file_chiudi=tmp_path / "x1", file_riparti=tmp_path / "x2", file_capitale=tmp_path / "d2" / "capitale", avvisa=lambda t: None)
    d.tick(T0)
    veri = {(q["symbol"], q["side"], q["quantity"], q["price"]) for q in _post(finto) if q.get("type") == "LIMIT"}
    m = Mercato()
    p, _ = _conti(tmp_path, m, pesi)
    p.tick(m.ora, "f5tb")
    miei = {(o["symbol"], o["side"], o["origQty"], dm.testo(float(o["price"]))) for o in map(p.conti["f5tb"]._cliente._mostra, p.conti["f5tb"]._cliente._carica()["ordini"].values())}
    assert len(veri) == 2 and miei == veri


def test_lo_stop_chiude_tutto_e_il_conto_riparte_da_solo_alla_decisione_dopo(tmp_path):
    """C464: con un Firebase che risponde come quello vero, il conto riparte il giorno dopo e compra il lunedì dopo."""
    m = Mercato()
    p, fb = _conti(tmp_path, m, {"AUSDT": 0.5, "BUSDT": 0.5})
    _giri(p, m, 65, "f5tb", "g1")
    m.mark.update({"AUSDT": 120.0, "BUSDT": 60.0})             # prima sale: lo stop resta sopra il pavimento di 650
    _giri(p, m, 3, "f5tb", "g1")
    m.mark.update({"AUSDT": 76.0, "BUSDT": 38.0})
    _giri(p, m, 3, "f5tb", "g1")
    c, g = p.conti["f5tb"], p.conti["g1"]
    assert _conto(c._cliente)[2] == {} and str(c.carica()["fermo"]["motivo"]).startswith("stop sul conto")
    assert "telefono" not in (fb.get_rtdb("/paper_come_demo/f5tb/fermo") or {})
    m.ora = (M0 + 1) * 86400.0 + 600
    (tmp_path / "paper_g1.json").write_text(json.dumps({"ultimo_lunedi": M0 + 1, "pesi": {"AUSDT": 0.5}}))
    _giri(p, m, 3, "f5tb", "g1")
    assert not c.carica().get("fermo") and c._cliente._carica()["posizioni"] == {} and not c._cliente.chiedi("GET", "/fapi/v1/openOrders")
    assert len(g._cliente.chiedi("GET", "/fapi/v1/openOrders")) == 1          # G1 ha già la decisione dopo
    m.ora = (M0 + 7) * 86400.0 + 600
    (tmp_path / "paper_f5tb.json").write_text(json.dumps({"ultimo_lunedi": M0 + 7, "pesi": {"AUSDT": 0.5}}))
    _giri(p, m, 3, "f5tb")
    assert len(c._cliente.chiedi("GET", "/fapi/v1/openOrders")) == 1


def test_sotto_il_pavimento_non_riparte_da_solo_ma_con_un_capitale_nuovo_suo_si(tmp_path):
    m = Mercato()
    p, _ = _conti(tmp_path, m, {"AUSDT": 0.5, "BUSDT": 0.5})
    _giri(p, m, 65, "g1", "g11")
    m.mark.update({"AUSDT": 60.0, "BUSDT": 30.0})
    _giri(p, m, 3, "g1", "g11")
    m.ora = (M0 + 1) * 86400.0 + 600
    for f in ("paper_g1.json", "paper_g11.json"):
        (tmp_path / f).write_text(json.dumps({"ultimo_lunedi": M0 + 1, "pesi": {"AUSDT": 0.5}}))
    _giri(p, m, 3, "g1", "g11")
    assert p.conti["g1"].carica().get("fermo") and p.conti["g11"].carica().get("fermo")
    (tmp_path / "paper_come_demo_g1_capitale").write_text("999")
    (tmp_path / "paper_come_demo_g1_riparti").write_text("riparti con un capitale nuovo")
    _giri(p, m, 3, "g1", "g11")                                # ripartito: compra alla decisione dopo, come il demo
    m.ora = (M0 + 2) * 86400.0 + 600
    for f in ("paper_g1.json", "paper_g11.json"):
        (tmp_path / f).write_text(json.dumps({"ultimo_lunedi": M0 + 2, "pesi": {"AUSDT": 0.5}}))
    _giri(p, m, 4, "g1", "g11")
    assert not p.conti["g1"].carica().get("fermo") and p.conti["g1"].carica()["conto_ridotto"]["capitale"] == 999
    assert len(p.conti["g1"]._cliente.chiedi("GET", "/fapi/v1/openOrders")) == 1 and p.conti["g11"].carica().get("fermo")


def test_un_conto_sparito_non_ne_apre_uno_nuovo(tmp_path):
    m = Mercato()
    p, _ = _conti(tmp_path, m)
    _giri(p, m, 2, "f5")
    (tmp_path / "c" / "f5_borsa.json").unlink()
    p2, fb2 = _conti(tmp_path, m)
    _giri(p2, m, 2, "f5")
    assert not (tmp_path / "c" / "f5_borsa.json").exists() and "sparito" in fb2.get_rtdb("/paper_come_demo/f5/errore")["testo"]


def test_le_chiavi_nell_ambiente_non_contano(tmp_path, monkeypatch):
    for n in ("BINANCE_DEMO_API_KEY", "BINANCE_DEMO_API_SECRET", "BINANCE_DEMO2_API_KEY", "BINANCE_DEMO2_API_SECRET", "BINANCE_API_KEY"):
        monkeypatch.setenv(n, "x" * 20)
    p, _ = _conti(tmp_path, Mercato())
    for c in p.conti.values():
        assert type(c.cliente()) is bf.ClienteFinto and c.cliente().chiave == ""


def test_spento_non_fa_niente_e_un_errore_non_ferma_gli_altri(tmp_path, monkeypatch, capsys):
    m = Mercato()
    p, fb = _conti(tmp_path, m)
    (tmp_path / "acceso").unlink()
    p.tick(m.ora)
    assert m.chiamate == [] and not (tmp_path / "c").exists()
    (tmp_path / "acceso").write_text("si")
    monkeypatch.setattr(p.conti["f5"], "tick", lambda now: (_ for _ in ()).throw(RuntimeError("guasto")))
    p.tick(m.ora)
    assert "[paper_come_demo/f5] errore" in capsys.readouterr().out
    assert fb.get_rtdb("/paper_come_demo/g1n/stato")["stato"] == "acceso"
    assert m.chiamate.count("/fapi/v1/exchangeInfo") == 1 and m.chiamate.count("/fapi/v1/premiumIndex") == 1     # una lettura per tutti


class MercatoReale(Mercato):
    """Lo stesso mercato, letto da fapi: prezzi suoi, e una moneta che sul demo non c'è."""

    def __call__(self, metodo, url, headers=None, timeout=None):
        assert urlparse(url).hostname == "fapi.binance.com" and not (headers or {}).get("X-MBX-APIKEY")
        return super().__call__(metodo, url.replace("https://fapi.", "https://demo-fapi."), headers, timeout)


def test_i_due_gruppi_mercato_vero_e_gemelli_sul_demo(tmp_path, capsys):
    """Il proprietario, 28 dicembre 2026: tutte le strategie sui dati del mercato vero, G1 e F5 con la tendenza anche sui dati del demo."""
    from bot.portafoglio.paper_rete import MercatoVero
    demo_, vero = Mercato(), MercatoReale()
    vero.mark.update({"AUSDT": 110.0, "CUSDT": 20.0})
    demo_.tassi = [(M0 * 86400_000 + 8 * 3600_000, "AUSDT", 0.002, 100.0)]
    vero.tassi = [(M0 * 86400_000 + 8 * 3600_000, "AUSDT", 0.001, 110.0)]
    fb = _FirebaseVero()
    for f in ("acceso_v", "acceso_d"):
        (tmp_path / f).write_text("si")
    (tmp_path / "capitale").write_text("1000")
    for _, f, _, _ in pc.STRATEGIE.values():
        (tmp_path / f).write_text(json.dumps({"ultimo_lunedi": M0, "pesi": {"AUSDT": 0.30, "BUSDT": -0.30, "CUSDT": 0.20}}))
    posti = {"decisioni": tmp_path, "file_capitale": tmp_path / "capitale", "ops": tmp_path}
    v = pc.ContiPaper(fb, MercatoVero(http=vero, orologio=lambda: vero.ora), pc.RAMO_MERCATO, cartella=tmp_path / "v", interruttore=tmp_path / "acceso_v", **posti)
    d = pc.ContiPaper(fb, bf.MercatoDemo(http=demo_, orologio=lambda: demo_.ora), pc.RAMO, pc.GEMELLI, cartella=tmp_path / "d", interruttore=tmp_path / "acceso_d", **posti)
    assert set(v.conti) == set(pc.STRATEGIE) and set(d.conti) == {"g1", "f5tb"}
    vero.ora = demo_.ora = T0 + 9 * 3600                         # acceso in pieno lunedì: comprano tutti subito la decisione di oggi
    vero.tassi, demo_.tassi = [[(t + 8 * 3600_000, s, r, p) for t, s, r, p in x] for x in (vero.tassi, demo_.tassi)]
    for _ in range(62 + 7 * 60):
        v.tick(vero.ora, "g1", "f5", "f5tl")
        d.tick(demo_.ora, "g1", "f5", "f5tl")                    # f5 e f5tl non hanno un gemello: nessun errore
        vero.ora += 60
        demo_.ora += 60
    cv, cd = v.conti["g1"]._cliente, d.conti["g1"]._cliente
    pv, pd = _conto(cv)[2], _conto(cd)[2]
    assert set(pv) == {"AUSDT", "BUSDT", "CUSDT"} and set(pd) == {"AUSDT", "BUSDT"} and pv["AUSDT"] == pytest.approx(300 / 110, abs=0.001) and pd["AUSDT"] == 3.0
    assert _conto(v.conti["f5"]._cliente)[2] == pv == _conto(v.conti["f5tl"]._cliente)[2] and not (tmp_path / "d" / "f5.json").exists()
    fondo = lambda c: sum(x for k, x in c._carica()["redditi"].items() if k.endswith("FUNDING_FEE"))  # noqa: E731
    assert fondo(cv) == pytest.approx(-pv["AUSDT"] * 110 * 0.001) and fondo(cd) == pytest.approx(-3.0 * 100 * 0.002)
    assert cv.mercato.TAKER == 0.0005 and cd.mercato.TAKER == 0.0004
    assert fb.get_rtdb("/paper_mercato/g1/stato")["equity"] != fb.get_rtdb("/paper_come_demo/g1/stato")["equity"]
    assert fb.get_rtdb("/paper_mercato/g1/avvio")["indirizzo"].endswith("di fapi.binance.com") and "errore" not in capsys.readouterr().out


def test_i_gruppi_nascono_con_i_posti_giusti_e_il_mercato_giusto(monkeypatch, capsys):
    from bot.portafoglio.paper_rete import MercatoVero
    m = pc.crea_mercato_vero()
    a, b = pc.crea_conti_paper(_InMemoryStore(), m)
    assert (a.gruppo, b.gruppo) == ("paper_mercato", "paper_come_demo") and a.mercato is m and type(b.mercato) is bf.MercatoDemo
    for g in (a, b):
        for n, c in g.conti.items():
            assert c.interruttore == pc.RADICE / "ops" / f"{g.gruppo}_acceso" and c._capitali[1] == pc.RADICE / "ops" / f"{g.gruppo}_capitale"
            assert c._cliente.file_conto == pc.RADICE / "data" / g.gruppo / f"{n}_borsa.json" and c.NOME == f"{g.gruppo}/{n}"
            assert not c.acceso() and c._cliente.chiave == ""      # nei test l'interruttore vero non vale
    with pytest.raises(ValueError):
        pc.ContiPaper(_InMemoryStore(), bf.MercatoDemo(), pc.RAMO_MERCATO)
    with pytest.raises(ValueError):
        pc.ContiPaper(_InMemoryStore(), m, pc.RAMO)
    monkeypatch.setattr(pc, "MercatoDemo", lambda: (_ for _ in ()).throw(RuntimeError("guasto")))
    assert [g.gruppo for g in pc.crea_conti_paper(_InMemoryStore(), m)] == ["paper_mercato"] and "non creati" in capsys.readouterr().out
    assert isinstance(pc.crea_conti_paper(_InMemoryStore())[0].mercato, MercatoVero)


def test_partono_tutti_dalla_decisione_di_lunedi_28(tmp_path):
    m = Mercato()
    m.ora = T0 - 7 * 3600                                      # domenica pomeriggio: il file ha ancora la decisione di prima
    p, fb = _conti(tmp_path, m)
    for f in ("paper_f5tb.json", "paper_g1.json"):
        (tmp_path / f).write_text(json.dumps({"ultimo_lunedi": M0 - (7 if "f5" in f else 1), "pesi": {"AUSDT": 0.3, "BUSDT": -0.3}}))
    _giri(p, m, 3, "f5tb", "g1")
    assert p.conti["g1"]._cliente._carica()["ordini"] == {}
    st = fb.get_rtdb("/paper_come_demo/f5tb/stato")
    assert st["conto_ridotto"] is None and st["capitale_in_attesa"] == 1000      # la dashboard dice «compra la prima volta lunedì»
    m.ora = T0
    _giri(p, m, 2, "f5tb", "g1")
    assert p.conti["f5tb"]._cliente._carica()["ordini"] == {}
    (tmp_path / "paper_g1.json").write_text(json.dumps({"ultimo_lunedi": M0, "pesi": {"AUSDT": 0.3, "BUSDT": -0.3}}))
    _giri(p, m, 1, "f5tb", "g1")
    assert len(p.conti["g1"]._cliente._carica()["ordini"]) == 2


def test_con_il_mercato_demo_giu_si_prova_una_volta_sola_al_minuto(tmp_path):
    import requests
    m = Mercato()
    prove = []

    def giu(*a, **k):
        prove.append(1)
        raise requests.ConnectionError("giù")
    p, _ = _conti(tmp_path, m)
    p.mercato._cliente.http = giu
    p.tick(m.ora)
    assert len(prove) == 1                                     # nove conti, una richiesta sola
    m.ora += 61
    p.tick(m.ora)
    assert len(prove) == 2
    p.mercato._cliente.http = m
    m.ora += 61
    _giri(p, m, 2)
    assert all(len(c._cliente._carica()["ordini"]) == 2 for c in p.conti.values())


def test_il_bot_fa_girare_ogni_conto_subito_dopo_la_sua_decisione():
    t = (pc.RADICE / "bot" / "main.py").read_text(encoding="utf-8")
    t = t[t.index("    def run(self"):]
    posti = {n: t.index(f'"{n}"', t.index("self._conti_come_demo(")) for n in pc.STRATEGIE}
    for n in pc.STRATEGIE:
        assert posti[n] > t.index(f"self.paper_{n}.tick(")
    assert t.count("self._conti_come_demo(") == 7
    assert posti["f5tb"] > t.index("self.demo_f5tc.tick(") > t.index("self.conto_vero.tick(") and posti["g1"] > t.index("self.demo_g1.tick(")


@pytest.mark.parametrize("guasto", ["rete", 451, 503, 418])
def test_un_guasto_a_meta_ribilancio_non_perde_gli_ordini(tmp_path, guasto):
    """C466: anche un 451 o un 5xx è un guasto, non il rifiuto di un ordine."""
    import requests
    m = Mercato()
    p, _ = _conti(tmp_path, m)
    ordini = []

    def cade(metodo, url, **k):
        if "bookTicker" in url:
            ordini.append(1)
            if guasto == "rete":
                raise requests.ConnectionError("giù")
            r = Risposta({"msg": "x"}, guasto)
            r.headers = {"Retry-After": "7200"} if guasto == 418 else {}
            return r
        return m(metodo, url)
    p.mercato._cliente.http = cade
    p.tick(m.ora, "f5")
    c = p.conti["f5"]
    assert ordini and c._cliente._carica()["ordini"] == {} and int(c.carica().get("ultimo_giorno") or 0) == 0
    p.mercato._cliente.http = m
    if guasto == 418:                                          # C467: tutta l'attesa chiesta da Binance, nemmeno una lettura
        m.ora += 7000
        prima = len(m.chiamate)
        p.tick(m.ora, "f5", "g1")
        assert len(m.chiamate) == prima
    m.ora += dm.ATTESA_DOPO_ERRORE_S + 60
    _giri(p, m, 1, "f5")
    assert len(c._cliente._carica()["ordini"]) == 2 and c.carica()["ultimo_giorno"] == M0


def test_letture_troppo_lente_si_fermano_invece_di_tenere_fermo_il_bot(tmp_path):
    """C468: 7 secondi a lettura; oltre 90 secondi in 3 minuti il mercato si dichiara lento e si aspetta."""
    m = Mercato()

    def lento(metodo, url, **k):
        m.ora += 7
        return m(metodo, url)
    mercato = bf.MercatoDemo(http=lento, orologio=lambda: m.ora)
    prima = m.ora
    with pytest.raises(Exception, match="troppo lente"):
        for i in range(100):
            mercato.candele(f"X{i}USDT", int(T0 * 1000), int(T0 * 1000) + 600_000)
    assert m.ora - prima < 110


def test_il_client_di_firebase_rifiuta_un_percorso_vuoto():
    from bot.core.firebase_client import FirebaseClient
    fb = FirebaseClient.__new__(FirebaseClient)
    fb._memory, fb._live, fb._db = _InMemoryStore(), False, None
    for vuoto in (None, "", "/", " / "):
        assert fb.set_rtdb(vuoto, {"x": 1}) is False
    assert fb._memory._rtdb == {}


def test_un_riavvio_prima_del_primo_ordine_non_da_il_conto_per_sparito(tmp_path):
    """C476: il conto si scrive su file appena nasce."""
    m = Mercato()
    m.ora = T0 - 7 * 3600
    p, _ = _conti(tmp_path, m)
    _giri(p, m, 1, "f5")
    assert (tmp_path / "c" / "f5_borsa.json").exists()
    st = json.loads((tmp_path / "c" / "f5.json").read_text())
    (tmp_path / "c" / "f5.json").write_text(json.dumps({**st, "acceso_dal": m.ora}))      # fermato fra `acceso_dal` e il primo ordine
    m.ora = T0
    p2, _ = _conti(tmp_path, m)
    _giri(p2, m, 2, "f5")
    assert len(p2.conti["f5"]._cliente._carica()["ordini"]) == 2


def test_il_funding_non_leggibile_non_ferma_lo_stop(tmp_path, capsys):
    """C477: con la sola lettura del funding rotta il conto si protegge lo stesso, e il funding si conta quando torna."""
    m = Mercato()
    p, _ = _conti(tmp_path, m, {"AUSDT": 0.5, "BUSDT": 0.5})
    _giri(p, m, 65, "g1")
    c = p.conti["g1"]
    quattro = (M0 * 86400 + 4 * 3600) * 1000
    m.tassi = [(quattro, "AUSDT", 0.001, 100.0)]

    def rotto(metodo, url, **k):
        return Risposta({"msg": "x"}, 503) if "fundingRate" in url else m(metodo, url)
    p.mercato._cliente.http = rotto
    m.ora = quattro / 1000 + 130
    saldo = c._cliente._carica()["saldo"]
    _giri(p, m, 12, "g1")
    assert "si riprova fra 5 minuti" in capsys.readouterr().out and c._cliente._carica()["saldo"] == saldo
    p.mercato._cliente.http = m
    _giri(p, m, 10, "g1")
    assert c._cliente._carica()["saldo"] == pytest.approx(saldo - 5 * 100 * 0.001)
    p.mercato._cliente.http = rotto
    m.ora = quattro / 1000 + 3600 + 130
    m.mark.update({"AUSDT": 60.0, "BUSDT": 30.0})
    _giri(p, m, 8, "g1")
    assert c._cliente._carica()["posizioni"] == {} and c.carica()["fermo"]


def test_prima_del_primo_acquisto_niente_letture_dell_ora(tmp_path):
    m = Mercato()
    m.ora = T0 - 7 * 3600
    p, fb = _conti(tmp_path, m)
    (tmp_path / "paper_g1.json").write_text(json.dumps({"ultimo_lunedi": M0 - 1, "pesi": {"AUSDT": 0.3}}))
    _giri(p, m, 3, "g1")
    assert not fb.get_rtdb("/paper_come_demo/g1/ore")
