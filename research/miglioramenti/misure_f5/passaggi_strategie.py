"""Tutte le strategie in corso con lo stesso metro: 2021-2024 (sviluppo) e 2025-2026 (periodo chiuso), al 300% (il proprietario, 23 dicembre 2026: «voglio solo
assicurarmi che tutte abbiano seguito il passaggio di dati 2021 2024 altri anni chiusi, poi apertura 2025 e 2026 e poi paper e che questi risultati siano
comparabili»). Le serie sono quelle di `mesi_dashboard.py` (già calcolate e già aperte); il metro del periodo chiuso è la regola di base di research/VAULT.md, punto 3:
netto positivo, Sharpe almeno metà di quello del 2021-2024, discesa non oltre 1,5 volte. Solo da mostrare: per G1, G1 neutra, G11, F5 ed eventi il 2025-2026 era
già visto quando sono state scelte. Uso: python3 -m research.miglioramenti.misure_f5.passaggi_strategie"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.miglioramenti.misure_f5 import mesi_dashboard as m

NOMI = {"paper_g1": "G1", "paper_g1n": "G1 neutra", "paper_g11": "G11", "paper_f5": "F5", "paper_eventi": "Eventi", "paper_g1t": "G1 tendenza",
        "paper_g1tm": "G1 tendenza a metà", "paper_f5t": "F5 tendenza", "paper_f5tc": "F5 tetto 30%", "paper_f5tb": "F5 tetto 50%"}
VISTO = {"paper_g1", "paper_g1n", "paper_g11", "paper_f5", "paper_eventi"}          # scelte quando il 2025-2026 si vedeva già (prove 24, 26, 32, 57, 69, 88)
TAGLIO, FINE = 20089, 20800                                                       # 1° gennaio 2025, 13 dicembre 2026


def misura(r: pd.Series) -> dict:
    c = np.concatenate([[1.0], (1 + r).cumprod()])
    return {"totale": float(c[-1] - 1), "annuo": float(c[-1] ** (365 / len(r)) - 1), "sharpe": float(r.mean() / r.std() * np.sqrt(365)),
            "discesa": float((c / np.maximum.accumulate(c) - 1).min())}


def main():
    serie = {k: pd.concat([m.leggi(a), m.leggi(b)]) for k, (a, b) in m.SERIE.items()}
    serie["paper_g1n"], serie["paper_eventi"] = m.g1_neutra(), m.eventi()
    out = {}
    for k, nome in NOMI.items():
        r = serie[k]
        a, b = misura(r[r.index < TAGLIO]), misura(r[(r.index >= TAGLIO) & (r.index <= FINE)])
        regge = b["totale"] > 0 and b["sharpe"] >= a["sharpe"] / 2 and b["discesa"] >= 1.5 * a["discesa"]
        out[nome] = {"2021-2024": a, "2025-2026": b, "regge_nel_periodo_chiuso": bool(regge), "periodo_chiuso_mai_visto_prima": k not in VISTO}
        print(f"{nome:20s} 21-24 {100 * a['annuo']:+5.0f}%/anno Sh {a['sharpe']:.2f} dd {100 * a['discesa']:.0f}% | 25-26 {100 * b['annuo']:+5.0f}%/anno Sh {b['sharpe']:.2f} "
              f"dd {100 * b['discesa']:.0f}% | regge {regge} | mai visto {k not in VISTO}")
    (Path(__file__).resolve().parent / "passaggi_strategie.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
