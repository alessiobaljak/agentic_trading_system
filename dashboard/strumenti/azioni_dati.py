#!/usr/bin/env python3
"""I numeri giorno per giorno delle azioni per la dashboard (pagine «Strategie» e «Dettagli» dell'area Azioni, 24 dicembre 2026: il proprietario
«stock deve essere speculare a crypto»). Legge soltanto file già salvati dalla sessione delle azioni e scrive due file in `dashboard/app/data/`:

* `azioni_giorni.json`: ogni linea del paper (`stock/paper/paper_60_61.csv`) da 10.000 dollari virtuali, giorno per giorno, con le posizioni, le
  spese e la borsa negli stessi giorni; e le parti del secondo demo ai giri salvati nel repository (`stock/demo2/giornale.csv`);
* `azioni_mesi.json` (solo con `--mesi`: cambia di rado): il passato di ogni linea mese per mese dal 2021, dalle serie giornaliere delle prove
  (`stock/ricerca/prova_NNN/risultati/`). Nessun calcolo nuovo e nessun dato nuovo: sono le stesse serie degli esami, già pubblicate.

Solo libreria standard. Lo lancia da solo GitHub a ogni cambio del paper (`.github/workflows/dashboard_azioni.yml`); a mano:
    python3 dashboard/strumenti/azioni_dati.py [--mesi]
"""
from __future__ import annotations

import csv
import gzip
import json
import sys
from datetime import date
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
STOCK = RADICE / "stock"
R = STOCK / "ricerca"
DATI = RADICE / "dashboard" / "app" / "data"
CAPITALE = 10_000.0
LINEE = ["13-notte", "13-notte-L2", "20-vigilia", "35-IBS-QQQ", "50-VIX9D", "56-incertezza", "60-V1", "60-V5", "61-V1", "61-V2",
         "88-IEF-fine-mese", "96-volatilità", "116-DIX-GEX", "153-SPY-IEF", "176-notte", "224-insieme", "350-notte-paura"]
# le strategie del secondo demo, ognuna con la sua scheda, a leva 2 (il proprietario, 31/12/2026: «una scheda per strategia»)
DEMO2 = ("20-vigilia", "50-VIX9D", "96-volatilita")
DAL = "2021-01-01"          # come le crypto
MESE_A_GIORNI = "2026-12"   # da qui in poi si salvano i giorni, perché il mese si completa con i giorni veri


def chiave(linea: str) -> str:
    """Il nome della linea nella dashboard: senza accenti («96-volatilità» → «96-volatilita»)."""
    return linea.replace("à", "a")


# ------------------------------------------------------------------ il paper giorno per giorno
def posizioni(linea: str, quota: str) -> dict:
    """«SPY=1.0000|TLT=-0.3437» → {"SPY": 1.0, "TLT": -0.3437}; la 60 scrive solo la quota di SPY; la 13 quante lunghe e quante corte."""
    if not quota:
        return {}
    if "=" not in quota:
        return {"SPY": float(quota)}
    return {k: float(v) for k, v in (x.split("=") for x in quota.split("|"))}


def paper(righe: list[dict]) -> dict:
    per_linea: dict[str, list[dict]] = {}
    for r in righe:
        per_linea.setdefault(r["linea"], []).append(r)
    borsa = {n: {r["data"]: float(r["rendimento_netto"]) for r in per_linea.get(n, []) if r["tipo"] == "giorno"} for n in ("SPY", "SPY-apertura", "SPY-insieme")}
    fuori = {}
    for linea in LINEE:
        rr = sorted(per_linea.get(linea, []), key=lambda r: r["data"])
        partenza = next((r for r in rr if r["tipo"] == "partenza"), None)
        giorni = [r for r in rr if r["tipo"] == "giorno"]
        if not partenza:
            continue
        valore, spese, b, cambi, prima = CAPITALE, 0.0, 1.0, [], posizioni(linea, partenza["quota"])
        for r in giorni:
            spese += valore * float(r["costi"] or 0)
            valore = CAPITALE * float(r["valore"]) / 100
            b *= 1 + borsa["SPY-apertura" if linea.startswith("60") else "SPY-insieme" if linea == "224-insieme" else "SPY"].get(r["data"], 0.0)
            ora = posizioni(linea, r["quota"])
            if r is giorni[0] and r["data"] == partenza["data"]:
                continue            # il giorno della partenza si entra alla chiusura: la quota scritta è quella, vuota, del giorno prima
            if ora != prima:
                cambi.append({"giorno": r["data"], "prima": prima, "dopo": ora})
                prima = ora
        fuori[chiave(linea)] = {
            "partenza": partenza["data"], "giorni": {r["data"]: round(CAPITALE * float(r["valore"]) / 100, 2) for r in giorni},
            "posizioni": prima, "spese": round(spese, 2), "borsa": round(b - 1, 6) if giorni else None, "cambi": cambi[-10:],
        }
    spy = per_linea.get("SPY", [])
    return {"linee": fuori, "borsa": {r["data"]: round(CAPITALE * float(r["valore"]) / 100, 2) for r in spy if r["tipo"] == "giorno"}}


# ------------------------------------------------------------------ il secondo demo ai giri salvati nel repository
def demo2(righe: list[dict]) -> dict:
    """Il valore di ogni parte a ogni giro: le quote che aveva, al prezzo del giro (eseguito se c'è, altrimenti di riferimento). Il prestito
    finto è cominciato il 22 dicembre 2026: nei giri salvati qui (21 e 22) non ci sono ancora interessi."""
    quote: dict[str, float] = {}
    contanti: dict[str, float] = {}
    fuori: dict[str, dict[str, float]] = {}
    for r in sorted(righe, key=lambda r: (r["data"], r["simbolo"])):
        if r["simbolo"] == "BOXX" or not (r["prezzo_eseguito"] or r["prezzo_riferimento"]):      # i soldi fermi della 20 (2/1/2027): qui restano fra i contanti
            continue
        prezzo = float(r["prezzo_eseguito"] or r["prezzo_riferimento"])
        for pezzo in r["quote_volute"].split("|"):
            n, q = pezzo.split("=")
            contanti.setdefault(n, CAPITALE)
            quote.setdefault(n, 0.0)
            fuori.setdefault(n, {})[r["data"]] = round(contanti[n] + quote[n] * prezzo, 2)
            contanti[n] -= (float(q) - quote[n]) * prezzo
            quote[n] = float(q)
    return fuori


# ------------------------------------------------------------------ il passato, dalle serie delle prove
def leggi(f: str, colonna: str) -> dict[str, float]:
    p = R / f
    with (gzip.open(p, "rt", encoding="utf-8") if p.suffix == ".gz" else open(p, encoding="utf-8")) as h:
        r = csv.reader(h)
        i = next(r).index(colonna)
        return {x[0][:10]: float(x[i]) for x in r if x[i] != ""}


def unisci(prima: dict[str, float], dopo: dict[str, float]) -> dict[str, float]:
    return {**{g: v for g, v in prima.items() if g < "2025-01-01"}, **{g: v for g, v in dopo.items() if g >= "2025-01-01"}}


def contanti() -> dict[str, float]:
    return unisci(leggi("prova_116/risultati/rendimenti_giornalieri.csv", "contanti"),
                  leggi("prova_116/risultati/chiuso_2025_2026_serie_completa.csv", "contanti"))


def serie_passate() -> dict[str, dict[str, float]]:
    """Per ogni linea il rendimento netto di ogni giorno, nella versione che gira (le colonne sono quelle di prova_118/prova.py e riportato.py,
    e delle tabelle di stock/paper/README.md)."""
    c = contanti()
    ch = "risultati/chiuso_2025_2026_giornaliero.csv"
    s13 = unisci(leggi("prova_013/risultati/serie_1.csv", "netto"), leggi("prova_013/risultati/chiuso_2025_2026_serie.csv", "serie"))
    s88 = leggi(f"prova_088/{ch}", "netto")     # il 2025-2026 della 88 è senza gli interessi dei contanti: si rimettono, come nel paper
    fuori = {
        "13-notte": s13,
        "13-notte-L2": {g: 2 * v for g, v in s13.items()},      # come nel paper: guadagni e costi per 2
        "20-vigilia": leggi("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),
        "35-IBS-QQQ": unisci(leggi("prova_035/risultati/serie_nette.csv.gz", "A IBS|QQQ|soglia=0.1|uscita=t+2"), leggi(f"prova_035/{ch}", "netto")),
        "50-VIX9D": unisci(leggi("prova_050/risultati/serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori"), leggi(f"prova_050/{ch}", "netto")),
        "56-incertezza": unisci(leggi("prova_056/risultati/rendimenti_giornalieri.csv", "4"), leggi(f"prova_056/{ch}", "netto")),
        "88-IEF-fine-mese": unisci(leggi("prova_088/risultati/rendimenti_giornalieri.csv", "V3_sul_conto"), {g: v + c.get(g, 0.0) for g, v in s88.items()}),
        "96-volatilita": unisci(leggi("prova_096/risultati/rendimenti_giornalieri.csv", "V4"), leggi(f"prova_096/{ch}", "netto")),
        "116-DIX-GEX": unisci(leggi("prova_116/risultati/rendimenti_giornalieri.csv", "V5"), leggi(f"prova_116/{ch}", "netto")),
        "153-SPY-IEF": unisci(leggi("prova_153/risultati/rendimenti_giornalieri.csv", "V1_sul_conto"), leggi("prova_153/risultati/chiuso_2025_2026_P.csv", "x")),
        "demo1": unisci(leggi("prova_034/risultati/serie_nette.csv.gz", "B premio|R=10|positivo|lungo_o_fuori"), leggi(f"prova_034/{ch}", "netto")),
    }
    # la notte con il modello: il guadagno di una notte sta sul giorno della chiusura in cui si compra. Dal 2 gennaio 2027 con la commissione di 0,0043 $ per azione per lato
    # e gli interessi su metà conto (la serie di prima era senza commissione: il 2022 segnava +26% invece di +9%); la scrive stock/paper/confronto_spy.py
    fuori["176-notte"] = {**leggi("../paper/passato_176.csv", "rendimento"), "2026-12-11": 0.0}
    fuori["350-notte-paura"] = unisci(leggi("prova_350/serie.csv.gz", "V0"), leggi("prova_350/apertura.csv.gz", "V0"))      # con ogni spesa e gli interessi sui contanti
    for v in ("V1", "V5"):
        fuori[f"60-{v}"] = unisci(leggi("prova_060/risultati/rendimenti_giornalieri.csv", v), leggi(f"prova_060/risultati/chiuso_{v}.csv", "netto"))
    for v, col in (("V1", "V1_252_lunghe_e_corte_r4_insieme"), ("V2", "V2_126_lunghe_e_corte_r4_insieme")):
        fuori[f"61-{v}"] = unisci(leggi("prova_061/risultati/rendimenti_giornalieri.csv", col), leggi(f"prova_061/risultati/chiuso_{v}.csv", "insieme"))
    fuori["224-insieme"] = unisci(leggi("../insieme/risultati_224/serie.csv.gz", "A"), leggi("../insieme/risultati_224/apertura/serie.csv.gz", "A"))
    return fuori


def secondo_demo(s: dict, c: dict, dal: str = DAL, al: str = "9999", parti=("20-vigilia", "50-VIX9D", "88-IEF-fine-mese", "96-volatilita")) -> dict[str, float]:
    """Le parti del secondo demo come le tiene il demo: 10.000 $ ciascuna mai ribilanciate, a leva 2, con il prestito del gruppo al
    6,75% l'anno. Stesso conto di `stock/ricerca/prova_118/demo_cinque_leva2.py` (`come_il_demo`); il controllo contro i suoi numeri pubblicati
    (`singole_leva2.csv`, riga 20+50+88+96 a leva 2) è in tests/test_dashboard_azioni.py."""
    with open(R / "prova_096/risultati/posizioni.csv", encoding="utf-8") as h:
        pos96 = {x[list(x)[0]][:10]: float(x["V4_SPY"] or 0) + float(x["V4_TLT"] or 0) for x in csv.DictReader(h)}
    giorni = sorted(g for g in s["20-vigilia"] if dal <= g <= al)
    valore = {p: 1.0 for p in parti}
    fuori, prec = {}, None
    for g in giorni:
        cc = c.get(g, 0.0)
        passati = 1 if prec is None else (date.fromisoformat(g) - date.fromisoformat(prec)).days
        dati = {}
        for p in parti:
            r = s[p].get(g, 0.0)
            if p.startswith("88"):
                esp, cassa = float(abs(r - cc) > 1e-12), cc
            elif p.startswith("96"):
                esp = pos96.get(g, 0.0) if g < "2025-01-01" else float(abs(r - cc) >= 1e-9)
                cassa = cc * (1 - esp)
            else:
                esp, cassa = float(r != 0), 0.0
            dati[p] = (r, esp, cassa)
        totale = sum(valore.values())
        debito = max(0.0, sum(2 * dati[p][1] * valore[p] for p in parti) - totale)
        dentro = {p: max(0.0, 2 * dati[p][1] - 1) * valore[p] for p in parti}
        interessi, somma = debito * 0.0675 / 360 * passati, sum(dentro.values())
        for p in parti:
            r, _, cassa = dati[p]
            valore[p] = valore[p] * (1 + 2 * (r - cassa) + cassa) - (interessi * dentro[p] / somma if somma else 0.0)
        fuori[g], prec = sum(valore.values()) / totale - 1, g
    return fuori


def mesi(s: dict[str, float]) -> dict:
    giorni = sorted(g for g in s if g >= DAL)
    fattori: dict[str, float] = {}
    for g in giorni:
        if g[:7] < MESE_A_GIORNI:
            fattori[g[:7]] = fattori.get(g[:7], 1.0) * (1 + s[g])
    return {"dal": f"{giorni[0][:7]}-01", "al": giorni[-1], "mesi": {m: round(f - 1, 6) for m, f in fattori.items()},
            "giorni": {g: round(s[g], 6) for g in giorni if g[:7] >= MESE_A_GIORNI}}


# ------------------------------------------------------------------
def scrivi(nome: str, d: dict) -> None:
    (DATI / nome).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> None:
    with open(STOCK / "paper" / "paper_60_61.csv", encoding="utf-8") as h:
        righe = list(csv.DictReader(h))
    for nome in ("paper_176.csv", "paper_350.csv", "paper_insieme.csv"):        # la notte con il modello (notte_t5.py), quella con più somma (notte_350.py) e il conto insieme (insieme.py) hanno un file loro, nella stessa forma
        f = STOCK / "paper" / nome
        if f.exists():
            with open(f, encoding="utf-8") as h:
                righe += list(csv.DictReader(h))
    p = paper(righe)
    with open(STOCK / "demo2" / "giornale.csv", encoding="utf-8") as h:
        d2 = demo2(list(csv.DictReader(h)))
    scrivi("azioni_giorni.json", {"fonte": "stock/paper/paper_60_61.csv e stock/demo2/giornale.csv", **p, "demo2": d2})
    if "--mesi" in sys.argv:
        s = serie_passate()
        scrivi("azioni_mesi.json", {"fonte": "stock/ricerca/prova_NNN/risultati, serie giornaliere delle prove", "strategie": {k: mesi(v) for k, v in s.items()},
                                    "demo2": {k[:2]: mesi(secondo_demo(s, contanti(), parti=(k,))) for k in DEMO2}})


if __name__ == "__main__":
    main()
