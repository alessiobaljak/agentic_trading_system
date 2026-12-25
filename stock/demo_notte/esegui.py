"""Gli ordini della notte fra azioni (176 V2) sul SECONDO conto demo di Alpaca, accanto alle strategie di stock/demo2 (il proprietario, 25/12/2026: «metti la strategia su uno dei due conti alpaca»).

Una parte da 10.000 $ finti, leva 1: ogni sera 25 titoli comprati e 25 venduti allo scoperto poco prima della chiusura, tutto chiuso la mattina dopo, poco dopo l'apertura.
Ordini a mercato validi per il giorno («day»): sul conto demo gli ordini d'asta («cls», «opg») scadono spesso senza eseguirsi (stock/STATO.md, 14/12/2026). Quindi il demo paga lo
scarto fra denaro e lettera, che la strategia con le aste vere non paga: accanto a ogni notte si misura quanto sarebbe venuta ai prezzi ufficiali delle aste (`misura`).

Regole di sicurezza
* solo https://paper-api.alpaca.markets (la classe `E.Alpaca` rifiuta ogni altro indirizzo) e solo il conto con l'impronta scritta nello stato;
* SPY e IEF sono di stock/demo2: qui non si comprano, non si vendono e non si toccano mai. Ogni altro titolo del conto è di questa parte;
* azioni intere, al massimo 50 titoli, ogni ordine al massimo 1/25 del valore della parte e tutti insieme al massimo 1,1 volte, contati con il più alto fra il prezzo di chi sceglie e un
  prezzo di riferimento preso da un'altra fonte (la barra di oggi di tutte le borse); dopo l'entrata si ricontrolla il valore vero sul conto;
* si entra solo se in mano non c'è niente di ieri, una volta al giorno, fra 2 minuti e mezzo e 40 secondi dalla chiusura; lo stato si scrive prima del primo ordine; ogni ordine ha un nome unico;
* il file FERMO blocca le entrate, mai le uscite; l'uscita chiude quello che c'è davvero sul conto, non quello che lo stato pensa che ci sia.
"""
from __future__ import annotations

import csv
import json
import math
import os
import re
import time
from pathlib import Path

import pandas as pd

from stock.demo2 import esegui as E

CAPITALE = 10_000.0
PER_LATO = 25
TITOLI_MAX = 2 * PER_LATO
ORDINE_MAX = 1 / 25                                       # due fette (la fetta è 1/50): il riferimento può essere più alto del prezzo delle 15:45
LORDO_MAX = 1.10
RIF_MIN, RIF_MAX = 0.5, 2.0                               # prezzo di chi sceglie / riferimento: fuori da qui uno dei due è sbagliato
SQUILIBRIO_MAX = 3                                        # comprati meno venduti: oltre, ci si ferma e si avvisa
VALORE_MAX = 30_000.0                                     # oltre, qualcosa non torna: nessuna entrata
VALORE_MIN = 8_000.0                                      # sotto, la parte ha perso il 20%: nessuna entrata, si guarda insieme
POTERE_MIN = 2.0                                          # potere d'acquisto della notte almeno 2 volte il valore della parte (le vendite allo scoperto ne usano di più)
PREFISSO = "notte-"
NON_NOSTRI = frozenset(E.SIMBOLI)
SIMBOLO = re.compile(r"[A-Z]{1,5}(\.[A-Z])?")
ENTRATA_MIN, ENTRATA_ULTIMO = 2.5, 0.67                   # minuti alla chiusura: si comincia a ordinare a 2,5, dopo 0,67 non parte più niente
FINESTRA_ENTRATA = 18.0                                   # l'entrata si lancia alle 15:45: prima di 18 minuti dalla chiusura non è il suo momento
ATTESA_APERTURA_S = 60                                    # secondi dopo l'apertura prima di uscire
TENTATIVI_LANCIO, TENTATIVI_GIORNO = 3, 15                # ordini d'uscita per titolo: in un lancio (rifiuti compresi) e in un giorno (solo quelli accettati)
RESPINTI_MAX = 10                                         # tanti rifiuti di fila: si smette di entrare
SEC, PRESTITO, GIORNI_ANNO = 0.0000206, 0.03, 360         # come nella ricerca: Alpaca demo non li toglie, li togliamo noi
FERMO = "FERMO"
F_STATO, F_NOTTI, F_TITOLI = "stato.json", "notti.csv", "titoli.csv"
COL_NOTTI = ["chiusura", "uscita", "comprati", "venduti", "respinti", "in_parte", "comprato_usd", "venduto_usd", "lordo", "spese", "netto", "netto_pct", "valore", "lordo_aste", "costo_pb"]
COL_TITOLI = ["chiusura", "uscita", "simbolo", "lato", "previsto", "prezzo_1545", "qta_entrata", "prezzo_entrata", "qta_uscita", "prezzo_uscita", "lordo", "stato", "asta_chiusura", "asta_apertura"]


class Respinto(RuntimeError):
    """Alpaca ha detto no a un ordine: non esiste, si va avanti con gli altri."""


class Alpaca(E.Alpaca):
    """Il cliente di demo2 (solo conto demo, nessun rimando) con l'unico ordine di questa parte."""

    def ordina(self, simbolo: str, quantita: str, lato: str, id_cliente: str) -> dict:
        if simbolo in NON_NOSTRI or not SIMBOLO.fullmatch(simbolo):
            raise E.Rifiuto(f"simbolo non permesso: {simbolo!r}")
        if lato not in ("buy", "sell") or not E.quantita_valida(quantita) or not id_cliente.startswith(PREFISSO):
            raise E.Rifiuto("ordine non previsto")
        corpo = {"symbol": simbolo, "qty": quantita, "side": lato, "type": "market", "time_in_force": "day", "client_order_id": id_cliente}
        url = E.controlla_url(self.base + "/v2/orders")
        for k in range(4):
            r = self.http.post(url, json=corpo, timeout=E.TIMEOUT_S, allow_redirects=False)
            if r.status_code != 429:                      # troppe richieste: l'ordine non è entrato, si riprova con lo stesso nome
                break
            time.sleep(1 + k)
        if r.status_code in (400, 403, 404, 422, 429):
            raise Respinto(f"{r.status_code} {str(getattr(r, 'text', ''))[:120]}")
        return self._risposta(r, "ordine")


# ------------------------------------------------------------------ stato e file
def leggi_stato(cartella: Path) -> dict:
    s = json.loads((cartella / F_STATO).read_text(encoding="utf-8"))
    if not isinstance(s.get("notti"), dict) or not s.get("impronta_conto") or not math.isfinite(float(s["valore"])):
        raise E.Rifiuto("stato.json della notte senza conto, valore o notti: da guardare a mano")
    return s


def scrivi(f: Path, testo: str) -> None:
    tmp = f.with_name(f.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as h:
        h.write(testo)
        h.flush()
        os.fsync(h.fileno())                              # sul disco davvero, prima del primo ordine
    tmp.replace(f)


def scrivi_stato(cartella: Path, s: dict) -> None:
    scrivi(cartella / F_STATO, json.dumps(s, ensure_ascii=False, indent=1) + "\n")


def leggi_csv(f: Path) -> list:
    if not f.exists():
        return []
    with open(f, encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def scrivi_csv(f: Path, righe: list, colonne: list) -> None:
    tmp = f.with_name(f.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, colonne, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(righe)
    tmp.replace(f)


# ------------------------------------------------------------------ conto
def posizioni_nostre(cliente) -> dict:
    """{simbolo: quantità come testo, con il segno} di tutto quello che non è SPY o IEF."""
    out = {}
    for p in cliente.leggi("/v2/positions"):
        q = str(p.get("qty", ""))
        if p.get("symbol") in NON_NOSTRI:
            continue
        try:
            v = float(q)
        except ValueError:
            v = math.nan
        if not math.isfinite(v):
            raise E.Rifiuto(f"posizione di {p.get('symbol')} illeggibile ({q!r}): da guardare a mano")
        if v:
            out[p["symbol"]] = q
    return out


def ordini_nostri(cliente, giorno: str, stato: str = "all") -> dict:
    """{nome dell'ordine: ordine} della notte che comincia alla chiusura di `giorno`, letti a pagine di 500 dal più nuovo."""
    par, out = {"status": stato, "limit": 500, "direction": "desc", "after": f"{giorno}T00:00:00Z"}, {}
    for _ in range(20):
        pagina = cliente.leggi("/v2/orders", dict(par))
        nuovi = {o["client_order_id"]: o for o in pagina if o.get("client_order_id") not in out}
        out.update(nuovi)
        if len(pagina) < 500 or not nuovi:
            return {k: o for k, o in out.items() if str(k).startswith(f"{PREFISSO}{giorno}-")}
        par["until"] = (pd.Timestamp(min(o["submitted_at"] for o in pagina)) + pd.Timedelta(1, "ms")).isoformat()
    raise E.Rifiuto("troppi ordini dal giorno dell'entrata: elenco incompleto")


def e_il_conto_giusto(cliente, stato: dict) -> dict:
    conto = cliente.leggi("/v2/account")
    if not conto.get("account_number") or E.impronta_conto(conto["account_number"]) != stato["impronta_conto"]:
        raise E.Rifiuto("le chiavi non sono quelle del secondo conto demo (impronta diversa da quella dello stato)")
    return conto


def blocchi_entrata(cliente, cartella: Path, stato: dict) -> list:
    conto, b = e_il_conto_giusto(cliente, stato), []
    if (cartella / FERMO).exists():
        b.append("interruttore FERMO presente")
    if any(conto.get(k) for k in ("trading_blocked", "account_blocked", "trade_suspended_by_user")) or conto.get("shorting_enabled") is False:
        b.append("il conto non può operare o vendere allo scoperto")
    v = float(stato["valore"])
    if not VALORE_MIN <= v <= VALORE_MAX:
        b.append(f"valore della parte {v:,.0f} $ fuori da {VALORE_MIN:,.0f}-{VALORE_MAX:,.0f}")
    potere = float(conto.get("regt_buying_power") or 0)
    if not potere >= POTERE_MIN * v:
        b.append(f"potere d'acquisto della notte {potere:,.0f} $, ne servono {POTERE_MIN * v:,.0f}")
    if stato.get("aperta"):
        b.append(f"la notte del {stato['aperta']['giorno']} non è ancora chiusa")
    p = posizioni_nostre(cliente)
    if p:
        b.append("in mano c'è ancora " + ", ".join(sorted(p)[:10]))
    return b


def controlla_scelta(f: pd.DataFrame, valore: float) -> None:
    """I limiti, ricontrollati qui e non fidandosi di chi ha scelto."""
    if "rif" not in f:
        raise E.Rifiuto("manca il prezzo di riferimento")
    usd = f.qta * f[["P1", "rif"]].max(axis=1)
    male = [m for m, no in (
        ("titoli doppi", f.sim.duplicated().any()), ("troppi titoli", len(f) > TITOLI_MAX), ("lati sbagliati", not set(f.lato) <= {1, -1}),
        ("lati sbilanciati", (f.lato == 1).sum() > PER_LATO or (f.lato == -1).sum() > PER_LATO),
        ("simboli non permessi", any(s in NON_NOSTRI or not SIMBOLO.fullmatch(s) for s in f.sim)),
        ("quantità non intere", any(int(q) != q or q <= 0 for q in f.qta)), ("prezzi strani", not (f.P1 > 0).all() or not (f.rif > 0).all() or not (f.P1 / f.rif).between(RIF_MIN, RIF_MAX).all()),
        ("un ordine troppo grande", (usd > ORDINE_MAX * valore).any()), ("ordini troppo grandi insieme", usd.sum() > LORDO_MAX * valore)) if no]
    if male:
        raise E.Rifiuto("scelta fuori dai limiti: " + ", ".join(male))


def _esito(quale: str, giorno: str | None, dettaglio: str, in_orario: bool = True) -> dict:
    return {"esito": quale, "giorno": giorno, "dettaglio": dettaglio, "in_orario": in_orario}


# ------------------------------------------------------------------ entrata
def entra(cliente, cartella: Path, scelta, dormi=time.sleep, stampa=print) -> dict:
    """`scelta(g, dopo, valore, corta)` dà la tavola sim, lato, qta, P1, rif (decidi.decidi); `dopo` è la seduta dopo. Un errore della scelta ferma tutto prima di ogni ordine."""
    orologio = cliente.leggi("/v2/clock")
    adesso, chiusura, g, minuti = E._orario(orologio)
    giorno = str(g.date())
    if not orologio.get("is_open") or minuti > FINESTRA_ENTRATA:
        return _esito("fuori_finestra", giorno, f"borsa {'aperta' if orologio.get('is_open') else 'chiusa'}, {minuti:.0f} minuti alla chiusura", False)
    stato = leggi_stato(cartella)
    if giorno in stato["notti"] or (stato.get("aperta") or {}).get("giorno") == giorno:
        return _esito("gia_fatto", giorno, "l'entrata di oggi c'è già")
    b = blocchi_entrata(cliente, cartella, stato)
    if b:
        return _esito("bloccato", giorno, "; ".join(b))
    f = scelta(g, pd.Timestamp(E._ny(orologio["next_open"]).date()), float(stato["valore"]), chiusura.hour == 13)
    controlla_scelta(f, float(stato["valore"]))
    while True:                                           # si aspetta il momento, rileggendo l'ora di Alpaca
        orologio = cliente.leggi("/v2/clock")
        _, _, g2, minuti = E._orario(orologio)
        if g2 != g or not orologio.get("is_open") or minuti < ENTRATA_ULTIMO:
            return _esito("bloccato", giorno, f"finestra scaduta prima degli ordini ({minuti:.1f} minuti alla chiusura)")
        if minuti <= ENTRATA_MIN:
            break
        dormi(max(1.0, min(30.0, (minuti - ENTRATA_MIN) * 60)))
    b = blocchi_entrata(cliente, cartella, stato)
    if b:
        return _esito("bloccato", giorno, "; ".join(b))

    righe = {}
    lunghi, corti = (list(f[f.lato == s].itertuples()) for s in (1, -1))
    for coppia in zip(lunghi, corti):                     # uno comprato e uno venduto alla volta: se ci si ferma a metà i due lati sono pari
        for r in coppia:
            righe[r.sim] = {"lato": int(r.lato), "qta": int(r.qta), "prezzo_1545": round(float(r.P1), 4), "id": f"{PREFISSO}{giorno}-{r.sim}-E", "stato": "da mandare"}
    stato["aperta"] = {"giorno": giorno, "titoli": righe, "uscite": {}}
    scrivi_stato(cartella, stato)                         # prima del primo ordine: se il programma cade, la mattina dopo si sa cosa chiudere
    limite, di_fila, presi = time.monotonic() + (minuti - ENTRATA_ULTIMO) * 60, 0, {1: 0, -1: 0}
    for sim, r in righe.items():
        ferma = ("tempo finito" if time.monotonic() > limite else "troppi rifiuti" if di_fila >= RESPINTI_MAX
                 else "i due lati non sono pari" if presi[r["lato"]] - presi[-r["lato"]] >= SQUILIBRIO_MAX else "")
        if ferma:
            r["stato"] = f"non mandato: {ferma}"
            continue
        try:
            cliente.ordina(sim, str(r["qta"]), "buy" if r["lato"] > 0 else "sell", r["id"])
            r["stato"], di_fila = "mandato", 0
            presi[r["lato"]] += 1
        except Respinto as e:
            r["stato"], di_fila = f"respinto: {e}", di_fila + 1
        except Exception as e:                            # noqa: BLE001 - risposta persa: l'ordine può esserci, non si rimanda
            r["stato"], di_fila = f"incerto: {type(e).__name__}", di_fila + 1
    scrivi_stato(cartella, stato)
    dormi(max(0.0, (minuti * 60) - 60 * ENTRATA_ULTIMO))
    conta = leggi_entrate(cliente, stato)
    scrivi_stato(cartella, stato)
    p = posizioni_nostre(cliente)
    su, giu = sum(not q.startswith("-") for q in p.values()), sum(q.startswith("-") for q in p.values())
    testo, v = [f"in mano {su} comprati e {giu} venduti su {len(righe)}; {conta['respinti']} non entrati, {conta['in_parte']} eseguiti in parte"], float(stato["valore"])
    grandi = valori_veri(cliente)
    bene = len(p) >= 0.8 * len(righe)
    if abs(su - giu) > SQUILIBRIO_MAX:
        bene = False
        testo.append("i due lati non sono pari")
    troppo = [s for s, x in grandi.items() if x > ORDINE_MAX * v]
    if troppo or sum(grandi.values()) > LORDO_MAX * v:
        bene = False
        testo.append(f"valore sul conto oltre i limiti: {sum(grandi.values()):,.0f} $ in tutto" + (", troppo grandi " + ", ".join(troppo[:10]) if troppo else ""))
    stampa("; ".join(testo))
    return _esito("fatto" if bene else "fatto_in_parte", giorno, "; ".join(testo))


def valori_veri(cliente) -> dict:
    """Quanto valgono davvero, in dollari, i titoli della notte secondo il conto."""
    return {p["symbol"]: abs(float(p.get("market_value") or 0)) for p in cliente.leggi("/v2/positions") if p.get("symbol") not in NON_NOSTRI}


def leggi_entrate(cliente, stato: dict) -> dict:
    a = stato["aperta"]
    ordini = ordini_nostri(cliente, a["giorno"])
    respinti = in_parte = 0
    for r in a["titoli"].values():
        o = ordini.get(r["id"])
        if o is None:
            respinti += 1
            continue
        r["stato"], r["qta_entrata"] = o.get("status", "?"), float(o.get("filled_qty") or 0)
        r["prezzo_entrata"] = float(o["filled_avg_price"]) if o.get("filled_avg_price") else None
        in_parte += 0 < r["qta_entrata"] < r["qta"]
    return {"respinti": respinti, "in_parte": in_parte}


# ------------------------------------------------------------------ uscita
def esci(cliente, cartella: Path, dormi=time.sleep, stampa=print) -> dict:
    """Chiude tutto quello che c'è sul conto dei titoli entrati. Si può rilanciare quante volte si vuole: guarda sempre le posizioni vere."""
    stato = leggi_stato(cartella)
    a = stato.get("aperta")
    orologio = cliente.leggi("/v2/clock")
    adesso = E._ny(orologio["timestamp"])
    oggi = str(adesso.date())
    e_il_conto_giusto(cliente, stato)
    if not a:
        p = posizioni_nostre(cliente)
        return _esito("bloccato", oggi, "sul conto ci sono titoli che lo stato non conosce: " + ", ".join(sorted(p)[:10])) if p else _esito("niente", oggi, "niente da chiudere", False)
    if oggi <= a["giorno"]:
        return _esito("fuori_finestra", oggi, "l'uscita è domani", False)
    if not orologio.get("is_open"):
        attesa = (E._ny(orologio["next_open"]) - adesso).total_seconds()
        if attesa > 900:
            return _esito("fuori_finestra", oggi, "borsa chiusa", False)
        dormi(attesa + ATTESA_APERTURA_S)
        if not cliente.leggi("/v2/clock").get("is_open"):
            return _esito("bloccato", oggi, "la borsa non risulta aperta all'ora dell'apertura")
    for _ in range(TENTATIVI_LANCIO):
        aperti = {o["symbol"] for o in ordini_nostri(cliente, a["giorno"], "open").values()}       # prima gli ordini aperti, poi le posizioni: se uno si esegue in mezzo, il titolo si salta
        mie = {s: q for s, q in posizioni_nostre(cliente).items() if s in a["titoli"]}
        if not mie:
            break
        lotto = []
        for sim, q in mie.items():
            fatti = a["uscite"].setdefault(sim, [])
            if sim in aperti or sum(x["data"] == oggi and "no" not in x for x in fatti) >= TENTATIVI_GIORNO:
                continue
            x = {"id": f"{PREFISSO}{a['giorno']}-{sim}-U{len(fatti) + 1}", "data": oggi, "lato": "buy" if q.startswith("-") else "sell", "qta": q.lstrip("-")}
            fatti.append(x)
            lotto.append((sim, x))
        scrivi_stato(cartella, stato)
        for sim, x in lotto:
            try:
                cliente.ordina(sim, x["qta"], x["lato"], x["id"])
            except Respinto as e:
                x["no"] = str(e)
            except Exception as e:                        # noqa: BLE001 - risposta persa: il giro dopo guarda ordini aperti e posizioni prima di rimandare
                x["no"] = f"incerto: {type(e).__name__}"
        for _ in range(6):
            dormi(5)
            if not set(posizioni_nostre(cliente)) & set(a["titoli"]):
                break
    p = posizioni_nostre(cliente)
    mie, estranei = sorted(set(p) & set(a["titoli"])), sorted(set(p) - set(a["titoli"]))
    scrivi_stato(cartella, stato)
    if mie:
        return _esito("bloccato", oggi, f"non ancora chiusi {len(mie)} titoli: " + ", ".join(mie[:10]) + ("; sconosciuti " + ", ".join(estranei[:10]) if estranei else ""))
    r, note = chiudi_notte(cliente, cartella, stato, oggi)
    if estranei:
        note.append("sul conto ci sono titoli che lo stato non conosce: " + ", ".join(estranei[:10]))
    testo = f"notte del {r['chiusura']}: {r['netto']:+.2f} $ ({r['netto_pct']:+.2f}%), valore {r['valore']:,.2f} $"
    stampa(testo)
    return _esito("fatto_in_parte" if note else "fatto", oggi, "; ".join([testo, *note]))


def chiudi_notte(cliente, cartella: Path, stato: dict, oggi: str) -> tuple[dict, list]:
    """Conti della notte dai dollari veri degli ordini: venduto meno comprato (vale anche se una società ha diviso le azioni nella notte)."""
    a, ordini, note, righe = stato["aperta"], ordini_nostri(cliente, stato["aperta"]["giorno"]), [], []
    giorni = (pd.Timestamp(oggi) - pd.Timestamp(a["giorno"])).days
    comprato = venduto = corti = 0.0
    for sim, r in a["titoli"].items():
        def usd(o): return float(o.get("filled_qty") or 0) * float(o.get("filled_avg_price") or 0)
        e = ordini.get(r["id"])
        u = [ordini[x["id"]] for x in a["uscite"].get(sim, []) if x["id"] in ordini]
        qe, qu = float((e or {}).get("filled_qty") or 0), sum(float(o.get("filled_qty") or 0) for o in u)
        riga = {"chiusura": a["giorno"], "uscita": oggi, "simbolo": sim, "lato": r["lato"], "previsto": r["qta"], "prezzo_1545": r["prezzo_1545"], "qta_entrata": qe,
                "prezzo_entrata": (e or {}).get("filled_avg_price") or "", "qta_uscita": qu, "prezzo_uscita": f"{sum(map(usd, u)) / qu:.4f}" if qu else "", "lordo": "", "stato": r["stato"]}
        if qe and qu:
            tutti = [e, *u]
            c, v = (sum(usd(o) for o in tutti if o.get("side") == s) for s in ("buy", "sell"))
            comprato, venduto, corti = comprato + c, venduto + v, corti + (usd(e) if r["lato"] < 0 else 0.0)
            riga["lordo"] = f"{v - c:.4f}"
            if abs(qe - qu) > 1e-6:
                note.append(f"{sim}: entrate {qe:g} azioni, uscite {qu:g} (divisione delle azioni o uscita a mano? da guardare)")
        elif qe:
            note.append(f"{sim}: entrato e sparito dal conto senza un ordine d'uscita, contato zero (fusione? da guardare)")
        righe.append(riga)
    lordo, spese = venduto - comprato, SEC * venduto + PRESTITO / GIORNI_ANNO * giorni * corti
    prima = float(stato["valore"])
    stato["valore"] = round(prima + lordo - spese, 2)
    notte = {"chiusura": a["giorno"], "uscita": oggi, "comprati": sum(x["qta_entrata"] > 0 and x["lato"] > 0 for x in righe), "venduti": sum(x["qta_entrata"] > 0 and x["lato"] < 0 for x in righe),
             "respinti": sum(x["qta_entrata"] == 0 for x in righe), "in_parte": sum(0 < x["qta_entrata"] < x["previsto"] for x in righe), "comprato_usd": round(comprato, 2), "venduto_usd": round(venduto, 2),
             "lordo": round(lordo, 2), "spese": round(spese, 2), "netto": round(lordo - spese, 2), "netto_pct": round(100 * (lordo - spese) / prima, 4), "valore": stato["valore"], "lordo_aste": "", "costo_pb": ""}
    scrivi_csv(cartella / F_TITOLI, [x for x in leggi_csv(cartella / F_TITOLI) if x["chiusura"] != a["giorno"]] + righe, COL_TITOLI)
    scrivi_csv(cartella / F_NOTTI, [x for x in leggi_csv(cartella / F_NOTTI) if x["chiusura"] != a["giorno"]] + [notte], COL_NOTTI)
    stato["notti"][a["giorno"]] = {"uscita": oggi, "netto": notte["netto"], "valore": stato["valore"]}
    stato["aperta"] = None
    scrivi_stato(cartella, stato)                         # per ultimo: se si cade prima, al prossimo lancio i conti si rifanno uguali
    return notte, note


# ------------------------------------------------------------------ misura contro le aste ufficiali
def misura(cartella: Path, aste) -> int:
    """Per le notti chiuse e non ancora misurate: gli stessi titoli e le stesse quantità ai prezzi ufficiali delle due aste. `aste(simboli, da, a)` dà le tavole «ap» e «ch»."""
    notti, titoli = leggi_csv(cartella / F_NOTTI), leggi_csv(cartella / F_TITOLI)
    n = 0
    for x in notti:
        if x["lordo_aste"]:
            continue
        T = [t for t in titoli if t["chiusura"] == x["chiusura"] and t["lordo"]]
        if not T:
            continue
        A = aste([t["simbolo"] for t in T], x["chiusura"], x["uscita"])
        if pd.Timestamp(x["chiusura"]) not in A["ch"].index or pd.Timestamp(x["uscita"]) not in A["ap"].index:
            continue                                      # questa non si può misurare: non ferma le altre
        ch, ap, vero, teorico, mosso = A["ch"].loc[pd.Timestamp(x["chiusura"])], A["ap"].loc[pd.Timestamp(x["uscita"])], 0.0, 0.0, 0.0
        for t in T:
            c, p = float(ch.get(t["simbolo"], math.nan)), float(ap.get(t["simbolo"], math.nan))
            if not (c > 0 and p > 0):
                continue
            t["asta_chiusura"], t["asta_apertura"] = c, p
            qe, qu = float(t["qta_entrata"]), float(t["qta_uscita"])
            vero, teorico, mosso = vero + float(t["lordo"]), teorico + int(t["lato"]) * (qu * p - qe * c), mosso + qe * c + qu * p
        x["lordo_aste"], x["costo_pb"] = f"{teorico:.2f}", f"{1e4 * (teorico - vero) / mosso:.2f}" if mosso else ""
        n += 1
    if n:
        scrivi_csv(cartella / F_TITOLI, titoli, COL_TITOLI)
        scrivi_csv(cartella / F_NOTTI, notti, COL_NOTTI)
    return n
