"""Gli ordini d'acquisto in attesa molto sotto il prezzo nel paper (prova 305; bot/portafoglio/paper_rete.py, 27 dicembre 2026)."""
from __future__ import annotations

import tests.conftest  # noqa: F401  (stesso isolamento della suite: prima di ogni import di bot)

import math
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse

import numpy as np
import pytest

from bot.core.firebase_client import _InMemoryStore
from bot.portafoglio import paper_rete as pr
from tests.test_borsa_finta import FILTRI, Risposta

ORA0 = 20815 * 24 + 5                          # lunedì 28 dicembre 2026, le 05:00
MONETE = [f"M{i:02d}USDT" for i in range(30)]


class Vero:
    """Il mercato vero finto: prezzi fermi a 100 con uno scarto orario dell'1%; i crolli li mette il test nelle candele a 1 minuto."""

    def __init__(self):
        self.ora = ORA0 * 3600.0 + 25
        self.prezzo = {s: 100.0 for s in MONETE}
        self.minimi = {}                        # (moneta, minuto dall'epoca) -> minimo
        self.chiamate, self.minimo_ordine, self.guasto = [], {}, None

    def __call__(self, metodo, url, headers=None, timeout=None):
        u = urlparse(url)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        assert metodo == "GET" and u.hostname == "fapi.binance.com" and u.path in pr.PERCORSI_PUBBLICI and "signature" not in q
        self.chiamate.append((u.path, q))
        if self.guasto:
            return Risposta({"msg": "x"}, self.guasto)
        if u.path.endswith("exchangeInfo"):
            f = lambda s: [dict(x, notional=str(self.minimo_ordine.get(s, 5))) if x["filterType"] == "MIN_NOTIONAL" else x for x in FILTRI]  # noqa: E731
            return Risposta({"symbols": [{"symbol": s, "status": "TRADING", "filters": f(s)} for s in self.prezzo]})
        if u.path.endswith("premiumIndex"):
            return Risposta([{"symbol": s, "markPrice": str(p)} for s, p in self.prezzo.items()])
        if u.path.endswith("bookTicker"):
            return Risposta([{"symbol": s, "bidPrice": str(p), "bidQty": "1e6", "askPrice": str(p), "askQty": "1e6"} for s, p in self.prezzo.items()])
        if u.path.endswith("klines"):
            s = q["symbol"]
            if q["interval"] == "1h":
                fine = int(q["endTime"]) // pr.UN_ORA
                ore = range(fine - int(q["limit"]) + 1, fine + 1)
                return Risposta([[h * pr.UN_ORA, "0", "0", "0", str(100.0 if h % 2 else 101.0), "0", (h + 1) * pr.UN_ORA - 1] for h in ore])
            da = int(q["startTime"]) // 60_000
            return Risposta([[m * 60_000, "100", "100", str(self.minimi.get((s, m), 100.0)), "100"] for m in range(da, da + 60)])
        return Risposta([])


def _reti(tmp_path, m=None, universo=None):
    m = m or Vero()
    (tmp_path / "acceso").write_text("si")
    fb = _InMemoryStore()
    r = pr.Reti(fb, pr.MercatoVero(http=m, orologio=lambda: m.ora), cartella=tmp_path / "c", interruttore=tmp_path / "acceso")
    fonte = SimpleNamespace(_ultimo_risultato=(20815, {}, set(), set(), 100), _ultimo_universo=list(universo or MONETE))
    return r, m, fb, fonte


def _giri(r, m, fonte, minuti):
    for _ in range(minuti):
        r.tick(m.ora, fonte)
        m.ora += 60


def _tenute(conto):
    return set(conto.borsa.posizioni())


def _ordini(conto):
    return {s for _, s, _ in conto.borsa.in_attesa()}


def _livello(k, ora=ORA0):
    return (100.0 if (ora - 1) % 2 else 101.0) * math.exp(-k * np.array([math.log(1.01), -math.log(1.01)] * 360).std(ddof=1))


def test_mette_un_ordine_per_moneta_al_livello_della_prova(tmp_path):
    r, m, fb, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)                       # 25 monete a giro per caricare la storia, poi gli ordini
    for n, (_, k, _) in pr.RETI.items():
        c = r.conti[n].borsa
        o = c.chiedi("GET", "/fapi/v1/openOrders")
        assert len(o) == 30 and {x["side"] for x in o} == {"BUY"} and all(c._carica()["leve"][s] == 5 for s in MONETE)
        prezzo = float(o[0]["price"])
        assert prezzo == pytest.approx(_livello(k), abs=0.011) and prezzo <= _livello(k) + 1e-9
        assert float(o[0]["origQty"]) * prezzo == pytest.approx(20, abs=0.11)
    assert fb.get_rtdb("/paper_come_demo/oab/stato")["stato"] == "acceso"


def test_il_livello_e_quello_del_codice_della_prova():
    """Stessa formula di `trecentocinquesima.Dati` (S1 e CPREV): scarto tipo dei 720 rendimenti fino all'ora prima."""
    import pandas as pd
    rng = np.random.default_rng(305)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 1000)))
    st = pr.StoriaOre(None)
    st.chiusure["X"] = {h: float(c[h]) for h in range(279 - 1, 1000)}
    atteso = c[999] * math.exp(-8 * np.log(pd.Series(c)).diff().rolling(720, min_periods=500).std().iloc[999])
    assert st.livello("X", 1000, 8) == pytest.approx(atteso, rel=1e-12)
    st.chiusure["Y"] = {h: float(c[h]) for h in range(600, 1000)}
    assert st.livello("Y", 1000, 8) is None and st.livello("Z", 1000, 8) is None


def test_compra_nel_crollo_e_vende_dopo_quattro_ore(tmp_path):
    r, m, fb, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)
    minuto = ORA0 * 60 + 40
    m.minimi[("M03USDT", minuto)] = 80.0
    m.minimi[("M04USDT", minuto)] = _livello(8) * 0.9998             # lo tocca appena: non basta per 8 scarti, basta per 5
    _giri(r, m, fonte, 59)
    b, c = r.conti["oab"], r.conti["oac"]
    assert _tenute(b) == {"M03USDT"} and _tenute(c) == {"M03USDT", "M04USDT"}
    q, p, dal = b.borsa.posizioni()["M03USDT"]
    assert dal == (minuto + 1) * 60_000 and p == pytest.approx(_livello(8), abs=0.011)
    assert "M03USDT" not in _ordini(b) and len(_ordini(b)) == 29    # niente ordine nuovo sulla moneta occupata
    _giri(r, m, fonte, 4 * 60 - 25)
    assert _tenute(b) == {"M03USDT"}
    _giri(r, m, fonte, 8)
    st = b.carica()
    assert _tenute(b) == set() and st["fatte"] == 1 and _tenute(c) == {"M03USDT", "M04USDT"}
    op = st["operazioni"][0]
    assert op["moneta"] == "M03USDT" and op["comprata"] == dal / 1000 and op["fuori"] == 100.0 and op["lordo"] == pytest.approx(100 / p - 1, abs=1e-6)
    assert b.borsa._carica()["saldo"] == pytest.approx(1000 + q * (100 - p) - q * p * 0.0002 - q * 100 * 0.0005)
    assert fb.get_rtdb("/paper_come_demo/oab/operazioni") == st["operazioni"]
    assert "M03USDT" not in _ordini(b)                               # di nuovo libera dall'ora piena dopo l'uscita
    m.ora = (ORA0 + 5) * 3600.0 + 20
    _giri(r, m, fonte, 1)
    assert "M03USDT" in _ordini(b)


def test_il_miglior_venditore_sotto_il_livello_compra_subito(tmp_path):
    r, m, _, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)
    m.prezzo["M07USDT"] = 60.0
    _giri(r, m, fonte, 1)
    _, p, dal = r.conti["oab"].borsa.posizioni()["M07USDT"]
    assert p == pytest.approx(_livello(8), abs=0.011) and dal / 1000 == pytest.approx(m.ora - 60, abs=1)


def test_al_cambio_d_ora_l_acquisto_ha_il_minuto_della_candela(tmp_path):
    """C487: il prezzo è ancora sotto il livello all'ora nuova, ma la candela dice che l'acquisto è di 50 minuti prima."""
    r, m, _, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)
    m.minimi[("M07USDT", ORA0 * 60 + 10)] = 60.0
    m.prezzo["M07USDT"] = 60.0
    m.ora = (ORA0 + 1) * 3600.0 + 25
    _giri(r, m, fonte, 1)
    assert r.conti["oab"].borsa.posizioni()["M07USDT"][2] == (ORA0 * 60 + 11) * 60_000


def test_un_ordine_vale_solo_la_sua_ora_anche_se_il_bot_si_ferma(tmp_path):
    r, m, _, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)
    m.minimi[("M03USDT", ORA0 * 60 + 130)] = 50.0                    # due ore dopo, con il bot fermo
    m.ora = (ORA0 + 5) * 3600.0 + 30
    _giri(r, m, fonte, 3)
    b = r.conti["oab"]
    assert _tenute(b) == set() and {h for _, _, h in b.borsa.in_attesa()} == {ORA0 + 5} and len(_ordini(b)) == 30


def test_sotto_il_minimo_non_si_ordina_e_si_scrive(tmp_path):
    m = Vero()
    m.minimo_ordine["M00USDT"] = 100
    r, m, _, fonte = _reti(tmp_path, m)
    _giri(r, m, fonte, 5)
    u = r.conti["oab"].carica()["ultima_ora"]
    assert u["sotto_il_minimo"] == ["M00USDT"] and u["ordini"] == 29 and u["durata_s"] >= 0


def test_un_conto_troppo_piccolo_o_liquidato_lo_dice(tmp_path):
    """C486."""
    m = Vero()
    m.minimo_ordine = {s: 50 for s in MONETE}
    r, m, fb, fonte = _reti(tmp_path, m)
    _giri(r, m, fonte, 65)
    assert fb.get_rtdb("/paper_come_demo/oab/stato")["stato"].startswith("fermo: il conto è troppo piccolo")
    b = r.conti["oac"].borsa
    b._carica()["liquidato"] = int(m.ora * 1000)
    b._salva()
    m.minimo_ordine = {}
    m.ora += 3600
    _giri(r, m, fonte, 3)
    assert fb.get_rtdb("/paper_come_demo/oac/stato")["stato"].startswith("liquidato") and _ordini(r.conti["oac"]) == set() and len(_ordini(r.conti["oab"])) == 30


def test_cento_acquisti_insieme_stanno_nella_garanzia_e_escono_tutti(tmp_path):
    m = Vero()
    molte = [f"N{i:03d}USDT" for i in range(100)]
    m.prezzo = {s: 100.0 for s in molte}
    r, m, _, fonte = _reti(tmp_path, m, molte)
    _giri(r, m, fonte, 5)
    c = r.conti["oab"]
    assert len(_ordini(c)) == 100
    for s in molte:
        m.prezzo[s] = 80.0
    _giri(r, m, fonte, 1)
    assert len(_tenute(c)) == 100 and c.carica()["minimo"] < 1000 and c.carica()["ultima_ora"]["rifiutati"] == []
    m.ora += 4 * 3600
    _giri(r, m, fonte, 1)
    assert _tenute(c) == set() and c.carica()["fatte"] == 100 and len(c.carica()["operazioni"]) == 100


@pytest.mark.parametrize("dove", ["bookTicker", "premiumIndex", "exchangeInfo"])
def test_una_lettura_fallita_a_meta_non_lascia_ordini_ne_posizioni_dimenticati(tmp_path, dove):
    """C480: guasto mentre si mettono gli ordini, poi un crollo: alla fine tutto quello che c'è nella borsa si vende."""
    r, m, _, fonte = _reti(tmp_path)
    vero, conta = m.__call__, [0]

    def http(metodo, url, **k):
        if dove in url:
            conta[0] += 1
            if conta[0] == 2:
                raise pr.requests.ConnectionError("giù")
        return vero(metodo, url)
    r.mercato._cliente.http = http
    scade = r.mercato._leggi

    def senza_memoria(percorso, parametri=None, vale_s=10.0):        # ogni lettura va in rete: il guasto cade a metà degli ordini
        return scade(percorso, parametri, 0.0)
    r.mercato._leggi = senza_memoria
    _giri(r, m, fonte, 6)
    assert conta[0] > 2
    for c in r.conti.values():
        assert len(_ordini(c)) == 30 and len(c.borsa.in_attesa()) == 30
    for s in MONETE:
        m.prezzo[s] = 80.0
    _giri(r, m, fonte, 1)
    m.ora += 25 * 3600
    for s in MONETE:
        m.prezzo[s] = 100.0
    _giri(r, m, fonte, 3)
    for c in r.conti.values():
        assert _tenute(c) == set() and c.carica()["fatte"] == 30


def test_un_riavvio_in_ogni_punto_non_perde_e_non_raddoppia(tmp_path):
    """C480: il processo muore a ogni salvataggio della borsa, uno per volta; alla fine un ordine per moneta."""
    for morte in range(1, 90, 7):
        t = tmp_path / str(morte)
        t.mkdir()
        r, m, _, fonte = _reti(t)
        _giri(r, m, fonte, 1)
        b, conta = r.conti["oab"].borsa, [0]
        salva = b._salva

        def muori():
            conta[0] += 1
            if conta[0] == morte:
                raise SystemExit
            salva()
        b._salva = muori
        try:
            _giri(r, m, fonte, 3)
        except SystemExit:
            pass
        r2, _, _, _ = _reti(t, m)
        m.ora += 60
        _giri(r2, m, fonte, 4)
        attesa = [s for _, s, _ in r2.conti["oab"].borsa.in_attesa()]
        assert sorted(attesa) == MONETE, morte


def test_una_vendita_rifiutata_non_ferma_le_altre(tmp_path, capsys):
    """C484: la moneta esce dal listino delle scambiabili con un passo nuovo; le altre si vendono."""
    r, m, _, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)
    for s in ("M01USDT", "M02USDT", "M05USDT"):
        m.prezzo[s] = 60.0
    _giri(r, m, fonte, 1)
    b = r.conti["oab"]
    chiedi = b.borsa.chiedi

    def rifiuta(metodo, percorso, parametri=None, firmata=False):
        if (parametri or {}).get("side") == "SELL" and parametri["symbol"] == "M02USDT":
            raise RuntimeError('POST /fapi/v1/order: 400 {"code":-1111,"msg":"Precision"}')
        return chiedi(metodo, percorso, parametri, firmata=firmata)
    b.borsa.chiedi = rifiuta
    m.ora += 4 * 3600 + 60
    _giri(r, m, fonte, 1)
    assert _tenute(b) == {"M02USDT"} and "M02USDT non venduta" in capsys.readouterr().out
    b.borsa.chiedi = chiedi
    _giri(r, m, fonte, 1)
    assert _tenute(b) == set()


def test_riavvio_universo_dal_file_e_storia_ricaricata(tmp_path):
    r, m, fb, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)
    r2 = pr.Reti(fb, pr.MercatoVero(http=m, orologio=lambda: m.ora), cartella=tmp_path / "c", interruttore=tmp_path / "acceso")
    vuota = SimpleNamespace(_ultimo_risultato=None)
    m.ora = (ORA0 + 1) * 3600.0 + 20
    _giri(r2, m, vuota, 3)
    assert {h for _, _, h in r2.conti["oab"].borsa.in_attesa()} == {ORA0 + 1} and len(_ordini(r2.conti["oab"])) == 30


def test_mercato_giu_non_perde_ordini_e_fa_poche_richieste(tmp_path):
    r, m, fb, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)
    m.minimi[("M03USDT", ORA0 * 60 + 50)] = 70.0
    m.ora = (ORA0 + 1) * 3600.0 + 10
    m.guasto = 503
    prima = len(m.chiamate)
    _giri(r, m, fonte, 5)
    assert len(m.chiamate) - prima < 80
    m.guasto = None
    m.ora += 120
    _giri(r, m, fonte, 3)
    assert _tenute(r.conti["oab"]) == {"M03USDT"} == _tenute(r.conti["oac"])


@pytest.mark.parametrize("codice", [418, 429])
def test_dopo_un_limite_di_binance_le_letture_si_fermano(tmp_path, codice):
    """C481: al massimo quelle già partite, nessun nuovo tentativo, e poi tutta l'attesa chiesta."""
    r, m, _, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)

    def limite(metodo, url, **k):
        m.chiamate.append((url, {}))
        x = Risposta({"msg": "x"}, codice)
        x.headers = {"Retry-After": "900"}
        return x
    r.mercato._cliente.http = limite
    m.ora = (ORA0 + 1) * 3600.0 + 10
    prima = len(m.chiamate)
    _giri(r, m, fonte, 10)
    assert len(m.chiamate) - prima <= 16


def test_una_lettura_persa_non_ferma_le_altre_monete(tmp_path):
    """C483: due monete su trenta non rispondono; le altre ventotto hanno il loro ordine, le due arrivano dopo."""
    r, m, _, fonte = _reti(tmp_path)
    vero, giu = m.__call__, {"M10USDT", "M11USDT"}
    _giri(r, m, fonte, 3)

    def http(metodo, url, **k):
        if any(s in url for s in giu):
            raise pr.requests.Timeout("lenta")
        return vero(metodo, url)
    r.mercato._cliente.http = http
    m.ora = (ORA0 + 1) * 3600.0 + 10
    _giri(r, m, fonte, 1)
    b = r.conti["oab"]
    nuovi = {s for _, s, h in b.borsa.in_attesa() if h == ORA0 + 1}
    assert len(nuovi) == 28 and not nuovi & giu
    giu.clear()
    _giri(r, m, fonte, 2)
    assert {s for _, s, h in b.borsa.in_attesa() if h == ORA0 + 1} == set(MONETE)


def test_una_lettura_lenta_ha_un_tetto(tmp_path, monkeypatch):
    """C482: oltre il tetto le letture non ancora partite aspettano il giro dopo."""
    monkeypatch.setattr(pr, "TETTO_MOLTE_S", 0.2)
    m = Vero()

    def lento(metodo, url, **k):
        pr.time.sleep(0.05)
        return m(metodo, url)
    mercato = pr.MercatoVero(http=lento, orologio=lambda: m.ora)
    t = pr.time.monotonic()
    out = mercato.molte([(i, "/fapi/v1/klines", {"symbol": "M00USDT", "interval": "1h", "endTime": ORA0 * pr.UN_ORA - 1, "limit": 2}) for i in range(200)])
    assert pr.time.monotonic() - t < 1.0 and 8 <= len(out) < 100


def test_solo_letture_pubbliche_e_spento_non_fa_niente(tmp_path):
    r, m, _, fonte = _reti(tmp_path)
    (tmp_path / "acceso").unlink()
    _giri(r, m, fonte, 3)
    assert m.chiamate == [] and not (tmp_path / "c").exists()
    with pytest.raises(ValueError):
        pr._ClienteVeroPubblico._url("/fapi/v1/order")
    for c in r.conti.values():
        with pytest.raises(RuntimeError, match="non manda richieste"):
            c.borsa.http("POST", "https://fapi.binance.com/fapi/v1/order")
        assert c.borsa.chiave == ""


def test_il_codice_resta_nel_bot_ma_i_due_conti_sono_spenti():
    """Tolte dal paper il 29 dicembre 2026 (il proprietario: «se ordini sotto non hanno passato toglile»): senza interruttore non fanno niente."""
    t = (pr.RADICE / "bot" / "main.py").read_text(encoding="utf-8")
    assert "self.reti = crea_reti(self.fb, mercato_vero)" in t and "crea_conti_paper(self.fb, mercato_vero)" in t and "self.reti.tick(time.time(), self.paper_f5, self.paper_g1, self.paper_f5tl)" in t
    assert not (pr.RADICE / "ops" / "paper_rete_acceso").exists()


def test_il_file_del_conto_rotto_e_un_errore_non_un_conto_nuovo(tmp_path, capsys):
    r, m, _, fonte = _reti(tmp_path)
    _giri(r, m, fonte, 3)
    (tmp_path / "c" / "oab.json").write_text("{rotto")
    _giri(r, m, fonte, 2)
    assert "oab] errore" in capsys.readouterr().out and (tmp_path / "c" / "oab.json").read_text() == "{rotto"
    assert len(_ordini(r.conti["oac"])) == 30
