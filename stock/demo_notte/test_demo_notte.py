"""La notte fra azioni sul secondo demo, senza rete: Alpaca, i dati e Firebase sono finti."""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.demo2 import esegui as E
from stock.demo2.macchina import avvia as V
from stock.demo_notte import avvia as A
from stock.demo_notte import decidi as D
from stock.demo_notte import esegui as N

LUN, MAR = "2026-12-28", "2026-12-29"
CHIAVE, SEGRETO = "PK" + "A1B2C3D4E5F6G7H8", "s" * 40


class Risposta:
    def __init__(self, codice, corpo):
        self.status_code, self._corpo, self.text = codice, corpo, json.dumps(corpo)

    def json(self):
        return self._corpo


class Borsa:
    """Conto finto con l'orologio che avanza solo quando si aspetta. SPY 40 e IEF 10 sono di demo2: chi li tocca fa cadere il test."""

    def __init__(self, ora=f"{LUN} 15:45:20", conto="PA2SECONDO", chiusura="16:00", potere=100_000.0):
        self.t, self.conto, self.potere, self.chiusura = pd.Timestamp(ora, tz=E.A.NY), conto, potere, chiusura
        self.pos, self.ordini = {"SPY": 40.0, "IEF": 10.0}, []
        self.prezzi, self.respingi, self.rompi, self.parziali, self.fermi = {}, set(), set(), {}, set()
        self.extra, self.registro, self.veri, self.rifiuta_tutto, self.dopo_aperti = {}, [], {}, False, None

    def dormi(self, s):
        assert s >= 0
        self.t += pd.Timedelta(seconds=float(s))

    def orologio(self):
        g = self.t.normalize()
        ap, ch = g + pd.Timedelta(hours=9, minutes=30), pd.Timestamp(f"{g:%Y-%m-%d} {self.chiusura}", tz=E.A.NY)
        dopo = g + pd.Timedelta(days=1)
        aperta = ap <= self.t < ch
        return {"is_open": aperta, "timestamp": self.t.isoformat(), "next_close": (ch if self.t < ch else dopo + pd.Timedelta(hours=16)).isoformat(),
                "next_open": (ap if self.t < ap else dopo + pd.Timedelta(hours=9, minutes=30)).isoformat()}

    def get(self, url, params=None, timeout=None, allow_redirects=True):
        assert allow_redirects is False and url.startswith("https://paper-api.alpaca.markets/")
        p = url.split("alpaca.markets", 1)[1]
        if p == "/v2/clock":
            return Risposta(200, self.orologio())
        if p == "/v2/account":
            return Risposta(200, {"account_number": self.conto, "equity": "100000", "cash": "60000", "regt_buying_power": str(self.potere), "shorting_enabled": True, **self.extra})
        if p == "/v2/positions":
            return Risposta(200, [{"symbol": s, "qty": f"{q:g}", "market_value": str(q * self.veri.get(s, self.prezzi.get(s, 100.0)))} for s, q in self.pos.items() if q])
        if p == "/v2/orders":
            L = [o for o in self.ordini if params["status"] == "all" or o["status"] == "accepted"]
            L = [o for o in L if o["submitted_at"] >= params["after"] and o["submitted_at"] < params.get("until", "9")]
            if params["status"] == "open" and self.dopo_aperti:
                self.dopo_aperti(self)                             # qualcosa succede sul conto subito dopo la lettura degli ordini aperti
            return Risposta(200, sorted(L, key=lambda o: o["submitted_at"], reverse=True)[:params["limit"]])
        raise AssertionError("chiamata non prevista " + url)

    def _esegui(self, corpo):
        assert corpo["symbol"] not in ("SPY", "IEF") and corpo["type"] == "market" and corpo["time_in_force"] == "day"
        assert not any(o["client_order_id"] == corpo["client_order_id"] for o in self.ordini), "nome già usato"
        s, q, segno = corpo["symbol"], float(corpo["qty"]), 1 if corpo["side"] == "buy" else -1
        fatta = 0.0 if s in self.fermi else q * self.parziali.get(s, 1.0)
        o = {**corpo, "id": str(len(self.ordini)), "status": "filled" if fatta == q else "accepted" if s in self.fermi else "partially_filled", "filled_qty": f"{fatta:g}",
             "filled_avg_price": str(self.prezzi.get(s, 100.0)) if fatta else None, "submitted_at": (self.t.tz_convert("UTC") + pd.Timedelta(len(self.ordini), "us")).isoformat()}
        self.ordini.append(o)
        self.pos[s] = self.pos.get(s, 0.0) + segno * fatta
        return o

    def post(self, url, json=None, timeout=None, allow_redirects=True):
        assert allow_redirects is False and url == "https://paper-api.alpaca.markets/v2/orders"
        self.registro.append((self.t, json))
        if self.rifiuta_tutto or json["symbol"] in self.respingi:
            return Risposta(403, {"message": "asset cannot be sold short"})
        o = self._esegui(json)
        if json["symbol"] in self.rompi:
            self.rompi.discard(json["symbol"])
            raise ConnectionError("risposta persa")
        return Risposta(200, o)


def scelta(g=None, dopo=None, valore=10_000.0, corta=False, n=25):
    nomi = [f"L{chr(65 + i)}" for i in range(n)] + [f"C{chr(65 + i)}" for i in range(n)]
    return pd.DataFrame({"sim": nomi, "lato": [1] * n + [-1] * n, "P1": 100.0, "rif": 100.0, "qta": 1, "V2": 0.0})


@pytest.fixture
def base(tmp_path):
    N.scrivi_stato(tmp_path, {"creato": "2026-12-28", "impronta_conto": E.impronta_conto("PA2SECONDO"), "valore": 10_000.0, "notti": {}, "aperta": None})
    return tmp_path


def _entra(b, base, scelta=scelta):
    return N.entra(N.Alpaca(b), base, scelta, dormi=b.dormi, stampa=lambda *x: None)


def _esci(b, base):
    return N.esci(N.Alpaca(b), base, dormi=b.dormi, stampa=lambda *x: None)


def _nostre(b):
    return {s: q for s, q in b.pos.items() if s not in ("SPY", "IEF") and q}


def test_una_notte_intera_i_conti_tornano_e_le_quote_di_demo2_restano(base):
    b = Borsa()
    e = _entra(b, base)
    assert e["esito"] == "fatto" and len(_nostre(b)) == 50 and sum(_nostre(b).values()) == 0
    prima = b.registro[0][0]
    assert 40 <= (pd.Timestamp(f"{LUN} 16:00", tz=E.A.NY) - prima).total_seconds() <= 150        # niente prima di due minuti e mezzo dalla chiusura
    assert _entra(b, base)["esito"] == "gia_fatto" and len(b.registro) == 50
    b.t = pd.Timestamp(f"{MAR} 09:25", tz=E.A.NY)
    b.prezzi = {**{f"L{chr(65 + i)}": 102.0 for i in range(25)}, **{f"C{chr(65 + i)}": 101.0 for i in range(25)}}        # +2 $ sui comprati, -1 $ sui venduti
    e = _esci(b, base)
    assert e["esito"] == "fatto" and not _nostre(b) and b.pos["SPY"] == 40 and b.pos["IEF"] == 10
    assert all(t >= pd.Timestamp(f"{MAR} 09:30", tz=E.A.NY) for t, _ in b.registro[50:])
    s = N.leggi_stato(base)
    spese = N.SEC * (25 * 102 + 2500) + N.PRESTITO / 360 * 2500
    assert s["aperta"] is None and s["valore"] == pytest.approx(10_000 + 50 - 25 - spese, abs=0.01)
    n = N.leggi_csv(base / N.F_NOTTI)
    assert len(n) == 1 and n[0]["comprati"] == n[0]["venduti"] == "25" and len(N.leggi_csv(base / N.F_TITOLI)) == 50
    assert _esci(b, base)["esito"] == "niente" and _entra(b, base)["esito"] == "fuori_finestra"


@pytest.mark.parametrize("cambia, parola", [
    (lambda b, base: (base / "FERMO").touch(), "FERMO"), (lambda b, base: b.pos.update(XYZ=3.0), "in mano"), (lambda b, base: setattr(b, "potere", 15_000.0), "potere"),
    (lambda b, base: b.extra.update(trading_blocked=True), "non può operare"), (lambda b, base: b.extra.update(shorting_enabled=False), "non può operare")])
def test_blocchi_nessun_ordine(base, cambia, parola):
    b = Borsa()
    cambia(b, base)
    e = _entra(b, base)
    assert e["esito"] == "bloccato" and parola in e["dettaglio"] and not b.ordini and N.leggi_stato(base)["aperta"] is None


def test_un_altro_conto_e_rifiutato(base):
    b = Borsa(conto="PA1ALTRO")
    for f in (_entra, _esci):
        with pytest.raises(E.Rifiuto):
            f(b, base)
    assert not b.ordini


def test_fermo_messo_durante_l_attesa_blocca_l_entrata_ma_mai_l_uscita(base):
    b = Borsa()

    def tardi(*a):
        (base / "FERMO").touch()
        return scelta()
    assert _entra(b, base, tardi)["esito"] == "bloccato" and not b.ordini
    (base / "FERMO").unlink()
    _entra(b, base)
    (base / "FERMO").touch()
    b.t = pd.Timestamp(f"{MAR} 09:45", tz=E.A.NY)
    assert _esci(b, base)["esito"] == "fatto" and not _nostre(b)


@pytest.mark.parametrize("male", [
    lambda f: pd.concat([f, f.iloc[:1]]), lambda f: f.assign(qta=5), lambda f: f.assign(sim=["SPY", *f.sim[1:]]), lambda f: f.assign(sim=["../X", *f.sim[1:]]), lambda f: f.assign(lato=1),
    lambda f: f.assign(qta=0), lambda f: f.assign(P1=np.nan), lambda f: f.assign(qta=1.5), lambda f: f.assign(P1=205.0), lambda f: f.assign(P1=5.0, qta=39), lambda f: f.drop(columns="rif"), lambda f: f.assign(rif=np.nan), lambda f: f.assign(P1=60.0, qta=3)])
def test_una_scelta_fuori_dai_limiti_non_ordina(base, male):
    b = Borsa()
    with pytest.raises(E.Rifiuto):
        _entra(b, base, lambda *a: male(scelta()))
    assert not b.ordini and N.leggi_stato(base)["aperta"] is None


def test_dati_mancanti_o_calcolo_troppo_lungo_nessun_ordine(base):
    b = Borsa()

    def manca(*a):
        raise D.DatiMancanti("x")
    with pytest.raises(D.DatiMancanti):
        _entra(b, base, manca)

    def lenta(*a):
        b.dormi(14.5 * 60)
        return scelta()
    assert _entra(b, base, lenta)["esito"] == "bloccato" and not b.ordini


def test_ordini_respinti_risposte_perse_e_parziali(base):
    b = Borsa()
    b.respingi, b.rompi, b.parziali = {"CA", "CB"}, {"LA"}, {"LB": 0.5}
    f = scelta().assign(qta=2, P1=100.0)
    e = _entra(b, base, lambda *a: f.assign(P1=99.0))
    assert e["esito"] == "fatto" and len(_nostre(b)) == 48 and b.pos["LA"] == 2 and b.pos["LB"] == 1
    assert len(b.registro) == 50                                 # nessun ordine rimandato
    b.t, b.parziali = pd.Timestamp(f"{MAR} 09:25", tz=E.A.NY), {}
    assert _esci(b, base)["esito"] == "fatto" and not _nostre(b)
    n = N.leggi_csv(base / N.F_NOTTI)[0]
    assert (n["comprati"], n["venduti"], n["respinti"], n["in_parte"]) == ("25", "23", "2", "1") and float(n["lordo"]) == 0


def test_troppi_rifiuti_di_fila_ci_si_ferma(base):
    b = Borsa()
    b.respingi = set(scelta().sim)
    e = _entra(b, base)
    assert e["esito"] == "fatto_in_parte" and len(b.registro) == N.RESPINTI_MAX and not _nostre(b)


def test_il_programma_cade_a_meta_e_la_mattina_chiude_tutto(base):
    b = Borsa()
    vero, n = b.post, []

    def cade(*a, **k):
        n.append(1)
        if len(n) > 20:
            raise KeyboardInterrupt
        return vero(*a, **k)
    b.post = cade
    with pytest.raises(KeyboardInterrupt):
        _entra(b, base)
    assert len(_nostre(b)) == 20 and N.leggi_stato(base)["aperta"]["giorno"] == LUN
    b.post = vero
    assert _entra(b, base)["esito"] == "gia_fatto"
    b.t = pd.Timestamp(f"{MAR} 09:25", tz=E.A.NY)
    assert _esci(b, base)["esito"] == "fatto" and not _nostre(b)
    assert sum(x["comprati"] == "10" for x in N.leggi_csv(base / N.F_NOTTI)) == 1


def test_titolo_sospeso_resta_e_blocca_l_entrata_poi_si_chiude(base):
    b = Borsa()
    _entra(b, base)
    b.fermi = {"LA"}
    b.t = pd.Timestamp(f"{MAR} 09:25", tz=E.A.NY)
    e = _esci(b, base)
    assert e["esito"] == "bloccato" and "LA" in e["dettaglio"] and set(_nostre(b)) == {"LA"}
    assert sum(o["symbol"] == "LA" and o["side"] == "sell" for o in b.ordini) == 1                # l'ordine aperto non si raddoppia
    b.t = pd.Timestamp(f"{MAR} 15:45:20", tz=E.A.NY)
    assert _entra(b, base)["esito"] == "bloccato"
    o = next(o for o in b.ordini if o["symbol"] == "LA" and o["side"] == "sell")                  # riapre: l'ordine si esegue
    o.update(status="filled", filled_qty="1", filled_avg_price="100")
    b.pos["LA"] = 0
    assert _esci(b, base)["esito"] == "fatto" and N.leggi_stato(base)["aperta"] is None


def test_azioni_divise_nella_notte_si_vende_tutto_e_i_dollari_tornano(base):
    b = Borsa()
    _entra(b, base)
    b.pos["LA"], b.prezzi["LA"] = 4.0, 25.0                       # una divisione 4 a 1
    b.pos["CA"], b.prezzi["CA"] = -4.0, 25.0
    b.t = pd.Timestamp(f"{MAR} 09:25", tz=E.A.NY)
    e = _esci(b, base)
    assert e["esito"] == "fatto_in_parte" and "divisione" in e["dettaglio"] and not _nostre(b)
    assert float(N.leggi_csv(base / N.F_NOTTI)[0]["lordo"]) == 0


def test_rifiuti_all_apertura_non_consumano_la_giornata(base):
    b = Borsa()
    _entra(b, base)
    b.rifiuta_tutto, b.t, n = True, pd.Timestamp(f"{MAR} 09:25", tz=E.A.NY), len(b.registro)
    assert _esci(b, base)["esito"] == "bloccato" and len(b.registro) == n + 50 * N.TENTATIVI_LANCIO
    b.rifiuta_tutto, b.t = False, pd.Timestamp(f"{MAR} 10:30", tz=E.A.NY)
    assert _esci(b, base)["esito"] == "fatto" and not _nostre(b)


def test_un_ordine_che_si_esegue_fra_le_due_letture_non_si_raddoppia(base):
    b = Borsa()
    _entra(b, base)
    b.fermi, b.t = {"LA"}, pd.Timestamp(f"{MAR} 09:45", tz=E.A.NY)
    _esci(b, base)

    def adesso(x):                                               # l'ordine rimasto aperto si esegue subito dopo che il programma ha letto gli ordini aperti
        o = next(o for o in x.ordini if o["symbol"] == "LA" and o["side"] == "sell")
        if o["status"] == "accepted":
            o.update(status="filled", filled_qty="1", filled_avg_price="100")
            x.pos["LA"] = 0
    b.dopo_aperti, b.t = adesso, pd.Timestamp(f"{MAR} 10:30", tz=E.A.NY)
    assert _esci(b, base)["esito"] == "fatto" and not _nostre(b)
    assert sum(o["symbol"] == "LA" for o in b.ordini) == 2


def test_un_lato_respinto_ci_si_ferma_quasi_pari(base):
    b = Borsa()
    b.respingi = {s for s in scelta().sim if s.startswith("C")}
    e = _entra(b, base)
    assert e["esito"] == "fatto_in_parte" and len(_nostre(b)) == N.SQUILIBRIO_MAX


def test_valore_vero_sul_conto_oltre_i_limiti_avvisa(base):
    b = Borsa()
    b.veri = {"LA": 19_500.0}
    e = _entra(b, base)
    assert e["esito"] == "fatto_in_parte" and "oltre i limiti" in e["dettaglio"] and "LA" in e["dettaglio"]


def test_piu_di_500_ordini_nell_elenco_non_fermano_l_uscita(base):
    b = Borsa()
    _entra(b, base)
    for k in range(700):
        b.ordini.append({"client_order_id": f"altro-{k}", "symbol": "SPY", "side": "buy", "status": "canceled", "filled_qty": "0", "filled_avg_price": None,
                         "submitted_at": (pd.Timestamp(f"{LUN} 23:00", tz="UTC") + pd.Timedelta(k, "s")).isoformat()})
    b.t = pd.Timestamp(f"{MAR} 09:45", tz=E.A.NY)
    assert _esci(b, base)["esito"] == "fatto" and not _nostre(b) and N.leggi_csv(base / N.F_NOTTI)[0]["comprati"] == "25"


def test_titolo_sparito_e_titolo_sconosciuto_danno_l_allarme(base):
    b = Borsa()
    _entra(b, base)
    b.pos["LA"], b.pos["NUOVA"] = 0, 2.0
    b.t = pd.Timestamp(f"{MAR} 09:25", tz=E.A.NY)
    e = _esci(b, base)
    assert e["esito"] == "fatto_in_parte" and "LA" in e["dettaglio"] and "NUOVA" in e["dettaglio"] and b.pos["NUOVA"] == 2
    assert _esci(b, base)["esito"] == "bloccato"


def test_mai_uscita_lo_stesso_giorno_ne_a_borsa_chiusa(base):
    b = Borsa()
    _entra(b, base)
    assert _esci(b, base)["esito"] == "fuori_finestra"
    b.t = pd.Timestamp(f"{MAR} 07:00", tz=E.A.NY)
    assert _esci(b, base)["esito"] == "fuori_finestra" and len(_nostre(b)) == 50


def test_seduta_corta(base):
    b = Borsa(ora=f"{LUN} 12:45:20", chiusura="13:00")
    visto = []
    assert _entra(b, base, lambda g, dopo, v, corta: visto.append((str(dopo.date()), corta)) or scelta())["esito"] == "fatto" and visto == [(MAR, True)]
    assert _entra(Borsa(ora=f"{LUN} 12:45:20"), base)["esito"] == "fuori_finestra"


@pytest.mark.parametrize("sim, q, lato, idc", [("SPY", "1", "sell", "notte-x"), ("AAPL", "0", "buy", "notte-x"), ("AAPL", "1", "short", "notte-x"), ("AAPL", "1", "buy", "demo2-x"), ("aapl", "1", "buy", "notte-x")])
def test_ordini_non_previsti(sim, q, lato, idc):
    b = Borsa()
    with pytest.raises(E.Rifiuto):
        N.Alpaca(b).ordina(sim, q, lato, idc)
    assert not b.ordini


def test_misura_contro_le_aste(base):
    b = Borsa()
    _entra(b, base)
    b.t = pd.Timestamp(f"{MAR} 09:25", tz=E.A.NY)
    _esci(b, base)
    S = list(scelta().sim)
    aste = lambda sim, da, a: {"ch": pd.DataFrame(100.0, [pd.Timestamp(LUN)], S), "ap": pd.DataFrame([[101.0] * 25 + [100.0] * 25], [pd.Timestamp(MAR)], S)}
    assert N.misura(base, aste) == 1 and N.misura(base, aste) == 0
    n = N.leggi_csv(base / N.F_NOTTI)[0]
    assert float(n["lordo_aste"]) == 25 and float(n["costo_pb"]) == pytest.approx(1e4 * 25 / (5000 + 5025), abs=0.01)


# ------------------------------------------------------------------ il lancio dalla macchina
@pytest.fixture
def macchina(base, tmp_path, monkeypatch):
    cred = tmp_path / "cred"
    cred.mkdir()
    (cred / V.F_CHIAVI).write_text(f"APCA_API_KEY_ID={CHIAVE}\nAPCA_API_SECRET_KEY={SEGRETO}\nAPCA_BASE_URL={E.INDIRIZZO_DEMO}\n")
    for k, v in (("CREDENTIALS_DIRECTORY", cred), ("STATE_DIRECTORY", base), ("FIREBASE_DATABASE_URL", "https://finto.example.com")):
        monkeypatch.setenv(k, str(v))
    monkeypatch.setattr(D, "cartelle", lambda b: None)

    class Orologio(datetime):                                  # lunedì 28/12/2026 a mezzogiorno: con la data vera i test cadevano dal 31/12
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 28, 12, 0, tzinfo=E.A.NY).astimezone(tz)
    monkeypatch.setattr(A, "datetime", Orologio)
    scritti = []
    return {"scritti": scritti, "scrivi": lambda d, c, u: scritti.append(d)}


def _lancia(m, compito, f):
    r = A.principale([compito], cliente=object(), scrivi=m["scrivi"], compiti={compito: f})
    a = [d[A.ALLARME] for d in m["scritti"] if A.ALLARME in d][-1]
    return r, a and a["testo"]


def test_allarme_prima_della_pagina_resta_finche_il_compito_non_torna_a_posto(macchina, base):
    def cade(c, d, stampa):
        raise RuntimeError(f"guasto con la chiave {SEGRETO}")
    male = lambda c, d, stampa: N._esito("bloccato", LUN, "x")
    r, a = _lancia(macchina, "entra", male)
    assert r == V.CON_ALLARME and "bloccato" in a and list(macchina["scritti"][0]) == [A.ALLARME] and A.NODO in macchina["scritti"][1]
    r, a = _lancia(macchina, "entra", lambda c, d, stampa: N._esito("fuori_finestra", MAR, "", False))
    assert r == V.CON_ALLARME and "bloccato" in a
    assert _lancia(macchina, "esci", cade)[0] == V.CON_ALLARME
    assert "errore" in _lancia(macchina, "entra", lambda c, d, stampa: N._esito("fatto", MAR, "bene"))[1]      # l'entrata è a posto, l'uscita no
    assert _lancia(macchina, "esci", lambda c, d, stampa: N._esito("fatto", MAR, "bene"))[1] is None


def test_firebase_giu_non_si_dice_tutto_bene(macchina):
    def rotto(*a):
        raise OSError("giù")
    assert A.principale(["entra"], cliente=object(), scrivi=rotto, compiti={"entra": lambda c, d, stampa: N._esito("fatto", LUN, "")}) == 4


def test_notte_mancante():
    s = {"notti": {"2026-12-28": {}}, "aperta": None, "creato": "2026-12-28T10:00:00-05:00"}
    assert A.notte_mancante(s, {}, pd.Timestamp("2026-12-30")) == "2026-12-29"
    assert A.notte_mancante(s, {"entra": {"giorno": "2026-12-29"}}, pd.Timestamp("2026-12-30")) is None
    mai = lambda nato: A.notte_mancante({"notti": {}, "aperta": None, "creato": nato}, {}, pd.Timestamp("2026-12-30"))
    assert mai("2026-12-29T10:00:00-05:00") == "2026-12-29" and mai("2026-12-29T18:00:00-05:00") is None      # mai partita dal primo giorno: si dice


def test_notte_ancora_in_mano_e_un_allarme_dopo_le_undici():
    s, ora = {"aperta": {"giorno": LUN}}, lambda x: pd.Timestamp(x, tz=E.A.NY).to_pydatetime()
    assert A.ancora_in_mano(s, ora(f"{MAR} 14:00")) == LUN and LUN in A.testo_allarme({}, None, LUN)
    fine = {"aperta": {"giorno": "2026-12-31"}}                  # 1° gennaio venerdì, poi il fine settimana: è normale averla in mano fino a lunedì 4
    assert all(A.ancora_in_mano(fine, ora(x)) is None for x in ("2027-01-01 11:30", "2027-01-02 15:00", "2027-01-04 10:40"))
    assert A.ancora_in_mano(fine, ora("2027-01-04 11:30")) == "2026-12-31" and A.ancora_in_mano(fine, ora("2027-01-05 09:00")) == "2026-12-31"
    assert A.ancora_in_mano(s, ora(f"{MAR} 10:40")) is None and A.ancora_in_mano(s, ora(f"{LUN} 16:10")) is None and A.ancora_in_mano({"aperta": None}, ora(f"{MAR} 14:00")) is None


def test_compito_ucciso_resta_un_allarme_e_un_giro_fuori_orario_non_lo_toglie(macchina, base):
    def ucciso(c, d, stampa):
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        A.principale(["esci"], cliente=object(), scrivi=macchina["scrivi"], compiti={"esci": ucciso})
    assert "partito e non finito" in _lancia(macchina, "prepara", lambda c, d, stampa: N._esito("fatto", MAR, ""))[1]
    assert "partito e non finito" in _lancia(macchina, "esci", lambda c, d, stampa: N._esito("fuori_finestra", MAR, "", False))[1]
    assert _lancia(macchina, "esci", lambda c, d, stampa: N._esito("fatto", MAR, ""))[1] is None


def test_lucchetto_occupato_l_entrata_lo_dice(macchina, base, monkeypatch):
    import fcntl
    monkeypatch.setattr(A, "ATTESA_LUCCHETTO_S", {})
    h = open(base / A.F_LUCCHETTO, "a", encoding="utf-8")
    fcntl.flock(h, fcntl.LOCK_EX)
    r, a = _lancia(macchina, "entra", lambda c, d, stampa: N._esito("fatto", LUN, ""))
    h.close()
    assert r == V.CON_ALLARME and "in corso" in a


def test_pagina_non_scritta_e_un_allarme(macchina):
    scritti = []

    def scrivi(d, c, u):
        if A.NODO in d:
            raise OSError("troppo grande")
        scritti.append(d)
    assert A.principale(["entra"], cliente=object(), scrivi=scrivi, compiti={"entra": lambda c, d, stampa: N._esito("fatto", LUN, "")}) == V.CON_ALLARME
    assert "pagina non aggiornata" in scritti[-1][A.ALLARME]["testo"]


def test_le_chiavi_vanno_solo_ad_alpaca_e_mai_i_rimandi(monkeypatch):
    import requests
    visti = []

    class S:
        def get(self, url, **k):
            visti.append((url, k))
            return "ok"
    monkeypatch.setattr(requests, "get", requests.get)
    A.dati_con_chiavi(S())
    assert requests.get("https://data.alpaca.markets/v2/stocks/bars", params={}, timeout=5) == "ok" and visti[0][1]["allow_redirects"] is False
    for u in ("https://api.alpaca.markets/v2/orders", "https://example.com/", "http://data.alpaca.markets/x"):
        with pytest.raises(E.Rifiuto):
            requests.get(u)
    with pytest.raises(E.Rifiuto):
        requests.get("https://data.alpaca.markets/x", headers={"a": "b"})
    assert len(visti) == 1


# ------------------------------------------------------------------ la scelta
def test_scegli_25_e_25_nella_fetta_e_mai_un_vietato_allo_scoperto():
    n = 1400
    caso = np.random.default_rng(1)
    Z = pd.DataFrame({k: caso.normal(size=n) for k in D.T.F}).assign(sim=["".join(chr(65 + i // 26 ** k % 26) for k in range(3)) for i in range(n)], g=pd.Timestamp(LUN), P1=caso.uniform(5, 400, n), giu=0.0).assign(rif=lambda x: x.P1)

    class M:
        def predict(self, X):
            return X[:, 0]
    peggiori = set(Z.sort_values(D.T.F[0]).sim[:40])
    f = D.scegli(Z, peggiori, 10_000, [M()])
    assert (f.lato == 1).sum() == (f.lato == -1).sum() == 25 and not set(f.sim[f.lato < 0]) & peggiori
    assert (f.qta * f.P1 * D.MARGINE <= 200).all() and (f.qta >= 1).all()
    N.controlla_scelta(f, 10_000)
    with pytest.raises(D.DatiMancanti):
        D.scegli(Z.iloc[:900], set(), 10_000, [M()])


def test_il_modello_dell_anno_dopo_manca_si_dice():
    D.modello(2026)
    with pytest.raises(D.DatiMancanti, match="modello del 2031"):
        D.modello(2031)


def test_unita_di_systemd_e_installatore():
    q = Path(__file__).parent / "macchina"
    if not q.exists():
        pytest.skip("manca la cartella della macchina")
    s = (q / "trading-stock-notte@.service").read_text(encoding="utf-8")
    pr = (q / "trading-stock-notte-prova.service").read_text(encoding="utf-8")
    assert "OnFailure" in s and "OnFailure" not in pr and "avvia prova" in pr and "is-active" not in (q / "installa_notte.sh").read_text(encoding="utf-8")
    assert "alpaca2.env" in s and "ProtectSystem=strict" in s and re.search(r"MemoryMax=\d+", s)
    assert "enable --now" not in "\n".join(x for x in (q / "installa_notte.sh").read_text(encoding="utf-8").splitlines() if not x.lstrip().startswith(("#", "echo")))


def test_elenco_dei_file_completo_e_copia_che_funziona_da_sola(tmp_path):
    import subprocess
    import sys
    from stock.demo_notte.macchina import pacchetto as P
    assert P.leggi() == P.elenco(), "rilanciare python3 -m stock.demo_notte.macchina.pacchetto"
    P.copia(tmp_path / "codice")
    r = subprocess.run([sys.executable, "-B", "-W", "ignore", "-m", "stock.demo_notte.macchina.controllo"], cwd=tmp_path / "codice", capture_output=True, text=True)
    assert r.returncode == 0 and "bene" in r.stdout, r.stderr[-800:]
    (tmp_path / "demo2.json").write_text(json.dumps({"impronta_conto": "abc"}))
    (tmp_path / "stato").mkdir()
    c = [sys.executable, "-B", "-W", "ignore", "-m", "stock.demo_notte.macchina.controllo", "--stato", str(tmp_path / "demo2.json"), str(tmp_path / "stato")]
    assert subprocess.run(c, cwd=tmp_path / "codice", capture_output=True).returncode == 0 and N.leggi_stato(tmp_path / "stato")["valore"] == 10_000
    assert subprocess.run(c, cwd=tmp_path / "codice", capture_output=True).returncode == 1
