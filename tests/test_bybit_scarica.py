"""Lo scaricatore di Bybit (research/bybit/scarica_bybit.py) con un'interfaccia finta: da qui Bybit risponde 403."""
import gzip
import io
import json
import os
import urllib.error

import pytest

from research.bybit import scarica_bybit as sb

G = sb.GIORNO_MS
ORA = sb.INIZIO_MS + 1500 * G + 5 * 3600_000       # 1500 giorni dopo il 1° gennaio 2020, alle 05:00


def _finto(quotata_giorno=1000, simboli=("AAAUSDT", "BBBUSDT"), errore_su=None):
    """Interfaccia finta: ogni moneta quotata dal giorno ``quotata_giorno``, funding ogni 8 ore, un dato al giorno."""
    chiamate = []
    inizio = sb.INIZIO_MS + quotata_giorno * G

    def prendi(percorso, p):
        chiamate.append((percorso, dict(p)))
        s = p.get("symbol")
        if errore_su and s == errore_su:
            raise sb.ErroreApi("retCode 10001: symbol invalid")
        if percorso == "/v5/market/instruments-info":
            if p.get("status"):
                return {"list": [], "nextPageCursor": ""}
            return {"list": [{"symbol": x, "contractType": "LinearPerpetual", "quoteCoin": "USDT", "status": "Trading",
                              "launchTime": str(inizio), "deliveryTime": "0", "fundingInterval": 480,
                              "baseCoin": x[:3]} for x in simboli] +
                    [{"symbol": "BTCUSDT-27DEC24", "contractType": "LinearFutures", "quoteCoin": "USDT"}],
                    "nextPageCursor": ""}
        if percorso == "/v5/market/funding/history":
            fine = p.get("endTime", ORA)
            tss = [t for t in range(inizio, ORA + 1, 8 * 3600_000) if t <= fine]
            tss = sorted(tss, reverse=True)[: p["limit"]]
            return {"list": [{"symbol": s, "fundingRate": "0.0001", "fundingRateTimestamp": str(t)} for t in tss]}
        giorni = [t for t in range(inizio, ORA + 1, G)]
        if percorso == "/v5/market/kline":
            tss = sorted([t for t in giorni if p["start"] <= t <= p["end"]], reverse=True)[: p["limit"]]
            return {"list": [[str(t), "1", "2", "0.5", "1.5", "10", "15"] for t in tss]}
        if percorso == "/v5/market/open-interest":
            tss = sorted([t for t in giorni if p["startTime"] <= t <= p["endTime"]], reverse=True)
            # due pagine con il cursore
            if p.get("cursor"):
                tss = tss[100:200]
                return {"list": [{"openInterest": "7", "timestamp": str(t)} for t in tss], "nextPageCursor": ""}
            return {"list": [{"openInterest": "7", "timestamp": str(t)} for t in tss[:100]],
                    "nextPageCursor": "avanti" if len(tss) > 100 else ""}
        if percorso == "/v5/market/account-ratio":
            tss = sorted([t for t in giorni if p["startTime"] <= t <= p["endTime"]], reverse=True)[: p["limit"]]
            return {"list": [{"symbol": s, "buyRatio": "0.6", "sellRatio": "0.4", "timestamp": str(t)} for t in tss]}
        raise AssertionError(percorso)

    return prendi, chiamate


def _leggi_archivio(url, timeout=0):
    return b'<a href="AAAUSDT/">x</a><a href="ZZZUSDT/">x</a><a href="BTCPERP/">x</a><a href="BTCUSDT-27DEC24/">x</a>'


def test_funding_va_indietro_fino_alla_quotazione():
    prendi, chiamate = _finto()
    righe = sb.funding(prendi, "AAAUSDT", ORA)
    attese = len(range(sb.INIZIO_MS + 1000 * G, ORA + 1, 8 * 3600_000))
    assert len(righe) == attese
    assert righe[0][0] == sb.INIZIO_MS + 1000 * G
    assert len({r[0] for r in righe}) == len(righe)
    assert [c for c in chiamate if c[0].endswith("funding/history")][0][1]["endTime"] == ORA


def test_candele_senza_il_giorno_in_corso_e_si_ferma_prima_della_quotazione():
    prendi, chiamate = _finto(quotata_giorno=200)
    righe = sb.candele(prendi, "AAAUSDT", ORA)
    assert righe[0][0] == sb.INIZIO_MS + 200 * G
    assert all(r[0] + G <= ORA for r in righe)
    assert len(righe) == 1500 - 200          # il giorno 1500 è in corso
    assert righe[-1][1:] == ("1", "2", "0.5", "1.5", "10", "15")
    # finestre da 1000 giorni: due bastano per 1300 giorni
    assert len([c for c in chiamate if c[0].endswith("kline")]) == 2


def test_oi_usa_il_cursore_e_le_finestre():
    prendi, chiamate = _finto(quotata_giorno=1000)
    righe = sb.oi(prendi, "AAAUSDT", ORA)
    assert len(righe) == 501
    assert any(c[1].get("cursor") == "avanti" for c in chiamate)


def test_rapporto_ripiega_senza_date_se_l_interfaccia_le_rifiuta():
    def prendi(percorso, p):
        if "startTime" in p:
            raise sb.ErroreApi("retCode 10001: params error")
        return {"list": [{"buyRatio": "0.5", "sellRatio": "0.5", "timestamp": str(ORA - G)}]}
    assert sb.rapporto(prendi, "AAAUSDT", ORA) == [(ORA - G, "0.5", "0.5")]


def test_simboli_unisce_interfaccia_e_archivio():
    prendi, _ = _finto()
    elenco, note = sb.simboli(prendi, _leggi_archivio)
    assert sorted(elenco) == ["AAAUSDT", "BBBUSDT", "ZZZUSDT"]
    assert elenco["ZZZUSDT"]["fonte"] == "archivio"
    assert note == []


def test_scarica_intero_riprende_e_scrive_per_anno(tmp_path):
    cache, uscita = str(tmp_path / "cache"), str(tmp_path / "uscita")
    prendi, chiamate = _finto(errore_su="ZZZUSDT")
    assert sb.scarica(prendi, _leggi_archivio, cache, uscita, ORA, stampa=lambda *_: None) == 0
    nomi = sorted(os.listdir(uscita))
    assert "LEGGIMI.md" in nomi
    assert "funding_2022.csv.gz" in nomi and "funding_2024.csv.gz" in nomi
    with gzip.open(os.path.join(uscita, "funding_2024.csv.gz"), "rt") as f:
        testo = f.read().splitlines()
    assert testo[0] == "simbolo,ts,tasso"
    assert {r.split(",")[0] for r in testo[1:]} == {"AAAUSDT", "BBBUSDT"}
    stato = json.load(open(os.path.join(cache, "stato.json")))
    assert stato["finito"] and stato["n_errori"] == 4          # ZZZUSDT sconosciuta per i quattro dati
    # il blocco è libero alla fine
    fd = sb._prendi_blocco(cache)
    assert fd is not None
    os.close(fd)
    # gzip senza data: rilanciato, stessi byte
    prima = open(os.path.join(uscita, "funding_2024.csv.gz"), "rb").read()
    n = len(chiamate)
    assert sb.scarica(prendi, _leggi_archivio, cache, uscita, ORA, stampa=lambda *_: None) == 0
    assert open(os.path.join(uscita, "funding_2024.csv.gz"), "rb").read() == prima
    # al secondo lancio non riscarica le monete già fatte (solo l'elenco)
    assert all(c[0] == "/v5/market/instruments-info" for c in chiamate[n:])


def test_bloccato_dal_paese_si_ferma_subito(tmp_path):
    def leggi(url, timeout=0):
        raise urllib.error.HTTPError(url, 403, "Forbidden", {},
                                     io.BytesIO(b'{"error":"configured to block access from your country"}'))
    with pytest.raises(sb.Bloccato):
        sb.prendi_http("/v5/market/time", {}, leggi=leggi, dormi=lambda s: None)


def test_limite_di_richieste_si_riprova(tmp_path):
    risposte = [urllib.error.HTTPError("u", 429, "Too many", {}, io.BytesIO(b"")),
                json.dumps({"retCode": 10006, "retMsg": "Too many visits"}).encode(),
                json.dumps({"retCode": 0, "result": {"list": [1]}}).encode()]

    def leggi(url, timeout=0):
        r = risposte.pop(0)
        if isinstance(r, Exception):
            raise r
        return r
    assert sb.prendi_http("/v5/x", {}, leggi=leggi, dormi=lambda s: None) == {"list": [1]}


def test_esito_senza_scaricamento(tmp_path):
    righe = []
    assert sb.esito(str(tmp_path / "c"), str(tmp_path / "u"), stampa=righe.append) == 0
    assert "non è ancora partito" in righe[0]


def test_nomi_strani_non_diventano_file(tmp_path):
    prendi, _ = _finto(simboli=("AAAUSDT", "../../../XUSDT", "a/bUSDT"))

    def leggi(url, timeout=0):
        return b'<a href="../ZZZUSDT/">x</a><a href="BBBUSDT/">x</a>'
    elenco, note = sb.simboli(prendi, leggi)
    assert sorted(elenco) == ["AAAUSDT", "BBBUSDT"]
    assert len([n for n in note if "scartato" in n]) == 2


def test_niente_in_uscita_se_si_ferma_a_meta(tmp_path):
    cache, uscita = str(tmp_path / "cache"), str(tmp_path / "uscita")
    prendi, _ = _finto()

    def prendi_che_si_blocca(percorso, p):
        if percorso == "/v5/market/kline":
            raise sb.Bloccato("HTTP 403 country")
        return prendi(percorso, p)
    assert sb.scarica(prendi_che_si_blocca, _leggi_archivio, cache, uscita, ORA, stampa=lambda *_: None) == 1
    assert not os.path.exists(uscita)
    assert "bloccato" in json.load(open(os.path.join(cache, "stato.json")))
    righe = []
    sb.esito(cache, uscita, stampa=righe.append)
    assert "fermo prima della fine" in righe[0]


def test_disco_quasi_pieno_si_ferma(tmp_path, monkeypatch):
    cache, uscita = str(tmp_path / "cache"), str(tmp_path / "uscita")
    prendi, chiamate = _finto()
    monkeypatch.setattr(sb, "DISCO_MINIMO", 10 ** 18)
    assert sb.scarica(prendi, _leggi_archivio, cache, uscita, ORA, stampa=lambda *_: None) == 1
    assert chiamate == [] and not os.path.exists(uscita)


def test_un_secondo_lancio_insieme_non_parte(tmp_path):
    cache = str(tmp_path / "cache")
    os.makedirs(cache)
    fd = sb._prendi_blocco(cache)
    righe = []
    prendi, chiamate = _finto()
    assert sb.scarica(prendi, _leggi_archivio, cache, str(tmp_path / "u"), ORA, stampa=righe.append) == 0
    assert "già in corso" in righe[0] and chiamate == []
    os.close(fd)


def test_la_prova_non_scrive_niente(tmp_path, monkeypatch):
    monkeypatch.setattr(sb, "CACHE", str(tmp_path / "c"))
    monkeypatch.setattr(sb, "USCITA", str(tmp_path / "u"))
    prendi, _ = _finto(quotata_giorno=1400)
    righe = []
    assert sb.solo_prova(prendi, _leggi_archivio, stampa=righe.append) == 0
    assert os.listdir(tmp_path) == []
    assert any("BTCUSDT funding" in r for r in righe)
