"""Scrive i dati della sezione «Secondo demo» dell'area Azioni della dashboard (`dashboard/app/components/stock/demo2.json`).

Legge i tre file che il giro del secondo conto demo salva nel repository (`stock/demo2/stato.json`, `giornale.csv`, `STATO_DEMO2.md`; formato
in `stock/demo2/esegui.py`) e calcola per ognuna delle cinque parti valore, guadagno, posizione e prossima mossa. Le date della prossima mossa
vengono dalle stesse funzioni del paper e del demo (finestre della 20 e della 88, ultimo giorno del mese della 96, giorni di decisione della
56), importate senza modifiche: nessuna data scritta a mano. Nessuna chiamata ad Alpaca, nessuna rete.

Se i file mancano (prima del primo giro) scrive lo stato «primo giro».

    python3 -m stock.demo2_dashboard
"""
from __future__ import annotations

import csv
import json
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from stock.demo2 import esegui as E

A = E.A
QUI = Path(__file__).resolve().parent
CARTELLA_DEMO2 = QUI / "demo2"
PAPER = QUI / "paper" / "paper_60_61.csv"
PASSATO = QUI / "ricerca" / "prova_118" / "risultati" / "singole_leva2.csv"      # ogni strategia alla leva del demo, contro lo SPY
USCITA = QUI.parent / "dashboard" / "app" / "components" / "stock" / "demo2.json"

# nomi semplici, gli stessi della pagina Strategie (stock/strategie_dashboard.py, PROMOSSE_SEMPLICI)
NOMI = {
    "20-vigilia": (20, "Le feste di borsa"),
    "50-VIX9D": (50, "La paura a breve (VIX a 9 giorni)"),
    "56-incertezza": (56, "L'incertezza dai giornali"),
    "88-IEF-fine-mese": (88, "Titoli di Stato a fine mese"),
    "96-volatilità": (96, "Fuori quando la borsa è agitata"),
}
assert set(NOMI) == set(E.STRATEGIE)
GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
STATI = {"filled": "eseguito", "partially_filled": "eseguito in parte", "canceled": "annullato", "expired": "scaduto",
         "rejected": "rifiutato", "done_for_day": "chiuso per oggi", "replaced": "sostituito", "new": "in attesa", "accepted": "in attesa"}
ULTIMI_ORDINI = 12
CHIUSURE_ANTICIPATE = {date(2026, 12, 24), date(2027, 11, 26)}   # borsa chiusa alle 13:00: il giro del pomeriggio salta (stock/demo2/README.md)


def _d(x) -> date:
    return pd.Timestamp(x).date()


def it(d) -> str:
    """2026-12-18 → «18/12/2026»."""
    d = _d(d)
    return f"{d.day}/{d.month}/{d.year}"


def con(prep: str, d) -> str:
    """«dal 4/1/2027», ma «dall'8/1/2027» e «dell'11/1/2027» (prep: «da», «a», «de»)."""
    return f"{prep}ll'{it(d)}" if _d(d).day in (8, 11) else f"{prep}l {it(d)}"


def it_giorno(d) -> str:
    """2026-12-18 → «venerdì 18/12/2026»."""
    return f"{GIORNI[_d(d).weekday()]} {it(d)}"


def giorno_borsa(d: date) -> date:
    """`d` se quel giorno il giro può ordinare, altrimenti il primo dopo (festivi in A.FESTIVI, sedute corte in CHIUSURE_ANTICIPATE)."""
    while d.weekday() >= 5 or d in A.FESTIVI or d in CHIUSURE_ANTICIPATE:
        d = A.prossimo_giorno(d)
    return d


def saltata(r: dict) -> bool:
    """Riga di un giro a borsa chiusa o fuori orario: non ha ordini né prezzi di una seduta, e porta la data della seduta DOPO (revisione del
    22/12/2026, Medio 1). La pagina non la usa."""
    s = (r.get("stato") or "")
    return s.startswith("nessun ordine") and ("mercato chiuso" in s or "minuti alla chiusura" in s)


def _num(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v else None


# ------------------------------------------------------------------ la prossima mossa, con le funzioni del paper e del demo
def _calendario_fino(d0: date) -> pd.DatetimeIndex:
    """Giorni di borsa chiusi prima di `d0` dal calendario pubblicato (come E.calendario quando Yahoo non c'è)."""
    return pd.DatetimeIndex(E.giorni_borsa(date(2025, 6, 1), d0))


def _finestre_20(d0: date) -> list:
    cal = _calendario_fino(d0)
    _, fin = A.linea_20(pd.Series(1.0, index=cal), E.V20, A.INIZIO_NUOVE, A.futuri(cal[-1]))
    return [(_d(e), _d(x)) for e, x in fin]


def _finestre_88(d0: date) -> list:
    g = pd.Timestamp(d0)
    cal = _calendario_fino(d0)
    tutti = pd.DatetimeIndex(sorted({x for x in cal if x >= A.DECISIONE_88_96} | {g} | set(A.futuri(g))))
    return [(_d(tutti[a]), _d(tutti[b])) for a, b in E.P88.finestre(E.V88, tutti)]


def _decisioni_96(d0: date) -> list:
    """La prima decisione del paper (18/12/2026) e poi l'ultimo giorno di borsa di ogni mese (A._fine_mese_96)."""
    inizio = A.DECISIONE_88_96
    cal = pd.DatetimeIndex([x for x in _calendario_fino(d0) if x >= inizio] + [x for x in A.futuri(pd.Timestamp(d0) - pd.Timedelta(days=1))])
    cal = pd.DatetimeIndex(sorted(set(cal) | {inizio}))
    return [_d(inizio)] + [_d(cal[i]) for i in range(len(cal)) if cal[i] > inizio and A._fine_mese_96(cal, i)]


def _decisioni_56(d0: date) -> list:
    g = pd.Timestamp(d0)
    tutti = pd.DatetimeIndex(sorted({x for x in _calendario_fino(d0) if x >= A.INIZIO_56} | {g} | set(A.futuri(g))))
    with A._Periodo(A.INIZIO_56, tutti[min(len(tutti) - 1, 120)]):
        return [_d(x) for x in E.P56.giorni_decisione(tutti)]


def _finestra(fin: list, d0: date, simbolo: str) -> tuple[str, str | None]:
    """Testo e data della prossima mossa di una strategia a finestre (20, 88): dentro se una finestra è cominciata prima di `d0` e finisce
    da `d0` in poi."""
    corrente = [(e, x) for e, x in fin if e < d0 <= x]
    dopo = [(e, x) for e, x in fin if e >= d0]
    if corrente:
        e, x = corrente[0]
        t = f"Tiene {simbolo} fino {con('a', x)}: vende alle 15:40 di quel giorno."
        if dopo:
            t += f" Poi di nuovo {con('da', dopo[0][0])} {con('a', dopo[0][1])}."
        return t, str(x)
    if dopo:
        e, x = dopo[0]
        t = f"Compra {simbolo} alle 15:40 {con('de', e)} e lo tiene fino {con('a', x)}."
        if len(dopo) > 1:
            t += f" Poi {con('da', dopo[1][0])} {con('a', dopo[1][1])}."
        return t, str(e)
    return "Nessuna finestra nel calendario pubblicato.", None


def prossima_mossa(strategia: str, d0: date, decise_56: dict, dentro: bool = False) -> dict:
    """`d0`: il primo giorno di borsa con un giro ancora da fare. Ritorna {"regola", "testo", "data"}."""
    if strategia in E.CHIUSE:
        quando = it(E.CHIUSE[strategia])
        return {"regola": "", "testo": f"Chiusa da te il {quando}: " + (f"vende tutto al prossimo giro, {it_giorno(d0)}." if dentro else
                                                                         "non compra più, i suoi soldi restano fermi."), "data": str(d0) if dentro else None}
    if strategia == "20-vigilia":
        t, d = _finestra(_finestre_20(d0), d0, "lo SPY")
        fermi = f" Negli altri giorni i soldi stanno in {E.PARCHEGGIO}, un fondo che rende come i titoli di Stato a 3 mesi." if strategia in E.PARCHEGGIANO else ""
        return {"regola": "Lo SPY dai 5 giorni di borsa prima di una festa ai 5 dopo." + fermi, "testo": t, "data": d}
    if strategia == "88-IEF-fine-mese":
        t, d = _finestra(_finestre_88(d0), d0, "l'IEF")
        return {"regola": "I titoli di Stato (IEF) negli ultimi 3 giorni di borsa del mese.", "testo": t, "data": d}
    if strategia == "96-volatilità":
        for dd in _decisioni_96(d0):
            ex = A.prossimo_giorno(dd)
            if ex >= d0:
                return {"regola": "Decide l'ultimo giorno di borsa del mese: SPY se la borsa è calma, contanti se è agitata.",
                        "testo": f"Decide alla chiusura {con('de', dd)}; se cambia, esegue alle 15:40 {con('de', ex)}.",
                        "data": str(ex)}
        return {"regola": "", "testo": "Nessuna decisione nel calendario pubblicato.", "data": None}
    if strategia == "50-VIX9D":
        return {"regola": "Ogni giorno: SPY se ieri il VIX a 9 giorni non superava il VIX, fuori se lo superava.",
                "testo": f"Controlla ogni giorno alle 15:40; il prossimo giro è {it_giorno(d0)}.", "data": str(d0)}
    if strategia == "56-incertezza":
        regola = "Una volta a settimana: fuori dallo SPY per una settimana se l'incertezza nei giornali è salita molto."
        for dd in _decisioni_56(d0):
            if str(dd) in decise_56:
                continue
            dati = _d(E.P56.giorno_dati(pd.Timestamp(dd)))
            attesa = " (in attesa del dato)" if dd < d0 else ""
            return {"regola": regola,
                    "testo": f"Prossima decisione: {it_giorno(dd)}{attesa}, con l'incertezza fino {con('a', dati)}. Esegue alle 15:40 del "
                             f"primo giro in cui il dato è uscito, di solito il lunedì o il martedì dopo.", "data": str(dd)}
        return {"regola": regola, "testo": "Nessuna decisione nel calendario pubblicato.", "data": None}
    raise KeyError(strategia)


# ------------------------------------------------------------------ i file del giro
def _ultimo_giro(stato: dict, righe: list) -> date | None:
    giorni = [_d(k) for k in (stato.get("giri") or {})] + [_d(r["data"]) for r in righe if r.get("data")]
    return max(giorni) if giorni else None


def _prezzi(righe: list) -> dict:
    """Per simbolo l'ultimo prezzo del giornale: la chiusura vera del giorno se c'è, poi il prezzo eseguito, poi quello di riferimento."""
    out = {}
    for r in righe:
        p = _num(r.get("chiusura_del_giorno")) or _num(r.get("prezzo_eseguito")) or _num(r.get("prezzo_riferimento"))
        if p and r.get("simbolo"):
            out[r["simbolo"]] = {"prezzo": p, "data": r.get("data")}
    return out


def spy_stessi_giorni(righe: list) -> dict | None:
    """Lo SPY tenuto dal primo prezzo del giornale all'ultimo, senza leva e senza dividendi (come le parti): il confronto dell'obiettivo del
    proprietario del 21/12/2026 («fare meglio dello S&P 500»). None finché c'è un prezzo solo."""
    p = []
    for r in righe:
        if r.get("simbolo") == "SPY":
            entrata = _num(r.get("prezzo_eseguito")) or _num(r.get("prezzo_riferimento"))
            if entrata:
                p.append((r["data"], entrata))
    fine = _prezzi(righe).get("SPY")
    if not p or not fine or (len(p) == 1 and fine["prezzo"] == p[0][1]):
        return None
    return {"pct": round((fine["prezzo"] / p[0][1] - 1) * 100, 2), "dal": p[0][0], "al": fine["data"]}


def passato(file: Path = PASSATO, leva: float = E.LEVA, gruppo: tuple = tuple(n for s, (n, _) in NOMI.items() if s not in E.CHIUSE)) -> dict:
    """Per strategia (e per `gruppo`, le strategie aperte insieme, chiave «insieme») i due periodi del passato alla leva del demo, contro lo SPY."""
    if not file.exists():
        return {}
    out: dict = {}
    with file.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if float(r["leva"]) != float(leva):
                continue
            if "+" in r["strategia"] and r["strategia"] != "+".join(map(str, sorted(gruppo))):
                continue                                       # un altro gruppo (per esempio con una strategia poi chiusa)
            k = "insieme" if "+" in r["strategia"] else int(r["strategia"])
            out.setdefault(k, []).append({
                "periodo": r["periodo"], **{c: round(float(r[c]) * 100, 1) for c in ("annuo", "spy_annuo", "discesa", "spy_discesa")},
                "rende_piu": r["rende_piu"] == "True", "discesa_non_peggiore": r["discesa_non_peggiore"] == "True"})
    if len(gruppo) == 1 and gruppo[0] in out:              # resta una strategia sola: il gruppo è lei
        out["insieme"] = out[gruppo[0]]
    return out


def _ferme(righe: list, ultimo: date | None) -> set:
    """Le strategie scritte «ferma» nella colonna pesi delle righe dell'ultimo giro (es. «20=1 ferma|50=0»)."""
    out = set()
    for r in righe:
        if ultimo and r.get("data") == str(ultimo):
            for pezzo in (r.get("pesi") or "").split("|"):
                if pezzo.endswith(" ferma"):
                    out.add(pezzo.split("=")[0])
    return {s for s in E.STRATEGIE if s[:2] in out}


def _ordini(righe: list) -> list:
    out = []
    for r in righe:
        o = (r.get("ordine") or "").split()
        if len(o) != 2 or o[0] not in {"buy", "sell"}:
            continue
        stato = (r.get("stato") or "").strip()
        out.append({
            "data": r.get("data"), "ora_ny": (r.get("ora_ny") or "")[:5] or None, "simbolo": r.get("simbolo"),
            "lato": "compra" if o[0] == "buy" else "vende",
            "quantita": _num(r.get("quantita_eseguita")) or _num(o[1]),
            "prezzo": _num(r.get("prezzo_eseguito")),
            "stato": STATI.get(stato, "non mandato" if stato.startswith("nessun ordine") else (stato or "senza esito")),
        })
    return list(reversed(out))[:ULTIMI_ORDINI]


def tavolino(file: Path = PAPER) -> list:
    """Le linee della 13 nel paper a tavolino, una scheda ciascuna (22/12/2026: anche a leva 2, richiesta del proprietario)."""
    leve = {A.LINEE_13[0]: 1, **{n: int(x) for n, x in A.LEVA_13.items()}}
    return [x for x in (tavolino_13(file, n, l) for n, l in leve.items()) if x]


def tavolino_13(file: Path = PAPER, linea: str = "13-notte", leva: int = 1) -> dict | None:
    """Una linea della 13 nel paper a tavolino (nessun ordine): valore riportato a 10.000 $ e SPY sugli stessi giorni. None se il file o le righe mancano."""
    if not file.exists():
        return None
    p = pd.read_csv(file, dtype={"linea": str})
    r = p[p["linea"] == linea]
    dopo = r[r["tipo"] == "giorno"]
    if dopo.empty:
        return None
    inizio, fine = r["data"].iloc[0], dopo["data"].iloc[-1]
    s = p[(p["linea"] == "SPY") & (p["data"] > inizio) & (p["data"] <= fine)].set_index("data")["rendimento_netto"]
    comuni = [d for d in dopo["data"] if d in s.index]
    if not comuni or comuni != list(dopo["data"])[:len(comuni)]:
        return None                                        # confronto solo sugli stessi giorni
    dopo, s, fine = dopo.iloc[:len(comuni)], s.loc[comuni], comuni[-1]      # lo SPY è indietro: tutti e due fino all'ultimo giorno comune
    v = float(dopo["valore"].iloc[-1]) / float(r["valore"].iloc[0])
    return {"chiave": linea, "numero": 13, "nome": "La notte fra azioni", "leva": leva, "partenza": E.CAPITALE_PARTE, "valore": round(E.CAPITALE_PARTE * v, 2),
            "guadagno": round(E.CAPITALE_PARTE * (v - 1), 2), "guadagno_pct": round((v - 1) * 100, 2),
            "spy_pct": round((float((1 + s).prod()) - 1) * 100, 2), "dal": inizio, "al": fine, "notti": len(dopo)}


def costruisci(cartella: Path = CARTELLA_DEMO2, oggi: date | None = None) -> dict:
    oggi = oggi or datetime.now(A.NY).date()
    stato = E.leggi_stato(cartella / E.F_STATO.name)
    righe = [r for r in E.leggi_giornale(cartella / E.F_GIORNALE.name) if not saltata(r)]
    md = cartella / E.F_STATO_MD.name
    ultimo = _ultimo_giro(stato, righe)
    d0 = giorno_borsa(max(oggi, A.prossimo_giorno(ultimo) if ultimo else _d(E.PARTENZA)))
    prezzi = _prezzi(righe)
    ferme = _ferme(righe, ultimo)
    parti_stato = stato.get("parti") or {}
    pesi = stato.get("pesi") or {}
    primo = not parti_stato
    ieri = passato()

    parti = []
    for s, simbolo in E.STRATEGIE.items():
        n, nome = NOMI[s]
        p = parti_stato.get(s)
        partenza = float(p["capitale_iniziale"]) if p else E.CAPITALE_PARTE
        quote = float(p["quote"]) if p else 0.0
        pr = prezzi.get(simbolo)
        fermi, pf = E.fermi(p) if p else 0.0, prezzi.get(E.PARCHEGGIO)
        valore = None                                      # prima del primo giro la parte non esiste ancora: si mostra solo la partenza
        if p and (quote <= 1e-9 or pr) and (fermi <= 1e-9 or pf):
            valore = E.valore_parte(p, pr["prezzo"] if pr else 0.0, pf["prezzo"] if pf else None)
        parti.append({
            "chiave": s, "numero": n, "nome": nome, "simbolo": simbolo, "partenza": partenza,
            "valore": round(valore, 2) if valore is not None else None,
            "guadagno": round(valore - partenza, 2) if valore is not None else None,
            "guadagno_pct": round((valore / partenza - 1) * 100, 2) if valore is not None and partenza else None,
            "quote": round(quote, 4), "dentro": quote > 1e-9, "voluta_dentro": bool(pesi.get(s)) if pesi else None,
            "prezzo": round(pr["prezzo"], 2) if pr and quote > 1e-9 else None, "prezzo_del": pr["data"] if pr and quote > 1e-9 else None,
            "investito": round(quote * pr["prezzo"], 2) if pr and quote > 1e-9 else None,
            "prestito": round(max(0.0, -float(p["contanti"])), 2) if p else 0.0,
            "fondo": {"simbolo": E.PARCHEGGIO, "quote": round(fermi, 4), "valore": round(fermi * pf["prezzo"], 2)} if fermi > 1e-9 and pf else None,
            "ferma": s in ferme, "passato": ieri.get(n, []), "chiusa": E.CHIUSE.get(s),
            "prossima": prossima_mossa(s, d0, stato.get("decisioni_56") or {}, quote > 1e-9),
        })

    # parti con la stessa identica posizione e lo stesso valore: la pagina lo dice, perché i numeri uguali non sembrino un errore
    for x in parti:
        x["uguale_a"] = [y["numero"] for y in parti if y is not x and x["dentro"] and y["dentro"] and y["simbolo"] == x["simbolo"]
                         and y["quote"] == x["quote"] and y["valore"] == x["valore"]]

    valore_conto = next((_num(r.get("valore_conto")) for r in reversed(righe) if _num(r.get("valore_conto"))), None)
    # il totale: le strategie aperte, più una chiusa finché ha ancora quote (poi i suoi soldi sono fermi e il suo risultato resta nella sua scheda)
    conta = [x for x in parti if x["dentro"] or not x["chiusa"]]
    somma = sum(x["valore"] for x in conta) if all(x["valore"] is not None for x in conta) else None
    # contanti veri del conto (senza i dividendi): quelli mai dati alle parti più quelli delle parti, senza gli interessi finti già tolti
    contanti = None
    if parti_stato and stato.get("capitale_iniziale_conto"):
        contanti = float(stato["capitale_iniziale_conto"]) + sum(
            float(p["contanti"]) + float(p.get("interessi_pagati", 0.0)) - float(p["capitale_iniziale"]) for p in parti_stato.values())
    debito = E.interessi(parti_stato, 1)[1] if parti_stato else 0.0
    return {
        "aggiornato": datetime.now(A.NY).isoformat(timespec="minutes"),
        "primo_giro": primo,
        "messaggio": (f"Primo giro {it_giorno(_d(E.PARTENZA))} alle 15:40 di New York: per ora le parti sono in contanti."
                      if primo else None),
        "ultimo_giro": str(ultimo) if ultimo else None,
        "prossimo_giro": str(d0),
        "conto": {
            "valore": round(valore_conto, 2) if valore_conto else None,
            "parti": round(somma, 2) if somma is not None else None,
            "partenza_parti": sum(x["partenza"] for x in conta), "quante": len(conta),
            "contanti": round(contanti, 2) if contanti is not None else None,
            "spy": spy_stessi_giorni(righe) if parti_stato else None, "passato": ieri.get("insieme", []), "leva": E.LEVA,
            "debito_parti": round(debito, 2), "interessi_al_giorno": round(debito * E.TASSO_PRESTITO / E.GIORNI_TASSO, 2),
        },
        "parti": parti,
        "ordini": _ordini(righe),
        "tavolino": tavolino(),
        "ha_stato_md": md.exists(),
        "fonte": "stock/demo2/stato.json, giornale.csv e STATO_DEMO2.md (scritti dal giro delle 15:40 di New York, stock/demo2/esegui.py)",
    }


def main() -> None:
    dati = costruisci()
    USCITA.write_text(json.dumps(dati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"scritto {USCITA}: primo giro {dati['primo_giro']}, ultimo giro {dati['ultimo_giro']}, {len(dati['ordini'])} ordini")
    for p in dati["parti"]:
        print(f"  {p['numero']}: {p['prossima']['testo']}")
    # la pagina Strategie si rifà nello stesso giro: dal 20 al 22/12/2026 era rimasta ferma alla prova 116 (controllo di qualità del 22/12)
    from stock import strategie_dashboard
    strategie_dashboard.main()


if __name__ == "__main__":
    main()
