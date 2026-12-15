"""Prova 63: controllo dei dati PRIMA di ogni rendimento. Scrive risultati/controllo_dati.md (conteggi per anno, usciti dalla borsa, ordini possibili)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca.prova_063 import motore63 as m, prova as p  # noqa: E402


def main() -> None:
    D = p.Dati()
    L = ["# Prova 63: controllo dei dati (prima di ogni rendimento)", ""]
    prezzi = set(D.simboli) - {"__SPY__"}
    tit = pd.read_csv(p.dc.DATI / "titoli_alpaca.csv", dtype={"simbolo": str}, keep_default_na=False)
    inatt = set(tit[tit["stato"] == "inactive"]["simbolo"])
    senza_cik = set(pd.read_csv(p.RIS / "senza_cik.csv", dtype=str, keep_default_na=False)["simbolo"])
    L += [f"* Titoli dell'elenco di Alpaca: {len(tit)} (attivi {len(tit) - len(inatt)}, usciti {len(inatt)}).",
          f"* Titoli con prezzi giornalieri nei file (500 + nuove): {len(prezzi)}; usciti con prezzi: {len(inatt & prezzi)}; usciti senza prezzi: {len(inatt - prezzi)}.",
          f"* Titoli con prezzi senza CIK nell'elenco della SEC di oggi: {len(senza_cik)}; fra questi usciti dalla borsa: {len(senza_cik & inatt)} su {len(inatt & prezzi)} usciti con prezzi.",
          f"* Usciti con prezzi E con CIK (cioe' che possono avere bilanci): {len((inatt & prezzi) - senza_cik)}.", ""]
    L += ["Per anno (decisione 1° maggio): righe con bilanci utilizzabili, poi zombie per definizione dopo i filtri (eta' 10 anni, capitalizzazione 100 milioni-10 miliardi, prezzo >= 2, 1 milione di dollari al giorno, entrata possibile al primo giorno, una sola classe per societa'):", "",
          "| anno | righe con bilanci | senza prezzo non aggiustato | z1 (variante 1,2,3) | z4 (variante 4) | z5 (variante 5) | z6 (variante 6) | sani (>5) | z1 usciti dalla borsa | z1 non vendibili oggi |", "|---|---|---|---|---|---|---|---|---|---|"]
    usciti_entrati = set()
    for a in p.ANNI:
        t0, tX, tr = m.giorni_entrata_uscita(D.cal, a, p.vault.FINE_SVILUPPO)
        t = p.tabella_anno(D, a, t0)
        nopx = int(t["prezzo"].isna().sum())
        u = p.un_titolo_per_societa(t)
        ins = p.insiemi(u)
        z1 = u[ins["z1"]]
        for k in ("z1", "z4", "z5", "z6"):
            usciti_entrati |= set(u[ins[k]]["simbolo"]) & inatt
        L.append(f"| {a} | {len(t)} | {nopx} | {int(ins['z1'].sum())} | {int(ins['z4'].sum())} | {int(ins['z5'].sum())} | {int(ins['z6'].sum())} | {int(ins['sani'].sum())} | "
                 f"{int(z1['simbolo'].isin(inatt).sum())} | {int((z1['simbolo'].map(lambda s: D.vendibile.get(s, '')) == False).sum())} |")  # noqa: E712
    L += ["", f"Titoli usciti dalla borsa che entrano davvero in almeno una zombie (qualunque variante, qualunque anno): {len(usciti_entrati)} {sorted(usciti_entrati)}", ""]
    (p.RIS / "controllo_dati.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:30]))


if __name__ == "__main__":
    main()
