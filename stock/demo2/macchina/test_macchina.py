"""Il giro del secondo demo sulla macchina, senza rete: Alpaca, i dati e Firebase sono finti (l'Alpaca finto è quello di test_esegui)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from stock.demo2 import esegui as E
from stock.demo2.macchina import avvia as V
from stock.demo2.macchina import pacchetto as P
from stock.demo2.test_esegui import PESI, Risposta, SessioneFinta, _post

QUI = Path(__file__).parent
CHIAVE, SEGRETO = "PK" + "A1B2C3D4E5F6G7H8", "s" * 40


@pytest.fixture
def macchina(tmp_path, monkeypatch):
    """Cartelle di systemd finte, dati e quote finti, Firebase che scrive in una lista."""
    cred, stato = tmp_path / "cred", tmp_path / "stato"
    cred.mkdir(), stato.mkdir()
    (cred / V.F_CHIAVI).write_text(f"APCA_API_KEY_ID={CHIAVE}\nAPCA_API_SECRET_KEY={SEGRETO}\nAPCA_BASE_URL={E.INDIRIZZO_DEMO}\n")
    monkeypatch.setenv("CREDENTIALS_DIRECTORY", str(cred))
    monkeypatch.setenv("STATE_DIRECTORY", str(stato))
    monkeypatch.setenv("FIREBASE_DATABASE_URL", "https://finto.example.com")
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, s: (dict(PESI), ["finto"], {}, [], {}))
    monkeypatch.setattr(E, "scarica_dati", lambda: {"errori": {}})
    scritti = []
    return {"cred": cred, "stato": stato, "scritti": scritti, "scrivi": lambda d, c, u: scritti.append(d)}


def _giro(**k):
    return E.giro(dormi=lambda x: None, **k)                         # senza aspettare davvero i 60 secondi dell'esecuzione


def _lancia(m, s, argv=(), giro=_giro):
    return V.principale(list(argv), cliente=E.Alpaca(s), scrivi=m["scrivi"], giro=giro)


def _scritti(m, chiave):
    """Tutto quello che è stato scritto sotto una chiave di Firebase, in ordine."""
    return [d[chiave] for d in m["scritti"] if chiave in d]


def _allarme(m):
    a = _scritti(m, "allarmi/demo2")[-1]
    return a and a["testo"]


def test_un_giro_ordina_scrive_la_pagina_e_non_si_ripete(macchina):
    s = SessioneFinta(ora="15:33:00")
    assert _lancia(macchina, s) == 0
    assert len(_post(s, "SPY")) == 1 and len(_post(s, "IEF")) == 1
    assert list(macchina["scritti"][0]) == ["allarmi/demo2"] and _allarme(macchina) is None      # l'allarme per primo e da solo
    d = _scritti(macchina, "demo2")[-1]
    assert d["esito"] == "fatto" and d["dove"] == "macchina" and d["ultimo_giro"] == "2026-12-21" and "tavolino" not in d
    s.ora = "15:43:00"
    assert _lancia(macchina, s) == 0 and len(_post(s)) == 2          # il secondo orario del timer non fa niente
    assert _scritti(macchina, "demo2")[-1]["esito"] == "gia_fatto"


@pytest.mark.parametrize("aperto, ora", [(False, "15:40:00"), (True, "12:33:00"), (True, "15:58:00")])
def test_fuori_finestra_non_chiama_il_giro(macchina, aperto, ora):
    def mai(**k):
        raise AssertionError("il giro non va chiamato")
    assert _lancia(macchina, SessioneFinta(aperto=aperto, ora=ora), giro=mai) == 0
    assert not (macchina["stato"] / "giornale.csv").exists() and not (macchina["stato"] / "stato.json").exists()
    assert _scritti(macchina, "demo2")[-1]["esito"] == "fuori_finestra"


def test_interruttore_fermo_allarme_e_poi_riprova(macchina):
    s = SessioneFinta(ora="15:33:00")
    (macchina["stato"] / E.FERMO).write_text("")
    assert _lancia(macchina, s) == V.CON_ALLARME and not _post(s) and "FERMO" in _allarme(macchina)
    s.ora = "15:43:00"
    assert _lancia(macchina, s) == V.CON_ALLARME and not _post(s) and "bloccato" in _allarme(macchina)
    (macchina["stato"] / E.FERMO).unlink()
    assert _lancia(macchina, s) == 0 and len(_post(s)) == 2 and _allarme(macchina) is None


# ------------------------------------------------------------------ Alto 1 della revisione: «fatto» con l'ordine non partito
def test_dato_mancante_al_primo_orario_si_riprova_al_secondo(macchina, monkeypatch):
    ferme = {"96-volatilità": ["fonte SPY non arrivata"]}
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, s: (dict(PESI), [], {}, [], dict(ferme)))
    s = SessioneFinta(ora="15:33:00")
    assert _lancia(macchina, s) == V.CON_ALLARME and not _post(s)
    assert "riprovo fra dieci minuti" in _allarme(macchina) and "96" in _allarme(macchina) and not (macchina["stato"] / "stato.json").exists()
    s.ora = "15:43:00"
    assert _lancia(macchina, s) == V.CON_ALLARME and len(_post(s)) == 2        # il secondo va avanti con quello che c'è, e lo dice
    assert "fatto in parte" in _allarme(macchina) and "ferme per un dato mancante: 96" in _allarme(macchina)
    assert _lancia(macchina, s) == V.CON_ALLARME and "fatto in parte" in _allarme(macchina)      # «gia_fatto» non cancella l'allarme


def test_dato_tornato_al_secondo_orario(macchina, monkeypatch):
    ferme = {"50-VIX9D": ["manca il segnale"]}
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, s: (dict(PESI), [], {}, [], dict(ferme)))
    s = SessioneFinta(ora="15:33:00")
    assert _lancia(macchina, s) == V.CON_ALLARME and not _post(s)
    ferme.clear()
    s.ora = "15:43:00"
    assert _lancia(macchina, s) == 0 and len(_post(s)) == 2 and _allarme(macchina) is None


def test_ordine_rifiutato_da_alpaca_e_un_allarme(macchina):
    s = SessioneFinta(ora="15:43:00", esegui=False)
    vera = s.post

    def rifiuta(url, **k):
        r = vera(url, **k)
        for o in s.ordini.values():
            o["status"] = "rejected"
        return r
    s.post = rifiuta
    assert _lancia(macchina, s) == V.CON_ALLARME
    assert "SPY: rejected" in _allarme(macchina)
    assert _lancia(macchina, s) == V.CON_ALLARME and "rejected" in _allarme(macchina)


def test_prezzo_vecchio_e_un_allarme(macchina):
    s = SessioneFinta(ora="15:43:00")
    vera = s.get

    def vecchio(url, **k):
        r = vera(url, **k)
        if "/trades/latest" in url:
            r._corpo["trade"]["t"] = "2026-12-21T12:00:00-05:00"
        return r
    s.get = vecchio
    assert _lancia(macchina, s) == V.CON_ALLARME and not _post(s) and "vecchio" in _allarme(macchina)


def test_posizione_cambiata_durante_il_giro_e_un_allarme(macchina):
    s = SessioneFinta(ora="15:43:00")
    vera, n = s.get, [0]

    def cambia(url, **k):
        if url.endswith("/v2/positions"):
            n[0] += 1
            if n[0] == 2:
                s.pos["SPY"] += 1
        return vera(url, **k)
    s.get = cambia
    assert _lancia(macchina, s) == V.CON_ALLARME and "e' cambiata durante il giro" in _allarme(macchina)


# ------------------------------------------------------------------ Alto 2: l'allarme parte anche nei guasti seri
def test_stato_illeggibile_allarme(macchina):
    (macchina["stato"] / "stato.json").write_text("{rotto")
    s = SessioneFinta()
    assert _lancia(macchina, s) == V.CON_ALLARME and not _post(s) and "errore" in _allarme(macchina)


def test_disco_pieno_allarme(macchina, monkeypatch):
    def pieno(*a, **k):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(E, "scrivi_stato", pieno)
    monkeypatch.setattr(V, "scrivi_json", pieno)
    s = SessioneFinta(ora="15:43:00")
    assert _lancia(macchina, s) == V.CON_ALLARME and not _post(s) and "No space left" in _allarme(macchina)


def test_firebase_giu_non_perde_il_giro(macchina):
    s = SessioneFinta(ora="15:43:00")

    def rotto(d, c, u):
        raise RuntimeError("firebase giu'")
    macchina["scrivi"] = rotto
    assert _lancia(macchina, s) == 4 and len(_post(s)) == 2              # 4: systemd lo conta come guasto e riprova l'allarme
    assert json.loads((macchina["stato"] / V.F_ULTIMO).read_text())["esito"] == "fatto"


def test_pagina_che_cade_allarme_e_giro_salvo(macchina, monkeypatch):
    def cade(c):
        raise ValueError("pagina")
    monkeypatch.setattr(V, "pagina", cade)
    s = SessioneFinta(ora="15:43:00")
    assert _lancia(macchina, s) == V.CON_ALLARME and len(_post(s)) == 2 and "pagina non aggiornata" in _allarme(macchina)


def test_giorno_saltato_allarme(macchina):
    s = SessioneFinta(ora="15:43:00")                                    # lunedì 21/12
    assert _lancia(macchina, s) == 0
    s.giorno = "2026-12-22"
    s.ora = "12:33:00"
    assert _lancia(macchina, s) == 0                                     # il giorno dopo, fuori orario: ieri il giro c'era
    s.giorno, s.ora = "2026-12-23", "15:43:00"
    assert _lancia(macchina, s) == V.CON_ALLARME and "il 2026-12-22 non c'è stato nessun giro" in _allarme(macchina)
    s.giorno, s.ora = "2026-12-24", "15:43:00"
    assert _lancia(macchina, s) == 0 and _allarme(macchina) is None


def test_allarme_da_solo(macchina):
    assert V.principale(["--allarme", "il giro è caduto"], scrivi=macchina["scrivi"]) == 0
    assert _allarme(macchina) == "Secondo demo, il giro è caduto"


# ------------------------------------------------------------------ Alto 3: lo stato deve tornare con il conto
def test_stato_vecchio_blocca_prima_di_ordinare(macchina):
    s = SessioneFinta(ora="15:43:00")
    assert _lancia(macchina, s) == 0
    vecchio = (macchina["stato"] / "stato.json").read_text()
    n = len(_post(s))
    s.pos["SPY"] += 5                                                    # un giro fatto altrove, o quote comprate a mano
    s.giorno = "2026-12-22"
    assert _lancia(macchina, s) == V.CON_ALLARME and len(_post(s)) == n
    assert "le parti hanno" in _allarme(macchina) and (macchina["stato"] / "stato.json").read_text() == vecchio
    s.ora = "12:33:00"
    assert _lancia(macchina, s) == V.CON_ALLARME                         # si vede anche fuori orario


def test_conto_sbagliato_si_vede_anche_fuori_orario(macchina):
    s = SessioneFinta(ora="15:43:00")
    assert _lancia(macchina, s) == 0
    s.conto, s.ora = "PA1PRIMO", "18:00:00"
    s.aperto = False
    assert _lancia(macchina, s) == V.CON_ALLARME and "impronta" in _allarme(macchina)


def test_ordine_in_volo_non_blocca_il_confronto(macchina):
    s = SessioneFinta(ora="15:43:00", esegui=False)
    assert _lancia(macchina, s) == V.CON_ALLARME and "accepted" in _allarme(macchina)
    s.esegui_tutto()
    s.esegui, s.giorno = True, "2026-12-22"
    assert _lancia(macchina, s) == 0 and _allarme(macchina) is None
    d = E.leggi_stato(macchina["stato"] / "stato.json")
    assert d["in_volo"] == {} and V.controlla_conto(E.Alpaca(s), d) == []


def test_stato_perso_rifiutato_senza_ordini(macchina):
    s = SessioneFinta(passati=[{"client_order_id": "demo2-2026-12-18-SPY", "status": "filled"}])
    assert _lancia(macchina, s) == V.CON_ALLARME and not _post(s) and "non riparto da zero" in _allarme(macchina)


def test_risposta_persa_dopo_l_ordine_non_ne_manda_un_altro(macchina):
    s = SessioneFinta(rompi_dopo_post=True)
    assert _lancia(macchina, s) == V.CON_ALLARME and len(_post(s, "SPY")) == 1
    s.rompi_dopo_post, s.ora = False, "15:43:00"
    _lancia(macchina, s)
    assert len(_post(s, "SPY")) == 1                                     # l'ordine del giorno ha un nome unico


def test_prova_dice_se_va_e_non_scrive_niente(macchina, capsys, monkeypatch):
    s = SessioneFinta(ora="15:43:00")
    assert _lancia(macchina, s) == 0
    n, prima, m = len(_post(s)), sorted(x.name for x in macchina["stato"].iterdir()), len(macchina["scritti"])
    s.aperto = False
    assert _lancia(macchina, s, ["--prova"]) == 0 and "PROVA, TUTTO A POSTO" in capsys.readouterr().out
    monkeypatch.setattr(E, "scarica_dati", lambda: {"errori": {"EPU": "403"}})
    assert _lancia(macchina, s, ["--prova"]) == 1 and "fonte EPU non raggiunta" in capsys.readouterr().out
    monkeypatch.setattr(E, "scarica_dati", lambda: {"errori": {}})
    for motivo, codice in (("calcolo fallito ValueError('SPY di Yahoo indietro: ultima chiusura 2026-12-18')", 0), ("calcolo fallito KeyError('x')", 1)):
        monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, st, m=motivo: (
            dict(PESI), [f"96-volatilità: FERMA oggi ({m}): tiene le sue quote"], {}, [], {"96-volatilità": [m]}))
        assert _lancia(macchina, s, ["--prova"]) == codice
        out = capsys.readouterr().out
        assert ("Nota, normale fuori orario" in out) == (codice == 0) and ("PROVA, TUTTO A POSTO" in out) == (codice == 0)
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, st: (dict(PESI), ["finto"], {}, [], {}))
    (macchina["stato"] / E.FERMO).write_text("")
    assert _lancia(macchina, s, ["--prova"]) == 1 and "FERMO" in capsys.readouterr().out
    (macchina["stato"] / E.FERMO).unlink()
    s.conto = "PA1PRIMO"
    assert _lancia(macchina, s, ["--prova"]) == 1 and "PROVA, PROBLEMI" in capsys.readouterr().out
    assert len(_post(s)) == n and sorted(x.name for x in macchina["stato"].iterdir()) == prima and len(macchina["scritti"]) == m


def test_due_giri_insieme_il_secondo_esce(macchina):
    import fcntl
    s = SessioneFinta()
    with open(macchina["stato"] / V.F_LUCCHETTO, "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        assert _lancia(macchina, s) == 0
    assert not s.chiamate and not macchina["scritti"]


# ------------------------------------------------------------------ i buchi di Yahoo (23/12/2026)
def _con_barre(s, spy, codice=200):
    """L'Alpaca finto che risponde anche alle barre giornaliere, uguali a `spy`."""
    vera = s.get

    def get(url, params=None, **k):
        if url.endswith("/bars"):
            assert url.startswith(E.INDIRIZZO_DATI) and (params["feed"], params["adjustment"]) in (("sip", "raw"), ("sip", "all"), ("iex", "raw"))
            x = spy[(spy.index >= params["start"]) & (spy.index <= params["end"])]
            s.chiamate.append(("GET", url, params))
            return Risposta(codice, {"bars": [{"t": f"{g.date()}T05:00:00Z", "o": r.Open, "h": r.High, "l": r.Low, "c": r.Close} for g, r in x.iterrows()]})
        return vera(url, params=params, **k)
    s.get = get
    return s


@pytest.mark.parametrize("codice, riempito", [(200, True), (500, False)])
def test_buco_di_yahoo_riempito_con_alpaca(macchina, monkeypatch, codice, riempito, capsys):
    import pandas as pd
    giorni = pd.DatetimeIndex(E.A.pubblicati("2026-11-02", "2026-12-21"))
    spy = pd.DataFrame({c: 500.0 for c in ("Open", "High", "Low", "Close", "AdjClose")}, index=giorni)
    monkeypatch.setattr(E, "scarica_dati", lambda: {"SPY": spy.drop(giorni[-1]), "IEF": spy.copy(), "errori": {}})
    visti = []
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, st: (visti.append(dati["SPY"]), (dict(PESI), [], {}, [], {}))[1])
    s = _con_barre(SessioneFinta(ora="15:43:00"), spy, codice)
    assert _lancia(macchina, s) == 0 and len(_post(s)) == 2                       # la seconda fonte è un aiuto: se cade, il giro va avanti com'era
    assert (giorni[-1] in visti[-1].index) == riempito
    assert ("riempito con la chiusura di Alpaca" if riempito else "seconda fonte non riuscita") in capsys.readouterr().out
    assert len([c for c in s.chiamate if c[1].endswith("/SPY/bars")]) == (3 if riempito else 1) and not [c for c in s.chiamate if c[1].endswith("/IEF/bars")]


def test_chiavi_solo_del_demo_e_mai_a_schermo(macchina, capsys):
    k, s = V.chiavi(macchina["cred"])
    c = V.cliente_con_chiavi(k, s)
    assert c.http.headers["APCA-API-KEY-ID"] == CHIAVE and c.http.trust_env is False and c.base == E.INDIRIZZO_DEMO
    with pytest.raises(E.Rifiuto):
        E.controlla_url("https://api.alpaca.markets/v2/orders")
    f = macchina["cred"] / V.F_CHIAVI
    for testo in (f"APCA_API_KEY_ID=AK{'B' * 18}\nAPCA_API_SECRET_KEY={SEGRETO}\n", "APCA_API_KEY_ID=\nAPCA_API_SECRET_KEY=\n",
                  f"APCA_API_KEY_ID={CHIAVE}\nAPCA_API_SECRET_KEY={SEGRETO}\nAPCA_BASE_URL=https://api.alpaca.markets\n"):
        f.write_text(testo)
        with pytest.raises(V.ErroreConfig):
            V.chiavi(macchina["cred"])
        assert V.principale([], scrivi=macchina["scrivi"]) == V.CON_ALLARME and "ErroreConfig" in _allarme(macchina)
    out = capsys.readouterr().out
    assert SEGRETO not in out and CHIAVE not in out
    assert V.oscura(f"errore {CHIAVE} {SEGRETO}", (CHIAVE, SEGRETO)) == "errore [chiave] [chiave]"


def test_firebase_solo_nel_suo_ramo(tmp_path):
    for k in ("demo", "/altro", "allarmi/servizio", "demo2/.."):
        with pytest.raises(ValueError):
            V.scrivi_firebase({k: 1}, tmp_path, "https://finto.example.com")


def test_senza_systemd_non_parte(monkeypatch):
    monkeypatch.delenv("CREDENTIALS_DIRECTORY", raising=False)
    assert V.principale([]) == 3


# ------------------------------------------------------------------ il pacchetto e l'installatore
def test_elenco_dei_file_completo():
    assert P.leggi() == P.elenco(), "rilanciare: python3 -m stock.demo2.macchina.pacchetto"
    assert not [x for x in P.leggi() if ".." in x or not x.startswith("stock/")]


def test_la_copia_isolata_parte(tmp_path):
    P.copia(tmp_path)
    r = subprocess.run([sys.executable, "-B", "-W", "ignore", "-c",
                        "import stock.demo2.macchina.avvia as V, stock.demo2_dashboard as D; print(V.__file__); print(len(D.passato()))"],
                       cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    assert r.stdout.split() == [str(tmp_path / "stock/demo2/macchina/avvia.py"), "5"]          # le cinque strategie; «insieme» c'è solo se ne resta una aperta, e dal 2/1/2027 nessuna


def test_installatore_e_servizio():
    sh = (QUI / "installa_demo2.sh").read_text(encoding="utf-8")
    assert "systemctl enable" not in re.sub(r'^echo .*$', "", sh, flags=re.M) and "stock/demo2/FERMO" in sh
    if shutil.which("bash"):
        assert subprocess.run(["bash", "-n", str(QUI / "installa_demo2.sh")]).returncode == 0
    unita = {n: (QUI / f"trading-stock-demo2{n}.service").read_text(encoding="utf-8") for n in ("", "-prova", "-allarme")}
    assert all("User=azioni-demo2" in x and "NoNewPrivileges=yes" in x and "Restart=" not in x for x in unita.values())
    assert "OnFailure=trading-stock-demo2-allarme.service" in unita[""] and f"SuccessExitStatus={V.CON_ALLARME}" in unita[""]
    assert "avvia --prova" in unita["-prova"] and V.F_CHIAVI not in unita["-allarme"] and "OnFailure" not in unita["-allarme"]
    orari = re.findall(r"^OnCalendar=.*$", (QUI / "trading-stock-demo2.timer").read_text(encoding="utf-8"), flags=re.M)
    assert len(orari) == 2 and all("America/New_York" in x and "Mon..Fri" in x and "33,43" in x for x in orari)


def test_librerie_con_versione_esatta():
    righe = [x for x in (QUI / "librerie.txt").read_text(encoding="utf-8").split("\n") if x and not x.startswith("#")]
    assert all(re.fullmatch(r"[a-z0-9.-]+==[0-9][\w.]*", x) for x in righe)
    assert {"numpy", "pandas", "scipy", "requests", "firebase-admin"} <= {x.split("==")[0] for x in righe}


def test_il_fondo_dei_soldi_fermi_deve_tornare_con_il_conto(macchina, monkeypatch):
    """2 gennaio 2027: le quote di BOXX delle parti contro quelle vere, come per lo SPY e l'IEF."""
    s = SessioneFinta(ora="15:33:00")
    parti = {x: {"simbolo": y, "capitale_iniziale": 10_000.0, "contanti": 10_000.0, "quote": 0.0} for x, y in E.STRATEGIE.items()}
    parti["20-vigilia"].update(contanti=10.0, fermi=83.25)
    stato = {"parti": parti, "impronta_conto": E.impronta_conto("PA2SECONDO"), "in_volo": {}}
    assert V.controlla_conto(E.Alpaca(s), stato) == []             # il fondo non ferma il giro: lo SPY deve poter andare avanti
    assert "il conto 0.0000" in E.fondo_non_torna(stato, 0.0) and E.fondo_non_torna(stato, 83.25) is None
    (macchina["stato"] / "stato.json").write_text(json.dumps({**stato, "pesi": {}, "decisioni_56": {}, "giri": {}}))
    monkeypatch.setattr(E, "PARCHEGGIANO", ("20-vigilia",))
    monkeypatch.setattr(E, "quote_strategie", lambda dati, g, adesso, x: ({k: 0.0 for k in E.STRATEGIE}, ["finto"], {}, [], {}))
    s.ora = "15:43:00"
    assert _lancia(macchina, s) == V.CON_ALLARME and "BOXX" in _allarme(macchina) and not _post(s)
