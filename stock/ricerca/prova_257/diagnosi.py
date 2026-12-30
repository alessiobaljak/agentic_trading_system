"""Prova 257: quanto pesa il controllo fallito. NON e' una variante e non calcola rendimenti: conta quante società col segnale scritto avrebbero autonomia di 12 mesi o piu'
aggiungendo le voci degli investimenti a breve nate con le regole contabili del 2018 (e le fondazioni di credito, sic mancante, tolte perche' fondi chiusi).
Uso: python3 -m stock.ricerca.prova_257.diagnosi  -> diagnosi.csv e una riga a schermo."""
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_257 import scarica_cassa as C

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_257")
P = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p257")
EXTRA = ["AvailableForSaleSecuritiesDebtSecuritiesCurrent", "DebtSecuritiesCurrent", "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent",
         "MarketableSecurities", "AvailableForSaleSecuritiesDebtSecurities", "HeldToMaturitySecuritiesCurrent", "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLossCurrent"]
STRETTE = EXTRA[:3]


def main():
    C.D = P / "sec_extra"
    C.VOCI = set(EXTRA)
    C.D.mkdir(exist_ok=True)
    for t in [f"{y}q{q}" for y in range(2015, 2025) for q in (1, 2, 3, 4)]:
        if C.uno(t):
            print(t, flush=True)
    n = pd.concat([pd.read_parquet(f) for f in sorted(C.D.glob("*.parquet"))], ignore_index=True)
    n = n[(n.ddate == n.period) & (n.qtrs == 0) & (n.uom == "USD")]
    U = pd.read_parquet(QUI / "universo.parquet")
    U = U[pd.to_numeric(U.sic, errors="coerce").notna()].copy()

    def primo(tags):
        out = None
        for t in tags:
            x = n[n.tag == t].drop_duplicates("adsh").set_index("adsh").value.reindex(U.adsh)
            out = x if out is None else out.fillna(x)
        return out.to_numpy()

    righe = []
    for nome, tags in (("scritte", []), ("piu_le_tre_voci_nuove", STRETTE), ("piu_tutte_le_voci_viste", EXTRA)):
        inv = U.inv.to_numpy(float)
        if tags:
            x = primo(tags)
            inv = np.where((inv == 0) & np.isfinite(x), x, inv)
        ok = U.cassa.notna().to_numpy() & (U.flusso < 0).to_numpy()
        mesi = np.where(ok, (U.cassa.to_numpy() + inv) / np.where(ok, -U.flusso.to_numpy(), 1) * 12, np.nan)
        s = U.assign(m=mesi)
        v1 = s[s.m < 12].sort_values(["g", "m", "cik"]).groupby("g").head(25)
        tutte = s[s.m < 12].groupby("g").size()
        base = U[U.mesi < 12].sort_values(["g", "mesi", "cik"]).groupby("g").head(25)
        chiavi = set(zip(v1.g, v1.cik))
        righe.append({"voci": nome, "mediana_societa_col_segnale": float(tutte.median()), "minimo_mese": int(tutte.min()), "casi_nel_paniere_V1": len(v1),
                      "quota_del_paniere_scritto_che_resta": round(float(np.mean([k in chiavi for k in zip(base.g, base.cik)])), 3),
                      "quota_del_paniere_scritto_sopra_12_mesi": round(float((s.m.reindex(base.index) >= 12).mean()), 3)})
    r = pd.DataFrame(righe)
    r.to_csv(QUI / "diagnosi.csv", index=False)
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
