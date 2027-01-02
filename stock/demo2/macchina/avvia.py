"""Il giro del secondo conto demo sulla macchina Hetzner (regola comune 6), al posto della routine dentro la sessione.

Non decide e non ordina niente da solo: chiama `stock.demo2.esegui.giro`, il programma già approvato, passandogli il conto con le chiavi della
macchina e la cartella dello stato. Intorno al giro (revisione `stock/revisioni/2026-12-23-demo2-macchina.md`):
* prima, anche fuori orario: il conto è quello del primo giro e la somma delle quote delle parti è la posizione vera; se no, nessun ordine e allarme;
* fuori dalla finestra di 5-30 minuti dalla chiusura non chiama il giro (nel giornale non entrano righe a borsa chiusa);
* al primo orario, se un dato manca, non ordina e lascia il giro all'orario dopo (15:43 di New York), che va comunque avanti con quello che c'è;
* dopo, guarda le righe: un ordine non partito o non eseguito, o una strategia ferma, è un allarme anche se il giro è «fatto»;
* se il giorno di borsa prima non ha un giro, allarme.
Su Firebase scrive prima l'allarme (`/azioni/allarmi/demo2`), da solo, poi la pagina (`/azioni/demo2`).

    python -m stock.demo2.macchina.avvia                  # lo lancia systemd (trading-stock-demo2.timer)
    python -m stock.demo2.macchina.avvia --prova          # controlli e calcolo a schermo: nessun ordine, nessun file, niente su Firebase
    python -m stock.demo2.macchina.avvia --allarme TESTO  # solo l'allarme (trading-stock-demo2-allarme.service, quando il giro cade)

Uscita: 0 tutto bene; 10 qualcosa non va e l'allarme è arrivato su Firebase (per systemd non è un guasto); altro = guasto, parte l'allarme di systemd.

Chiavi: solo dalla cartella delle credenziali di systemd (F_CHIAVI, F_FIREBASE); mai a schermo, mai in un file dello stato. Vanno solo a
paper-api.alpaca.markets e data.alpaca.markets: gli altri indirizzi li rifiuta `esegui.controlla_url`, i rimandi non si seguono, e Yahoo, Cboe e
FRED si leggono con richieste a parte, senza chiavi.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from stock.demo2 import esegui as E

RAMO = "azioni"
F_CHIAVI = "alpaca2.env"
F_FIREBASE = "azioni-service-account.json"
F_ULTIMO = "ultimo_giro.json"                                 # l'esito dell'ultima volta che è partito, anche fuori orario
F_ESITO = "ultimo_esito.json"                                 # l'esito dell'ultimo giro in orario: resta finché non ce n'è uno nuovo
F_VERSIONE = Path(__file__).resolve().parents[3] / "VERSIONE"  # scritto dall'installatore: quale salvataggio del repository gira
TOLLERANZA_QUOTE = 0.001
RIPROVA_SE_OLTRE_MIN = 22                                     # al primo orario mancano 27 minuti, al secondo 17
MALE = ("errore", "rifiutato", "bloccato", "fatto_in_parte", "riprova")
CON_ALLARME = 10
ATTESE = ("SPY di Yahoo indietro", "50: manca il segnale del")   # la fonte risponde ma la chiusura di ieri non c'è ancora (capita la mattina)
F_LUCCHETTO = "giro.lock"


class ErroreConfig(RuntimeError):
    pass


def leggi_valori(percorso: Path) -> dict:
    out = {}
    for riga in percorso.read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if riga and not riga.startswith("#") and "=" in riga:
            k, v = riga.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def chiavi(credenziali: Path) -> tuple[str, str]:
    v = leggi_valori(credenziali / F_CHIAVI)
    if v.get("APCA_BASE_URL", E.INDIRIZZO_DEMO).rstrip("/") != E.INDIRIZZO_DEMO:
        raise ErroreConfig(f"{F_CHIAVI}: indirizzo diverso dal conto demo")
    k, s = v.get("APCA_API_KEY_ID", ""), v.get("APCA_API_SECRET_KEY", "")
    if not re.fullmatch(r"[A-Z0-9]{16,32}", k) or len(s) < 20:
        raise ErroreConfig(f"{F_CHIAVI}: chiavi mancanti o di forma strana")
    if k.startswith("AK"):                                    # le chiavi dei soldi veri di Alpaca cominciano con AK, quelle del demo con PK
        raise ErroreConfig(f"{F_CHIAVI}: sembra la chiave di un conto con soldi veri; serve quella del secondo conto demo")
    return k, s


def oscura(testo: str, segreti: tuple) -> str:
    for s in segreti:
        if s:
            testo = testo.replace(s, "[chiave]")
    return testo


def cliente_con_chiavi(k: str, s: str) -> E.Alpaca:
    import requests
    http = requests.Session()
    http.trust_env = False                                    # niente proxy né .netrc: le chiavi vanno solo dove dice esegui.controlla_url
    http.headers.update({"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s})
    return E.Alpaca(sessione=http)


def fatto(cartella: Path, giorno: str) -> bool:
    return giorno in (E.leggi_stato(cartella / E.F_STATO.name).get("giri") or {})


def controlla_conto(cliente: E.Alpaca, stato: dict) -> list:
    """I motivi per non ordinare: un altro conto, o parti che non tornano con la posizione vera (stato vecchio, quote toccate a mano). Un simbolo con
    un ordine in volo si salta: la sua differenza la chiude il giro. Senza stato decide `esegui.giro` (primo giro)."""
    if not stato.get("parti"):
        return []
    numero = cliente.leggi("/v2/account").get("account_number")
    if not numero or E.impronta_conto(numero) != stato.get("impronta_conto"):
        return ["le chiavi non sono quelle del secondo conto demo (impronta del conto diversa da quella dello stato)"]
    vere = E._posizioni(cliente.leggi("/v2/positions"))
    out = []
    for sim in (s for s in E.SIMBOLI if s != E.PARCHEGGIO):     # il fondo dei soldi fermi non ferma lo SPY: lo controlla il giro (E.fondo_non_torna)
        parti = E.quote_delle_parti(stato["parti"], sim)
        if sim not in (stato.get("in_volo") or {}) and abs(parti - vere[sim]) > TOLLERANZA_QUOTE:
            out.append(f"{sim}: le parti hanno {parti:.4f} quote, il conto {vere[sim]:.4f} (stato vecchio o quote toccate a mano)")
    return out


def giro_mancante(stato: dict, g) -> str | None:
    """Il giorno di borsa prima di `g`, se non ha un giro (macchina spenta, timer fermo, giro caduto)."""
    giri = stato.get("giri") or {}
    if not giri:
        return None
    prima = str(E.giorno_prima(g).date())
    return prima if prima not in giri and prima > min(giri) else None


def problemi_delle_righe(righe: list) -> list:
    """Quello che non è andato in un giro «fatto»: ordini non partiti o non eseguiti per intero, strategie ferme."""
    out = []
    for r in righe:
        if r["stato"] not in ("filled", "nessun ordine: posizione gia' giusta"):
            out.append(f"{r['simbolo']}: {r['stato']}")
        ferme = [x.split("=")[0] for x in r["pesi"].split("|") if x.endswith(" ferma")]
        if ferme:
            out.append(f"ferme per un dato mancante: {', '.join(ferme)}")
    return list(dict.fromkeys(out))


def completa(dati: dict, cliente: E.Alpaca, adesso: datetime) -> dict:
    """I buchi di Yahoo sullo SPY e sull'IEF riempiti con le barre giornaliere di Alpaca (stock/paper/aggiorna.py, riempi_buchi). Se la seconda fonte
    non risponde o non coincide, il dato resta com'è: la strategia che lo usa si ferma da sola, come prima."""
    def barre(s, da, a, feed, correzione):
        url = E.controlla_url(f"{E.INDIRIZZO_DATI}/v2/stocks/{E.controlla_simbolo(s)}/bars")
        par = {"timeframe": "1Day", "start": str(da), "end": str(a), "feed": feed, "adjustment": correzione}
        return E.A.barre_da_json(cliente._risposta(cliente.http.get(url, params=par, timeout=15, allow_redirects=False), "barre giornaliere"))

    note = []
    for s in E.SIMBOLI:
        if s in dati:
            try:
                dati[s], n = E.A.riempi_buchi(dati[s], lambda da, a, feed, corr, s=s: barre(s, da, a, feed, corr), adesso)
                note += [f"{s}: {x}" for x in n]
            except Exception as e:                            # noqa: BLE001 - la seconda fonte è un aiuto, non una condizione
                note.append(f"{s}: seconda fonte non riuscita ({type(e).__name__})")
    dati["note_buchi"] = note
    return dati


def un_giro(cliente: E.Alpaca, cartella: Path, giro=E.giro, stampa=print) -> dict:
    """{"esito", "giorno", "dettaglio", "in_orario"}. Esiti: fatto, gia_fatto, fuori_finestra e quelli di MALE. Un errore diverso esce com'è."""
    orologio = cliente.leggi("/v2/clock")
    adesso, _, g, minuti = E._orario(orologio)
    giorno = str(g.date())
    in_orario = bool(orologio.get("is_open")) and E.MINUTI_MIN <= minuti <= E.MINUTI_MAX

    def esito(quale, dettaglio):
        return {"esito": quale, "giorno": giorno, "dettaglio": dettaglio, "in_orario": in_orario}

    stato = E.leggi_stato(cartella / E.F_STATO.name)
    male = controlla_conto(cliente, stato)
    if male:
        return esito("bloccato", "; ".join(male))
    if in_orario and fatto(cartella, giorno):
        return esito("gia_fatto", "il giro di oggi c'è già")
    if not in_orario:
        return esito("fuori_finestra", f"borsa {'aperta' if orologio.get('is_open') else 'chiusa'}, {minuti:.0f} minuti alla chiusura "
                                       f"(serve fra {E.MINUTI_MIN} e {E.MINUTI_MAX}); conto e quote tornano")
    try:
        dati = completa(E.scarica_dati(), cliente, adesso)
        for n in dati["note_buchi"]:
            stampa("dati: " + n)
        if minuti > RIPROVA_SE_OLTRE_MIN:
            p = giro(prova=True, cliente=cliente, dati=dati, cartella=cartella, stampa=lambda *x: None)
            manca = list(p["blocchi"]) + [x for b in p["per_simbolo"].values() for x in b] + problemi_ferme(p["righe"])
            if manca:
                return esito("riprova", "riprovo fra dieci minuti: " + "; ".join(dict.fromkeys(manca)))
        r = giro(cliente=cliente, dati=dati, cartella=cartella, stampa=stampa)
    except E.Rifiuto as e:
        return esito("rifiutato", str(e))
    if not fatto(cartella, giorno):
        return esito("bloccato", "; ".join(r["blocchi"]) or "senza motivo scritto")
    male = problemi_delle_righe(r["righe"])
    if male:
        return esito("fatto_in_parte", "; ".join(male))
    return esito("fatto", "; ".join(f"{x['simbolo']}: {x['stato']}" for x in r["righe"]))


def problemi_ferme(righe: list) -> list:
    return [x for x in problemi_delle_righe([{**r, "stato": "filled"} for r in righe])]


def allarme_di(esito: dict, prima: dict, manca: str | None) -> str | None:
    """Il testo dell'allarme, o None se va tutto bene. `prima` = l'esito dell'ultimo giro in orario: «gia_fatto» e un giro fuori orario non
    cancellano un allarme di quel giro."""
    testi = []
    if esito["esito"] in MALE:
        testi.append(f"giro del {esito['giorno'] or 'giorno'}: {esito['esito'].replace('_', ' ')}. {esito['dettaglio']}")
    elif esito["esito"] != "fatto" and prima.get("esito") in MALE:
        testi.append(f"giro del {prima.get('giorno') or 'giorno'}: {prima['esito'].replace('_', ' ')}. {prima.get('dettaglio', '')}")
    if manca:
        testi.append(f"il {manca} non c'è stato nessun giro")
    return ("Secondo demo, " + "; ".join(testi))[:700] if testi else None


def leggi_json(f: Path) -> dict:
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def scrivi_json(f: Path, d: dict) -> None:
    tmp = f.with_name(f.name + ".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(f)


def pagina(cartella: Path) -> dict:
    """La pagina «Secondo demo» dallo stato della macchina (stesso conto di stock/demo2_dashboard.py), senza la 13 che vive nel paper."""
    from stock import demo2_dashboard as D
    prima, D.CHIUSURE_ANTICIPATE = D.CHIUSURE_ANTICIPATE, frozenset()      # qui il giro parte anche nei giorni corti (12:33 di New York)
    try:
        d = D.costruisci(cartella)
    finally:
        D.CHIUSURE_ANTICIPATE = prima
    d.pop("tavolino", None)
    return d


def scrivi_firebase(dati: dict, credenziali: Path, url: str) -> None:
    if not set(dati) <= {"demo2", "allarmi/demo2"}:
        raise ValueError("chiave fuori dal ramo del secondo demo")
    import firebase_admin
    from firebase_admin import credentials, db
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(str(credenziali / F_FIREBASE)), {"databaseURL": url})
    db.reference(f"/{RAMO}").update(dati)


def prova_a_schermo(cliente: E.Alpaca, cartella: Path, giro, stampa) -> int:
    """Per l'installazione: conto giusto, quote che tornano, tutte le fonti raggiunte dalla macchina, calcolo a secco. Nessun ordine, nessun file."""
    stato = E.leggi_stato(cartella / E.F_STATO.name)
    male = controlla_conto(cliente, stato) if stato.get("parti") else ["manca lo stato delle parti (stato.json)"]
    dati = completa(E.scarica_dati(), cliente, E._orario(cliente.leggi("/v2/clock"))[0])
    for n in dati["note_buchi"]:
        stampa("dati: " + n)
    errori = dati.get("errori", {})
    male += [f"fonte {k} non raggiunta: {v}" for k, v in errori.items()]
    if (cartella / E.FERMO).exists():
        male.append("c'è l'interruttore FERMO sulla macchina: con quello non ordina")
    attese = []
    try:
        p = giro(prova=True, cliente=cliente, dati=dati, cartella=cartella, stampa=stampa)
        fondo = E.fondo_non_torna(stato, E._posizioni(cliente.leggi("/v2/positions"))[E.PARCHEGGIO]) if stato.get("parti") else None
        male += [fondo] if fondo else []
        for n in p["note"]:
            if ": FERMA oggi (" in n and not any(f"fonte {k} non arrivata" in n for k in errori):
                (attese if any(x in n for x in ATTESE) else male).append(n.split("): tiene")[0] + ")")
    except E.Rifiuto as e:
        male.append(str(e))
    if attese:
        stampa("Nota, normale fuori orario: un dato di ieri non è ancora uscito (" + "; ".join(attese) + ")")
    stampa("PROVA, TUTTO A POSTO" if not male else "PROVA, PROBLEMI: " + "; ".join(dict.fromkeys(male)))
    return 1 if male else 0


def principale(argv=None, cliente=None, scrivi=scrivi_firebase, giro=E.giro) -> int:
    ap = argparse.ArgumentParser(description="Secondo conto demo: un giro sulla macchina")
    ap.add_argument("--prova", action="store_true", help="controlli e calcolo a schermo, senza ordini, senza file, niente su Firebase")
    ap.add_argument("--allarme", metavar="TESTO", help="scrive solo l'allarme su Firebase")
    a = ap.parse_args(argv)
    cred = os.environ.get("CREDENTIALS_DIRECTORY")
    if not cred:
        print("ERRORE: va lanciato da systemd (manca CREDENTIALS_DIRECTORY)")
        return 3
    cred, url, adesso = Path(cred), os.environ.get("FIREBASE_DATABASE_URL", ""), int(time.time())
    if a.allarme:
        scrivi({"allarmi/demo2": {"ora": adesso, "testo": f"Secondo demo, {a.allarme}"[:700]}}, cred, url)
        return 0
    if not os.environ.get("STATE_DIRECTORY"):
        print("ERRORE: va lanciato da systemd (manca STATE_DIRECTORY)")
        return 3
    cartella = Path(os.environ["STATE_DIRECTORY"])
    k = s = ""

    def stampa(*x):
        print(oscura(" ".join(map(str, x)), (k, s)), flush=True)

    stampa(f"versione {F_VERSIONE.read_text(encoding='utf-8').strip() if F_VERSIONE.exists() else 'non scritta'}")
    lucchetto = None
    try:
        if cliente is None:
            k, s = chiavi(cred)
            cliente = cliente_con_chiavi(k, s)
        if a.prova:
            return prova_a_schermo(cliente, cartella, giro, stampa)
        lucchetto = open(cartella / F_LUCCHETTO, "a", encoding="utf-8")       # noqa: SIM115 - si chiude in fondo
        try:
            fcntl.flock(lucchetto, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            stampa("un altro giro è in corso: esco")
            return 0
        esito = un_giro(cliente, cartella, giro=giro, stampa=stampa)
    except Exception as e:                                    # noqa: BLE001 - qualunque guasto deve arrivare all'allarme
        esito = {"esito": "errore", "giorno": None, "dettaglio": f"{type(e).__name__}: {e}", "in_orario": True}
        if a.prova:
            stampa(f"PROVA, PROBLEMI: {esito['dettaglio']}")
            return 1
    esito = {**esito, "dettaglio": oscura(esito["dettaglio"], (k, s))[:600], "ora": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    stampa(f"esito: {esito['esito']} ({esito['giorno']}): {esito['dettaglio']}")

    # 1. l'allarme, prima di tutto e da solo
    manca = None
    try:
        import pandas as pd
        if esito["giorno"]:
            manca = giro_mancante(E.leggi_stato(cartella / E.F_STATO.name), pd.Timestamp(esito["giorno"]))
    except Exception as e:                                    # noqa: BLE001 - uno stato illeggibile è già nell'esito
        stampa(f"giorno prima non controllato: {type(e).__name__}")
    testo = allarme_di(esito, leggi_json(cartella / F_ESITO), manca)
    consegnato = True
    try:
        scrivi({"allarmi/demo2": {"ora": adesso, "testo": oscura(testo, (k, s))} if testo else None}, cred, url)
    except Exception as e:                                    # noqa: BLE001
        consegnato = False
        stampa(f"ERRORE Firebase, allarme non scritto: {type(e).__name__}: {e}"[:300])
    # 2. gli esiti su disco: se il disco è pieno, l'allarme è già partito
    try:
        scrivi_json(cartella / F_ULTIMO, esito)
        if esito["in_orario"] and esito["esito"] != "gia_fatto":
            scrivi_json(cartella / F_ESITO, esito)
    except OSError as e:
        stampa(f"ERRORE, esito non salvato su disco: {e}")
    # 3. la pagina
    try:
        scrivi({"demo2": {**pagina(cartella), "battito": adesso, "esito": esito["esito"], "dove": "macchina"}}, cred, url)
    except Exception as e:                                    # noqa: BLE001 - la pagina non è il giro: l'ordine è già nello stato
        stampa(f"ERRORE, pagina non scritta (il giro resta com'è): {type(e).__name__}: {e}"[:300])
        if not testo and consegnato:
            try:
                scrivi({"allarmi/demo2": {"ora": adesso, "testo": f"Secondo demo, pagina non aggiornata: {type(e).__name__}"}}, cred, url)
                testo = "pagina"
            except Exception:                                 # noqa: BLE001
                consegnato = False
    finally:
        if lucchetto:
            lucchetto.close()
    if not consegnato:
        return 4
    return CON_ALLARME if testo else 0


if __name__ == "__main__":
    sys.exit(principale())
