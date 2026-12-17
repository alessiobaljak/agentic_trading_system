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


class Risposta:
    def __init__(self, codice, corpo):
        self.status_code, self._corpo, self.text = codice, corpo, json.dumps(corpo)

    def json(self):
        return self._corpo


class SessioneFinta:
    """Un conto demo finto: orologio, conto, posizioni, ordini. Un ordine si esegue subito al prezzo dato."""

    def __init__(self, aperto=True, ora="15:40:00", pos=0, contante=100_000.0, valore=100_000.0, prezzo=500.0, aperti=(), conto="PA2SECONDO",
                 ore=None, rompi_dopo_post=False, esegui=True, passati=()):
        self.aperto, self.ora, self.pos, self.contante, self.valore, self.prezzo = aperto, ora, pos, contante, valore, prezzo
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
            return Risposta(200, [{"symbol": "SPY", "qty": str(self.pos)}] if self.pos else [])
        if p == "/v2/orders":
            if params.get("status") == "all":
                return Risposta(200, self.passati + self.aperti + list(self.ordini.values()))
            return Risposta(200, self.aperti)
        if p == "/v2/orders:by_client_order_id":
            o = next((o for o in self.ordini.values() if o["client_order_id"] == params["client_order_id"]), None)
            return Risposta(200, o) if o else Risposta(404, {"message": "order not found"})
        if p.startswith("/v2/orders/"):
            return Risposta(200, self.ordini[p.rsplit("/", 1)[1]])
        if p == "/v2/stocks/SPY/trades/latest":
            return Risposta(200, {"trade": {"p": self.prezzo, "t": f"2026-12-21T{self.ora}-05:00"}})
        raise AssertionError("chiamata non prevista " + url)

    def post(self, url, json=None, timeout=None, allow_redirects=True):
        assert allow_redirects is False
        self.chiamate.append(("POST", url, json))
        q = int(json["qty"])
        oid = f"o{len(self.ordini) + 1}"
        if self.esegui:
            self.ordini[oid] = {**json, "id": oid, "status": "filled", "filled_qty": str(q), "filled_avg_price": str(self.prezzo)}
            self.pos += q if json["side"] == "buy" else -q
            self.contante -= (q if json["side"] == "buy" else -q) * self.prezzo
        else:
            self.ordini[oid] = {**json, "id": oid, "status": "accepted", "filled_qty": "0", "filled_avg_price": None}
        if self.rompi_dopo_post:
            raise TimeoutError("risposta persa dopo l'invio")
        return Risposta(200, {**json, "id": oid, "status": "new"})

    def esegui_tutto(self):
        for o in self.ordini.values():
            if o["status"] != "filled":
                q = int(o["qty"])
                o.update(status="filled", filled_qty=str(q), filled_avg_price=str(self.prezzo))
                self.pos += q if o["side"] == "buy" else -q


def _post(s):
    return [c for c in s.chiamate if c[0] == "POST"]


@pytest.fixture
def pesi(monkeypatch):
    valori = {"20-vigilia": 1.0, "50-VIX9D": 1.0, "56-incertezza": 0.0}
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, stato: (dict(valori), ["finto"], {}, list(dati.get("errori", {}).values())))
    return valori


def _giro(s, cartella, prova=False, errori=None):
    return E.giro(prova=prova, cliente=E.Alpaca(s), dati={"errori": errori or {}}, cartella=cartella, dormi=lambda x: None,
                  stampa=lambda *a: None)


# ------------------------------------------------------------------ indirizzi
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


def test_tutte_le_chiamate_vanno_al_demo(tmp_path, pesi):
    s = SessioneFinta()
    _giro(s, tmp_path)
    for _, url, _ in s.chiamate:
        assert url.startswith(("https://paper-api.alpaca.markets/", "https://data.alpaca.markets/"))


# ------------------------------------------------------------------ quando non si ordina
def test_mercato_chiuso_niente_ordine(tmp_path, pesi):
    s = SessioneFinta(aperto=False)
    r = _giro(s, tmp_path)
    assert not _post(s) and r["ordine"] is None and "mercato chiuso" in r["riga"]["stato"]
    assert "mercato chiuso" in (tmp_path / "giornale.csv").read_text()


@pytest.mark.parametrize("ora", ["15:00:00", "15:56:00", "09:45:00"])
def test_fuori_finestra_niente_ordine(tmp_path, pesi, ora):
    s = SessioneFinta(ora=ora)
    _giro(s, tmp_path)
    assert not _post(s)


def test_ordine_aperto_su_spy_niente_ordine(tmp_path, pesi):
    s = SessioneFinta(aperto=False)
    _giro(s, tmp_path)                                         # primo giro (mercato chiuso): crea lo stato
    s.aperto, s.aperti = True, [{"id": "x", "symbol": "SPY", "status": "new"}]
    r = _giro(s, tmp_path)
    assert not _post(s) and "aperti su SPY" in r["riga"]["stato"]


def test_prova_niente_ordine_niente_file(tmp_path, pesi):
    s = SessioneFinta()
    r = _giro(s, tmp_path, prova=True)
    assert not _post(s) and list(tmp_path.iterdir()) == []
    assert r["piano"]["finale"] == 133                         # 2 parti da 33.333,33 al 100% a 500: 133,33 quote


# ------------------------------------------------------------------ l'ordine
def test_ordine_day_a_mercato_e_idempotenza(tmp_path, pesi):
    s = SessioneFinta()
    r1 = _giro(s, tmp_path)
    post = _post(s)
    assert len(post) == 1
    corpo = post[0][2]
    assert corpo["type"] == "market" and corpo["time_in_force"] == "day" and corpo["symbol"] == "SPY"
    assert corpo["side"] == "buy" and corpo["qty"] == "133" and corpo["client_order_id"] == "demo2-2026-12-21"
    assert r1["riga"]["stato"] == "filled"
    # rilanciato nello stesso giorno: nessun secondo ordine
    r2 = _giro(s, tmp_path)
    assert len(_post(s)) == 1 and "gia' fatto" in r2["riga"]["stato"]
    assert len((tmp_path / "giornale.csv").read_text().strip().splitlines()) == 3    # intestazione + una riga per giro
    # anche con lo stato perso: rifiutato (giornale e ordini demo2-* esistono), nessun ordine
    (tmp_path / "stato.json").unlink()
    with pytest.raises(E.Rifiuto):
        _giro(s, tmp_path)
    assert len(_post(s)) == 1


def test_parti_seguono_la_posizione_vera(tmp_path, pesi):
    s = SessioneFinta()
    _giro(s, tmp_path)
    st = json.loads((tmp_path / "stato.json").read_text())
    q = {k: v["quote"] for k, v in st["parti"].items()}
    assert abs(sum(q.values()) - 133) < 1e-9 and q["56-incertezza"] == 0
    tot = sum(v["contanti"] + v["quote"] * 500 for v in st["parti"].values())
    assert abs(tot - 100_000) < 1e-6
    assert "sell" not in (tmp_path / "giornale.csv").read_text()


# ------------------------------------------------------------------ somma e limiti
def test_somma_delle_tre_quote():
    parti = E.parti_iniziali(90_000)
    pl = E.piano(parti, {"20-vigilia": 1.0, "50-VIX9D": 0.0, "56-incertezza": 1.0}, 400.0, 0, 90_000, 90_000)
    assert pl["volute"]["20-vigilia"] == pytest.approx(75.0) and pl["volute"]["50-VIX9D"] == 0
    assert pl["somma"] == pytest.approx(150.0) and pl["voluta"] == 150 and pl["diff"] == 150
    pl = E.piano(parti, {s: 1.0 for s in E.STRATEGIE}, 400.0, 0, 90_000, 90_000)
    assert pl["voluta"] == 225 and pl["finale"] == 223          # contante: 99,5% di 90.000 / 400 = 223
    pl = E.piano(parti, {s: 0.0 for s in E.STRATEGIE}, 400.0, 0, 90_000, 90_000)
    assert pl["finale"] == 0 and pl["diff"] == 0


def test_limiti_di_quantita():
    parti = E.parti_iniziali(30_000)
    # niente leva: il contante (solo 1.000) limita l'acquisto
    pl = E.piano(parti, {s: 1.0 for s in E.STRATEGIE}, 100.0, 0, 1_000, 30_000)
    assert pl["finale"] == 9 and pl["diff"] == 9
    # niente corti: da 50 quote a peso zero si vende al massimo 50
    pl = E.piano(parti, {s: 0.0 for s in E.STRATEGIE}, 100.0, 50, 25_000, 30_000)
    assert pl["finale"] == 0 and pl["diff"] == -50
    # tetto dell'ordine: valore dell'ordine <= 110% del conto
    pl = E.piano(parti, {s: 1.0 for s in E.STRATEGIE}, 100.0, 0, 1e9, 10_000)
    assert pl["diff"] * 100.0 <= E.TETTO_ORDINE * 10_000 and pl["diff"] == 110
    with pytest.raises(E.Rifiuto):
        E.piano(parti, {s: 1.0 for s in E.STRATEGIE}, 0.0, 0, 1_000, 30_000)
    with pytest.raises(E.Rifiuto):
        E.piano(parti, {s: 1.0 for s in E.STRATEGIE}, 100.0, 0, 1_000, 0.0)


def test_posizione_corta_rifiutata(tmp_path, pesi):
    s = SessioneFinta(pos=-5)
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


# ------------------------------------------------------------------ correzioni della revisione del 17/12 (quattro Alti)
def test_orologio_che_scade_durante_lo_scarico(tmp_path, pesi):
    s = SessioneFinta(ore=["15:50:00", "15:57:00"])           # prima lettura dentro la finestra, seconda a 3 minuti dalla chiusura
    r = _giro(s, tmp_path)
    assert not _post(s) and "finestra scaduta" in r["riga"]["stato"]


def test_orologio_riletto_ancora_buono(tmp_path, pesi):
    s = SessioneFinta(ore=["15:40:00", "15:41:00"])
    _giro(s, tmp_path)
    assert len(_post(s)) == 1


def test_dato_mancante_niente_ordine(tmp_path, pesi):
    s = SessioneFinta()
    r = _giro(s, tmp_path, errori={"VIX9D": "Cboe giu'"})
    assert not _post(s) and "Cboe giu'" in r["riga"]["stato"]


def test_attesa_della_56_non_ferma_le_altre(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, stato: (
        {"20-vigilia": 1.0, "50-VIX9D": 0.0, "56-incertezza": 0.0}, ["56: ... IN ATTESA del dato"], {}, []))
    s = SessioneFinta()
    _giro(s, tmp_path)
    assert len(_post(s)) == 1


def test_errore_dopo_invio_lascia_traccia_e_si_riconcilia(tmp_path, pesi):
    s = SessioneFinta(rompi_dopo_post=True)
    with pytest.raises(TimeoutError):
        _giro(s, tmp_path)
    st = json.loads((tmp_path / "stato.json").read_text())
    assert st["in_volo"]["id_cliente"] == "demo2-2026-12-21" and st["in_volo"]["quantita"] == 133
    s.rompi_dopo_post = False
    r = _giro(s, tmp_path)                                     # stesso giorno: riconcilia, nessun secondo ordine
    assert len(_post(s)) == 1
    st = json.loads((tmp_path / "stato.json").read_text())
    assert st["in_volo"] is None and abs(sum(v["quote"] for v in st["parti"].values()) - 133) < 1e-9
    giornale = (tmp_path / "giornale.csv").read_text()
    assert "o1" in giornale and "chiuso al giro dopo" in giornale
    assert "gia' fatto" in r["riga"]["stato"] or "gia' mandato" in r["riga"]["stato"]


def test_ordine_non_chiuso_in_60_secondi(tmp_path, pesi):
    s = SessioneFinta(esegui=False)
    _giro(s, tmp_path)
    st = json.loads((tmp_path / "stato.json").read_text())
    assert st["in_volo"] and all(v["quote"] == 0 for v in st["parti"].values())
    s.esegui_tutto()
    _giro(s, tmp_path)
    st = json.loads((tmp_path / "stato.json").read_text())
    assert st["in_volo"] is None and abs(sum(v["quote"] for v in st["parti"].values()) - 133) < 1e-9
    assert len(_post(s)) == 1
    assert len((tmp_path / "giornale.csv").read_text().strip().splitlines()) == 3   # la riga dell'ordine aggiornata + quella del giro


def test_primo_giro_con_spy_nel_conto_rifiutato(tmp_path, pesi):
    s = SessioneFinta(pos=42)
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
    st = json.loads((tmp_path / "stato.json").read_text())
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
    s = SessioneFinta(passati=[{"id": "v", "status": "filled", "client_order_id": "demo2-2026-12-18"}])
    with pytest.raises(E.Rifiuto, match="demo2"):
        _giro(s, tmp_path)


def test_interruttore_fermo(tmp_path, pesi):
    (tmp_path / "FERMO").write_text("")
    s = SessioneFinta()
    r = _giro(s, tmp_path)
    assert not _post(s) and "FERMO" in r["riga"]["stato"]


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
