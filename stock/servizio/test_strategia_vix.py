"""Test della regola sul VIX: python -m pytest stock/servizio -q"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import strategia_vix as sv  # noqa: E402


def test_premio_come_pandas():
    import numpy as np
    import pandas as pd
    c = [100, 101, 99, 102, 103, 101, 104, 105, 103, 106, 107]
    vol = pd.Series(c).pct_change().dropna().std() * np.sqrt(252) * 100
    assert sv.premio(20.0, c) == pytest.approx(400 - vol ** 2)


def test_premio_servono_undici_chiusure():
    with pytest.raises(sv.Fermo):
        sv.premio(20.0, [100] * 10)


def test_quote_con_margine():
    assert sv.quote_da_comprare(100000, 600.0) == 163
    assert sv.quote_da_comprare(-5, 600.0) == 0
    # anche se oggi lo SPY sale dell'1,9%, la posizione resta dentro il conto
    assert 163 * 600.0 * 1.019 < 100000


def test_fermo_illeggibile_vale_come_fermo(tmp_path, monkeypatch):
    assert sv.fermo_presente(tmp_path / "manca") is False
    (tmp_path / "c").write_text("")
    assert sv.fermo_presente(tmp_path / "c") is True
    def nega(self, *a, **k):
        raise PermissionError("negato")
    monkeypatch.setattr(sv.Path, "stat", nega)
    assert sv.fermo_presente(tmp_path / "manca") is True


def test_finestra():
    from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York")
    ch = datetime(2026, 12, 14, 16, 0, tzinfo=ny)
    assert sv.in_finestra(datetime(2026, 12, 14, 15, 42, tzinfo=ny), ch)
    assert not sv.in_finestra(datetime(2026, 12, 14, 15, 50, tzinfo=ny), ch)
    assert not sv.in_finestra(datetime(2026, 12, 14, 15, 30, tzinfo=ny), ch)


def test_decidi_rifiuta_dati_vecchi():
    spy = [("2026-12-10", 100.0)] * 11
    with pytest.raises(sv.Fermo):
        sv.decidi({"2026-12-11": 15.0}, spy, "2026-12-11")


def test_vix_cboe():
    t = "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,15,16,14,15.5\n"
    assert sv.vix_cboe(t) == {"2026-12-11": 15.5}


class _Alpaca:
    """Conto demo finto. `esecuzioni`: id del cliente → ordine come lo restituisce Alpaca (stato, quote eseguite, prezzo medio)."""

    def __init__(self, posizioni, aperta=True, aperti=None, ultimo=600.0, valore="100000", esecuzioni=None, rifiuta=False):
        self.ordini, self._pos, self._aperta, self._aperti, self._ultimo = [], posizioni, aperta, aperti or [], ultimo
        self._valore, self.esecuzioni, self._rifiuta = valore, esecuzioni or {}, rifiuta

    def ultimo_prezzo(self, s):
        return self._ultimo

    def leggi(self, p, par=None):
        if p == "/v2/orders:by_client_order_id":
            return self.esecuzioni[par["client_order_id"]]
        return {"/v2/clock": {"is_open": self._aperta, "next_close": "2026-12-14T16:00:00-05:00"},
                "/v2/calendar": [{"date": "2026-12-10"}, {"date": "2026-12-11"}, {"date": "2026-12-14"}],
                "/v2/account": {"equity": self._valore},
                "/v2/positions": self._pos, "/v2/orders": self._aperti}[p]

    def ordina_alla_chiusura(self, s, q, lato, idc):
        if self._rifiuta:
            raise RuntimeError("Alpaca ordine: risposta 403")
        self.ordini.append((s, q, lato, idc))
        return {"side": lato, "status": "accepted", "id": "x"}


def _dati(simbolo, inizio, fine):
    giorni = ["2026-11-%02d" % d for d in (25, 26, 28)] + ["2026-12-%02d" % d for d in (1, 2, 3, 4, 7, 8, 9, 10, 11)]
    return {"bars": [{"t": g + "T05:00:00Z", "c": 600.0 + i * 0.1} for i, g in enumerate(giorni)]}


class _Http:
    """VIX a 15: premio positivo, segnale «dentro»."""
    vix = "15.0"

    def get(self, url, **k):
        testo = "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,15,16,14,%s\n" % self.vix

        class R:
            status_code = 200
            text = testo
        return R()


class _HttpFuori(_Http):
    vix = "0.0"   # VIX quasi zero: premio negativo, segnale «fuori»


ADESSO = datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc)   # 15:42 a New York
ID_OGGI = "vix-premio-2026-12-14"


CHIUSA_VERA = sv.CHIUSA


@pytest.fixture
def cartella(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    monkeypatch.setattr(sv, "CHIUSA", None)                      # la regola accesa; i test in fondo la spengono
    return tmp_path / "stato"


def _giro(a, cartella, http=None, fatti=None):
    return sv.giro_strategia(a, _dati, http or _Http(), ADESSO, set() if fatti is None else fatti, cartella=cartella)


def _cassa(cartella, **campi):
    c = sv.cassa_nuova("2026-12-01")
    c.update(fase="normale", **campi)
    sv.scrivi_cassa(cartella, c)
    return c


def _salvata(cartella):
    return json.loads((cartella / sv.FILE_CASSA).read_text())


def test_giro_compra_una_volta_sola(cartella):
    """Entrata con la cassa nuova da 10.000 $ su un conto da 100.000 $: 98% di 10.000 / 601,1 (la chiusura di ieri, più alta) = 16."""
    a = _Alpaca([])
    fatti = set()
    st = _giro(a, cartella, fatti=fatti)
    assert st["acceso"] and a.ordini == [("SPY", 16, "buy", ID_OGGI)] and st["cassa"]["cassa"] == 10000
    assert _salvata(cartella)["in_corso"]["quantita"] == 16 and (cartella / sv.FILE_NASCITA).exists()
    st2 = _giro(a, cartella, fatti=fatti)
    assert len(a.ordini) == 1 and st2["nota"] == "ordine di oggi già deciso"


def test_interruttore_e_posizioni_estranee(cartella):
    f = sv.INTERRUTTORE
    f.write_text("")
    with pytest.raises(sv.Fermo):
        _giro(_Alpaca([]), cartella)
    f.unlink()
    with pytest.raises(sv.Fermo):
        _giro(_Alpaca([{"symbol": "AAPL", "qty": "1"}]), cartella)


def test_prezzo_di_oggi_piu_alto_usa_il_piu_alto(cartella):
    a = _Alpaca([], ultimo=650.0)
    _giro(a, cartella)
    assert a.ordini[0][1] == 15 and 15 * 650.0 <= 10000


def test_conto_piccolo_usa_il_conto(cartella):
    a = _Alpaca([], valore="8000")
    _giro(a, cartella)
    assert a.ordini == [("SPY", 13, "buy", ID_OGGI)]   # min(10.000, 8.000): floor(7.840 / 601,1) = 13


def test_ordini_aperti_fermano(cartella):
    with pytest.raises(sv.Fermo):
        _giro(_Alpaca([], aperti=[{"id": "x"}]), cartella)


def test_dentro_e_sale_del_20_per_cento_nessun_ordine(cartella):
    """Mentre è dentro la regola non aggiusta niente: 16 quote comprate a 600, oggi a 720 (+20%, 11.520 $)."""
    _cassa(cartella, quote=16, costo=16 * 600.0)
    a = _Alpaca([{"symbol": "SPY", "qty": "16"}], ultimo=720.0)
    st = _giro(a, cartella)
    assert st["acceso"] and a.ordini == [] and st["cassa"]["valore"] == pytest.approx(10000 + 16 * 120)


def _uscita(cartella, prezzo_vendita):
    _cassa(cartella, quote=16, costo=16 * 600.0)
    a = _Alpaca([{"symbol": "SPY", "qty": "16"}])
    _giro(a, cartella, http=_HttpFuori())
    assert a.ordini == [("SPY", 16, "sell", ID_OGGI)]
    # il giro dopo legge l'esecuzione vera da Alpaca (qui lo stesso giorno, con un nuovo elenco dei giorni fatti)
    b = _Alpaca([], esecuzioni={ID_OGGI: {"status": "filled", "filled_qty": "16", "filled_avg_price": str(prezzo_vendita)}})
    st = _giro(b, cartella, http=_HttpFuori())
    assert b.ordini == [] and _salvata(cartella)["quote"] == 0 and _salvata(cartella)["in_corso"] is None
    return st["cassa"]["cassa"]


def test_uscita_con_guadagno_la_cassa_sale(cartella):
    assert _uscita(cartella, 650.0) == pytest.approx(10000 + 16 * 50)


def test_uscita_con_perdita_la_cassa_scende(cartella):
    assert _uscita(cartella, 550.0) == pytest.approx(10000 - 16 * 50)


def test_rientro_con_la_cassa_nuova(cartella):
    _cassa(cartella, cassa=10800.0)
    a = _Alpaca([])
    _giro(a, cartella)
    assert a.ordini == [("SPY", 17, "buy", ID_OGGI)]   # floor(10.800 × 0,98 / 601,1) = 17
    b = _Alpaca([{"symbol": "SPY", "qty": "17"}], esecuzioni={ID_OGGI: {"status": "filled", "filled_qty": "17", "filled_avg_price": "601"}})
    _giro(b, cartella)
    c = _salvata(cartella)
    assert b.ordini == [] and c["quote"] == 17 and c["costo"] == pytest.approx(17 * 601) and c["cassa"] == 10800


def test_primo_giro_con_42_quote_e_dentro_una_vendita_sola(cartella):
    """18 dic 2026: il conto ha 42 quote (circa 29.000 $) comprate prima della cassa; segnale «dentro» → si scende a 14, mai acquisti."""
    a = _Alpaca([{"symbol": "SPY", "qty": "42"}], ultimo=690.0, valore="29000")
    st = _giro(a, cartella)
    assert st["acceso"] and a.ordini == [("SPY", 28, "sell", ID_OGGI)]   # floor(9.800 / 690) = 14 tenute
    b = _Alpaca([{"symbol": "SPY", "qty": "14"}], ultimo=700.0, valore="29000",
                esecuzioni={ID_OGGI: {"status": "filled", "filled_qty": "28", "filled_avg_price": "690"}})
    _giro(b, cartella)
    c = _salvata(cartella)
    assert b.ordini == [] and c["fase"] == "normale" and c["quote"] == 14 and c["costo"] == pytest.approx(14 * 690) and c["cassa"] == 10000


def test_primo_giro_con_42_quote_e_fuori_vende_tutto(cartella):
    a = _Alpaca([{"symbol": "SPY", "qty": "42"}], ultimo=690.0, valore="29000")
    _giro(a, cartella, http=_HttpFuori())
    assert a.ordini == [("SPY", 42, "sell", ID_OGGI)]
    b = _Alpaca([], valore="29000", esecuzioni={ID_OGGI: {"status": "filled", "filled_qty": "42", "filled_avg_price": "690"}})
    _giro(b, cartella, http=_HttpFuori())
    c = _salvata(cartella)
    assert b.ordini == [] and c["fase"] == "normale" and c["quote"] == 0 and c["cassa"] == 10000


def test_cassa_rotta_o_mancante_nessun_ordine(cartella):
    cartella.mkdir(parents=True)
    (cartella / sv.FILE_CASSA).write_text("{rotto")
    a = _Alpaca([])
    with pytest.raises(sv.Fermo):
        _giro(a, cartella)
    (cartella / sv.FILE_CASSA).write_text(json.dumps({"versione": 1, "cassa": -5}))
    with pytest.raises(sv.Fermo):
        _giro(a, cartella)
    (cartella / sv.FILE_CASSA).unlink()
    (cartella / sv.FILE_NASCITA).write_text("{}")   # la cassa era già nata: non si riparte da 10.000 $ in silenzio
    with pytest.raises(sv.Fermo):
        _giro(a, cartella)
    assert a.ordini == []


def test_quote_diverse_da_quelle_della_cassa_fermano(cartella):
    _cassa(cartella, quote=16, costo=16 * 600.0)
    a = _Alpaca([{"symbol": "SPY", "qty": "20"}])
    with pytest.raises(sv.Fermo):
        _giro(a, cartella, http=_HttpFuori())
    assert a.ordini == []


def test_ordine_di_ieri_non_chiuso_ferma(cartella):
    _cassa(cartella, in_corso={"id_cliente": "vix-premio-2026-12-11", "lato": "buy", "quantita": 16, "giorno": "2026-12-11"})
    a = _Alpaca([], esecuzioni={"vix-premio-2026-12-11": {"status": "accepted", "filled_qty": "0", "filled_avg_price": None}})
    with pytest.raises(sv.Fermo):
        _giro(a, cartella)
    assert a.ordini == []


def test_acquisto_parziale_entra_nella_cassa(cartella):
    _cassa(cartella, in_corso={"id_cliente": "vix-premio-2026-12-11", "lato": "buy", "quantita": 16, "giorno": "2026-12-11"})
    a = _Alpaca([{"symbol": "SPY", "qty": "10"}],
                esecuzioni={"vix-premio-2026-12-11": {"status": "canceled", "filled_qty": "10", "filled_avg_price": "600"}})
    _giro(a, cartella)
    c = _salvata(cartella)
    assert a.ordini == [] and c["quote"] == 10 and c["costo"] == pytest.approx(6000)


def test_ordine_rifiutato_la_cassa_torna_com_era(cartella):
    a = _Alpaca([], rifiuta=True)
    with pytest.raises(RuntimeError):
        _giro(a, cartella)
    assert _salvata(cartella)["in_corso"] is None


def test_leggi_vix_indirizzo_e_agente():
    """15 dic 2026: la Cboe serve il file da cdn-api.cboe.com; Yahoo vuole un agente da browser."""
    assert sv.FONTE_VIX.startswith("https://cdn-api.cboe.com/")
    chiamate = []

    class Risposta:
        def __init__(self, codice, testo=""):
            self.status_code, self.text = codice, testo

        def json(self):
            return {"chart": {"result": [{"timestamp": [], "indicators": {"quote": [{"close": []}]}}]}}

    class Http:
        def get(self, url, timeout, allow_redirects, headers):
            chiamate.append((url, allow_redirects, headers["User-Agent"]))
            if "cboe" in url:
                return Risposta(200, "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,1,2,1,15.5\n")
            return Risposta(429)

    v, fonte = sv.leggi_vix(Http())
    assert v == {"2026-12-11": 15.5} and fonte == "cdn-api.cboe.com"
    assert chiamate == [(sv.FONTE_VIX, False, "ricerca-azioni/1.0")]


def test_chiusure_spy_non_chiede_oggi():
    """16 dic 2026: la richiesta delle barre finisce a ieri, mai a oggi (Alpaca gratuito risponde 403 ai dati recenti)."""
    chieste = []

    def dati(simbolo, inizio, fine):
        chieste.append(fine)
        return _dati(simbolo, inizio, fine)

    spy = sv.chiusure_spy(dati, "2026-12-11")
    assert chieste == ["2026-12-11"] and spy[-1][0] == "2026-12-11"


# ------------------------------------------------------------------ l'interruttore CHIUSA (31 dicembre 2026)

class _HttpRotto:
    def get(self, *a, **k):
        raise AssertionError("da spenta il VIX non si legge")


@pytest.fixture
def spenta(cartella, monkeypatch):
    monkeypatch.setattr(sv, "CHIUSA", "2026-12-31")
    return cartella


def test_la_regola_e_accesa():
    assert CHIUSA_VERA is None                                # «Ok solo queste 4» (il proprietario, 31/12/2026)


def test_spenta_con_quote_vende_tutto_una_volta_sola(spenta):
    _cassa(spenta, quote=14, costo=14 * 700.0)
    a, fatti = _Alpaca(posizioni=[{"symbol": "SPY", "qty": "14"}]), set()
    st = _giro(a, spenta, _HttpRotto(), fatti)
    assert a.ordini == [("SPY", 14, "sell", ID_OGGI)]
    assert st["chiusa"] == "2026-12-31" and st["acceso"] is False
    _giro(a, spenta, _HttpRotto(), fatti)
    assert len(a.ordini) == 1


def test_spenta_e_vuota_non_compra_mai(spenta):
    """Con il segnale «dentro» (il VIX finto direbbe di comprare) la regola accesa compra, da spenta no; la cassa resta com'è."""
    _cassa(spenta, quote=0, costo=0.0)
    a = _Alpaca(posizioni=[])
    st = _giro(a, spenta, _HttpRotto())
    assert a.ordini == [] and st["ordine"] is None and _salvata(spenta)["cassa"] == 10_000.0 and _salvata(spenta)["quote"] == 0


def test_spenta_al_primo_allineamento_vende_tutto(spenta):
    a = _Alpaca(posizioni=[{"symbol": "SPY", "qty": "42"}])
    _giro(a, spenta, _HttpRotto())
    assert a.ordini == [("SPY", 42, "sell", ID_OGGI)]


def test_spenta_l_interruttore_ferma_ancora(spenta):
    _cassa(spenta, quote=14, costo=14 * 700.0)
    sv.INTERRUTTORE.write_text("")
    a = _Alpaca(posizioni=[{"symbol": "SPY", "qty": "14"}])
    with pytest.raises(sv.Fermo):
        _giro(a, spenta, _HttpRotto())
    assert a.ordini == []


def test_spenta_vende_anche_senza_chiusure_dello_spy(spenta):
    """Come il 15 dicembre: Alpaca rifiuta le barre giornaliere; e anche l'ultimo prezzo non arriva. La vendita parte lo stesso."""
    def rotte(*a):
        raise RuntimeError("Alpaca dati: risposta 403")

    class _SenzaPrezzo(_Alpaca):
        def ultimo_prezzo(self, s):
            raise RuntimeError("giù")
    for classe, dati in ((_Alpaca, rotte), (_SenzaPrezzo, rotte), (_SenzaPrezzo, lambda *a: {"bars": []})):
        _cassa(spenta, quote=14, costo=14 * 700.0)
        a = classe(posizioni=[{"symbol": "SPY", "qty": "14"}])
        st = sv.giro_strategia(a, dati, _HttpRotto(), ADESSO, set(), cartella=spenta)
        assert a.ordini == [("SPY", 14, "sell", ID_OGGI)] and st["prezzo_riferimento"] > 0


def test_spenta_e_vuota_senza_dati_nessun_ordine_e_nessun_allarme(spenta):
    _cassa(spenta, quote=0, costo=0.0)
    a = _Alpaca(posizioni=[])
    st = sv.giro_strategia(a, lambda *a: {"bars": []}, _HttpRotto(), ADESSO, set(), cartella=spenta)
    assert a.ordini == [] and st["ordine"] is None


def test_accesa_senza_chiusure_resta_ferma(cartella):
    """Riaccesa (CHIUSA = None) la protezione di prima vale ancora: senza chiusure nessun ordine."""
    a = _Alpaca(posizioni=[])
    with pytest.raises(sv.Fermo):
        sv.giro_strategia(a, lambda *a: {"bars": []}, _Http(), ADESSO, set(), cartella=cartella)
    assert a.ordini == []
