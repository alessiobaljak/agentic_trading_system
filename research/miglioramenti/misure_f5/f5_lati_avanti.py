"""Misura in avanti, a tavolino: F5, F5 con la tendenza su un lato solo (prova 302) e F5 con la tendenza sui due lati, sulle stesse settimane.

Il proprietario, 25 dicembre 2026: «preferisco avere più dati da confrontare». La prova 302 (revisione PASS tecnico del 26 dicembre) dice che il filtro della tendenza solo sul lato
comprato è meglio di F5 e pari al filtro sui due lati: qui si guarda che cosa fanno da oggi, senza toccare il bot. Contano le settimane dal **28 dicembre 2026**; quella del 21, già vista, si
scrive accanto come informazione. Pesi: F5 della ricerca del lunedì (`paper.json`, salvati in `f5_lati_pesi.json` la prima volta che si vedono), funzioni del bot per filtro e tetto, 300%,
prezzi e funding di Binance dal pannello, spese medie delle prove. Senza stop di conto, come il paper. Nessun verdetto a tempo: numeri per il lunedì.
Uso: python3 -m research.miglioramenti.misure_f5.f5_lati_avanti"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np

QUI = Path(__file__).resolve().parent
PAPER = QUI.parents[1] / "programma6" / "paper" / "paper.json"
PESI, USCITA = QUI / "f5_lati_pesi.json", QUI / "f5_lati_avanti.md"
INFO, CONTA = date(2026, 12, 21), date(2026, 12, 28)
SPESE_ANNO = {"F5": 0.049, "comprate": 0.063, "due lati": 0.073}      # RISULTATI_TRECENTODUESIMA.md, frazione del conto l'anno al 300%
NOMI = {"F5": "F5", "comprate": "tendenza solo sulle comprate", "due lati": "tendenza sui due lati (tetto 50%)"}


def salva_pesi(paper: dict, prima: dict) -> dict:
    f = (paper.get("adesso") or {}).get("F5") or {}
    lun = f.get("lunedi")
    if lun and date.fromisoformat(lun) >= INFO and lun not in prima:
        prima = {**prima, lun: {s: float(v) for lato in ("long", "short") for s, v in (f.get(lato) or {}).items()}}
    return prima


def pesi_delle_tre(base: dict, sigma: dict, tendenza: dict) -> dict:
    """I pesi al 300% delle tre strategie: ogni lato somma 1,5. Il filtro su un lato solo prende dal calcolo sui due lati solo quel lato (prova 302)."""
    from bot.portafoglio import f5
    w = {}
    for segno in (1, -1):
        tot = sum(abs(v) for v in base.values() if v * segno > 0)
        w.update({s: v / tot for s, v in base.items() if v * segno > 0})
    due, _ = f5.filtro_tendenza(w, sigma, tendenza, "s")
    solo = {**{s: v for s, v in due.items() if v > 0}, **{s: v for s, v in w.items() if v < 0}}
    tetto = lambda x: f5.tetto_per_moneta(x, f5.PaperF5TB.TETTO, f5.PaperF5TB.ESPOSIZIONE)[0]  # noqa: E731
    return {n: {s: 1.5 * v for s, v in x.items() if v} for n, x in (("F5", w), ("comprate", tetto(solo)), ("due lati", tetto(due)))}


def main() -> int:
    from bot.portafoglio import f5
    from research.programma6 import seconda as sc
    from research.programma6.paper import aggiorna as ag
    from research.programma7.revisione_g1n import nucleo as n
    pesi = json.loads(PESI.read_text()) if PESI.exists() else {}
    nuovi = salva_pesi(json.loads(PAPER.read_text()), pesi)
    if nuovi != pesi:
        PESI.write_text(json.dumps(nuovi, ensure_ascii=False, indent=1) + "\n")
    pan = sc.pannello()
    ag.applica_stima(pan)
    t0, sim, C = pan["t0"], pan["simboli"], np.asarray(pan["close"], float)
    R, F = np.nan_to_num(n.ritorni_tenuta(pan["open"], pan["close"])), np.nan_to_num(pan["funding"])
    btc = sim.index("BTCUSDT")
    righe, conta = [], {k: 1.0 for k in NOMI}
    settimane = 0
    for lun, base in sorted(nuovi.items()):
        d = date.fromisoformat(lun)
        m = int(sc.giorno(d.year, d.month, d.day))
        ch = {s: {t0 + k: float(C[k, sim.index(s)]) for k in range(m - t0 - 60, m - t0) if np.isfinite(C[k, sim.index(s)])} for s in base if s in sim}
        base = {s: v for s, v in base.items() if s in ch}
        tre = pesi_delle_tre(base, {s: f5.sigma_30(ch[s], m) for s in base}, {s: f5.tendenza_20(ch[s], m) for s in base})
        giorni = [g for g in range(m - t0, m - t0 + 7) if g < C.shape[0]]
        if not giorni:
            continue
        out = {}
        for nome, w in tre.items():
            x, cap, lati = np.zeros(len(sim)), 1.0 - SPESE_ANNO[nome] / 52, {1: 0.0, -1: 0.0}
            for s, v in w.items():
                x[sim.index(s)] = v
            for g in giorni:
                u = x * (R[g] - F[g])
                for segno in lati:
                    lati[segno] += cap * float(u[x * segno > 0].sum())
                r = float(u.sum())
                x, cap = x * (1 + R[g]) / (1 + r), cap * (1 + r)
            out[nome] = (cap - 1, lati[1], lati[-1])
        finita = len(giorni) == 7
        fase = "conta" if d >= CONTA and finita else ("in corso" if d >= CONTA else "solo informazione")
        if fase == "conta":
            settimane += 1
            for k in conta:
                conta[k] *= 1 + out[k][0]
        b = float(np.prod(1 + R[giorni, btc]) - 1)
        righe.append(f"| {lun} | {fase}, {len(giorni)} giorni | {b:+.1%} | " + " | ".join(f"{out[k][0]:+.2%} ({out[k][1]:+.1%} / {out[k][2]:+.1%})" for k in NOMI) + " |")
    L = ["# F5 e il filtro della tendenza su un lato o su due: misura in avanti (prova 302)", "",
         "Contano le settimane finite dal 28 dicembre 2026. Fra parentesi il guadagno delle comprate e quello delle vendute. Script `f5_lati_avanti.py`; senza stop di conto.", "",
         "| lunedì | settimana | Bitcoin | " + " | ".join(NOMI.values()) + " |", "|---|---|---|---|---|---|", *righe, "",
         f"Dal 28 dicembre, {settimane} settimane finite: " + ", ".join(f"{NOMI[k]} {conta[k] - 1:+.2%}" for k in NOMI) + ".",
         "Quanto dicono: poche settimane non separano le tre (revisione della 302: fra uno e due lati servirebbero migliaia di settimane)."]
    USCITA.write_text("\n".join(L) + "\n")
    print("\n".join(L[4:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
