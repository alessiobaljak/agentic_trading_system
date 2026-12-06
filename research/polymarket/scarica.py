"""Prova 177: scarico dei mercati mensili «toccare un livello» di Polymarket (gratis, senza chiave).

Uso:
  python3 -m research.polymarket.scarica elenco     # elenco eventi e mercati -> research/data/polymarket/eventi.json.gz
  python3 -m research.polymarket.scarica prezzi     # prezzi orari di ogni mercato (riprende da dove era arrivato)
  python3 -m research.polymarket.scarica nuovi      # lunedi in avanti: rifa elenco e prezzi solo degli eventi non finiti
I dati stanno in research/data/polymarket/ (fuori da git). Solo letture pubbliche, con pause.
"""
import datetime as dt
import gzip
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

RADICE = os.path.join(os.path.dirname(__file__), "..", "data", "polymarket")
GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"
MONETE = {"BTC": ["Bitcoin"], "ETH": ["Ethereum"], "SOL": ["Solana"], "XRP": ["XRP"]}
PAUSA = 0.25
PEZZO = 14 * 86400  # il servizio rifiuta intervalli oltre ~15 giorni


def _get(url, params, tentativi=6):
    for k in range(tentativi):
        try:
            r = requests.get(url, params=params, timeout=40)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 * (k + 1))
                continue
            return {"_errore": r.status_code, "_testo": r.text[:120]}
        except requests.RequestException:
            time.sleep(2 * (k + 1))
    return {"_errore": "rete"}


def _titolo_ok(titolo, nome):
    """evento mensile di toccare: 'What price will X hit in <Mese>?' oppure 'hit by <Mese> <giorno>?'; no settimanali, annuali, 'before'."""
    t = titolo
    if not re.match(rf"^What price will {nome} hit", t):
        return False
    if re.search(r"\b20\d\d\?$", t) or "before" in t:
        return False
    if re.search(r"\d+-\d+|\d+-[A-Z]", t):  # settimanali: July 14-20, July 28-August 3
        return False
    return bool(re.search(r"hit in (January|February|March|April|May|June|July|August|September|October|November|December)\?$", t)
                or re.search(r"hit by (January|February|March|April|May|June|July|August|September|October|November|December) \d+\?$", t))


def elenco():
    os.makedirs(RADICE, exist_ok=True)
    trovati = {}
    for moneta, nomi in MONETE.items():
        nome = nomi[0]
        for q in (f"What price will {nome} hit in", f"What price will {nome} hit by", f"What price will {nome} hit"):
            for stato in ("closed", "open"):
                for pag in range(1, 9):
                    r = _get(f"{GAMMA}/public-search", {"q": q, "events_status": stato, "page": pag, "limit_per_type": 50})
                    for e in r.get("events", []):
                        if _titolo_ok(e["title"], nome):
                            trovati[e["id"]] = (moneta, e["title"])
                    time.sleep(PAUSA)
                    if not r.get("pagination", {}).get("hasMore"):
                        break
    out = []
    for eid, (moneta, titolo) in sorted(trovati.items(), key=lambda x: int(x[0])):
        e = _get(f"{GAMMA}/events/{eid}", {})
        time.sleep(PAUSA)
        if "markets" not in e:
            continue
        mk = []
        for m in e["markets"]:
            try:
                tok = json.loads(m["clobTokenIds"])[0]
            except Exception:
                continue
            mk.append({"domanda": m.get("question"), "gruppo": m.get("groupItemTitle"), "token": tok,
                       "inizio": m.get("startDate"), "fine": m.get("endDate"), "chiuso": m.get("closed"),
                       "volume": m.get("volume")})
        out.append({"id": eid, "moneta": moneta, "titolo": e["title"], "fine": e["endDate"], "inizio": e.get("startDate"),
                    "volume": e.get("volume"), "chiuso": e.get("closed"), "mercati": mk})
    with gzip.open(os.path.join(RADICE, "eventi.json.gz"), "wt") as f:
        json.dump(out, f)
    return out


def carica_elenco():
    with gzip.open(os.path.join(RADICE, "eventi.json.gz"), "rt") as f:
        return json.load(f)


def _ts(s):
    return int(dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def prezzi(solo_aperti_o_mancanti=True, tutti=False):
    cart = os.path.join(RADICE, "prezzi")
    os.makedirs(cart, exist_ok=True)
    ev = carica_elenco()
    adesso = int(time.time())
    n = 0
    for e in ev:
        fine_ev = _ts(e["fine"])
        if e["fine"] >= "2026-12-02" and not tutti:
            continue  # la prova usa gli eventi fino a novembre 2026; quelli dopo si scaricano con «nuovi»
        percorso = os.path.join(cart, f"{e['id']}.json.gz")
        if solo_aperti_o_mancanti and os.path.exists(percorso) and e.get("chiuso") and fine_ev < adesso:
            continue
        inizio_ev = _ts(e["inizio"]) if e.get("inizio") else fine_ev - 40 * 86400
        def uno(m, inizio_ev=inizio_ev, fine_ev=fine_ev):
            a = _ts(m["inizio"]) if m.get("inizio") else inizio_ev
            a = max(a - 3600, fine_ev - 45 * 86400)
            b = min(fine_ev + 86400, adesso)
            pts, errori = [], 0
            t = a
            while t < b:
                u = min(t + PEZZO, b)
                r = _get(f"{CLOB}/prices-history", {"market": m["token"], "startTs": t, "endTs": u, "fidelity": 60})
                time.sleep(PAUSA)
                if "_errore" in r:
                    errori += 1
                else:
                    pts += [(h["t"], h["p"]) for h in r.get("history", [])]
                t = u
            return m["token"], {"punti": sorted(set(pts)), "errori": errori}
        with ThreadPoolExecutor(max_workers=4) as ex:      # 4 richieste alla volta, con pausa: gentile col servizio
            res = dict(ex.map(uno, e["mercati"]))
        with gzip.open(percorso, "wt") as f:
            json.dump(res, f)
        n += 1
        print(e["id"], e["moneta"], e["titolo"], len(res), "mercati", flush=True)
    return n


def carica_prezzi(eid):
    with gzip.open(os.path.join(RADICE, "prezzi", f"{eid}.json.gz"), "rt") as f:
        return json.load(f)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "elenco":
        o = elenco()
        print(len(o), "eventi")
    elif cmd == "prezzi":
        print(prezzi(), "eventi scaricati")
    elif cmd == "nuovi":
        elenco()
        print(prezzi(tutti=True), "eventi scaricati")
    else:
        print(__doc__)
