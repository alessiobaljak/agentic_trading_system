"""Funzioni comuni degli scarichi: richieste piano, con un nome generico del programma, ripetute se la fonte è occupata; righe salvate man mano (si riprende da dove ci si era fermati)."""
import gzip, json, threading, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path

NOME = {"User-Agent": "ricerca-dati/1.0"}
GREZZI = Path(__file__).resolve().parents[1] / "data" / "nuovi"      # fuori da git
CHIUSO = "2025-01-01"                     # da qui in poi i dati stanno in una cartella a parte («chiuso») e di loro si contano solo i giorni


class Passo:
    """Al massimo una richiesta ogni `pausa` secondi, anche con più fili."""
    def __init__(self, pausa):
        self.pausa, self.prossima, self.lucchetto = pausa, 0.0, threading.Lock()

    def aspetta(self):
        with self.lucchetto:
            ora = time.time()
            t = max(ora, self.prossima)
            self.prossima = t + self.pausa
        if t > ora:
            time.sleep(t - ora)


def prendi(url, passo=None, dati=None, intest=None, prove=6, attesa=60):
    """I byte della risposta; None se la fonte dice che non esiste (404). Sugli altri errori aspetta e riprova, poi si ferma."""
    err = None
    for k in range(prove):
        if passo:
            passo.aspetta()
        try:
            r = urllib.request.Request(url, data=dati, headers={**NOME, **(intest or {})})
            with urllib.request.urlopen(r, timeout=attesa) as x:
                return x.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = f"{e.code}"
            if e.code in (400, 401, 403):
                break
        except Exception as e:  # rete
            err = repr(e)[:120]
        time.sleep(1.5 * 2 ** k)
    raise RuntimeError(f"{url[:140]} -> {err}")


def js(*a, **k):
    b = prendi(*a, **k)
    return None if b is None else json.loads(b)


def giorno(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d")


def ms(g):
    return int(datetime.strptime(g, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)


def parte(g):
    return "chiuso" if g >= CHIUSO else "fino_2024"


def scrivi_gz(f, testo):
    f.parent.mkdir(parents=True, exist_ok=True)
    t = f.with_name(f.name + ".tmp")
    with gzip.open(t, "wt", encoding="utf-8") as h:
        h.write(testo)
    t.replace(f)
