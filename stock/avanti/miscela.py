"""La miscela sul conto demo (`stock/avanti/MISCELA.md`): un sesto del capitale a ciascuna delle regole delle prove 7, 15 e 16, su SPY e
QQQ. Sta nello **stesso conto demo** della prima candela (decisione del proprietario, 12 novembre 2026), con il suo capitale virtuale e
i suoi titoli (`stock/avanti/conto.py`). Le regole sono quelle scritte nelle prove, senza numeri nuovi.

    python -m stock.avanti.miscela auto       # tutti gli avvii automatici: guarda l'orologio e fa la cosa giusta per quest'ora
    python -m stock.avanti.miscela controlla

Chi avvia non deve essere puntuale (come `avanti.py`): la decisione della sera si può prendere a qualunque ora fra la chiusura e
l'apertura del giorno dopo (ordini «all'apertura»); la regola della banca centrale aspetta accesa le 14:00 o le 13:59.
"""
from __future__ import annotations

import json
import math
import re
import sys
import time
from datetime import date, datetime, timezone

import pandas as pd

from stock.avanti import avanti as av
from stock.avanti import conto
from stock.dati import alpaca, fomc

QUI = av.QUI
STATO = QUI / "miscela_stato.json"
DIARIO = QUI / "miscela_diario.csv"
SIMBOLI = conto.SIMBOLI_MISCELA
PARTI = 6                      # 3 regole × 2 fondi, un sesto ciascuna
QUOTA = 0.98
SOGLIA = 0.10                  # niente ordini sotto il 10% di una parte
# La leva (decisione del proprietario del 5 dicembre 2026, «Sì procedi miscela 1.5», dopo la misura 85, `prove/M085_risultati.md`):
# ogni parte compra 1,5 volte quello che comprava; le regole e le loro decisioni non cambiano. Il prestito lo fa il margine del conto
# demo. ESPOSIZIONE_MASSIMA è il tetto di sicurezza: le tre regole al massimo (0,98 + 1,5 × 0,98 + 0,98 per fondo, sesti) per la leva.
LEVA = 1.5
ESPOSIZIONE_MASSIMA = LEVA * 2 * (0.98 + 1.5 * 0.98 + 0.98) / 6
COMUNICATI = sorted(set(fomc.COMUNICATI_CHIUSO + fomc.COMUNICATI_AVANTI))
ID = "miscela"
TOLLERANZA_FED = pd.Timedelta(minutes=20)


# ---- le regole (funzioni pure, provate da stock/tests/test_avanti.py) ------------------------------------------------

def quota_calma(chiusure: pd.Series) -> float:
    """Prova 15: 16% / volatilità annua delle ultime 21 sedute, fra 0 e 1,5."""
    r = chiusure.iloc[-22:].pct_change().dropna()
    v = float(r.std(ddof=1) * math.sqrt(252))
    return float(min(max(0.16 / v, 0.0), 1.5)) if v > 0 else 1.5


def ampiezza(chiusure: dict[str, pd.Series]) -> float:
    """Prova 16: la quota dei titoli con almeno 200 chiusure che chiudono sopra la loro media di 200 sedute."""
    sopra = n = 0
    for c in chiusure.values():
        if len(c) >= 200:
            n += 1
            sopra += int(c.iloc[-1] > c.iloc[-200:].mean())
    return sopra / n if n else float("nan")


def giorni_fed(oggi: date, calendario: list[date]) -> str | None:
    """Prova 7: «vigilia» se domani di borsa c'è il comunicato (si compra alle 14:00), «giorno» se c'è oggi (si vende alle 13:59)."""
    if oggi in COMUNICATI:
        return "giorno"
    dopo = [d for d in calendario if d > oggi]
    if dopo and dopo[0] in COMUNICATI:
        return "vigilia"
    return None


def esposizione(stato: dict) -> dict[str, float]:
    """La frazione del capitale per fondo: la media delle tre regole, ognuna con un sesto del capitale per fondo, per la leva. Ci si
    ferma se il totale supera il tetto di sicurezza (uno stato rovinato non deve poter comprare più di quanto le regole permettono)."""
    e = {s: LEVA * (stato["fed"] * QUOTA + stato["calma"][s] * QUOTA + stato["ampiezza"]) / PARTI for s in SIMBOLI}
    if not all(x >= 0 for x in e.values()) or sum(e.values()) > ESPOSIZIONE_MASSIMA + 1e-9:
        raise ValueError(f"miscela: esposizione fuori dai limiti delle regole ({e}, tetto {ESPOSIZIONE_MASSIMA:.3f})")
    return e


def ordini(valore: float, esp: dict[str, float], prezzi: dict[str, float], posizioni: dict[str, float]) -> dict[str, int]:
    """Le azioni da comprare (+) o vendere (−) per arrivare all'esposizione; niente ordini sotto il 10% di una parte."""
    out = {}
    for s in SIMBOLI:
        voluto = max(0, int(valore * esp[s] / prezzi[s]))       # mai una vendita allo scoperto (revisione del 6 dicembre 2026)
        d = voluto - int(posizioni.get(s, 0))
        if d and (abs(d) * prezzi[s] >= SOGLIA * valore / PARTI or voluto == 0):
            out[s] = d
    return out


def cosa_fare(adesso: pd.Timestamp, sedute: list[dict], stato: dict) -> tuple[str, dict]:
    """(azione, dettagli): «fed», «sera» o «niente: perché». `sedute`: le sedute intorno a oggi (giorno, apertura, chiusura), in
    ordine. Funzione pura: un avvio in anticipo aspetta, un avvio in ritardo non fa mai niente fuori regola."""
    oggi = adesso.date()
    di_oggi = next((s for s in sedute if s["giorno"] == oggi), None)
    if di_oggi is not None:
        tipo = giorni_fed(oggi, [s["giorno"] for s in sedute if s["giorno"] >= oggi])
        fatta = tipo is None or (tipo == "vigilia" and stato["fed"] > 0) or (tipo == "giorno" and stato["fed"] == 0)
        if not fatta:
            ora = pd.Timestamp(f"{oggi} {'14:00' if tipo == 'vigilia' else '13:59'}", tz=av.NY)
            fine = di_oggi["chiusura"] - pd.Timedelta(minutes=2)
            # l'USCITA non si salta mai: in ritardo si vende subito, a borsa aperta (se no resterebbe investita per settimane);
            # l'ingresso in ritardo di più di 20 minuti invece si salta
            ultimo = fine if tipo == "giorno" else min(ora + TOLLERANZA_FED, fine)
            if ora - av.ATTESA_MASSIMA <= adesso <= ultimo and ora < di_oggi["chiusura"]:
                return "fed", {"tipo": tipo, "ora": ora}
            if tipo == "vigilia" and ultimo < adesso < di_oggi["chiusura"]:
                return "niente: troppo tardi per comprare prima della banca centrale, questo comunicato si salta", {"saltata": tipo}
    if any(s["apertura"] <= adesso < s["chiusura"] for s in sedute):
        return "niente: la borsa è aperta, la sera si decide dopo la chiusura", {}
    chiuse = [s for s in sedute if s["chiusura"] <= adesso]
    prossime = [s for s in sedute if s["apertura"] > adesso]
    if not chiuse or not prossime:
        return "niente: calendario insufficiente", {}
    ultima, prossima = chiuse[-1], prossime[0]
    if stato.get("ultima_sera") == ultima["giorno"].isoformat():
        return "niente: la sera è già fatta", {}
    # Alpaca accetta gli ordini «all'apertura» dalle 19:00 alle 9:28 di New York: prima non si resta accesi ad aspettare (un
    # giro che dorme con una copia vecchia del repository non salverebbe lo stato), si esce e ci pensa un avvio dopo
    if adesso < pd.Timestamp(f"{ultima['giorno']} 19:01", tz=av.NY):
        return "niente: troppo presto per la sera (dalle 19:00 di New York)", {}
    if adesso > prossima["apertura"] - pd.Timedelta(minutes=15):
        return "niente: troppo tardi per gli ordini all'apertura", {}
    return "sera", {"ultima": ultima, "prossima": prossima}


# ---- il conto -------------------------------------------------------------------------------------------------------

def leggi_stato() -> dict:
    if STATO.exists():
        return json.loads(STATO.read_text())
    return {"fed": 0.0, "calma": {s: 0.0 for s in SIMBOLI}, "ampiezza": 0.0, "ultima_sera": None}


def scrivi_stato(stato: dict) -> None:
    STATO.write_text(json.dumps(stato, indent=1, ensure_ascii=False))


COLONNE_DIARIO = ["giorno", "comando", "valore", "fed", "calma_SPY", "calma_QQQ", "ampiezza", "ordini", "note"]


def annota(riga: dict) -> None:
    pd.DataFrame([riga], columns=COLONNE_DIARIO).to_csv(DIARIO, mode="a", header=not DIARIO.exists(), index=False)


def sedute_intorno() -> list[dict]:
    oggi = av.ny_adesso().date()
    cal = av._richiesta("GET", "/v2/calendar", params={"start": (oggi - pd.Timedelta(days=10)).isoformat(),
                                                       "end": (oggi + pd.Timedelta(days=12)).isoformat()})
    return [{"giorno": date.fromisoformat(c["date"]), "apertura": pd.Timestamp(f"{c['date']} {c['open']}", tz=av.NY),
             "chiusura": pd.Timestamp(f"{c['date']} {c['close']}", tz=av.NY)} for c in cal]


def chiusure_rettificate(simboli: list[str], giorni: int) -> dict[str, pd.Series]:
    """Le chiusure rettificate a gruppi di 100; se un gruppo fallisce si riprova un titolo alla volta (`avanti.barre_a_gruppi`, audit
    del 27 novembre 2026: un simbolo che Alpaca non conosce fermava la sera di fine mese)."""
    fine = datetime.now(timezone.utc)
    inizio = (pd.Timestamp(fine) - pd.Timedelta(days=giorni)).to_pydatetime()
    return {s: df["close"] for s, df in av.barre_a_gruppi(simboli, "1Day", inizio, fine, rettifica="all").items() if not df.empty}


def settimana(g: date) -> str:
    a, s, _ = g.isocalendar()
    return f"{a}-W{s:02d}"


def decisioni(giorno: date, prossima: date, stato: dict) -> dict:
    """Quali regole si ricalcolano questa sera (funzione pura). Prima si guardava solo se fra questa seduta e la prossima cambiava la
    settimana (la calma) o il mese (l'ampiezza): se la sera dell'ultimo giorno saltava, la decisione saltava per tutta la settimana o
    tutto il mese. Ora si confronta la settimana e il mese della prossima seduta con quelli dell'ultima decisione salvata nello stato
    (audit del 27 novembre 2026); senza la chiave nello stato vale la regola di prima."""
    s_prossima, m_prossima = settimana(prossima), prossima.strftime("%Y-%m")
    s_fatta = stato.get("settimana_calma") or settimana(giorno)
    m_fatto = stato.get("mese_ampiezza") or giorno.strftime("%Y-%m")
    calma, amp = s_prossima != s_fatta, m_prossima != m_fatto
    note = []
    if calma and settimana(prossima) == settimana(giorno):
        note.append("calma decisa in ritardo: la sera di fine settimana era saltata")
    if amp and prossima.month == giorno.month:
        note.append("ampiezza decisa in ritardo: la sera di fine mese era saltata")
    return {"calma": calma, "ampiezza": amp, "settimana": s_prossima, "mese": m_prossima, "note": note}


def posizioni() -> dict[str, float]:
    return {p["symbol"]: float(p["qty"]) for p in conto.separa(av._richiesta("GET", "/v2/positions"))[1]}


def ordini_aperti() -> list[dict]:
    return [o for o in av._richiesta("GET", "/v2/orders", params={"status": "open", "limit": 500}) if conto.della_miscela(o["symbol"])]


def cancella_ordini(giorno=None) -> None:
    """Cancella gli ordini aperti della miscela (mai quelli della prima candela), salvo quelli già mandati per la sera di `giorno`
    con il tipo giusto (riconosciuti dal nome a ogni lettura: un giro che gira insieme non cancella gli ordini dell'altro). Poi
    ricontrolla fino a 30 secondi: se resta un ordine vecchio, si ferma con un errore PRIMA di mandare ordini nuovi (se no un
    «opg» rimasto vivo più un «day» nuovo raddoppierebbero la posizione)."""
    def da_cancellare() -> list[dict]:
        return [o for o in ordini_aperti() if giorno is None or not ordini_della_sera([o], giorno)]
    for o in da_cancellare():
        try:
            av._richiesta("DELETE", f"/v2/orders/{o['id']}")
        except alpaca.ErroreAlpaca:
            pass
    for _ in range(10):
        time.sleep(3)
        restano = da_cancellare()
        if not restano:
            return
    raise alpaca.ErroreAlpaca("miscela: ordini vecchi non cancellati: " + ", ".join(
        f"{o.get('client_order_id')} ({o.get('status')})" for o in restano))


MORTI = {"canceled", "pending_cancel", "expired", "rejected", "done_for_day", "replaced", "pending_replace", "suspended"}
# Gli ordini della sera vanno all'apertura come ordini a mercato «day» mandati a borsa chiusa (Alpaca li tiene in coda fino
# all'apertura). NON «opg»: sul conto demo gli ordini «opg» del 12 novembre 2026 sono scaduti alle 9:31 senza esecuzione.
TIF_SERA, NOME_SERA = "day", "sera-{giorno}-g"


def ordini_della_sera(aperti: list[dict], giorno) -> list[dict]:
    """Gli ordini aperti già mandati per la sera di `giorno` con il tipo giusto (gli altri, per esempio «opg», si cancellano)."""
    return [o for o in aperti if str(o.get("client_order_id", "")).startswith(f"miscela-sera-{giorno}-")
            and o.get("time_in_force") == TIF_SERA]


def manda(diff: dict[str, int], tif: str, nome: str) -> tuple[list[str], bool]:
    """Manda gli ordini; (descrizioni, tutti accettati). Un ordine già presente con lo stesso nome conta come accettato."""
    fatti, bene = [], True
    for s, q in diff.items():
        unico = f"miscela-{nome}-{s}"               # nome unico: Alpaca rifiuta un doppione
        corpo = {"symbol": s, "qty": str(abs(q)), "side": "buy" if q > 0 else "sell", "type": "market", "time_in_force": tif,
                 "client_order_id": unico}
        try:
            o = av._richiesta("POST", "/v2/orders", json=corpo)
            if o.get("status") in MORTI:            # trovato per nome dopo un errore di rete, ma morto: non conta come mandato
                fatti.append(f"{s} {q:+d} RIFIUTATO ({o.get('status')})")
                bene = False
            else:
                fatti.append(f"{s} {q:+d} ({o.get('status')})")
        except alpaca.ErroreAlpaca as e:
            try:
                gia = av._ordine_per_nome(unico)
            except alpaca.ErroreAlpaca as e2:       # non si sa se c'è: si va avanti con il titolo dopo, e il giro finisce in errore
                fatti.append(f"{s} {q:+d} DA VERIFICARE ({str(e)[:60]}; ricerca per nome fallita: {str(e2)[:60]})")
                bene = False
                continue
            if gia is not None and gia.get("status") not in MORTI:
                fatti.append(f"{s} {q:+d} (già mandato)")
            else:
                fatti.append(f"{s} {q:+d} RIFIUTATO ({str(e)[:100]})")
                bene = False
    return fatti, bene


def sera(ultima: dict, prossima: dict) -> str:
    """Dopo la chiusura di `ultima`: a fine settimana la regola della calma, a fine mese quella dell'ampiezza; ordini validi
    all'apertura di `prossima`. Alpaca accetta gli ordini «all'apertura» dalle 19:00 di New York: prima si aspetta."""
    giorno = ultima["giorno"]
    stato = leggi_stato()
    primo_giro = stato.get("ultima_sera") is None
    conto.parti(giorno.isoformat())                # la fotografia della partenza (una volta sola)
    v = conto.adesso()
    note = []
    dec = decisioni(giorno, prossima["giorno"], stato)
    fine_settimana, fine_mese = dec["calma"], dec["ampiezza"]
    note += dec["note"]
    ch = chiusure_rettificate(list(SIMBOLI), 60)
    for s in SIMBOLI:
        if ch[s].index[-1].tz_convert(av.NY).date() != giorno:
            return f"{giorno}: manca la chiusura di oggi di {s} (controllo dei dati), la sera si rifà al prossimo avvio"
    if stato["fed"] > 0 and prossima["giorno"] not in COMUNICATI:
        stato["fed"] = 0.0                         # un'uscita della banca centrale non fatta in giornata: si vende all'apertura
        note.append("banca centrale: uscita in ritardo, all'apertura")
    if fine_settimana or primo_giro:
        for s in SIMBOLI:
            q = quota_calma(ch[s])
            if abs(q - stato["calma"][s]) * QUOTA > SOGLIA or primo_giro:
                stato["calma"][s] = round(q, 4)
        note.append(f"calma {stato['calma']}")
    stato["settimana_calma"] = dec["settimana"] if (fine_settimana or primo_giro) else stato.get("settimana_calma") or settimana(giorno)
    if fine_mese or primo_giro:
        membri = pd.read_csv(QUI / "sp500_membri.csv")["simbolo"].tolist()
        tutte = chiusure_rettificate(membri, 330)
        if len(tutte) < 0.9 * len(membri):         # il controllo dei dati: almeno il 90% dei titoli
            return f"{giorno}: prezzi per {len(tutte)} titoli su {len(membri)} (controllo dei dati), la sera si rifà al prossimo avvio"
        a = ampiezza(tutte)
        stato["ampiezza"] = QUOTA if a >= 0.5 else QUOTA / 2
        note.append(f"ampiezza {a:.1%}")
    stato["mese_ampiezza"] = dec["mese"] if (fine_mese or primo_giro) else stato.get("mese_ampiezza") or giorno.strftime("%Y-%m")
    valore = conto.controlla_capitale(v["miscela"], "miscela, la sera", conto.CAPITALE_MISCELA)
    prezzi = {s: float(ch[s].iloc[-1]) for s in SIMBOLI}
    cancella_ordini(giorno)                        # gli ordini vecchi della miscela (anche gli «opg» di questa sera), se ce ne sono
    gia = ordini_della_sera(ordini_aperti(), giorno)
    # se un giro prima (che non ha salvato lo stato) ha già mandato gli ordini di questa sera, quelli non si cancellano e non si
    # rimandano: si mandano solo i titoli che mancano
    in_attesa = {o["symbol"] for o in gia}
    diff = {s: q for s, q in ordini(valore, esposizione(stato), prezzi, posizioni()).items() if s not in in_attesa}
    fatti, bene = manda(diff, TIF_SERA, NOME_SERA.format(giorno=giorno)) if diff else ([], True)
    fatti += [f"{o['symbol']} {o['side']} {o['qty']} (già in attesa)" for o in gia]
    if not bene:
        # non si segna la sera come fatta: un avvio dopo riprova; l'errore ferma il giro e avvisa
        raise alpaca.ErroreAlpaca(f"miscela, sera del {giorno}: ordini rifiutati: {'; '.join(fatti)}")
    stato["ultima_sera"] = giorno.isoformat()
    scrivi_stato(stato)
    annota({"giorno": giorno.isoformat(), "comando": "sera", "valore": round(valore, 2), "fed": stato["fed"],
            "calma_SPY": stato["calma"]["SPY"], "calma_QQQ": stato["calma"]["QQQ"], "ampiezza": stato["ampiezza"],
            "ordini": "; ".join(fatti), "note": "; ".join(note)})
    print(pubblica())
    return f"{giorno}: sera fatta ({'; '.join(note) or 'nessuna decisione nuova'}); ordini per l'apertura: {', '.join(fatti) or 'nessuno'}"


def fed(tipo: str, ora: pd.Timestamp) -> str:
    """Prova 7: alla vigilia del comunicato si compra alle 14:00, il giorno del comunicato si vende alle 13:59."""
    oggi = av.ny_adesso().date()
    attesa = (ora - av.ny_adesso()).total_seconds()
    if attesa > 0:
        time.sleep(attesa)
    stato = leggi_stato()
    valore = conto.adesso()["miscela"]
    if valore is None:
        return f"{oggi}: la miscela non è ancora partita (serve una sera prima), la regola della banca centrale si salta"
    valore = conto.controlla_capitale(valore, "miscela, la banca centrale", conto.CAPITALE_MISCELA)
    stato["fed"] = 1.0 if tipo == "vigilia" else 0.0
    ultimo = {s: float(alpaca._get(f"{alpaca.DATI_URL}/v2/stocks/{s}/trades/latest", {"feed": "iex"})["trade"]["p"])
              for s in SIMBOLI}
    diff = ordini(valore, esposizione(stato), ultimo, posizioni())
    fatti, bene = manda(diff, "day", f"fed-{tipo}-{oggi}") if diff else ([], True)
    if not bene:
        raise alpaca.ErroreAlpaca(f"miscela, banca centrale ({tipo}) del {oggi}: ordini rifiutati: {'; '.join(fatti)}")
    scrivi_stato(stato)
    annota({"giorno": oggi.isoformat(), "comando": f"fed {tipo}", "valore": round(valore, 2), "fed": stato["fed"],
            "calma_SPY": stato["calma"]["SPY"], "calma_QQQ": stato["calma"]["QQQ"], "ampiezza": stato["ampiezza"],
            "ordini": "; ".join(fatti), "note": f"alle {av.ny_adesso():%H:%M:%S} di New York"})
    print(pubblica())
    return f"{oggi}: banca centrale ({tipo}) fatta alle {av.ny_adesso():%H:%M:%S}: {', '.join(fatti) or 'nessun ordine'}"


def rifai_sera() -> str:
    """Una volta, a mano: rifà la sera dell'ultima seduta anche se è segnata come fatta (per esempio dopo ordini scaduti senza
    esecuzione). Solo nelle ore della sera; le regole e le quote non cambiano, gli ordini si confrontano con le posizioni."""
    stato = leggi_stato()
    stato.pop("ultima_sera", None)
    azione, d = cosa_fare(av.ny_adesso(), sedute_intorno(), stato)
    if azione != "sera":
        return f"rifai_sera: {azione}"
    return sera(d["ultima"], d["prossima"])


def auto() -> str:
    adesso = av.ny_adesso()
    azione, d = cosa_fare(adesso, sedute_intorno(), leggi_stato())
    print(f"{adesso:%Y-%m-%d %H:%M:%S} di New York: {azione}", flush=True)
    if azione == "fed":
        return fed(d["tipo"], d["ora"])
    if azione == "sera":
        return sera(d["ultima"], d["prossima"])
    if d.get("saltata"):
        oggi, comando = adesso.date().isoformat(), f"fed {d['saltata']} SALTATA"
        gia = DIARIO.exists() and ((pd.read_csv(DIARIO)[["giorno", "comando"]].astype(str) == [oggi, comando]).all(axis=1)).any()
        if not gia:                                # una riga sola per giorno
            annota({"giorno": oggi, "comando": comando, "note": azione})
    return azione


VIVI_O_IN_ATTESA = {"new", "accepted", "pending_new", "accepted_for_bidding", "held", "partially_filled"}
PERCHE = {"vigilia": "banca centrale, la vigilia (comprare)", "giorno": "banca centrale, il giorno del comunicato (vendere)"}


def operazioni(ordini: list[dict], giorni: int = 30) -> dict[str, list[dict]]:
    """Gli ordini della miscela per la scheda delle operazioni della Plancia (funzione pura; richiesta del proprietario del 28
    novembre 2026: «rivedi la scheda per far vedere tutte le strategie»). Un ordine eseguito va nel giorno di New York della sua
    esecuzione; uno ancora in attesa o morto nel giorno in cui è partito, con lo stato nella nota. Il perché viene dal nome
    dell'ordine: la sera di un giorno, o la regola della banca centrale. Solo gli ultimi `giorni` giorni con ordini."""
    out: dict[str, list[dict]] = {}
    for o in ordini:
        cid = str(o.get("client_order_id", ""))
        if not cid.startswith("miscela-"):
            continue
        sera = re.match(r"^miscela-sera-(\d{4}-\d{2}-\d{2})", cid)
        fed = re.match(r"^miscela-fed-([a-z]+)-(\d{4}-\d{2}-\d{2})", cid)
        perche = (f"decisa la sera del {sera.group(1)}" if sera else PERCHE.get(fed.group(1), "banca centrale") if fed else "")
        eseguite = float(o.get("filled_qty") or 0)
        quando = o.get("filled_at") if eseguite > 0 else o.get("submitted_at")
        if not quando:
            continue
        giorno = pd.Timestamp(quando).tz_convert(av.NY).date().isoformat()
        stato = str(o.get("status", ""))
        riga = {"simbolo": o.get("symbol", ""), "lato": o.get("side", ""), "genere": "ordine",
                "quantita": eseguite if eseguite > 0 else float(o.get("qty") or 0)}
        if eseguite > 0:
            riga.update({"ingresso": float(o["filled_avg_price"]), "ora_ingresso": o.get("filled_at")})
            nota = perche + ("; eseguito in parte" if stato == "partially_filled" else "")
        else:
            nota = "; ".join(x for x in (perche, "in attesa dell'apertura" if stato in VIVI_O_IN_ATTESA else f"non eseguito ({stato})") if x)
        riga["nota"] = nota
        out.setdefault(giorno, []).append(riga)
    tenuti = sorted(out)[-giorni:]
    return {g: sorted(out[g], key=lambda r: (r.get("ora_ingresso") or "", r["simbolo"])) for g in tenuti}


def pubblica() -> str:
    try:
        from stock.avanti import plancia
        v = conto.adesso()
        if v["miscela"] is None:
            return "Plancia: la miscela non è ancora partita"
        valore = v["miscela"]
        adesso = int(time.time())
        s = {"nome": "Miscela (banca centrale, calma, ampiezza), leva 1,5", "tipo": "demo", "ordine": 2, "valuta": "USD",
             "descrizione": "Un sesto del capitale a ciascuna di tre regole su SPY e QQQ: prima della banca centrale, più investiti "
                            "con il mercato calmo, metà fuori quando la salita la fanno in poche. Dal 7 dicembre 2026 con la leva "
                            "1,5 e 10'000 dollari virtuali, sul conto demo nuovo condiviso con la prima candela e la prova 45.",
             "capitale": conto.CAPITALE_MISCELA, "valore": round(valore, 2),
             "rendimento": round(valore / conto.CAPITALE_MISCELA - 1, 6),
             "comprate": sum(1 for p in v["posizioni_miscela"] if float(p["qty"]) > 0), "vendute": 0, "aggiornato": adesso,
             "pesi": {plancia.chiave(p["symbol"]): round(float(p["market_value"]) / valore, 4) for p in v["posizioni_miscela"]} or None,
             "giorni": conto.giorni("miscela") or None, "primo_giorno_dal_capitale": True}
        try:                                       # le operazioni della scheda: un errore qui non toglie il resto
            dopo = (pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=45)).isoformat()
            ordini = av._richiesta("GET", "/v2/orders", params={"status": "all", "limit": 500, "after": dopo, "direction": "desc",
                                                                "symbols": ",".join(conto.SIMBOLI_MISCELA)})
            s["operazioni"] = operazioni(ordini) or None
        except Exception as e:  # noqa: BLE001
            print(f"Plancia: operazioni della miscela non lette ({type(e).__name__}: {str(e)[:120]})", flush=True)
        errore = plancia.scrivi({"battito": adesso, f"strategie/{ID}": s})
        return errore or f"Plancia: pubblicata la miscela (valore {valore:,.2f} dollari)"
    except Exception as e:  # noqa: BLE001
        return f"Plancia: errore nella pubblicazione della miscela ({type(e).__name__}: {str(e)[:120]})"


def ordini_recenti(giorni: int = 5) -> str:
    """Sola lettura: gli ordini della miscela degli ultimi giorni con il loro stato (per capire se sono stati eseguiti)."""
    dopo = (pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=giorni)).isoformat()
    tutti = av._richiesta("GET", "/v2/orders", params={"status": "all", "limit": 500, "after": dopo, "direction": "asc"})
    righe = []
    for o in tutti:
        if not conto.della_miscela(o["symbol"]):
            continue
        righe.append(" | ".join(str(o.get(k)) for k in ("client_order_id", "symbol", "side", "qty", "type", "time_in_force", "status",
                                                        "submitted_at", "filled_at", "filled_qty", "filled_avg_price", "canceled_at",
                                                        "expired_at", "failed_at")))
    pos = posizioni()
    return "\n".join(righe or ["nessun ordine della miscela"]) + f"\nposizioni della miscela adesso: {pos or 'nessuna'}"


if __name__ == "__main__":
    comando = sys.argv[1] if len(sys.argv) > 1 else "controlla"
    funzioni = {"auto": auto, "controlla": av.controlla, "plancia": pubblica, "ordini": ordini_recenti, "rifai_sera": rifai_sera}
    print(funzioni[comando]())
