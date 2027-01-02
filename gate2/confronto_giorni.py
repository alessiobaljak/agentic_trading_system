"""Il conto paper contro la ricerca, giorno per giorno, per le tre candidate del conto vero: F5, F5 con la tendenza e il tetto al 50%, G1 (backlog P84, `docs/soglie_soldi_veri.md`, secondo semaforo).

La ricerca: stessi pesi del bot rifatti dal pannello (regole di `bot/portafoglio/f5.py` per la tendenza e il tetto), decisione all'apertura del giorno (F5 il lunedì, G1 ogni giorno), posizioni lasciate correre fra una decisione e
l'altra, funding vero, 0,02% su quello che si scambia. Il paper: il valore a fine giornata dei conti a prezzi veri, stampato in `docs/state.md` a ogni giro. I due conti si confrontano dal secondo giorno intero (il primo, il 28 dicembre
2026, i conti sono partiti alle 08:08 UTC).

Uso, dalla radice: `python3 -W ignore -m gate2.confronto_giorni [--dal 2026-12-29] [--leva 3]`. Scrive `gate2/confronto_giorni.md` e `.json`; i giorni del paper già salvati non si perdono quando escono dalla tabella dello stato."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

RADICE = Path(__file__).resolve().parents[1]
STATO = RADICE / "docs" / "state.md"
USCITA = RADICE / "gate2" / "confronto_giorni.json"
NOMI = {"f5": "F5", "f5tb": "F5 con la tendenza e il tetto", "g1": "G1"}
LIMITE = 0.0002


def paper(testo: str, nomi=NOMI) -> dict:
    """{data: {conto: valore}} dalla tabella «Valore a fine giornata» dello stato; l'ultima riga è in corso e si scarta."""
    m = re.search(r"\| giorno \|([^\n]+)\|\n\|[-|]+\|\n((?:\|[^\n]+\n)+)", testo[testo.index("Valore a fine giornata"):])
    conti = [x.strip() for x in m[1].split("|")]
    out = {}
    for r in m[2].strip().split("\n")[:-1]:
        c = [x.strip().replace(",", "") for x in r.strip("|").split("|")]
        out[c[0]] = {n: float(v) for n, v in zip(conti, c[1:]) if n in nomi and re.fullmatch(r"[\d.]+", v)}
    return out


def _pesi_f5(pan: dict, m: int) -> dict:
    """I pesi di F5 (lati al 100%) per la decisione del giorno ``m`` (indice nel pannello), come `research/programma6/paper/aggiorna.py`."""
    from research.programma6 import ottava as ot, sesta as se, terza as te, ventiquattresima as vq
    from research.programma6.paper import aggiorna as ag
    sim, t0 = pan["simboli"], pan["t0"]
    ps = te.pannello_settimane(pan, log=lambda x: None)
    li = ps["lunedi"] - t0
    sig5 = ot.sigma_30(pan, li)
    ct5 = np.where(np.isfinite(sig5), -se.funding_7(pan, li), np.nan)
    F = np.cumsum(pan["funding"], axis=0)
    s7, sig = F[m - 1] - F[m - 8], ot.sigma_30(pan, np.array([m]))[0]
    um = np.zeros((1, len(sim)), bool)
    um[0, [sim.index(x) for x in ag.posizioni_settimana(pan, m, np.zeros(len(sim)), False, universo=True)]] = True
    prima = li < m
    w = vq.pesi_banda(np.vstack([ct5[prima], np.where(np.isfinite(sig), -s7, np.nan)[None]]), np.vstack([ps["U"][prima], um]), np.vstack([sig5[prima], sig[None]]))[-1]
    return {sim[j]: float(w[j]) for j in np.flatnonzero(w)}


def _tendenza_e_tetto(pan: dict, m: int, pesi: dict, lato: float) -> dict:
    from bot.portafoglio import f5
    C, sim = pan["close"], pan["simboli"]
    ch = {s: {d: float(C[d, sim.index(s)]) for d in range(m - 60, m) if np.isfinite(C[d, sim.index(s)])} for s in pesi}
    nuovi = f5.filtro_tendenza(pesi, {s: f5.sigma_30(ch[s], m) for s in pesi}, {s: f5.tendenza_20(ch[s], m) for s in pesi}, "s")[0]
    return f5.tetto_per_moneta(nuovi, 0.5, lato)[0]


def ricerca(dal: str, leva: float = 3.0) -> dict:
    """{conto: {data: rendimento netto}} dal giorno ``dal`` all'ultimo del pannello. ``leva`` 3 = ogni lato 150% del conto."""
    from research.programma6 import seconda as sc
    from research.programma6.paper import aggiorna as ag
    from research.programma7.revisione_g1n import nucleo as n
    pan = sc.pannello()
    ag.applica_stima(pan)
    t0, T, sim, lato = pan["t0"], pan["close"].shape[0], pan["simboli"], leva / 2
    R, F = n.ritorni_tenuta(pan["open"], pan["close"]), pan["funding"]
    g0 = sc.giorno(*map(int, dal.split("-"))) - t0
    lun = g0 - (g0 + t0 + 3) % 7                               # il 1° gennaio 1970 era giovedì

    def vettore(p: dict) -> np.ndarray:
        x = np.zeros(len(sim))
        for s, v in p.items():
            x[sim.index(s)] = lato * v
        return x
    decisioni: dict = {"f5": {}, "f5tb": {}, "g1": {}}
    for m in range(lun, T, 7):
        p = _pesi_f5(pan, m)
        decisioni["f5"][m], decisioni["f5tb"][m] = vettore(p), vettore(_tendenza_e_tetto(pan, m, p, lato))
    idx = np.arange(sc.giorno(2026, 10, 23) - t0, T)           # G1 con la banda: la memoria parte con il paper, il 23 ottobre 2026
    W = n.pesi(pan, idx, n.universo_giorni(pan, idx))[0]
    decisioni["g1"] = {int(k): lato * W[i] for i, k in enumerate(idx) if k >= lun}
    out = {}
    for c, d in decisioni.items():
        x, r = np.zeros(len(sim)), {}
        for g in range(lun, T):
            spese = 0.0
            if g in d:
                spese = float(np.abs(d[g] - x).sum()) * LIMITE if g > lun else 0.0
                x = d[g].copy()
            lordo = float(np.nansum(x * np.nan_to_num(R[g])) - np.nansum(x * np.nan_to_num(F[g])))
            if g >= g0:
                r[sc.data(int(t0 + g))] = lordo - spese
            x = x * (1 + np.nan_to_num(R[g])) / (1 + lordo)
        out[c] = r
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dal", default="2026-12-29")
    p.add_argument("--leva", type=float, default=3.0)
    a = p.parse_args()
    prima = json.loads(USCITA.read_text(encoding="utf-8")) if USCITA.exists() else {"paper": {}}
    valori = prima["paper"] | paper(STATO.read_text(encoding="utf-8"))
    ric, date = ricerca(a.dal, a.leva), sorted(valori)
    righe, fine = [], {}
    for c, nome in NOMI.items():
        gp, gr, diff = 1.0, 1.0, []
        for ieri, g in zip(date, date[1:]):
            if g < a.dal or g not in ric[c] or c not in valori[g] or c not in valori[ieri]:
                continue
            rp = valori[g][c] / valori[ieri][c] - 1
            gp, gr = gp * (1 + rp), gr * (1 + ric[c][g])
            diff.append(rp - ric[c][g])
            righe.append(f"| {g} | {nome} | {rp:+.2%} | {ric[c][g]:+.2%} | {rp - ric[c][g]:+.2%} |")
        fine[c] = {"giorni": len(diff), "paper": gp - 1, "ricerca": gr - 1, "differenza": gp / gr - 1, "entro_mezzo_punto": sum(abs(x) <= 0.005 for x in diff)}
    testa = ["# Conto paper contro ricerca, giorno per giorno", "", f"Da `gate2/confronto_giorni.py`, leva {a.leva:.0%}, dal {a.dal}. Il semaforo (`docs/soglie_soldi_veri.md`) si legge solo a 28 giorni interi: prima sono numeri in corso.", "",
             "| Conto | Giorni | Paper | Ricerca | Differenza | Giorni entro mezzo punto |", "|---|---|---|---|---|---|"]
    testa += [f"| {NOMI[c]} | {x['giorni']} | {x['paper']:+.2%} | {x['ricerca']:+.2%} | {x['differenza']:+.2%} | {x['entro_mezzo_punto']} su {x['giorni']} |" for c, x in fine.items()]
    USCITA.write_text(json.dumps({"paper": valori, "ricerca": ric, "leva": a.leva, "fine": fine}, indent=0, ensure_ascii=False) + "\n", encoding="utf-8")
    USCITA.with_suffix(".md").write_text("\n".join([*testa, "", "| Giorno | Conto | Paper | Ricerca | Differenza |", "|---|---|---|---|---|", *sorted(righe)]) + "\n", encoding="utf-8")
    print("\n".join(testa[4:] + sorted(righe)))


if __name__ == "__main__":
    main()
