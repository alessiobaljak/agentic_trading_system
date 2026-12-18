"""Test del secondo conto demo, senza rete: Alpaca e i dati sono finti."""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.demo2 import esegui as E

NY = E.A.NY
PREZZI = {"SPY": 500.0, "IEF": 100.0}


class Risposta:
    def __init__(self, codice, corpo):
        self.status_code, self._corpo, self.text = codice, corpo, json.dumps(corpo)

    def json(self):
        return self._corpo


class SessioneFinta:
    """Un conto demo finto: orologio, conto, posizioni, ordini. Un ordine si esegue subito al prezzo dato."""

    def __init__(self, aperto=True, ora="15:40:00", pos=None, contante=100_000.0, valore=100_000.0, prezzi=None, aperti=(),
                 conto="PA2SECONDO", ore=None, rompi_dopo_post=False, esegui=True, passati=()):
        self.aperto, self.ora, self.contante, self.valore = aperto, ora, contante, valore
        self.pos = {"SPY": 0, "IEF": 0, **(pos or {})}
        self.prezzi = {**PREZZI, **(prezzi or {})}
        self.aperti, self.conto, self.ore = list(aperti), conto, list(ore or [])
        self.rompi_dopo_post, self.esegui, self.passati = rompi_dopo_post, esegui, list(passati)
        self.chiamate, self.ordini = [], {}

    def get(self, url, params=None, timeout=None, allow_redirects=True):
        assert allow_redirects is False
        self.chiamate.append(("GET", url, params))
        p = url.split("alpaca.markets", 1)[1]
        if p == "/v2/clock":
            if self.ore:
                self.ora = self.ore.pop(0)
            return Risposta(200, {"is_open": self.aperto, "timestamp": f"2026-12-21T{self.ora}-05:00",
                                  "next_close": "2026-12-21T16:00:00-05:00", "next_open": "2026-12-22T09:30:00-05:00"})
        if p == "/v2/account":
            return Risposta(200, {"equity": str(self.valore), "cash": str(self.contante), "account_number": self.conto})
        if p == "/v2/positions":
            return Risposta(200, [{"symbol": s, "qty": str(q)} for s, q in self.pos.items() if q])
        if p == "/v2/orders":
            if params.get("status") == "all":
                return Risposta(200, self.passati + self.aperti + list(self.ordini.values()))
            return Risposta(200, self.aperti)
        if p == "/v2/orders:by_client_order_id":
            o = next((o for o in self.ordini.values() if o["client_order_id"] == params["client_order_id"]), None)
            return Risposta(200, o) if o else Risposta(404, {"message": "order not found"})
        if p.startswith("/v2/orders/"):
            return Risposta(200, self.ordini[p.rsplit("/", 1)[1]])
        m = re.fullmatch(r"/v2/stocks/([A-Z]+)/trades/latest", p)
        if m:
            return Risposta(200, {"trade": {"p": self.prezzi[m.group(1)], "t": f"2026-12-21T{self.ora}-05:00"}})
        raise AssertionError("chiamata non prevista " + url)

    def _applica(self, o):
        q = int(o["qty"])
        segno = 1 if o["side"] == "buy" else -1
        o.update(status="filled", filled_qty=str(q), filled_avg_price=str(self.prezzi[o["symbol"]]))
        self.pos[o["symbol"]] += segno * q
        self.contante -= segno * q * self.prezzi[o["symbol"]]

    def post(self, url, json=None, timeout=None, allow_redirects=True):
        assert allow_redirects is False
        self.chiamate.append(("POST", url, json))
        oid = f"o{len(self.ordini) + 1}"
        self.ordini[oid] = {**json, "id": oid, "status": "accepted", "filled_qty": "0", "filled_avg_price": None}
        if self.esegui:
            self._applica(self.ordini[oid])
        if self.rompi_dopo_post:
            raise TimeoutError("risposta persa dopo l'invio")
        return Risposta(200, {**json, "id": oid, "status": "new"})

    def esegui_tutto(self):
        for o in self.ordini.values():
            if o["status"] != "filled":
                self._applica(o)


def _post(s, simbolo=None):
    return [c for c in s.chiamate if c[0] == "POST" and (simbolo is None or c[2]["symbol"] == simbolo)]


PESI = {"20-vigilia": 1.0, "50-VIX9D": 1.0, "56-incertezza": 0.0, "88-IEF-fine-mese": 1.0, "96-volatilità": 0.0}


@pytest.fixture
def pesi(monkeypatch):
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, stato: (dict(PESI), ["finto"], {}, list(dati.get("errori", {}).values())))
    return PESI


def _giro(s, cartella, prova=False, errori=None):
    return E.giro(prova=prova, cliente=E.Alpaca(s), dati={"errori": errori or {}}, cartella=cartella, dormi=lambda x: None,
                  stampa=lambda *a: None)


def _riga(r, simbolo):
    return next(x for x in r["righe"] if x["simbolo"] == simbolo)


def _stato(tmp_path):
    return json.loads((tmp_path / "stato.json").read_text())


# ------------------------------------------------------------------ indirizzi e simboli
@pytest.mark.parametrize("url", ["https://api.alpaca.markets", "https://api.alpaca.markets/", "http://paper-api.alpaca.markets",
                                 "https://paper-api.alpaca.markets.altro.com", "https://broker-api.alpaca.markets"])
def test_indirizzo_dei_soldi_veri_rifiutato(url):
    with pytest.raises(E.Rifiuto):
        E.Alpaca(SessioneFinta(), indirizzo=url)


def test_controlla_url():
    with pytest.raises(E.Rifiuto):
        E.controlla_url("https://api.alpaca.markets/v2/orders")
    with pytest.raises(E.Rifiuto):
        E.controlla_url("https://paper-api.alpaca.markets:8443/v2/orders")
    assert E.controlla_url("https://paper-api.alpaca.markets/v2/orders")
    assert E.controlla_url("https://data.alpaca.markets/v2/stocks/SPY/trades/latest")


@pytest.mark.parametrize("simbolo", ["QQQ", "TLT", "spy", "SPY ", "", "IEF,SPY"])
def test_simbolo_non_permesso_rifiutato(simbolo):
    s = SessioneFinta()
    c = E.Alpaca(s)
    with pytest.raises(E.Rifiuto):
        c.ordina(simbolo, 1, "buy", "demo2-x")
    with pytest.raises(E.Rifiuto):
        c.ultimo_prezzo(simbolo)
    assert not _post(s)
    assert E.SIMBOLI == ("SPY", "IEF") and set(E.STRATEGIE.values()) == {"SPY", "IEF"}


def test_tutte_le_chiamate_vanno_al_demo(tmp_path, pesi):
    s = SessioneFinta()
    _giro(s, tmp_path)
    for _, url, _ in s.chiamate:
        assert url.startswith(("https://paper-api.alpaca.markets/", "https://data.alpaca.markets/"))


# ------------------------------------------------------------------ quando non si ordina
def test_mercato_chiuso_niente_ordine(tmp_path, pesi):
    s = SessioneFinta(aperto=False)
    r = _giro(s, tmp_path)
    assert not _post(s) and not r["ordini"] and all("mercato chiuso" in x["stato"] for x in r["righe"])
    assert "mercato chiuso" in (tmp_path / "giornale.csv").read_text()


@pytest.mark.parametrize("ora", ["15:00:00", "15:56:00", "09:45:00"])
def test_fuori_finestra_niente_ordine(tmp_path, pesi, ora):
    s = SessioneFinta(ora=ora)
    _giro(s, tmp_path)
    assert not _post(s)


def test_ordine_aperto_niente_ordine(tmp_path, pesi):
    s = SessioneFinta(aperto=False)
    _giro(s, tmp_path)                                         # primo giro (mercato chiuso): crea lo stato
    s.aperto, s.aperti = True, [{"id": "x", "symbol": "IEF", "status": "new"}]
    r = _giro(s, tmp_path)
    assert not _post(s) and all("aperti" in x["stato"] for x in r["righe"])


def test_prova_niente_ordine_niente_file(tmp_path, pesi):
    s = SessioneFinta()
    r = _giro(s, tmp_path, prova=True)
    assert not _post(s) and list(tmp_path.iterdir()) == []
    assert r["piano"]["SPY"]["finale"] == 40 and r["piano"]["IEF"]["finale"] == 100   # 2 parti da 10.000 a 500; 1 parte da 10.000 a 100


# ------------------------------------------------------------------ gli ordini
def test_un_ordine_day_a_mercato_per_simbolo_e_idempotenza(tmp_path, pesi):
    s = SessioneFinta()
    r1 = _giro(s, tmp_path)
    assert len(_post(s)) == 2
    spy, ief = _post(s, "SPY")[0][2], _post(s, "IEF")[0][2]
    for c in (spy, ief):
        assert c["type"] == "market" and c["time_in_force"] == "day" and c["side"] == "buy"
    assert spy["qty"] == "40" and spy["client_order_id"] == "demo2-2026-12-21-SPY"
    assert ief["qty"] == "100" and ief["client_order_id"] == "demo2-2026-12-21-IEF"
    assert all(x["stato"] == "filled" for x in r1["righe"])
    # rilanciato nello stesso giorno: nessun altro ordine
    r2 = _giro(s, tmp_path)
    assert len(_post(s)) == 2 and all("gia' fatto" in x["stato"] for x in r2["righe"])
    assert len((tmp_path / "giornale.csv").read_text().strip().splitlines()) == 5    # intestazione + una riga per simbolo per giro
    # anche con lo stato perso: rifiutato (giornale e ordini demo2-* esistono), nessun ordine
    (tmp_path / "stato.json").unlink()
    with pytest.raises(E.Rifiuto):
        _giro(s, tmp_path)
    assert len(_post(s)) == 2


def test_ogni_parte_10000_e_il_resto_non_si_usa(tmp_path, pesi):
    s = SessioneFinta()
    _giro(s, tmp_path)
    st = _stato(tmp_path)
    assert all(v["capitale_iniziale"] == E.CAPITALE_PARTE == 10_000 for v in st["parti"].values()) and len(st["parti"]) == 5
    q = {k: v["quote"] for k, v in st["parti"].items()}
    assert q["20-vigilia"] == pytest.approx(20) and q["50-VIX9D"] == pytest.approx(20) and q["88-IEF-fine-mese"] == pytest.approx(100)
    assert q["56-incertezza"] == 0 and q["96-volatilità"] == 0
    tot = sum(v["contanti"] + v["quote"] * PREZZI[v["simbolo"]] for v in st["parti"].values())
    assert tot == pytest.approx(50_000) and tot <= 100_000                       # la somma delle parti non supera il conto
    assert s.pos == {"SPY": 40, "IEF": 100} and s.contante == pytest.approx(100_000 - 40 * 500 - 100 * 100)


def test_conto_troppo_piccolo_rifiutato(tmp_path, pesi):
    s = SessioneFinta(valore=40_000, contante=40_000)
    with pytest.raises(E.Rifiuto, match="almeno 50,000"):
        _giro(s, tmp_path)
    assert not _post(s)


def test_una_parte_non_supera_10000_piu_il_suo_guadagno():
    parti = E.parti_iniziali(100_000)
    tutti = {s: 1.0 for s in E.STRATEGIE}
    pl = E.piano(parti, {**tutti, "x": 5.0}, PREZZI, {"SPY": 0, "IEF": 0}, 1e9, 100_000)     # anche con un peso fuori scala
    for s, x in E.STRATEGIE.items():
        assert pl[x]["volute"][s] * PREZZI[x] <= E.CAPITALE_PARTE + 1e-9
    E.ripartisci(parti, pl["SPY"]["volute"], pl["SPY"]["finale"], 500.0)
    E.ripartisci(parti, pl["IEF"]["volute"], pl["IEF"]["finale"], 100.0)
    nuovi = {"SPY": 600.0, "IEF": 110.0}                                      # SPY +20%, IEF +10%
    pl2 = E.piano(parti, tutti, nuovi, {"SPY": pl["SPY"]["finale"], "IEF": pl["IEF"]["finale"]}, 1e9, 100_000)
    for s, x in E.STRATEGIE.items():
        p = parti[s]
        guadagno = E.valore_parte(p, nuovi[x]) - p["capitale_iniziale"]
        assert pl2[x]["volute"][s] * nuovi[x] <= E.CAPITALE_PARTE + guadagno + 1e-6
    somma = sum(E.valore_parte(parti[s], nuovi[x]) for s, x in E.STRATEGIE.items())
    assert somma <= 100_000 + sum(pl["SPY"]["volute"].values()) * 100 + 100 * 10   # il conto cresce con lo stesso guadagno


def test_somma_delle_parti_su_spy():
    parti = E.parti_iniziali(90_000)
    pesi = {"20-vigilia": 1.0, "50-VIX9D": 0.0, "56-incertezza": 1.0, "88-IEF-fine-mese": 0.0, "96-volatilità": 1.0}
    pl = E.piano(parti, pesi, {"SPY": 400.0, "IEF": 100.0}, {"SPY": 0, "IEF": 0}, 90_000, 90_000)
    assert pl["SPY"]["volute"]["20-vigilia"] == pytest.approx(25.0) and pl["SPY"]["volute"]["50-VIX9D"] == 0
    assert pl["SPY"]["somma"] == pytest.approx(75.0) and pl["SPY"]["finale"] == 75 and pl["IEF"]["finale"] == 0
    assert "88-IEF-fine-mese" not in pl["SPY"]["volute"] and list(pl["IEF"]["volute"]) == ["88-IEF-fine-mese"]


def test_limiti_di_quantita():
    parti = E.parti_iniziali(50_000)
    tutti = {s: 1.0 for s in E.STRATEGIE}
    zero = {s: 0.0 for s in E.STRATEGIE}
    p = {"SPY": 100.0, "IEF": 100.0}
    # niente leva: il contante (solo 1.000) limita gli acquisti, anche sommando i due simboli
    pl = E.piano(parti, tutti, p, {"SPY": 0, "IEF": 0}, 1_000, 50_000)
    assert pl["SPY"]["finale"] == 9 and pl["IEF"]["finale"] == 0
    # niente corti: da 50 quote a peso zero si vende al massimo 50
    pl = E.piano(parti, zero, p, {"SPY": 50, "IEF": 7}, 25_000, 50_000)
    assert pl["SPY"]["diff"] == -50 and pl["IEF"]["diff"] == -7 and pl["SPY"]["finale"] == 0
    # tetto dell'ordine: valore dell'ordine <= 110% del conto
    pl = E.piano(parti, tutti, p, {"SPY": 0, "IEF": 0}, 1e9, 10_000)
    assert pl["SPY"]["diff"] * 100.0 <= E.TETTO_ORDINE * 10_000 and pl["SPY"]["diff"] == 110
    with pytest.raises(E.Rifiuto):
        E.piano(parti, tutti, {"SPY": 0.0, "IEF": 100.0}, {"SPY": 0, "IEF": 0}, 1_000, 50_000)
    with pytest.raises(E.Rifiuto):
        E.piano(parti, tutti, p, {"SPY": 0, "IEF": 0}, 1_000, 0.0)


def test_posizione_corta_rifiutata(tmp_path, pesi):
    s = SessioneFinta(pos={"IEF": -5})
    with pytest.raises(E.Rifiuto):
        _giro(s, tmp_path)
    assert not _post(s)


# ------------------------------------------------------------------ le strategie (funzioni del paper, dati finti)
def _cal(fino):
    return pd.DatetimeIndex(E.giorni_borsa(pd.Timestamp("2025-06-02").date(), pd.Timestamp(fino).date()))


def test_quota_20_finestra_di_capodanno():
    g = pd.Timestamp("2026-12-28")
    assert E.quota_20(_cal(g), g)[0] == 1.0
    g = pd.Timestamp("2026-12-22")
    assert E.quota_20(_cal(g), g)[0] == 0.0
    g = pd.Timestamp("2027-01-08")                            # uscita di Capodanno = entrata di Martin Luther King: resta dentro
    assert E.quota_20(_cal(g), g)[0] == 1.0
    g = pd.Timestamp("2027-01-25")                            # chiusura dell'uscita: si vende
    assert E.quota_20(_cal(g), g)[0] == 0.0


def test_quota_50_segnale_del_giorno_prima():
    g = pd.Timestamp("2026-12-21")
    cal = _cal(g)
    adesso = datetime(2026, 12, 21, 15, 40, tzinfo=NY)
    vix = pd.Series(20.0, index=cal)
    v9 = pd.Series(18.0, index=cal)
    v9.iloc[-1] = 25.0                                         # venerdi' 18/12: VIX9D sopra il VIX -> fuori
    assert E.quota_50(cal, v9, vix, g, adesso)[0] == 0.0
    v9.iloc[-1] = 18.0
    assert E.quota_50(cal, v9, vix, g, adesso)[0] == 1.0
    q, nota = E.quota_50(cal, v9.iloc[:-1], vix.iloc[:-1], g, adesso)   # il Cboe non ha ancora pubblicato il 18/12
    assert q is None and "manca" in nota
    assert E.quota_50(cal, v9, vix, pd.Timestamp("2026-12-17"), adesso)[0] == 0.0   # prima della partenza


def test_quota_56_aspetta_il_dato_e_poi_decide():
    rng = np.random.default_rng(0)
    giorni = pd.date_range("2023-01-01", "2026-12-17", freq="D")
    epu = pd.Series(np.exp(rng.normal(5, 0.2, len(giorni))), index=giorni)
    vix = pd.DataFrame({"Close": 15 + rng.random(len(giorni))}, index=giorni)
    vix = vix[vix.index.dayofweek < 5]
    g = pd.Timestamp("2026-12-18")
    cal = _cal(g)
    adesso = datetime(2026, 12, 18, 15, 40, tzinfo=NY)
    w, nota, nuove = E.quota_56(cal, epu[epu.index <= "2026-12-15"], vix, g, adesso, {})
    assert w == 0.0 and not nuove and "IN ATTESA" in nota
    w, nota, nuove = E.quota_56(cal, epu, vix, g, adesso, {})
    assert list(nuove) == ["2026-12-18"] and w == nuove["2026-12-18"]["peso"] and w in (0.0, 1.0)
    # una decisione gia' presa non cambia piu'
    w2, _, nuove2 = E.quota_56(cal, epu, vix, g, adesso, {"2026-12-18": {"peso": 1 - w, "DZ4": 0.0}})
    assert w2 == 1 - w and not nuove2


def test_quota_88_ultimi_tre_giorni_del_mese():
    # dicembre 2026: ultimo giorno di borsa 31/12, T-3 = 28/12 (25/12 festa)
    for g, atteso in [("2026-12-18", 0.0), ("2026-12-24", 0.0), ("2026-12-28", 1.0), ("2026-12-30", 1.0), ("2026-12-31", 0.0),
                      ("2027-01-26", 1.0), ("2027-01-29", 0.0)]:
        g = pd.Timestamp(g)
        assert E.quota_88(_cal(g), g)[0] == atteso, g
    assert E.quota_88(_cal("2026-12-17"), pd.Timestamp("2026-12-17"))[0] == 0.0       # prima della partenza


def _spy_finto(fino, alta_vol_da=None):
    """SPY finto: volatilita' normale, piu' bassa negli ultimi tre mesi (calma), molto alta da `alta_vol_da`."""
    rng = np.random.default_rng(1)
    giorni = pd.DatetimeIndex(E.giorni_borsa(pd.Timestamp("2022-01-03").date(), pd.Timestamp(fino).date()))
    r = rng.normal(0.0004, 0.008, len(giorni))
    r[giorni >= "2026-09-01"] *= 0.3
    if alta_vol_da:
        r[giorni >= alta_vol_da] *= 30
    c = 300 * np.cumprod(1 + r)
    return pd.DataFrame({"Close": c, "AdjClose": c}, index=giorni)


def test_quota_96_ordine_il_giorno_dopo_la_decisione():
    adesso = lambda g: datetime(*pd.Timestamp(g).timetuple()[:3], 15, 40, tzinfo=NY)
    # prima della chiusura del 18/12: nessuna decisione, zero
    g = pd.Timestamp("2026-12-18")
    assert E.quota_96(_spy_finto(g), g, adesso(g))[0] == 0.0
    # volatilita' bassa: la decisione del 18/12 (da contanti) vale dal giro del 21/12
    g = pd.Timestamp("2026-12-21")
    w, nota = E.quota_96(_spy_finto(g), g, adesso(g))
    assert w == 1.0 and "2026-12-18" in nota
    # volatilita' alta da novembre: la regola dei due giorni dice fuori
    assert E.quota_96(_spy_finto(g, "2026-11-20"), g, adesso(g))[0] == 0.0
    # volatilita' alta dal 22/12: alle 15:40 del 31/12 vale ancora la decisione del 18/12; quella del 31/12 si esegue il 4/1
    spy = _spy_finto("2027-01-05", "2026-12-22")
    w31, n31 = E.quota_96(spy, pd.Timestamp("2026-12-31"), adesso("2026-12-31"))
    w4, n4 = E.quota_96(spy, pd.Timestamp("2027-01-04"), adesso("2027-01-04"))
    assert "2026-12-18" in n31 and "2026-12-31" in n4 and w31 == 1.0 and w4 == 0.0


def test_yahoo_indietro_l_ultimo_giorno_del_mese_e_un_errore():
    # giro del 4/1/2027: serve la chiusura del 31/12 (ultimo giorno di borsa di dicembre, decisione della 96)
    g = pd.Timestamp("2027-01-04")
    adesso = datetime(2027, 1, 4, 15, 40, tzinfo=NY)
    spy = _spy_finto("2027-01-04")
    assert spy.index[-1] == pd.Timestamp("2026-12-31")
    E.quota_96(spy, g, adesso)                                     # dati giusti: nessun errore
    indietro = spy.iloc[:-1]                                       # Yahoo fermo al 30/12
    with pytest.raises(ValueError, match="indietro"):
        E.quota_96(indietro, g, adesso)
    dati = {"SPY": indietro, "errori": {}}
    pesi, note, _, errori = E.quote_strategie(dati, g, adesso, {})
    assert any("96" in e and "indietro" in e for e in errori) and any("88" in e and "indietro" in e for e in errori)


def test_yahoo_indietro_niente_ordine(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "quota_20", lambda cal, g: (1.0, "20"))
    s = SessioneFinta()                                            # giro del 21/12: serve la chiusura del 18/12
    spy = _spy_finto("2026-12-18")                                 # ultima chiusura 17/12
    r = E.giro(cliente=E.Alpaca(s), dati={"SPY": spy, "errori": {}}, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
    assert not _post(s) and all("indietro" in x["stato"] for x in r["righe"])


def test_stato_vecchio_a_tre_parti_rifiutato(tmp_path, pesi):
    vecchio = {"parti": {s: {"capitale_iniziale": 1, "contanti": 1, "quote": 0} for s in ("20-vigilia", "50-VIX9D", "56-incertezza")},
               "in_volo": None, "impronta_conto": E.impronta_conto("PA2SECONDO")}
    (tmp_path / "stato.json").write_text(json.dumps(vecchio))
    s = SessioneFinta()
    with pytest.raises(E.Rifiuto, match="formato vecchio"):
        _giro(s, tmp_path)
    assert not _post(s)


# ------------------------------------------------------------------ correzioni della revisione del 17/12 (quattro Alti)
def test_orologio_che_scade_durante_lo_scarico(tmp_path, pesi):
    s = SessioneFinta(ore=["15:50:00", "15:57:00"])           # prima lettura dentro la finestra, seconda a 3 minuti dalla chiusura
    r = _giro(s, tmp_path)
    assert not _post(s, "SPY") and "finestra scaduta" in _riga(r, "SPY")["stato"]


def test_orologio_riletto_ancora_buono(tmp_path, pesi):
    s = SessioneFinta(ore=["15:40:00", "15:41:00", "15:41:30"])
    _giro(s, tmp_path)
    assert len(_post(s)) == 2


def test_dato_mancante_niente_ordine(tmp_path, pesi):
    s = SessioneFinta()
    r = _giro(s, tmp_path, errori={"VIX9D": "Cboe giu'"})
    assert not _post(s) and all("Cboe giu'" in x["stato"] for x in r["righe"])


def test_attesa_della_56_non_ferma_le_altre(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, stato: (
        {**PESI, "50-VIX9D": 0.0}, ["56: ... IN ATTESA del dato"], {}, []))
    s = SessioneFinta()
    _giro(s, tmp_path)
    assert len(_post(s)) == 2


def test_errore_dopo_invio_lascia_traccia_e_si_riconcilia(tmp_path, pesi):
    s = SessioneFinta(rompi_dopo_post=True)
    with pytest.raises(TimeoutError):
        _giro(s, tmp_path)
    st = _stato(tmp_path)
    assert st["in_volo"]["SPY"]["id_cliente"] == "demo2-2026-12-21-SPY" and st["in_volo"]["SPY"]["quantita"] == 40
    s.rompi_dopo_post = False
    r = _giro(s, tmp_path)                                     # stesso giorno: riconcilia SPY, nessun secondo ordine SPY; l'IEF parte
    assert len(_post(s, "SPY")) == 1 and len(_post(s, "IEF")) == 1
    st = _stato(tmp_path)
    assert st["in_volo"] == {} and st["parti"]["20-vigilia"]["quote"] == pytest.approx(20)
    giornale = (tmp_path / "giornale.csv").read_text()
    assert "o1" in giornale and "chiuso al giro dopo" in giornale
    assert "gia' mandato" in _riga(r, "SPY")["stato"] and _riga(r, "IEF")["stato"] == "filled"


def test_ordine_non_chiuso_in_60_secondi(tmp_path, pesi):
    s = SessioneFinta(esegui=False)
    _giro(s, tmp_path)
    st = _stato(tmp_path)
    assert set(st["in_volo"]) == {"SPY", "IEF"} and all(v["quote"] == 0 for v in st["parti"].values())
    s.esegui_tutto()
    _giro(s, tmp_path)
    st = _stato(tmp_path)
    assert st["in_volo"] == {} and st["parti"]["88-IEF-fine-mese"]["quote"] == pytest.approx(100)
    assert len(_post(s)) == 2
    assert len((tmp_path / "giornale.csv").read_text().strip().splitlines()) == 5   # le righe degli ordini aggiornate + quelle del giro


@pytest.mark.parametrize("pos", [{"SPY": 42}, {"IEF": 3}])
def test_primo_giro_con_quote_nel_conto_rifiutato(tmp_path, pesi, pos):
    s = SessioneFinta(pos=pos)
    with pytest.raises(E.Rifiuto, match="primo giro"):
        _giro(s, tmp_path)
    assert not _post(s) and not (tmp_path / "stato.json").exists()


def test_primo_giro_con_ordini_aperti_rifiutato(tmp_path, pesi):
    s = SessioneFinta(aperti=[{"id": "x", "symbol": "SPY", "status": "new", "client_order_id": "altro"}])
    with pytest.raises(E.Rifiuto, match="ordini aperti"):
        _giro(s, tmp_path)


def test_conto_diverso_rifiutato(tmp_path, pesi):
    s = SessioneFinta()
    _giro(s, tmp_path)
    st = _stato(tmp_path)
    assert st["impronta_conto"] == E.impronta_conto("PA2SECONDO") and "PA2SECONDO" not in (tmp_path / "stato.json").read_text()
    s2 = SessioneFinta(conto="PA1PRIMO")
    with pytest.raises(E.Rifiuto, match="impronta"):
        _giro(s2, tmp_path)
    assert not _post(s2)


def test_stato_perso_con_giornale_rifiutato(tmp_path, pesi):
    s = SessioneFinta(aperto=False)
    _giro(s, tmp_path)
    (tmp_path / "stato.json").unlink()
    with pytest.raises(E.Rifiuto, match="giornale"):
        _giro(SessioneFinta(), tmp_path)


def test_stato_perso_con_ordini_demo2_rifiutato(tmp_path, pesi):
    s = SessioneFinta(passati=[{"id": "v", "status": "filled", "client_order_id": "demo2-2026-12-18-SPY"}])
    with pytest.raises(E.Rifiuto, match="demo2"):
        _giro(s, tmp_path)


def test_interruttore_fermo(tmp_path, pesi):
    (tmp_path / "FERMO").write_text("")
    s = SessioneFinta()
    r = _giro(s, tmp_path)
    assert not _post(s) and all("FERMO" in x["stato"] for x in r["righe"])


def test_main_rifiuto_codice_2(monkeypatch, capsys):
    def no(**k):
        raise E.Rifiuto("prova")
    monkeypatch.setattr(E, "giro", no)
    assert E.main([]) == 2 and "RIFIUTATO" in capsys.readouterr().out


# ------------------------------------------------------------------ segreti
def test_nessuna_chiave_nei_file():
    for f in Path(E.__file__).parent.iterdir():
        if f.is_file() and f.suffix in (".py", ".md", ".csv", ".json"):
            t = f.read_text(encoding="utf-8")
            assert not re.search(r"\b(PK|AK|CK)[A-Z0-9]{16,}\b", t), f
            assert ("APCA-API-" + "SECRET") not in t, f
    codice = Path(E.__file__).read_text(encoding="utf-8")
    assert "APCA" not in codice and "headers" not in codice


def test_giro_sh_salva_solo_lo_stato_e_mai_forzato():
    t = (Path(E.__file__).parent / "giro.sh").read_text(encoding="utf-8")
    assert "--force" not in t and "push -f" not in t and "+HEAD" not in t
    assert 'FILE_STATO=(stock/demo2/stato.json stock/demo2/giornale.csv stock/demo2/STATO_DEMO2.md)' in t
    assert 'git add -- "${PRESENTI[@]}"' in t and 'git commit -m "$MESSAGGIO" -- "${PRESENTI[@]}"' in t
    assert "git add -A" not in t and "git add ." not in t and 'RAMO="claude/brave-albattani-1b12fv"' in t
    assert "for i in 1 2 3 4" in t


def test_giro_sh_merge_e_trailer_fisso():
    t = (Path(E.__file__).parent / "giro.sh").read_text(encoding="utf-8")
    assert "rebase" not in t
    assert "--force" not in t and "push -f" not in t
    assert "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" in t
    assert "Claude-Session: https://claude.ai/code/session_01RPSK4moBBmrFiANN18oZ7F" in t
    assert "git log" not in t
