"""Parità fra il bot e la ricerca per F5 con la tendenza e il tetto al 50% per moneta (la candidata del 4 gennaio; prove 278 e 282 B).

Per ogni lunedì del 2021-2024 (208): si parte dai pesi di F5 della ricerca e dalle chiusure del pannello, si passano alle funzioni VERE del bot
(`bot/portafoglio/f5.py`: `sigma_30`, `tendenza_20`, `filtro_tendenza`, `tetto_per_moneta`, nell'ordine di `PaperF5TB.pesi_del_lunedi`) e si
confrontano i pesi con quelli della ricerca (`pesi_sm` della 275 e `tetto` della 282). Nessun rendimento: non è una prova, solo un confronto del codice.
Solo il periodo di sviluppo (vault). Lancio: `python3 -m research.miglioramenti.misure_f5.parita_f5tb` (circa un minuto); scrive parita_f5tb.json."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

QUI = Path(__file__).resolve().parent


def main() -> int:
    from bot.portafoglio import f5
    from research.programma6 import ottava as ot, sesta as se
    from research.programma7 import duecentosettantacinquesima as d275, duecentosettantottesima as d278, duecentottantaduesima as d282
    t0 = time.time()
    cx = d275.contesto()
    pan, ps, W5 = cx["pan"], cx["ps"], cx["W5"]
    nomi, C, lun = list(pan["simboli"]), np.asarray(pan["close"], float), ps["lunedi"] - pan["t0"]
    WT = d275.pesi_sm(W5, ot.sigma_30(pan, lun), d278.tendenze278(pan, lun)["T1"], "s")[0]
    WB, _ = d282.tetto(WT, f5.PaperF5TB.TETTO)
    assert f5.PaperF5TB.TETTO == 0.50 and f5.PaperF5TB.ESPOSIZIONE == d282.MM == 1.5 and f5.PaperF5TB.MODO_TENDENZA == "s"
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    scarto_t, scarto_b, diverse, somma, al_tetto, applicato = [], [], 0, [], 0, 0
    for r in righe:
        m, i = int(ps["lunedi"][r]), int(lun[r])
        pesi = {nomi[j]: float(W5[r, j]) for j in np.flatnonzero(W5[r])}
        chiusure = {s: {pan["t0"] + k: float(C[k, nomi.index(s)]) for k in range(max(0, i - 60), i + 1)
                        if np.isfinite(C[k, nomi.index(s)])} for s in pesi}      # fino al giorno m compreso: il bot non deve usarlo
        sigma = {s: f5.sigma_30(chiusure[s], m) for s in pesi}
        tend = {s: f5.tendenza_20(chiusure[s], m) for s in pesi}
        con_t, info = f5.filtro_tendenza(pesi, sigma, tend, "s")
        con_b, _ = f5.tetto_per_moneta(con_t, f5.PaperF5TB.TETTO, f5.PaperF5TB.ESPOSIZIONE)
        for bot, ric, dove in ((con_t, WT[r], scarto_t), (con_b, WB[r], scarto_b)):
            v = np.zeros(len(nomi))
            for s, w in bot.items():
                v[nomi.index(s)] = w
            dove.append(float(np.abs(v - ric).max()))
            diverse += int(((v != 0) != (ric != 0)).sum())
        applicato += any(x["applicato"] for x in info.values())
        x = np.abs(np.array(list(con_b.values()))) * 1.5
        somma.append(float(x.sum()))
        al_tetto += int((x > 0.5 - 1e-9).any())
    out = {"lunedi": len(righe), "scarto_massimo_tendenza": max(scarto_t), "scarto_massimo_tetto": max(scarto_b), "monete_diverse": diverse,
           "lunedi_con_il_filtro_applicato": int(applicato), "lunedi_con_una_moneta_al_tetto": al_tetto, "somma_dei_pesi_massima": max(somma),
           "somma_dei_pesi_minima": min(somma), "passa": bool(max(scarto_t + scarto_b) < 1e-9 and diverse == 0)}
    (QUI / "parita_f5tb.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=1, ensure_ascii=False), f"\n{time.time() - t0:.0f} secondi")
    return 0 if out["passa"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
