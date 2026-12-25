"""Pubblica il paper del programma 6 sulla dashboard (20 ott 2026).

Il paper delle candidate del programma 6 (`research/programma6/paper/`) si calcola fuori dalla macchina, ogni mattina,
dai dati pubblici di Binance, e finisce nel repository (`paper.json`). Questo script lo riduce a quello che il pannello
mostra e lo scrive in `dashboard/app/data/paper6.json`, che la dashboard legge da se'. Lo lancia GitHub Actions
(`.github/workflows/snapshot.yml`). Fino al 25 dicembre 2026 lo scriveva su Firebase: da allora i lavori di GitHub
possono solo leggere Firebase (decisione del proprietario del 13 dicembre). Non tocca il bot, le posizioni, i trade o
il saldo del paper del bot, e non usa nessuna chiave.

Uso: python -m scripts.pubblica_paper6 [percorso di paper.json]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
FONTE = RADICE / "research" / "programma6" / "paper" / "paper.json"
USCITA = RADICE / "dashboard" / "app" / "data" / "paper6.json"

DESCRIZIONI = {
    "F3": "funding fra monete, pesi secondo la volatilità",
    "K1": "denaro che entra, leva che costa poco",
    "M1": "modello che unisce tutti gli indicatori (alberi)",
    "F2": "funding fra monete, pesi uguali",
    "C1": "28 indicatori combinati (CTREND)",
    "A1": "tendenza pubblicata (9 canali di Donchian)",
    "F3 + M1 a rischio uguale": "le due più forti insieme",
    "F5": "funding fra monete con la banda: la più solida sul passato",
    "K2": "K1 con la banda (costruzione)",
    "M6": "il modello con la media di cinque semi",
    "M7": "M6 con la banda",
    "F5 + M7 a rischio uguale (informazione)": "funding con la banda e modello con la banda insieme",
    "F5 + M7 + K2 a rischio uguale (informazione)": "le tre con la banda insieme",
    "M7 + M8 a rischio uguale (informazione)": "i due modelli insieme",
}

#: le strategie in parole semplici, per la scheda «Strategie nuove» (stato al 21 ottobre 2026, fonte research/REGISTRO.md)
STRATEGIE = [
    {"nome": "Funding con la banda (F5)", "stato": "la più solida, quella da usare; non passa il voto corretto (0,81 su 0,95)",
     "monete": "le 100 più scambiate dei futures di Binance (circa 25 long e 25 short alla volta)",
     "regola": "long dove il funding è basso, short dove è alto; si entra nel 20% e si esce sotto il 40%; ogni lunedì",
     "passato": "dal 2021 Sharpe 1,93, +57% l'anno, ogni anno positiva; a costi tripli Sharpe 1,60"},
    {"nome": "Monete appena quotate, short con uscita (N3)",
     "stato": "valida per operazione, ma da tenere rende poco (Sharpe 0,62 come portafoglio, discesa −47%)",
     "monete": "ogni moneta nuova dei futures di Binance (circa 100-240 l'anno)",
     "regola": "short a 7 giorni dalla quotazione contro il Bitcoin; esce se la moneta sale del 30%, se no dopo 30 giorni",
     "passato": "Binance dal 2021: +4,3% a operazione su 613 (p 0,0017); come portafoglio Sharpe 0,62, 2026 −12,5%"},
    {"nome": "Funding al tetto (E4)", "stato": "promettente, non confermata",
     "monete": "le monete dove Binance accorcia l'intervallo del funding con funding positivo (circa 20 l'anno)",
     "regola": "short la moneta contro il Bitcoin per 7 giorni",
     "passato": "Binance dal 2023: +11,7% a operazione su 62 (p 0,0047); su Gate.io non confermata"},
]


def documento(paper: dict, adesso: float | None = None) -> dict:
    """Il documento per la dashboard: le candidate (periodi, rendimento, Sharpe, l'ultima settimana o l'ultimo giorno)
    le posizioni di adesso (F5, F3, K1, M1), le strategie in parole semplici e gli eventi di N3 e E4."""
    candidate = []
    for nome, c in (paper.get("candidate") or {}).items():
        serie = c.get("settimane") or c.get("giorni") or {}
        ultima = sorted(serie.items())[-1] if serie else None
        candidate.append({
            "nome": nome,
            "descrizione": DESCRIZIONI.get(nome, ""),
            "periodi": int(c.get("periodi") or 0),
            "unita": "giorni" if "giorni" in c else "settimane",
            "totale": c.get("totale"),
            "sharpe": c.get("sharpe"),
            "ultimo": {"data": ultima[0], "netto": ultima[1]} if ultima else None,
        })
    posizioni = {}
    for nome in ("F5", "F3", "K1", "M1"):
        a = (paper.get("adesso") or {}).get(nome) or {}
        posizioni[nome] = {"lunedi": a.get("lunedi"),
                           "long": [{"moneta": k, "peso": v} for k, v in sorted((a.get("long") or {}).items(), key=lambda x: -x[1])],
                           "short": [{"moneta": k, "peso": v} for k, v in sorted((a.get("short") or {}).items(), key=lambda x: x[1])]}
    return {
        "meta": {"versione_schema": 1, "generato_at": float(adesso if adesso is not None else time.time()),
                 "fonte": "research/programma6/paper/paper.json"},
        "dati_fino_al": paper.get("dati_fino_al"),
        "funding_stimato_dal": paper.get("funding_stimato_dal"),
        "inizio_misura": {"giorni": "2026-10-20", "settimane": "2026-10-26"},
        "verdetto": "nessuna attesa fissa (decisione del proprietario del 1° novembre 2026): i numeri sono informazione ogni settimana",
        "candidate": candidate,
        "posizioni": posizioni,
        "nuove_nell_universo": paper.get("nuove_nell_universo") or [],
        "strategie": STRATEGIE,
        "eventi_n3": [{k: x.get(k) for k in ("mercato", "simbolo", "ingresso", "stato", "r", "fermata")}
                      for x in (paper.get("eventi_N3") or [])],
        "eventi_e4": [{"simbolo": x.get("simbolo"), "data": x.get("data"), "r7": x.get("r7")}
                      for x in (paper.get("eventi_E4") or [])],
        "settimana_in_corso": paper.get("settimana_in_corso") or {},
        "passato": {k: [{"mese": m, "valore": v} for m, v in serie] for k, serie in (paper.get("passato") or {}).items()},
    }


def scrivi(doc: dict, uscita: Path = USCITA) -> bool:
    """Scrive il documento solo se i numeri sono cambiati (l'ora da sola non conta): vero se ha scritto."""
    def senza_ora(d: dict) -> dict:
        return {**d, "meta": {k: v for k, v in (d.get("meta") or {}).items() if k != "generato_at"}}
    nuovo = json.loads(json.dumps(doc, ensure_ascii=False))
    try:
        if senza_ora(json.loads(uscita.read_text(encoding="utf-8"))) == senza_ora(nuovo):
            return False
    except (OSError, ValueError, AttributeError):
        pass
    uscita.write_text(json.dumps(nuovo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return True


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    fonte = Path(argv[0]) if argv else FONTE
    if not fonte.exists():
        print(f"[paper6] {fonte} non c'e': niente da pubblicare")
        return 0
    doc = documento(json.loads(fonte.read_text(encoding="utf-8")))
    scritto = scrivi(doc)
    print(f"[paper6] {'scritto' if scritto else 'gia uguale'}: dati fino al {doc['dati_fino_al']}, {len(doc['candidate'])} candidate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
