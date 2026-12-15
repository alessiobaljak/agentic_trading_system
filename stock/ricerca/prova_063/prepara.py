"""Prova 63, passo 1 (nessun rendimento): per ogni anno di decisione (1° maggio 2016-2024) e ogni simbolo con CIK calcola dai fatti depositati
entro il 30 aprile: rapporti di copertura (3 e 2 anni), flusso di cassa operativo, eta', azioni di copertina.
Scrive risultati/fondamentali.csv.gz e l'elenco dei simboli per cui servono i prezzi non aggiustati (non nel file p20)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca.prova_063 import motore63 as m  # noqa: E402

DATI = RADICE / "stock/ricerca/dati"
RIS = RADICE / "stock/ricerca/prova_063/risultati"
ANNI = list(range(2016, 2025))


def main() -> None:
    sc = json.loads((DATI / "p63_sec/simboli_cik.json").read_text())
    per_cik: dict[int, list] = {}
    for s, c in sc.items():
        per_cik.setdefault(c, []).append(s)
    righe, mancanti = [], []
    for k, (c, simboli) in enumerate(sorted(per_cik.items())):
        f = DATI / f"p63_sec/fatti_{c:010d}.json.gz"
        if not f.exists():
            mancanti.append(c)
            continue
        d = m.carica_fatti(f)
        if d.get("404"):
            continue
        for a in ANNI:
            D = pd.Timestamp(a, 4, 30)
            c3 = m.copertura(d["annuali"], D, 3)
            c2 = m.copertura(d["annuali"], D, 2)
            if c2 is None:
                continue
            eta = m.eta_anni(d["eta"], D)
            az = m.azioni_copertina(d["azioni"], D)
            ocf = m.cassa_ultimo_anno(d["annuali"], D, c2[1][0])
            for s in simboli:
                righe.append({"anno": a, "simbolo": s, "cik": c, "c1": c2[0][0], "c2": c2[0][1], "c3": c3[0][2] if c3 else None,
                              "fine_ultimo": c2[1][0].date(), "ocf": ocf, "eta": eta, "azioni": az})
    t = pd.DataFrame(righe)
    t.to_csv(RIS / "fondamentali.csv.gz", index=False)
    print("righe", len(t), "CIK senza file", len(mancanti))
    z = t[(t["c1"] < 1.5) & (t["c2"] < 1.5) & (t["c3"] < 1.5)]
    h = t[(t["c1"] > 5) & (t["c2"] > 5) & (t["c3"] > 5)]
    z2 = t[(t["c1"] < 1) & (t["c2"] < 1)]
    print("per anno: zombie <1.5 (3 anni)", z.groupby("anno").size().to_dict())
    print("per anno: zombie <1 (2 anni)", z2.groupby("anno").size().to_dict())
    print("per anno: sani >5", h.groupby("anno").size().to_dict())
    p20 = set(pd.read_csv(DATI / "p20_raw_universo.csv.gz", usecols=["simbolo"], dtype={"simbolo": str}, keep_default_na=False)["simbolo"])
    serve = sorted((set(z["simbolo"]) | set(z2["simbolo"]) | set(h["simbolo"])) - p20)
    pd.DataFrame({"simbolo": serve}).to_csv(RIS / "simboli_raw_da_scaricare.csv", index=False)
    print("simboli candidati", len(set(z["simbolo"]) | set(z2["simbolo"]) | set(h["simbolo"])), "da scaricare non aggiustati", len(serve))


if __name__ == "__main__":
    main()
