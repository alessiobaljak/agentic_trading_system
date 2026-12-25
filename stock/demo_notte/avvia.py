"""La notte fra azioni (176) sulla macchina Hetzner, sul secondo conto demo di Alpaca. La lancia systemd (trading-stock-notte@*.timer), un compito alla volta:

    python -m stock.demo_notte.avvia prepara    # 11:30 di New York (e 14:00 se alle 11:30 non è riuscita): scarica i dati, misura le notti finite contro le aste. Nessun ordine
    python -m stock.demo_notte.avvia entra      # 15:45 (12:45 nelle sedute corte): sceglie 25 e 25 e ordina negli ultimi due minuti e mezzo
    python -m stock.demo_notte.avvia esci       # 10:30 (prima lo scarto fra denaro e lettera è troppo largo), poi 10:50, 12:10 e 15:20 se è rimasto qualcosa
    python -m stock.demo_notte.avvia prova      # calcolo intero sull'ultima seduta, conto e fonti controllati: nessun ordine, niente su Firebase
    python -m stock.demo_notte.avvia allarme TESTO

Uscita: 0 bene; 10 qualcosa non va e l'allarme è arrivato su Firebase; altro = guasto (parte l'allarme di systemd).
Chiavi: le stesse di stock/demo2, solo dalla cartella delle credenziali di systemd, mai a schermo. Vanno solo a paper-api.alpaca.markets e data.alpaca.markets."""
from __future__ import annotations

import fcntl
import os
import sys
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from stock.demo2 import esegui as E
from stock.demo2.macchina import avvia as V
from stock.demo_notte import decidi as D
from stock.demo_notte import esegui as N

NODO, ALLARME = "demo_notte", "allarmi/demo_notte"
F_ESITI = "esiti.json"                                        # l'ultimo esito in orario di ogni compito: l'allarme resta finché quel compito non torna a posto
F_LUCCHETTO = "notte.lock"
ATTESA_LUCCHETTO_S = {"prepara": 0, "entra": 420, "esci": 900}                            # l'entrata aspetta fino alle 15:52, poi rinuncia e lo dice
ORA_IN_MANO = 11 * 60                                         # dalle 11:00 di New York una notte di ieri ancora in mano è un allarme, chiunque giri
ORA_ENTRATA = 15                                              # se lo stato è nato prima delle 15 di un giorno, quel giorno ci si aspetta già un'entrata
BENE = {"fatto", "gia_fatto", "fuori_finestra", "niente"}
COMPITI = ("prepara", "entra", "esci")
NOTTI_IN_PAGINA = 30


def dati_con_chiavi(http) -> None:
    """Le funzioni che scaricano i dati (paper e prove) chiamano `requests.get`: in questo processo ogni `requests.get` passa dalla sessione con le chiavi, e solo verso Alpaca."""
    import requests

    def get(url, params=None, timeout=60, **resto):
        if resto:
            raise E.Rifiuto(f"richiesta con parametri non previsti: {sorted(resto)}")
        return http.get(E.controlla_url(url), params=params, timeout=timeout, allow_redirects=False)
    requests.get = get


# ------------------------------------------------------------------ i compiti
def prepara(cliente, cartella: Path, stampa=print) -> dict:
    orologio = cliente.leggi("/v2/clock")
    adesso, _, g, minuti = E._orario(orologio)
    if not orologio.get("is_open") or adesso.hour * 60 + adesso.minute < 10 * 60:
        return N._esito("fuori_finestra", str(g.date()), "borsa chiusa o appena aperta", False)
    note = []
    if D.f_pronto(g).exists():
        return N._esito("gia_fatto", str(g.date()), "i dati di oggi ci sono già")
    try:
        n = N.misura(cartella, lambda S, da, a: D.N.aste_giorni(S, da, D.N._limite(datetime.now(timezone.utc))))
        if n:
            stampa(f"notti misurate contro le aste: {n}")
    except Exception as e:                                    # noqa: BLE001 - la misura non deve fermare la preparazione
        note.append(f"misura contro le aste non riuscita ({type(e).__name__})")
    p = D.prepara(g, datetime.now(timezone.utc))
    return N._esito("fatto", str(g.date()), "; ".join([f"dati pronti, {p['aperti']} titoli con l'apertura di oggi", *note]))


def entra(cliente, cartella: Path, stampa=print) -> dict:
    def scelta(g, dopo, valore, corta):
        fine = 20 - (time.time() % 60) if time.time() % 60 < 20 else 0          # le barre dell'ultimo minuto servono intere: si parte 20 secondi dopo il minuto
        time.sleep(fine)
        f = D.decidi(g, dopo, valore, corta)
        f.assign(giorno=str(g.date())).to_csv(cartella / "scelta.csv", index=False)
        stampa(f"scelti {len(f)} titoli")
        return f
    return N.entra(cliente, cartella, scelta, stampa=stampa)


def notte_mancante(stato: dict, esiti: dict, g: pd.Timestamp) -> str | None:
    """Il giorno di borsa prima di `g`, se da quando la parte esiste non c'è né una notte né un motivo scritto (macchina spenta, timer fermo o mai acceso)."""
    prima = str(E.giorno_prima(g).date())
    nato = pd.Timestamp(stato["creato"])
    nato = nato.tz_localize(E.A.NY) if nato.tzinfo is None else nato.tz_convert(E.A.NY)
    if pd.Timestamp(f"{prima} {ORA_ENTRATA}:00", tz=E.A.NY) < nato or prima in stato["notti"] or (stato.get("aperta") or {}).get("giorno") == prima:
        return None
    return None if (esiti.get("entra") or {}).get("giorno") == prima else prima


# ------------------------------------------------------------------ pagina e allarme
def _n(x):
    try:
        return round(float(x), 4)
    except (TypeError, ValueError):
        return None


def pagina(cartella: Path, esiti: dict) -> dict:
    stato, notti = N.leggi_stato(cartella), N.leggi_csv(cartella / N.F_NOTTI)
    a = stato.get("aperta") or {}
    T = [r for r in (a.get("titoli") or {}).values() if (r.get("qta_entrata") or 0) > 0]
    aste = [x for x in notti if x["lordo_aste"]]
    return {
        "aggiornato": datetime.now(timezone.utc).isoformat(timespec="seconds"), "capitale": N.CAPITALE, "valore": stato["valore"], "partenza": stato["creato"],
        "giorni": {x["uscita"]: _n(x["valore"]) for x in notti},
        "in_mano": {"dal": a.get("giorno"), "comprati": sum(r["lato"] > 0 for r in T), "venduti": sum(r["lato"] < 0 for r in T)} if T else None,
        "notti": [{"chiusura": x["chiusura"], "uscita": x["uscita"], "netto": _n(x["netto"]), "pct": _n(x["netto_pct"]), "titoli": int(x["comprati"]) + int(x["venduti"]),
                   "aste": _n(x["lordo_aste"]), "lordo": _n(x["lordo"]), "costo_pb": _n(x["costo_pb"])} for x in notti[-NOTTI_IN_PAGINA:]],
        "quante": len(notti), "buone": sum(float(x["netto"]) > 0 for x in notti),
        "totale_aste": round(sum(float(x["lordo_aste"]) for x in aste), 2) if aste else None, "totale_stesse_notti": round(sum(float(x["lordo"]) for x in aste), 2) if aste else None,
        "esiti": {k: {"esito": v.get("esito"), "giorno": v.get("giorno")} for k, v in esiti.items()}, "battito": int(time.time()), "dove": "macchina"}


def ancora_in_mano(stato: dict, adesso: datetime) -> str | None:
    """La notte aperta, se è passata una seduta in cui andava chiusa (oggi dalle 11:00, altrimenti la seduta prima): nelle feste e nei fine settimana è normale averla in mano."""
    a, oggi = stato.get("aperta"), adesso.date()
    if not a:
        return None
    tardi = adesso.hour * 60 + adesso.minute >= ORA_IN_MANO and len(E.giorni_borsa(oggi, oggi + timedelta(days=1))) > 0
    dovuta = oggi if tardi else E.giorno_prima(pd.Timestamp(oggi)).date()
    return a["giorno"] if a["giorno"] < str(dovuta) else None


def testo_allarme(esiti: dict, manca: str | None, in_mano: str | None = None) -> str | None:
    t = [f"{k} del {v.get('giorno') or 'giorno'}: {v['esito'].replace('_', ' ')}, {v.get('dettaglio', '')}" for k, v in esiti.items() if v.get("esito") not in BENE]
    if in_mano:
        t.insert(0, f"la notte del {in_mano} è ancora in mano")
    if manca:
        t.append(f"il {manca} non c'è stata nessuna entrata")
    return ("Notte fra azioni (176, secondo demo): " + "; ".join(t))[:700] if t else None


def scrivi_firebase(dati: dict, credenziali: Path, url: str) -> None:
    if not set(dati) <= {NODO, ALLARME}:
        raise ValueError("chiave fuori dal ramo della notte")
    import firebase_admin
    from firebase_admin import credentials, db
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(str(credenziali / V.F_FIREBASE)), {"databaseURL": url})
    db.reference(f"/{V.RAMO}").update(dati)


def prova(cliente, cartella: Path, stampa) -> int:
    """Per l'installazione: conto, stato, dati, modello e memoria, sull'ultima seduta finita. Nessun ordine; i file scaricati restano (servono al primo giorno)."""
    male, stato = [], N.leggi_stato(cartella)
    if stato.get("aperta"):
        stampa(f"nota: c'è una notte in mano, quella del {stato['aperta']['giorno']}: è normale fra la sera e la mattina, ma qui sotto risulta come problema")
    male += [x for x in N.blocchi_entrata(cliente, cartella, stato)]
    adesso = datetime.now(timezone.utc)
    spy = D.N.calendario(D.N._limite(adesso))
    orologio = cliente.leggi("/v2/clock")
    g = spy.index[-2] if orologio.get("is_open") else spy.index[-1]
    corta = g in D.N.CORTE
    ora = pd.Timestamp(f"{g:%Y-%m-%d} {'11:31' if corta else '14:31'}", tz=E.A.NY).to_pydatetime()
    t = time.time()
    p = D.prepara(g, ora)
    dopo = pd.Timestamp(datetime.now(E.A.NY).date()) if orologio.get("is_open") else pd.Timestamp(E._ny(orologio["next_open"]).date())
    f = D.decidi(g, dopo, float(stato["valore"]), corta)
    D.f_pronto(g).unlink(missing_ok=True)
    N.controlla_scelta(f, float(stato["valore"]))
    import resource
    stampa(f"calcolo sulla seduta del {g.date()}: {p['aperti']} titoli, scelti {(f.lato > 0).sum()} da comprare e {(f.lato < 0).sum()} da vendere, {(f.qta * f.P1).sum():,.0f} $ in tutto, "
           f"{time.time() - t:.0f} secondi, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.0f} MB")
    stampa("PROVA, TUTTO A POSTO" if not male else "PROVA, PROBLEMI: " + "; ".join(male))
    return 1 if male else 0


def principale(argv=None, cliente=None, scrivi=scrivi_firebase, compiti=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    compito = argv[0] if argv else ""
    if compito not in (*COMPITI, "prova", "allarme"):
        print("uso: avvia prepara | entra | esci | prova | allarme TESTO")
        return 2
    cred = os.environ.get("CREDENTIALS_DIRECTORY")
    if not cred or not (compito == "allarme" or os.environ.get("STATE_DIRECTORY")):
        print("ERRORE: va lanciato da systemd")
        return 3
    cred, url, ora = Path(cred), os.environ.get("FIREBASE_DATABASE_URL", ""), int(time.time())
    if compito == "allarme":
        scrivi({ALLARME: {"ora": ora, "testo": f"Notte fra azioni (176, secondo demo): {' '.join(argv[1:])}"[:700]}}, cred, url)
        return 0
    cartella, k, s = Path(os.environ["STATE_DIRECTORY"]), "", ""

    def stampa(*x):
        print(V.oscura(" ".join(map(str, x)), (k, s)), flush=True)

    stampa(f"versione {V.F_VERSIONE.read_text(encoding='utf-8').strip() if V.F_VERSIONE.exists() else 'non scritta'}, compito {compito}")
    lucchetto, preso = open(cartella / F_LUCCHETTO, "a", encoding="utf-8"), False          # noqa: SIM115 - si chiude con il processo
    fine = time.monotonic() + ATTESA_LUCCHETTO_S.get(compito, 0)
    while not preso:
        try:
            fcntl.flock(lucchetto, fcntl.LOCK_EX | fcntl.LOCK_NB)
            preso = True
        except BlockingIOError:
            if time.monotonic() >= fine:
                break
            time.sleep(5)
    if not preso and compito in ("prova", "prepara"):         # non c'è fretta: la preparazione riprova alle 14:00, e senza dati l'entrata lo dice
        stampa("un altro compito è in corso: esco")
        return 0
    esiti = V.leggi_json(cartella / F_ESITI)
    prima = esiti.get(compito)
    oggi = str(datetime.now(E.A.NY).date())
    if preso and compito != "prova":                          # se il compito viene ucciso resta scritto, e l'allarme resta acceso finché non torna a posto
        V.scrivi_json(cartella / F_ESITI, {**esiti, compito: {"esito": "partito", "giorno": oggi, "dettaglio": "partito e non finito"}})
    try:
        if not preso:
            raise E.Rifiuto("un altro compito è rimasto in corso: questo non è partito")
        D.cartelle(cartella)
        if cliente is None:
            k, s = V.chiavi(cred)
            http = V.cliente_con_chiavi(k, s).http
            dati_con_chiavi(http)
            cliente = N.Alpaca(sessione=http)
        if compito == "prova":
            return prova(cliente, cartella, stampa)
        esito = (compiti or {"prepara": prepara, "entra": entra, "esci": lambda c, d, stampa: N.esci(c, d, stampa=stampa)})[compito](cliente, cartella, stampa=stampa)
    except Exception as e:                                    # noqa: BLE001 - qualunque guasto deve arrivare all'allarme
        stampa(V.oscura(traceback.format_exc()[-1500:], (k, s)))
        if compito == "prova":
            stampa(f"PROVA, PROBLEMI: {type(e).__name__}: {e}"[:600])
            return 1
        quale = "bloccato" if isinstance(e, (D.DatiMancanti, E.Rifiuto)) else "errore"
        esito = N._esito(quale, oggi, f"{type(e).__name__}: {e}")
    esito["dettaglio"] = V.oscura(str(esito["dettaglio"]), (k, s))[:500]
    stampa(f"esito: {esito['esito']} ({esito['giorno']}): {esito['dettaglio']}")

    esiti = V.leggi_json(cartella / F_ESITI)                  # riletto: un altro compito può averlo cambiato mentre questo aspettava
    if esito["in_orario"] and not (esito["esito"] == "gia_fatto" and (prima or {}).get("giorno") == esito["giorno"]):
        esiti[compito] = {x: esito[x] for x in ("esito", "giorno", "dettaglio")}
    elif prima:
        esiti[compito] = prima
    else:
        esiti.pop(compito, None)
    manca = in_mano = None
    try:
        stato = N.leggi_stato(cartella)
        manca, in_mano = notte_mancante(stato, esiti, pd.Timestamp(oggi)), ancora_in_mano(stato, datetime.now(E.A.NY))
    except Exception as e:                                    # noqa: BLE001 - uno stato illeggibile è già nell'esito
        stampa(f"giorno prima non controllato: {type(e).__name__}")
    testo, consegnato = testo_allarme(esiti, manca, in_mano), True
    try:                                                      # 1. l'allarme, prima di tutto e da solo
        scrivi({ALLARME: {"ora": ora, "testo": testo} if testo else None}, cred, url)
    except Exception as e:                                    # noqa: BLE001
        consegnato = False
        stampa(f"ERRORE Firebase, allarme non scritto: {type(e).__name__}: {e}"[:300])
    try:                                                      # 2. l'esito su disco
        V.scrivi_json(cartella / F_ESITI, esiti)
    except OSError as e:
        stampa(f"ERRORE, esito non salvato: {e}")
    try:                                                      # 3. la pagina
        scrivi({NODO: pagina(cartella, esiti)}, cred, url)
    except Exception as e:                                    # noqa: BLE001 - la pagina non è l'ordine
        stampa(f"ERRORE, pagina non scritta: {type(e).__name__}: {e}"[:300])
        if not testo and consegnato:
            try:
                testo = f"Notte fra azioni (176, secondo demo): pagina non aggiornata, {type(e).__name__}"
                scrivi({ALLARME: {"ora": ora, "testo": testo}}, cred, url)
            except Exception:                                 # noqa: BLE001
                consegnato = False
    if not consegnato:
        return 4
    return V.CON_ALLARME if testo else 0


if __name__ == "__main__":
    sys.exit(principale())
