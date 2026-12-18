"""Prova 259 (DUECENTOCINQUANTANOVESIMA.md, regole 077c5a9): G1 e G11 che si avvicinano ai pesi di ogni giorno solo in parte (ritmo di adeguamento).
Motore orario della prova 257 (importato, non cambiato): il motore riceve i pesi tenuti al posto dei pesi obiettivo; spese e funding li calcola da solo.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentocinquantanovesima
"""
from __future__ import annotations

import gzip
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as m7

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquantanovesima"
RIS7 = m7.RIS
ID = "duecentocinquantanovesima"
SEME = 259
LAMBDA = {"A": 0.5, "B": 0.33}
PICCOLO = 1e-6          # sotto questo peso (0,0001% del conto) il peso tenuto vale zero
SBILANCIO = 0.10
TETTO_LATO = 1.0        # 150% del conto a 300% = 1,0 al 100% (il motore moltiplica per m = 1,5)


def pesi_parziali(W, lam):
    """Peso tenuto = peso di ieri + lam * (obiettivo di oggi - peso di ieri). Con lam = 1 sono i pesi obiettivo, senza altre operazioni."""
    if lam == 1.0:
        return W.copy()
    out = np.zeros_like(W)
    prev = np.zeros(W.shape[1])
    n_sc, n_tetto = 0, 0
    for k in range(W.shape[0]):
        x = prev + lam * (W[k] - prev)
        x[np.abs(x) < PICCOLO] = 0.0
        L, S = float(x[x > 0].sum()), float(-x[x < 0].sum())
        if L > TETTO_LATO:
            x[x > 0] *= TETTO_LATO / L
            n_tetto += 1
        if S > TETTO_LATO:
            x[x < 0] *= TETTO_LATO / S
            n_tetto += 1
        L, S = float(x[x > 0].sum()), float(-x[x < 0].sum())
        if L + S > 0 and abs(L - S) > SBILANCIO * (L + S):
            if L > S:
                x[x > 0] *= S / L
            else:
                x[x < 0] *= L / S
            n_sc += 1
        out[k] = x
        prev = x
    pesi_parziali.n_scalati, pesi_parziali.n_tetto = n_sc, n_tetto
    return out


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = m7.commit()
    log = lambda x: print(x, flush=True)
    cx = m7.contesto()
    giorni = cx["giorni"]
    nd = len(giorni)
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    Wob = {"G1": cx["W"]["G1"], "G11": cx["W"]["G11"]}
    # sbilancio dei pesi obiettivo (per sapere se il passo del 10% puo' toccare il controllo con lam = 1)
    log(f"[pronto] {time.time() - t0:.0f}s")

    # ---------------- controllo: lam = 1 ridà base_G1 e base_G11 della 257 byte per byte
    ident = {}
    P = {}
    for strat in ("G1", "G11"):
        cx["W"][f"{strat}_L1"] = pesi_parziali(Wob[strat], 1.0)
        Pq = m7.periodi_G(cx, f"{strat}_L1")
        s = m7.simula(Pq, None, True, "giusto")
        mt, rg, wk = m7.metriche(s, giorni, None)
        import io
        b = io.StringIO()
        pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(b, index=False)
        with gzip.open(RIS7 / f"base_{strat}.csv.gz", "rb") as f:
            ident[strat] = bool(f.read() == b.getvalue().encode())
        P[strat] = Pq
    par = {"lam_1_identica_a_base_257": ident}
    prove.registra(ID, "controllo_lam1", {"controllo": "lam = 1 contro base_G1 e base_G11 della 257, byte per byte"}, "giornaliera con candele a 1 ora", nd, par,
                   "identica" if all(ident.values()) else "DIVERSA", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo lam=1] {ident}")
    if not all(ident.values()):
        log("LAM = 1 NON RIDA' LA BASE: mi fermo")
        return 1

    # ---------------- riferimenti e varianti
    ris, rgs, wks, giri, extra = {}, {}, {}, {}, {}
    for strat in ("G1", "G11"):
        for v in ("base", "A", "B"):
            if v == "base":
                Pq = P[strat]
                Wk = Wob[strat]
            else:
                nome = f"{strat}_{v}"
                try:
                    Wk = pesi_parziali(Wob[strat], LAMBDA[v])
                    sc_n, tt_n = getattr(pesi_parziali, "n_scalati", 0), getattr(pesi_parziali, "n_tetto", 0)
                    cx["W"][nome] = Wk
                    Pq = m7.periodi_G(cx, nome)
                except Exception as e:
                    prove.registra(ID, nome, {"strategia": strat, "lambda": LAMBDA[v]}, "giornaliera con candele a 1 ora", 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                    log(f"ERRORE {nome}: {e!r}")
                    continue
            s = m7.simula(Pq, None, True, "giusto")
            mt, rg, wk = m7.metriche(s, giorni, None)
            vault.controlla_serie(pd.Series(rg, index=giorni), "giorni")
            ris[(strat, v)], rgs[(strat, v)], wks[(strat, v)] = mt, rg, wk
            dfo = te.conto(Wk * m7.MM, cx["R"], cx["F"], cx["costo"])
            giri[(strat, v)] = float(dfo["giro"].mean())
            extra[(strat, v)] = {"spese_annue_punti_motore": float(Pq["sp_n"].mean() * 365), "funding_pagato_annuo_punti": float(Pq["fund"].mean() * 365),
                                 "lordo_annuo_punti": float(Pq["lordo"].mean() * 365), "giro_medio_giornaliero": giri[(strat, v)],
                                 "monete_medie_in_lista": float((Wk != 0).sum(axis=1).mean())}
            if v != "base":
                extra[(strat, v)].update({"giorni_con_sbilancio_scalato": int(sc_n), "tetto_lato_scattato": int(tt_n)})
                pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{strat}_{v}.csv.gz", index=False)
            log(f"[{strat} {v}] {time.time() - t0:.0f}s composto {mt['rendimento_composto']:+.2f} sharpe {mt['sharpe_365']:.2f} stop {mt['stop_scatti']}")

    # ---------------- esame e cinque punti
    nuove, cand = {}, {}
    for (strat, v), wk in wks.items():
        if v == "base":
            continue
        n_ = f"259 {strat} {v}"
        nuove[n_] = pd.Series(wk, index=(giorni[0] + 7 * np.arange(len(wk))).astype(np.int64))
        cand[n_] = {**te.numeri_settimana(nuove[n_]), "annuo": float(ris[(strat, v)]["rendimento_composto"]), "per_anno": ris[(strat, v)]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=m7.conv))
    log(f"[esame] {time.time() - t0:.0f}s")
    tabella = []
    for strat in ("G1", "G11"):
        b = ris[(strat, "base")]
        for v in ("A", "B"):
            if (strat, v) not in ris:
                continue
            r = ris[(strat, v)]
            diff = pd.Series(wks[(strat, v)] - wks[(strat, "base")])
            neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
            sdv = diff.std(ddof=1)
            tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
            iv = ex["candidate"][f"259 {strat} {v}"]["in_vigore"]
            p1 = bool(r["sharpe_365"] >= b["sharpe_365"] + 0.10 and r["rendimento_composto"] > b["rendimento_composto"])
            p2 = bool(r["discesa_con_chiusure_orarie"] >= b["discesa_con_chiusure_orarie"] - 1e-12)
            p3 = bool(all(x > 0 for x in r["per_anno_composto"].values()))
            p4 = bool(iv["esito"] == "PROMETTENTE")
            p5 = bool(diff.mean() > 0 and tt >= 2)
            esito = "promettente" if (p1 and p2 and p3 and p4 and p5) else "non promettente"
            corr = float(np.corrcoef(rgs[(strat, v)], rgs[(strat, "base")])[0, 1])
            riga = {"variante": f"{strat}_{v}", "lambda": LAMBDA[v], "p1": p1, "p2": p2, "p3": p3, "p4": p4, "p5": p5, "esito": esito, "sharpe": r["sharpe_365"],
                    "sharpe_base": b["sharpe_365"], "composto": r["rendimento_composto"], "composto_base": b["rendimento_composto"],
                    "discesa": r["discesa_con_chiusure_orarie"], "discesa_base": b["discesa_con_chiusure_orarie"], "per_anno": r["per_anno_composto"],
                    "per_anno_base": b["per_anno_composto"], "esame_probabilita": iv["probabilita"], "esame_t": iv["t"], "esame_esito": iv["esito"],
                    "diff_settimane_media": float(diff.mean()), "diff_settimane_t_efficaci": tt, "correlazione_giorni_con_base": corr,
                    "stop_conto_vero": r["stop_scatti"], "variante_extra": extra[(strat, v)], "base_extra": extra[(strat, "base")]}
            tabella.append(riga)
            prove.registra(ID, f"{strat}_{v}", {"strategia": strat, "lambda": LAMBDA[v], "m": m7.MM, "periodo": "2021-01-04..2024-12-29"},
                           "giornaliera con candele a 1 ora", nd, riga, esito, seme=SEME, commit=cm)
    for strat in ("G1", "G11"):
        prove.registra(ID, f"{strat}_senza_regola", {"strategia": strat, "lambda": 1.0}, "giornaliera con candele a 1 ora", nd,
                       {**ris[(strat, "base")], **extra[(strat, "base")]}, "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)
    (RIS / "tabella.json").write_text(json.dumps({"tabella": tabella, "controlli": par, "riferimenti": {f"{a}": {**ris[(a, 'base')], **extra[(a, 'base')]} for a in ("G1", "G11")}},
                                                 indent=1, default=m7.conv))
    for r in tabella:
        e, b = r["variante_extra"], r["base_extra"]
        log(f"{r['variante']:6s} {r['esito']:16s} sharpe {r['sharpe']:.2f}/{r['sharpe_base']:.2f} comp {r['composto']:+.2f}/{r['composto_base']:+.2f} disc {r['discesa']:.3f}/{r['discesa_base']:.3f} "
            f"punti {int(r['p1'])}{int(r['p2'])}{int(r['p3'])}{int(r['p4'])}{int(r['p5'])} spese {100*e['spese_annue_punti_motore']:.1f}/{100*b['spese_annue_punti_motore']:.1f} giro {e['giro_medio_giornaliero']:.3f}/{b['giro_medio_giornaliero']:.3f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
