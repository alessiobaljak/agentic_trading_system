"""Test del secondo conto demo, senza rete: Alpaca e i dati sono finti."""
from __future__ import annotations

import json
import re
from datetime import datetime
from decimal import Decimal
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
                 conto="PA2SECONDO", ore=None, rompi_dopo_post=False, esegui=True, passati=(), giorno="2026-12-21", potere="regt"):
        self.aperto, self.ora, self.contante, self.valore, self.giorno = aperto, ora, contante, valore, giorno
        self.potere = potere                                     # "regt": 2 x patrimonio - posizioni; None: campo assente; numero: quello
        self.pos = {k: Decimal(str(v)) for k, v in {"SPY": 0, "IEF": 0, **(pos or {})}.items()}     # quote frazionarie, esatte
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
            return Risposta(200, {"is_open": self.aperto, "timestamp": f"{self.giorno}T{self.ora}-05:00",
                                  "next_close": f"{self.giorno}T16:00:00-05:00", "next_open": f"{self.giorno}T23:59:00-05:00"})
        if p == "/v2/account":
            c = {"equity": str(self.valore), "cash": str(self.contante), "account_number": self.conto}
            if self.potere == "regt":
                c["regt_buying_power"] = str(2 * self.valore - sum(float(q) * self.prezzi[k] for k, q in self.pos.items()))
            elif self.potere is not None:
                c["regt_buying_power"] = str(self.potere)
            return Risposta(200, c)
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
            return Risposta(200, {"trade": {"p": self.prezzi[m.group(1)], "t": f"{self.giorno}T{self.ora}-05:00"}})
        raise AssertionError("chiamata non prevista " + url)

    def _applica(self, o):
        q = Decimal(o["qty"])
        segno = 1 if o["side"] == "buy" else -1
        if segno < 0 and q > self.pos[o["symbol"]]:
            raise AssertionError("vendita oltre la posizione: sarebbe un corto")
        o.update(status="filled", filled_qty=str(q), filled_avg_price=str(self.prezzi[o["symbol"]]))
        self.pos[o["symbol"]] += segno * q
        self.contante -= segno * float(q) * self.prezzi[o["symbol"]]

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


L = E.LEVA                                                       # 21/12: leva 2 sul valore di ogni parte
PESI = {"20-vigilia": 1.0, "50-VIX9D": 1.0, "56-incertezza": 0.0, "88-IEF-fine-mese": 1.0, "96-volatilità": 0.0}


CHIUSE_VERE = dict(E.CHIUSE)


@pytest.fixture(autouse=True)
def nessuna_chiusa(monkeypatch):
    """I test scritti prima del 23/12/2026 provano il programma con le cinque strategie aperte; quelli in fondo («chiusa») usano E.CHIUSE vero."""
    monkeypatch.setattr(E, "CHIUSE", {})


@pytest.fixture
def con_la_56_chiusa(monkeypatch, nessuna_chiusa):
    monkeypatch.setattr(E, "CHIUSE", {"56-incertezza": "2026-12-23"})


@pytest.fixture
def pesi(monkeypatch):
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, stato: (dict(PESI), ["finto"], {}, list(dati.get("errori", {}).values()), {}))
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
    assert L == 2 and r["piano"]["SPY"]["finale"] == 80 and r["piano"]["IEF"]["finale"] == 200   # leva 2: 2 parti da 10.000 a 500; 1 a 100


# ------------------------------------------------------------------ gli ordini
def test_un_ordine_day_a_mercato_per_simbolo_e_idempotenza(tmp_path, pesi):
    s = SessioneFinta()
    r1 = _giro(s, tmp_path)
    assert len(_post(s)) == 2
    spy, ief = _post(s, "SPY")[0][2], _post(s, "IEF")[0][2]
    for c in (spy, ief):
        assert c["type"] == "market" and c["time_in_force"] == "day" and c["side"] == "buy"
    assert spy["qty"] == "80" and spy["client_order_id"] == "demo2-2026-12-21-SPY"
    assert ief["qty"] == "200" and ief["client_order_id"] == "demo2-2026-12-21-IEF"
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
    assert q["20-vigilia"] == pytest.approx(40) and q["50-VIX9D"] == pytest.approx(40) and q["88-IEF-fine-mese"] == pytest.approx(200)
    assert q["56-incertezza"] == 0 and q["96-volatilità"] == 0
    assert st["parti"]["20-vigilia"]["contanti"] == pytest.approx(-10_000)           # leva 2: il prestito virtuale e' nei contanti della parte
    tot = sum(v["contanti"] + v["quote"] * PREZZI[v["simbolo"]] for v in st["parti"].values())
    assert tot == pytest.approx(50_000) and tot <= 100_000                       # la somma delle parti non supera il conto
    assert s.pos == {"SPY": 80, "IEF": 200} and s.contante == pytest.approx(100_000 - 80 * 500 - 200 * 100)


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
        assert pl[x]["volute"][s] * PREZZI[x] <= L * E.CAPITALE_PARTE + 1e-9
    E.ripartisci(parti, pl["SPY"]["volute"], pl["SPY"]["finale"], 500.0)
    E.ripartisci(parti, pl["IEF"]["volute"], pl["IEF"]["finale"], 100.0)
    nuovi = {"SPY": 600.0, "IEF": 110.0}                                      # SPY +20%, IEF +10%
    pl2 = E.piano(parti, tutti, nuovi, {"SPY": pl["SPY"]["finale"], "IEF": pl["IEF"]["finale"]}, 1e9, 100_000)
    for s, x in E.STRATEGIE.items():
        p = parti[s]
        guadagno = E.valore_parte(p, nuovi[x]) - p["capitale_iniziale"]
        assert pl2[x]["volute"][s] * nuovi[x] <= L * (E.CAPITALE_PARTE + guadagno) + 1e-6
    somma = sum(E.valore_parte(parti[s], nuovi[x]) for s, x in E.STRATEGIE.items())
    assert somma == pytest.approx(50_000 + sum(pl["SPY"]["volute"].values()) * 100 + pl["IEF"]["finale"] * 10)   # lo stesso guadagno del conto


def test_somma_delle_parti_su_spy():
    parti = E.parti_iniziali(90_000)
    pesi = {"20-vigilia": 1.0, "50-VIX9D": 0.0, "56-incertezza": 1.0, "88-IEF-fine-mese": 0.0, "96-volatilità": 1.0}
    pl = E.piano(parti, pesi, {"SPY": 400.0, "IEF": 100.0}, {"SPY": 0, "IEF": 0}, 90_000, 90_000)
    assert pl["SPY"]["volute"]["20-vigilia"] == pytest.approx(50.0) and pl["SPY"]["volute"]["50-VIX9D"] == 0
    assert pl["SPY"]["somma"] == pytest.approx(150.0) and pl["SPY"]["finale"] == 150 and pl["IEF"]["finale"] == 0
    assert "88-IEF-fine-mese" not in pl["SPY"]["volute"] and list(pl["IEF"]["volute"]) == ["88-IEF-fine-mese"]


def test_limiti_di_quantita():
    parti = E.parti_iniziali(50_000)
    tutti = {s: 1.0 for s in E.STRATEGIE}
    zero = {s: 0.0 for s in E.STRATEGIE}
    p = {"SPY": 100.0, "IEF": 100.0}
    # niente leva: il contante (solo 1.000, si usa il 99,5%) limita gli acquisti, anche sommando i due simboli (quote frazionarie)
    pl = E.piano(parti, tutti, p, {"SPY": 0, "IEF": 0}, 1_000, 50_000)
    assert pl["SPY"]["finale"] == 9.95 and pl["SPY"]["qta"] == "9.95" and pl["IEF"]["finale"] == 0 and pl["IEF"]["qta"] == ""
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


def test_quota_20_finestra_di_natale():
    """Come la regola (revisione del 18/12, Alto 1): Natale 17/12 -> 4/1/2027 tenuta, Capodanno (23/12 -> 8/1) saltata, poi 8/1 -> 25/1. Il
    17/12 e' prima della partenza: il demo compra alle 15:40 del 18/12 (la prima chiusura possibile) e vende alle 15:40 del 4/1."""
    attesi = [("2026-12-17", 0.0), ("2026-12-18", 1.0), ("2026-12-22", 1.0), ("2026-12-23", 1.0), ("2026-12-31", 1.0), ("2027-01-04", 0.0),
              ("2027-01-05", 0.0), ("2027-01-07", 0.0), ("2027-01-08", 1.0), ("2027-01-22", 1.0), ("2027-01-25", 0.0)]
    for g, atteso in attesi:
        g = pd.Timestamp(g)
        assert E.quota_20(_cal(g), g)[0] == atteso, g
    q, nota = E.quota_20(_cal("2026-12-18"), pd.Timestamp("2026-12-18"))
    assert "2026-12-18 -> 2027-01-04" in nota and "2026-12-17" in nota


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
    pesi, note, _, errori, ferme = E.quote_strategie(dati, g, adesso, {})
    assert not errori                                              # non ferma tutto il giro: solo la 88 e la 96 (Medio 2 del 18/12)
    assert any("indietro" in m for m in ferme["96-volatilità"]) and any("indietro" in m for m in ferme["88-IEF-fine-mese"])
    assert "20-vigilia" not in ferme


def test_yahoo_indietro_ferma_88_e_96_non_la_20(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "quota_20", lambda cal, g: (1.0, "20"))
    s = SessioneFinta()                                            # giro del 21/12: serve la chiusura del 18/12
    spy = _spy_finto("2026-12-18")                                 # ultima chiusura 17/12
    r = E.giro(cliente=E.Alpaca(s), dati={"SPY": spy, "errori": {}}, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
    assert [c[2]["qty"] for c in _post(s, "SPY")] == ["40"]       # solo la parte della 20 (10.000 $ a leva 2, a 500); 50 e 56 ferme
    assert not _post(s, "IEF") and "indietro" in _riga(r, "IEF")["stato"] and "ferme" in _riga(r, "IEF")["stato"]
    st = _stato(tmp_path)
    assert st["parti"]["20-vigilia"]["quote"] == pytest.approx(40) and st["parti"]["88-IEF-fine-mese"]["quote"] == 0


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
        {**PESI, "50-VIX9D": 0.0}, ["56: ... IN ATTESA del dato"], {}, [], {}))
    s = SessioneFinta()
    _giro(s, tmp_path)
    assert len(_post(s)) == 2


def test_errore_dopo_invio_lascia_traccia_e_si_riconcilia(tmp_path, pesi):
    s = SessioneFinta(rompi_dopo_post=True)
    with pytest.raises(TimeoutError):
        _giro(s, tmp_path)
    st = _stato(tmp_path)
    assert st["in_volo"]["SPY"]["id_cliente"] == "demo2-2026-12-21-SPY" and st["in_volo"]["SPY"]["quantita"] == "80"
    s.rompi_dopo_post = False
    r = _giro(s, tmp_path)                                     # stesso giorno: riconcilia SPY, nessun secondo ordine SPY; l'IEF parte
    assert len(_post(s, "SPY")) == 1 and len(_post(s, "IEF")) == 1
    st = _stato(tmp_path)
    assert st["in_volo"] == {} and st["parti"]["20-vigilia"]["quote"] == pytest.approx(40)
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
    assert st["in_volo"] == {} and st["parti"]["88-IEF-fine-mese"]["quote"] == pytest.approx(200)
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


# ------------------------------------------------------------------ una fonte giu' ferma solo chi la usa (revisione del 18/12, Medio 2)
def _quote_finte(monkeypatch, q20=1.0, q88=1.0):
    monkeypatch.setattr(E, "quota_20", lambda cal, g: (q20, "20"))
    monkeypatch.setattr(E, "quota_56", lambda cal, epu, vix, g, adesso, decise: (0.0, "56", {}))
    monkeypatch.setattr(E, "quota_88", lambda cal, g: (q88, "88"))
    monkeypatch.setattr(E, "quota_96", lambda spy, g, adesso: (0.0, "96"))
    monkeypatch.setattr(E, "controlla_fresco", lambda spy, g, adesso: None)


def test_fonte_giu_ferma_solo_chi_la_usa(tmp_path, monkeypatch):
    _quote_finte(monkeypatch)
    s = SessioneFinta()
    dati = {"SPY": _spy_finto("2026-12-18"), "EPU": pd.Series(dtype=float), "VIX_Y": pd.DataFrame(), "VIX": pd.Series(dtype=float),
            "errori": {"VIX9D": "Cboe giu'"}}
    r = E.giro(cliente=E.Alpaca(s), dati=dati, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
    assert [c[2]["qty"] for c in _post(s, "SPY")] == ["40"] and [c[2]["qty"] for c in _post(s, "IEF")] == ["200"]   # 20 e 88 vanno
    assert not r["blocchi"] and any("50-VIX9D: FERMA" in n and "Cboe giu'" in n for n in r["note"])
    st = _stato(tmp_path)
    assert st["parti"]["50-VIX9D"]["quote"] == 0 and st["parti"]["20-vigilia"]["quote"] == pytest.approx(40)
    assert "50=0 ferma" in _riga(r, "SPY")["pesi"]


def test_fonte_che_nessuno_dichiara_ferma_tutto(tmp_path, monkeypatch):
    _quote_finte(monkeypatch)
    s = SessioneFinta()
    dati = {"SPY": _spy_finto("2026-12-18"), "EPU": pd.Series(dtype=float), "VIX_Y": pd.DataFrame(), "errori": {"ALTRA": "giu'"}}
    r = E.giro(cliente=E.Alpaca(s), dati=dati, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
    assert not _post(s) and all("ALTRA" in x["stato"] for x in r["righe"])


def test_fonti_dichiarate():
    assert E.FONTI == {"20-vigilia": (), "50-VIX9D": ("VIX9D", "VIX"), "56-incertezza": ("EPU", "VIX_Y"), "88-IEF-fine-mese": ("SPY",),
                       "96-volatilità": ("SPY",)}


def test_ferma_tiene_le_sue_quote():
    parti = E.parti_iniziali(100_000)
    parti["50-VIX9D"].update(quote=13.91234, contanti=10_000 - 13.91234 * 500)
    parti["20-vigilia"].update(quote=20.0, contanti=0.0)
    pesi = {s: 0.0 for s in E.STRATEGIE}                       # anche con peso zero la 50 ferma non vende
    pl = E.piano(parti, pesi, PREZZI, {"SPY": "33.91234", "IEF": "0"}, 50_000, 100_000, {"50-VIX9D": ["fonte VIX9D non arrivata"]})
    assert pl["SPY"]["volute"]["50-VIX9D"] == 13.91234 and pl["SPY"]["lato"] == "sell" and pl["SPY"]["qta"] == "20"
    assert pl["SPY"]["finale"] == pytest.approx(13.91234, abs=1e-12)
    prima = dict(parti["50-VIX9D"])
    E.ripartisci(parti, pl["SPY"]["volute"], pl["SPY"]["finale"], 500.0, {"50-VIX9D"})
    assert parti["50-VIX9D"] == prima and parti["20-vigilia"]["quote"] == pytest.approx(0, abs=1e-9)
    assert parti["20-vigilia"]["contanti"] == pytest.approx(10_000)


# ------------------------------------------------------------------ quote frazionarie (18/12: «Frazioni di quota»)
def test_per_difetto_e_testo():
    assert E.per_difetto(19.999999999999996) == Decimal("20") and E.per_difetto(13.91049) == Decimal("13.9104")
    assert E.per_difetto(0.0) == 0 and E.per_difetto(-3.0) == 0 and E.per_difetto(float("nan")) == 0
    assert E.testo_quantita(Decimal("40.0000")) == "40" and E.testo_quantita(Decimal("13.9100")) == "13.91" and E.testo_quantita(0.0) == "0"
    assert E.testo_quantita("27.820667978") == "27.820667978"


@pytest.mark.parametrize("q", ["0", "0.0000000001", "-1", "1e3", "1,5", "", " 1", 1, 1.5, "nan"])
def test_ordina_rifiuta_quantita_non_valide(q):
    s = SessioneFinta()
    with pytest.raises(E.Rifiuto):
        E.Alpaca(s).ordina("SPY", q, "buy", "demo2-x")
    assert not _post(s)


def test_quantita_frazionarie_e_idempotenza(tmp_path, pesi, monkeypatch):
    monkeypatch.setattr(E, "TASSO_PRESTITO", 0.0)                 # qui si provano gli arrotondamenti: senza interessi del prestito
    s = SessioneFinta(prezzi={"SPY": 718.89, "IEF": 95.37})
    _giro(s, tmp_path)
    spy, ief = _post(s, "SPY")[0][2], _post(s, "IEF")[0][2]
    assert spy["qty"] == "55.6413" and ief["qty"] == "209.7095"          # leva 2: 40.000 $ e 20.000 $ per difetto a 4 decimali
    assert spy["type"] == "market" and spy["time_in_force"] == "day" and ief["time_in_force"] == "day"
    assert float(spy["qty"]) * 718.89 <= 40_000 and float(ief["qty"]) * 95.37 <= 20_000
    assert 40_000 - float(spy["qty"]) * 718.89 < 0.0001 * 718.89     # investe il 100% della regola meno il resto dell'arrotondamento
    st = _stato(tmp_path)
    assert st["parti"]["20-vigilia"]["quote"] + st["parti"]["50-VIX9D"]["quote"] == pytest.approx(55.6413)
    # giorno dopo, stessi pesi e prezzi: nessun ordine (differenza zero o sotto 1 $)
    s.giorno = "2026-12-22"
    r = _giro(s, tmp_path)
    assert len(_post(s)) == 2 and all("gia' giusta" in x["stato"] for x in r["righe"])


def test_vendita_di_tutta_la_posizione_quantita_esatta(tmp_path, pesi, monkeypatch):
    s = SessioneFinta(prezzi={"SPY": 718.89, "IEF": 95.37})
    _giro(s, tmp_path)
    s.pos["SPY"] = Decimal("55.641334978")                         # la posizione vera di Alpaca, con 9 decimali
    zero = {x: 0.0 for x in E.STRATEGIE}
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, stato: (dict(zero), [], {}, [], {}))
    s.giorno = "2026-12-22"
    _giro(s, tmp_path)
    vendite = [c[2] for c in _post(s) if c[2]["side"] == "sell"]
    assert {v["symbol"]: v["qty"] for v in vendite} == {"SPY": "55.641334978", "IEF": "209.7095"}
    assert s.pos == {"SPY": 0, "IEF": 0}
    st = _stato(tmp_path)
    assert all(abs(v["quote"]) < 1e-9 for v in st["parti"].values())


def test_niente_corti_con_le_frazioni():
    parti = E.parti_iniziali(50_000)
    zero = {x: 0.0 for x in E.STRATEGIE}
    pl = E.piano(parti, zero, PREZZI, {"SPY": "0.000000007", "IEF": "3.123456789"}, 0, 50_000)
    assert pl["SPY"]["qta"] == "0.000000007" and pl["IEF"]["qta"] == "3.123456789" and pl["SPY"]["finale"] == pl["IEF"]["finale"] == 0
    # vendita parziale: per difetto, la posizione resta sopra la somma voluta (mai sotto zero)
    parti["20-vigilia"].update(quote=0.0, contanti=10_000.0)
    pesi = {**zero, "20-vigilia": 0.5}                              # vuole 20 quote a 500 (mezzo peso, leva 2)
    pl = E.piano(parti, pesi, PREZZI, {"SPY": "25.123456789", "IEF": "0"}, 0, 50_000)
    assert pl["SPY"]["lato"] == "sell" and pl["SPY"]["qta"] == "5.1234" and pl["SPY"]["finale"] >= pl["SPY"]["somma"] >= 0
    with pytest.raises(E.Rifiuto):
        E.piano(parti, zero, PREZZI, {"SPY": "-1", "IEF": "0"}, 0, 50_000)
    with pytest.raises(E.Rifiuto, match="9 decimali"):
        E.piano(parti, zero, PREZZI, {"SPY": "1.0000000001", "IEF": "0"}, 0, 50_000)


def test_posizione_frazionaria_non_rifiutata(tmp_path, pesi, monkeypatch):
    monkeypatch.setattr(E, "TASSO_PRESTITO", 0.0)                 # senza interessi: la vendita e' solo la parte in piu'
    s = SessioneFinta()
    _giro(s, tmp_path)                                             # crea lo stato: SPY 80, IEF 200 (leva 2)
    s.pos["SPY"] = Decimal("80.5")
    s.giorno = "2026-12-22"
    r = _giro(s, tmp_path)                                         # nessun rifiuto; la parte in piu' (0,5) si vende per tornare a 80
    assert _riga(r, "SPY")["posizione_prima"] == "80.5" and [c[2]["qty"] for c in _post(s, "SPY")][-1] == "0.5"


# ------------------------------------------------------------------ leva 2 (21/12, «Prepara demo leva 2») e prestito virtuale
def test_leva_2_e_mai_oltre_2(monkeypatch):
    assert E.LEVA == 2.0 and E.LEVA_MASSIMA == 2.0
    parti = E.parti_iniziali(100_000)
    pesi = {s: 0.0 for s in E.STRATEGIE}
    pesi.update({"20-vigilia": 1.0, "50-VIX9D": 0.5, "88-IEF-fine-mese": 1.0})
    pl = E.piano(parti, pesi, PREZZI, {"SPY": 0, "IEF": 0}, 1e9, 100_000)
    assert pl["SPY"]["volute"]["20-vigilia"] == pytest.approx(40) and pl["SPY"]["volute"]["50-VIX9D"] == pytest.approx(20)
    assert pl["IEF"]["volute"]["88-IEF-fine-mese"] == pytest.approx(200)
    monkeypatch.setattr(E, "LEVA", 5.0)                           # anche se qualcuno alzasse LEVA, di notte mai oltre 2 (Alpaca)
    pl = E.piano(parti, {**pesi, "20-vigilia": 3.0}, PREZZI, {"SPY": 0, "IEF": 0}, 1e9, 100_000)
    assert pl["SPY"]["volute"]["20-vigilia"] == pytest.approx(40)


def test_interessi_sul_debito_del_gruppo():
    parti = E.parti_iniziali(100_000)
    for k in ("20-vigilia", "50-VIX9D", "56-incertezza"):        # tre parti dentro a leva 2 (-10.000), due fuori (+10.000): debito 10.000
        parti[k]["contanti"] = -10_000.0
    q, debito = E.interessi(parti, 3)
    assert debito == pytest.approx(10_000) and set(q) == {"20-vigilia", "50-VIX9D", "56-incertezza"}
    assert sum(q.values()) == pytest.approx(10_000 * 0.0675 * 3 / 360) and q["20-vigilia"] == pytest.approx(q["50-VIX9D"])
    parti["56-incertezza"]["contanti"] = 10_000.0               # i contanti delle parti fuori coprono: nessun debito, nessun interesse
    assert E.interessi(parti, 3) == ({}, 0.0)
    parti["56-incertezza"]["contanti"] = -10_000.0
    assert E.interessi(parti, 0)[0] == {}


def test_interessi_pagati_una_volta_al_giorno(tmp_path, pesi):
    s = SessioneFinta()
    _giro(s, tmp_path)                                             # lunedi' 21/12: compra a leva 2, segna la data
    st = _stato(tmp_path)
    assert st["interessi_fino_al"] == "2026-12-21" and all("interessi_pagati" not in v for v in st["parti"].values())
    debito = -sum(v["contanti"] for v in st["parti"].values())
    assert debito == pytest.approx(10_000)                        # 20, 50 e 88 a -10.000; 56 e 96 a +10.000
    s.giorno = "2026-12-22"
    s.aperto = False
    _giro(s, tmp_path)                                             # giro bloccato: nessun interesse, data ferma
    assert _stato(tmp_path)["interessi_fino_al"] == "2026-12-21"
    _giro(s, tmp_path, prova=True)                                 # prova: niente scritto
    assert _stato(tmp_path)["interessi_fino_al"] == "2026-12-21"
    s.aperto = True
    r = _giro(s, tmp_path)                                         # martedi': un giorno di interessi
    st = _stato(tmp_path)
    pagati = sum(v.get("interessi_pagati", 0.0) for v in st["parti"].values())
    assert st["interessi_fino_al"] == "2026-12-22" and pagati == pytest.approx(10_000 * 0.0675 / 360)
    assert any("prestito virtuale" in n for n in r["note"])
    _giro(s, tmp_path)                                             # rilanciato lo stesso giorno: bloccato, niente di nuovo
    assert sum(v.get("interessi_pagati", 0.0) for v in _stato(tmp_path)["parti"].values()) == pytest.approx(pagati)


def _parti_dentro(prezzo=500.0):
    """Parti dopo un giro a leva 2 con tutte dentro: ogni parte 10.000 $ di valore, 20.000 $ di SPY o IEF, contanti -10.000."""
    parti = E.parti_iniziali(100_000)
    for s, x in E.STRATEGIE.items():
        parti[s].update(quote=20_000 / PREZZI[x], contanti=-10_000.0)
    return parti


def test_parte_ferma_vende_solo_oltre_la_leva_2():
    parti = _parti_dentro()
    tutti = {s: 1.0 for s in E.STRATEGIE}
    giu = {"SPY": 400.0, "IEF": 100.0}                            # SPY -20%: la parte vale 8.000 - 10.000 + ... = 6.000, la leva salirebbe a 2,67
    pos = {"SPY": str(4 * 40), "IEF": "200"}
    pl = E.piano(parti, tutti, giu, pos, 1e9, 100_000, ferme={"56-incertezza": ["fonte giu'"]})
    v56 = E.valore_parte(parti["56-incertezza"], 400.0)
    assert v56 == pytest.approx(6_000) and pl["SPY"]["volute"]["56-incertezza"] == pytest.approx(2 * 6_000 / 400)
    assert pl["SPY"]["tagliate"] == ["56-incertezza"] and pl["SPY"]["volute"]["56-incertezza"] * 400 <= 2 * v56 + 1e-6
    su = {"SPY": 600.0, "IEF": 100.0}                             # SPY +20%: la parte ferma NON compra (tiene le sue 40 quote)
    pl = E.piano(parti, tutti, su, pos, 1e9, 100_000, ferme={"56-incertezza": ["fonte giu'"]})
    assert pl["SPY"]["volute"]["56-incertezza"] == pytest.approx(40) and pl["SPY"]["tagliate"] == []


def test_tutte_ferme_passa_solo_la_vendita_oltre_la_leva_2(tmp_path, monkeypatch):
    spy_parti = E.di("SPY")
    ferme = {s: ["fonte giu'"] for s in spy_parti}
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, stato: ({s: 1.0 for s in E.STRATEGIE}, [], {}, [], dict(ferme)))
    s = SessioneFinta(pos={"SPY": 160, "IEF": 200}, prezzi={"SPY": 400.0})       # SPY -20% dopo un giro a leva 2
    st = {"creato": "x", "capitale_iniziale_conto": 100_000.0, "parti": _parti_dentro(), "pesi": {}, "decisioni_56": {}, "giri": {},
          "in_volo": {}, "impronta_conto": E.impronta_conto("PA2SECONDO"), "interessi_fino_al": "2026-12-21"}
    (tmp_path / "stato.json").write_text(json.dumps(st))
    (tmp_path / "giornale.csv").write_text(",".join(E.COLONNE) + "\n")
    r = _giro(s, tmp_path)
    vendite = [c[2] for c in _post(s, "SPY")]
    assert len(vendite) == 1 and vendite[0]["side"] == "sell"
    assert float(vendite[0]["qty"]) == pytest.approx(160 - 4 * 2 * 6_000 / 400, abs=1e-3)   # torna a 2 volte il valore di ogni parte
    assert any("passa solo la vendita" in n for n in r["note"])
    # stesso giorno ma con lo SPY risalito: nessun eccesso, quindi nessun ordine e il blocco «tutte ferme» resta
    s2 = SessioneFinta(pos={"SPY": 160, "IEF": 200}, prezzi={"SPY": 600.0})
    (tmp_path / "stato.json").write_text(json.dumps(st))
    (tmp_path / "giornale.csv").write_text(",".join(E.COLONNE) + "\n")
    r2 = _giro(s2, tmp_path)
    assert not _post(s2, "SPY") and "ferme oggi" in _riga(r2, "SPY")["stato"]


def test_potere_della_notte_limita_gli_acquisti(tmp_path, pesi):
    s = SessioneFinta(potere=30_000)
    r = _giro(s, tmp_path)
    comprato = sum(float(c[2]["qty"]) * PREZZI[c[2]["symbol"]] for c in _post(s))
    assert comprato <= 0.995 * 30_000 + 1e-6 and any("potere d'acquisto" in n for n in r["note"])


def test_senza_potere_della_notte_si_usa_il_contante(tmp_path, pesi):
    s = SessioneFinta(potere=None, contante=55_000, valore=100_000)
    r = _giro(s, tmp_path)
    comprato = sum(float(c[2]["qty"]) * PREZZI[c[2]["symbol"]] for c in _post(s))
    assert comprato <= 0.995 * 55_000 + 1e-6 and any("non da' il potere" in n for n in r["note"])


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


# ------------------------------------------------------------------ una strategia chiusa dal proprietario (la 56, 23/12/2026)
def _dati_buoni():
    spy = _spy_finto("2026-12-18")
    v = pd.Series(17.0, index=spy.index)
    return {"SPY": spy, "VIX": v, "VIX9D": v - 1}


TRANNE_LA_20 = {"50-VIX9D": "2026-12-31", "56-incertezza": "2026-12-23", "88-IEF-fine-mese": "2026-12-31", "96-volatilità": "2026-12-31"}


def test_chiuse_vere():
    assert CHIUSE_VERE == TRANNE_LA_20                                                                               # «Ok solo queste 4» (31/12/2026): la 20 resta


def test_chiusa_vale_zero_senza_i_suoi_dati(con_la_56_chiusa, monkeypatch):
    def mai(*a):
        raise AssertionError("la 56 non si calcola più")
    monkeypatch.setattr(E, "quota_56", mai)
    g, adesso = pd.Timestamp("2026-12-21"), datetime(2026, 12, 21, 15, 40, tzinfo=NY)
    prima = {"pesi": {"56-incertezza": 1.0}, "decisioni_56": {"2026-12-18": {"peso": 1.0}}}
    pesi, note, nuove, errori, ferme = E.quote_strategie({**_dati_buoni(), "errori": {"EPU": "403", "VIX_Y": "giu'"}}, g, adesso, prima)
    assert pesi["56-incertezza"] == 0.0 and nuove == {} and errori == [] and "56-incertezza" not in ferme
    assert any(n.startswith("56: chiusa dal proprietario") for n in note)


def test_chiusa_i_suoi_dati_non_si_scaricano(con_la_56_chiusa, monkeypatch):
    chiesti = []
    monkeypatch.setattr(E.A, "_yahoo", lambda s, *a: chiesti.append(s))
    monkeypatch.setattr(E.A, "_cboe", lambda s: chiesti.append(s))
    monkeypatch.setattr(E.A, "_fred_epu", lambda: chiesti.append("EPU"))
    d = E.scarica_dati()
    assert sorted(chiesti) == ["IEF", "SPY", "VIX", "VIX9D"] and set(d) == {"SPY", "IEF", "VIX", "VIX9D", "errori"}


def test_chiusa_vende_tutto_e_poi_sta_ferma(con_la_56_chiusa, tmp_path, monkeypatch):
    """Lo stato vero del 22/12 (20, 50 e 56 con 27,359 quote): il giro dopo vende solo le quote della 56, quello dopo ancora non tocca niente di suo."""
    parti = {s: {"simbolo": x, "capitale_iniziale": 10_000.0, "contanti": 10_000.0, "quote": 0.0} for s, x in E.STRATEGIE.items()}
    for k in ("20-vigilia", "50-VIX9D", "56-incertezza"):
        parti[k].update(contanti=-10_000.0, quote=40.0)
    st = {"creato": "x", "capitale_iniziale_conto": 100_000.0, "parti": parti, "pesi": {k: 1.0 for k in ("20-vigilia", "50-VIX9D", "56-incertezza")},
          "decisioni_56": {}, "giri": {"2026-12-18": {}}, "in_volo": {}, "impronta_conto": E.impronta_conto("PA2SECONDO"), "interessi_fino_al": "2026-12-18"}
    E.scrivi_stato(st, tmp_path / "stato.json")
    vere = {"20-vigilia": 1.0, "50-VIX9D": 1.0, "88-IEF-fine-mese": 0.0, "96-volatilità": 0.0}
    monkeypatch.setattr(E, "quota_20", lambda cal, g: (1.0, "20"))
    monkeypatch.setattr(E, "quota_50", lambda *a: (1.0, "50"))
    monkeypatch.setattr(E, "quota_88", lambda cal, g: (0.0, "88"))
    monkeypatch.setattr(E, "quota_96", lambda *a: (0.0, "96"))
    monkeypatch.setattr(E, "controlla_fresco", lambda *a: None)
    s = SessioneFinta(pos={"SPY": 120}, contante=40_000.0)
    E.giro(cliente=E.Alpaca(s), dati={**_dati_buoni(), "errori": {}}, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
    d = _stato(tmp_path)
    ordini = _post(s)
    assert len(ordini) == 1 and ordini[0][2]["side"] == "sell" and 40 <= float(ordini[0][2]["qty"]) <= 40.1        # 40 della 56, più gli interessi
    assert d["parti"]["56-incertezza"]["quote"] == 0 and d["parti"]["56-incertezza"]["contanti"] == pytest.approx(10_000, abs=10)
    assert sum(d["parti"][k]["quote"] for k in vere if E.STRATEGIE[k] == "SPY") == pytest.approx(float(s.pos["SPY"]), abs=1e-6)
    fermi = d["parti"]["56-incertezza"]["contanti"]
    s.giorno = "2026-12-22"
    E.giro(cliente=E.Alpaca(s), dati={**_dati_buoni(), "errori": {}}, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
    d = _stato(tmp_path)
    assert d["parti"]["56-incertezza"]["quote"] == 0 and d["parti"]["56-incertezza"]["contanti"] == fermi
    assert "(chiusa)" in (tmp_path / "STATO_DEMO2.md").read_text()


def test_chiusa_e_vuota_fuori_dal_prestito(con_la_56_chiusa):
    parti = {s: {"simbolo": x, "capitale_iniziale": 10_000.0, "contanti": 10_000.0, "quote": 0.0} for s, x in E.STRATEGIE.items()}
    for k in ("20-vigilia", "50-VIX9D", "96-volatilità"):
        parti[k].update(contanti=-10_000.0, quote=40.0)
    q, debito = E.interessi(parti, 1)
    assert debito == pytest.approx(20_000) and set(q) == {"20-vigilia", "50-VIX9D", "96-volatilità"}                # la 88 presta, la 56 no
    parti["56-incertezza"].update(contanti=-10_000.0, quote=40.0)                                                    # finché ha quote è nel gruppo
    assert E.interessi(parti, 1)[1] == pytest.approx(30_000)


def test_chiusa_le_altre_tutte_ferme_si_dice_ancora(con_la_56_chiusa, tmp_path, monkeypatch):
    """Con la 56 vuota, se 20, 50 e 96 sono ferme il simbolo resta bloccato come prima: la chiusa non conta fra le vive."""
    st = {"creato": "x", "capitale_iniziale_conto": 100_000.0, "parti": E.parti_iniziali(100_000.0), "pesi": {}, "decisioni_56": {}, "giri": {},
          "in_volo": {}, "impronta_conto": E.impronta_conto("PA2SECONDO")}
    E.scrivi_stato(st, tmp_path / "stato.json")
    ferme = {k: ["fonte giu'"] for k in ("20-vigilia", "50-VIX9D", "96-volatilità")}
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, stato: ({k: 0.0 for k in E.STRATEGIE}, [], {}, [], ferme))
    r = _giro(SessioneFinta(), tmp_path)
    assert "tutte le strategie su SPY ferme oggi" in _riga(r, "SPY")["stato"]


# ------------------------------------------------------------------ chiuse la 56 (23/12/2026) e la 88 (31/12/2026)
@pytest.fixture
def chiuse_56_88(monkeypatch, nessuna_chiusa):
    monkeypatch.setattr(E, "CHIUSE", {"56-incertezza": "2026-12-23", "88-IEF-fine-mese": "2026-12-31"})


def _stato_del_30_dicembre(tmp_path, ief=220.2):
    """Come il conto del 30/12: 20 e 50 nello SPY, 88 nell'IEF con le quote fuori dal conto delle altre, 56 già vuota."""
    parti = {s: {"simbolo": x, "capitale_iniziale": 10_000.0, "contanti": 10_000.0, "quote": 0.0} for s, x in E.STRATEGIE.items()}
    for k in ("20-vigilia", "50-VIX9D"):
        parti[k].update(contanti=-10_000.0, quote=40.0)
    parti["88-IEF-fine-mese"].update(contanti=10_000.0 - ief * PREZZI["IEF"], quote=ief)
    E.scrivi_stato({"creato": "x", "capitale_iniziale_conto": 100_000.0, "parti": parti, "pesi": {k: 1.0 for k in ("20-vigilia", "50-VIX9D", "88-IEF-fine-mese")},
                    "decisioni_56": {}, "giri": {"2026-12-18": {}}, "in_volo": {}, "impronta_conto": E.impronta_conto("PA2SECONDO"),
                    "interessi_fino_al": "2026-12-18"}, tmp_path / "stato.json")


def test_chiusa_la_88_vende_tutto_l_ief_e_poi_non_compra_piu(chiuse_56_88, tmp_path, monkeypatch):
    """Anche in un giorno in cui la sua regola direbbe «dentro»: il giro vende tutto l'IEF, quello dopo non manda più ordini sull'IEF."""
    _stato_del_30_dicembre(tmp_path)
    monkeypatch.setattr(E, "quota_20", lambda cal, g: (1.0, "20"))
    monkeypatch.setattr(E, "quota_50", lambda *a: (1.0, "50"))
    monkeypatch.setattr(E, "quota_88", lambda cal, g: (1.0, "88: dentro la finestra"))
    monkeypatch.setattr(E, "quota_96", lambda *a: (0.0, "96"))
    monkeypatch.setattr(E, "controlla_fresco", lambda *a: None)
    s = SessioneFinta(pos={"SPY": 80, "IEF": 220.2}, contante=40_000.0)
    E.giro(cliente=E.Alpaca(s), dati={**_dati_buoni(), "errori": {}}, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
    d = _stato(tmp_path)
    ief = _post(s, "IEF")
    assert len(ief) == 1 and ief[0][2]["side"] == "sell" and float(ief[0][2]["qty"]) == pytest.approx(220.2)
    assert d["parti"]["88-IEF-fine-mese"]["quote"] == 0 and d["parti"]["88-IEF-fine-mese"]["contanti"] == pytest.approx(10_000, abs=15)
    assert d["parti"]["20-vigilia"]["quote"] == pytest.approx(40, abs=0.1) and d["parti"]["50-VIX9D"]["quote"] == pytest.approx(40, abs=0.1)
    fermi = d["parti"]["88-IEF-fine-mese"]["contanti"]
    s.giorno = "2026-12-22"
    E.giro(cliente=E.Alpaca(s), dati={**_dati_buoni(), "errori": {}}, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
    d = _stato(tmp_path)
    assert len(_post(s, "IEF")) == 1 and d["parti"]["88-IEF-fine-mese"]["quote"] == 0 and d["parti"]["88-IEF-fine-mese"]["contanti"] == fermi


def test_chiusa_la_88_lo_spy_vecchio_ferma_solo_la_96(chiuse_56_88, monkeypatch):
    """La 88 non guarda più lo SPY di Yahoo: se non arriva resta a zero, non «ferma» con le quote di prima."""
    g, adesso = pd.Timestamp("2026-12-21"), datetime(2026, 12, 21, 15, 40, tzinfo=NY)
    dati = {k: v for k, v in _dati_buoni().items() if k != "SPY"}
    pesi, note, _, errori, ferme = E.quote_strategie({**dati, "errori": {"SPY": "giu'"}}, g, adesso, {"pesi": {"88-IEF-fine-mese": 1.0}})
    assert pesi["88-IEF-fine-mese"] == 0.0 and "88-IEF-fine-mese" not in ferme and "96-volatilità" in ferme and errori == []


def test_chiusa_e_vuota_la_88_non_presta_piu(chiuse_56_88):
    parti = {s: {"simbolo": x, "capitale_iniziale": 10_000.0, "contanti": 10_000.0, "quote": 0.0} for s, x in E.STRATEGIE.items()}
    for k in ("20-vigilia", "50-VIX9D", "96-volatilità"):
        parti[k].update(contanti=-10_000.0, quote=40.0)
    q, debito = E.interessi(parti, 1)
    assert debito == pytest.approx(30_000) and set(q) == {"20-vigilia", "50-VIX9D", "96-volatilità"}
    assert E.fonti_utili() == {"SPY", "IEF", "VIX9D", "VIX"}


# ------------------------------------------------------------------ chiuse anche la 50 e la 96 (31/12/2026): resta la 20, o nessuna
def _tre_giri(tmp_path, monkeypatch, chiuse, dati=None):
    """Lo stato del 30/12 (20 e 50 nello SPY, 88 nell'IEF) con `chiuse`: tre giri in tre giorni, con le regole vecchie che direbbero sempre «dentro»."""
    monkeypatch.setattr(E, "CHIUSE", chiuse)
    _stato_del_30_dicembre(tmp_path)
    monkeypatch.setattr(E, "quota_20", lambda cal, g: (1.0, "20"))
    for k in ("quota_50", "quota_96"):
        monkeypatch.setattr(E, k, lambda *a: (1.0, "dentro"))
    monkeypatch.setattr(E, "quota_88", lambda cal, g: (1.0, "88: dentro"))
    monkeypatch.setattr(E, "controlla_fresco", lambda *a: None)
    s = SessioneFinta(pos={"SPY": 80, "IEF": 220.2}, contante=40_000.0)
    stati = []
    for giorno in ("2026-12-21", "2026-12-22", "2026-12-23"):
        s.giorno = giorno
        E.giro(cliente=E.Alpaca(s), dati=dati or {"SPY": _dati_buoni()["SPY"], "errori": {}}, cartella=tmp_path, dormi=lambda x: None, stampa=lambda *a: None)
        stati.append(_stato(tmp_path))
    return s, stati


def test_chiuse_50_88_96_vende_tutto_il_loro_e_la_20_resta(tmp_path, monkeypatch):
    s, stati = _tre_giri(tmp_path, monkeypatch, TRANNE_LA_20)
    assert len(_post(s, "IEF")) == 1 and _post(s, "IEF")[0][2]["side"] == "sell"
    primo = _post(s, "SPY")[0][2]
    assert primo["side"] == "sell" and float(primo["qty"]) == pytest.approx(40, abs=0.1)                             # le 40 della 50, non quelle della 20
    for d in stati:
        assert all(d["parti"][k]["quote"] == 0 for k in TRANNE_LA_20) and d["parti"]["20-vigilia"]["quote"] == pytest.approx(40, abs=0.3)
    assert stati[-1]["parti"]["20-vigilia"]["quote"] == pytest.approx(float(s.pos["SPY"]), abs=1e-6)                 # tutto lo SPY del conto è della 20
    ferme = [[d["parti"][k]["contanti"] for k in TRANNE_LA_20] for d in stati]
    assert ferme[0] == ferme[1] == ferme[2]                                                                          # i loro soldi restano fermi


def test_chiuse_50_88_96_senza_yahoo_la_20_va_avanti(chiuse_56_88, monkeypatch):
    monkeypatch.setattr(E, "CHIUSE", TRANNE_LA_20)
    assert E.fonti_utili() == {"SPY", "IEF"}                                                                         # niente Cboe né FRED; lo SPY per calendario e misura
    g, adesso = pd.Timestamp("2026-12-21"), datetime(2026, 12, 21, 15, 40, tzinfo=NY)
    pesi, note, _, errori, ferme = E.quote_strategie({"errori": {"SPY": "giu'", "IEF": "giu'"}}, g, adesso, {"pesi": {k: 1.0 for k in E.STRATEGIE}})
    assert errori == [] and ferme == {} and {k for k, v in pesi.items() if v} == {"20-vigilia"}


def test_tutte_chiuse_si_svuota_e_non_ordina_piu(tmp_path, monkeypatch):
    """Se il proprietario spegne anche la 20: un giro vende tutto (quantità esatte del conto), poi nessun ordine e nessun interesse."""
    s, stati = _tre_giri(tmp_path, monkeypatch, {k: "2026-12-31" for k in E.STRATEGIE})
    assert {(o[2]["symbol"], o[2]["side"], float(o[2]["qty"])) for o in _post(s)} == {("SPY", "sell", 80.0), ("IEF", "sell", 220.2)}
    assert all(p["quote"] == 0 for d in stati for p in d["parti"].values())
    assert E.interessi(stati[-1]["parti"], 1)[1] == 0 and [p["contanti"] for p in stati[0]["parti"].values()] == [p["contanti"] for p in stati[2]["parti"].values()]
    assert all("ferme" not in r["stato"] for r in E.leggi_giornale(tmp_path / "giornale.csv"))
