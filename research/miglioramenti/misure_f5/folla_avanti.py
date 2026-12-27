"""Misura in avanti: la folla che paga (prova 185, variante B) accanto a F5, ogni lunedi'.

Piano: research/programma7/MIGLIORARE_F5.md, sezione «Le misure in avanti» (decisione del proprietario del 17 dicembre 2026).
Stesso codice della prova 185: le funzioni sono importate da centottantacinquesima.py e da centottantacinquesima_chiuso.py, non copiate ne' cambiate
(folla, riporta_lati, conta_lim, matrice_oi_con_chiuso, scarica_mancanti, copertura_peso). Il calcolo parte dal primo lunedi' del 2025 come la prova
(il conto delle spese porta con se' i pesi della settimana prima), quindi le settimane fino al 23 novembre 2026 coincidono con i file consegnati
della prova (controllo scritto nell'uscita). Non scrive file `vault_`, non tocca il registro ne' le regole.

Settimane: dal 30 novembre al 14 dicembre = ponte (non contano); dal 21 dicembre in poi = quelle che contano (composto e discesa dal 21 dicembre).
Una settimana e' finita quando la sua domenica e' dentro il pannello.

Uso (dalla radice del repo):  python3 -m research.miglioramenti.misure_f5.folla_avanti
"""
from __future__ import annotations

import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centottantacinquesima as m
from research.programma7 import centottantacinquesima_chiuso as ch

QUI = Path(__file__).resolve().parent
PROVA = 185
G = lambda y, mm, d: (date(y, mm, d) - date(1970, 1, 1)).days  # noqa: E731
PRIMO_PONTE = G(2026, 11, 30)
PRIMO_CHE_CONTA = G(2026, 12, 21)
PRIMO_2025 = G(2025, 1, 1)


def _data(g: int) -> str:
    return (date(1970, 1, 1) + pd.Timedelta(days=int(g))).isoformat()


def _composto_e_discesa(s: pd.Series) -> tuple:
    eq = (1 + s).cumprod()
    return float(eq.iloc[-1] - 1), float((eq / eq.cummax() - 1).min())


def main() -> int:
    from research.programma6 import ottava as ot, sesta as se, terza as te, ventiquattresima as vq, seconda as sc
    from research.src import vault
    pan = vault.pannello_aperto(PROVA)            # si ferma da solo se l'apertura per la 185 non c'e'
    ch.SECCO["si"] = False
    m.matrice_oi_sviluppo = m.matrice_oi          # come nella prova chiusa: la funzione di prima, intatta
    m.matrice_oi = ch.matrice_oi_con_chiuso       # folla() la chiama per nome dal modulo
    vault.ore_sviluppo = lambda simbolo: vault.ore_aperte(PROVA, simbolo)   # solo per conta_lim (spese a limite), come nella prova chiusa
    ultimo = int(pan["t0"]) + pan["close"].shape[0] - 1
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    ct = np.where(np.isfinite(sig), -S7, np.nan)
    ctx = {"R": ps["R"], "F": ps["F"], "lunedi": ps["lunedi"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"])}
    W5 = vq.pesi_banda(ct, ps["U"], sig)
    primo = int(ps["lunedi"][ps["lunedi"] >= PRIMO_2025].min())
    ultima_finita = int(ps["lunedi"][ps["lunedi"] + 6 <= ultimo].max())
    scar = ch.scarica_mancanti(pan, ps, primo, ultima_finita)       # solo quello che manca (zip grezzi, stesse impronte)
    rango = m.folla(pan, ps, sig)
    righe = np.flatnonzero((ps["lunedi"] >= primo) & (ps["lunedi"] <= ultima_finita) & (ps["lunedi"] + 6 <= ultimo))
    WB = m.riporta_lati(W5 * (0.5 + rango), W5)
    cop = ch.copertura_peso(pan, ps, W5, righe)
    dB = m.conta_lim(ctx, WB, righe)
    dF = m.conta_lim(ctx, W5, righe)
    copv = pd.Series({int(ps["lunedi"][k]): x for k, (_, x) in zip(righe, cop["per_lunedi"])})
    nB, nF = dB["netto"], dF["netto"]

    # controllo contro i file consegnati dalla prova 185 (stessi lunedi')
    ris = m.RIS
    cB = pd.read_csv(ris / "vault_settimane_B.csv.gz", index_col=0)["netto"]
    cF = pd.read_csv(ris / "vault_settimane_riferimento.csv.gz", index_col=0)["netto"]
    comuni = nB.index.intersection(cB.index)
    ctrl = {"settimane_comuni": int(len(comuni)),
            "differenza_massima_B": float((nB.loc[comuni] - cB.loc[comuni]).abs().max()) if len(comuni) else None,
            "differenza_massima_F5": float((nF.loc[comuni] - cF.loc[comuni]).abs().max()) if len(comuni) else None}

    sel = nB.index[nB.index >= PRIMO_PONTE]
    tab = pd.DataFrame({"lunedi": sel, "data_lunedi": [_data(g) for g in sel], "fase": ["ponte" if g < PRIMO_CHE_CONTA else "conta" for g in sel],
                        "netto_B": nB.loc[sel].values, "netto_F5": nF.loc[sel].values, "differenza_B_meno_F5": (nB.loc[sel] - nF.loc[sel]).values,
                        "copertura_oi_peso_F5": copv.loc[sel].values}).reset_index(drop=True)
    conta = tab[tab["fase"] == "conta"]
    riga_conta = None
    if len(conta):
        rB, ddB = _composto_e_discesa(conta["netto_B"])
        rF, ddF = _composto_e_discesa(conta["netto_F5"])
        cum = float(conta["differenza_B_meno_F5"].sum())
        tab["differenza_cumulata_dal_21_dic"] = np.where(tab["fase"] == "conta", tab["differenza_B_meno_F5"].where(tab["fase"] == "conta", 0).cumsum(), np.nan)
        riga_conta = {"settimane": int(len(conta)), "composto_B": rB, "discesa_B": ddB, "composto_F5": rF, "discesa_F5": ddF, "differenza_cumulata": cum,
                      "composto_B_meno_F5": rB - rF}
    else:
        tab["differenza_cumulata_dal_21_dic"] = np.nan
    tab.to_csv(QUI / "folla_avanti.csv", index=False, float_format="%.6f")

    ora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    L = [f"# La folla che paga (prova 185 B) accanto a F5, misura in avanti", "",
         f"Calcolata il {ora}. Pannello fino al {sc.data(ultimo)}; ultima settimana finita: lunedi' {sc.data(ultima_finita)}. Script `folla_avanti.py`, "
         "stesso codice della prova 185 (F5 al 200%, stessi costi, spese a ordine limite). Rendimenti netti della settimana (lunedi'-domenica), non annualizzati.", "",
         f"Controllo contro i file della prova (`vault_settimane_B` e `vault_settimane_riferimento`): {ctrl['settimane_comuni']} settimane comuni, "
         f"differenza massima B {ctrl['differenza_massima_B']}, F5 {ctrl['differenza_massima_F5']}.",
         f"Scarico: {scar}.", "",
         "## Le settimane (30 novembre - 14 dicembre = ponte, non contano; dal 21 dicembre contano)", "",
         "| lunedi' | fase | B | F5 | B meno F5 | copertura interesse aperto sul peso di F5 |", "|---|---|---|---|---|---|"]
    for _, r in tab.iterrows():
        L.append(f"| {r['data_lunedi']} | {r['fase']} | {r['netto_B']:+.2%} | {r['netto_F5']:+.2%} | {r['differenza_B_meno_F5']:+.2%} | {r['copertura_oi_peso_F5']:.1%} |")
    L += ["", "## Dal 21 dicembre 2026", ""]
    if riga_conta:
        c = riga_conta
        L.append(f"{c['settimane']} settimane. Composto: B {c['composto_B']:+.2%}, F5 {c['composto_F5']:+.2%} (B meno F5 {c['composto_B_meno_F5']:+.2%}). "
                 f"Discesa fra fine settimane: B {c['discesa_B']:.2%}, F5 {c['discesa_F5']:.2%}. Differenza cumulata (somma delle differenze settimanali): {c['differenza_cumulata']:+.2%}.")
    else:
        L.append("Nessuna settimana finita dal 21 dicembre: composto, discesa e differenza cumulata ancora non ci sono.")
    (QUI / "folla_avanti.md").write_text("\n".join(L) + "\n")
    (QUI / "folla_avanti_controllo.json").write_text(json.dumps({"controllo": ctrl, "scarico": scar, "ultima_finita": ultima_finita, "conta": riga_conta}, indent=1, default=str))

    print(f"[folla_avanti] pannello fino al {sc.data(ultimo)}; ultima settimana finita: lunedi' {sc.data(ultima_finita)}; scarico {scar}")
    print(f"[controllo] {ctrl}")
    for _, r in tab.iterrows():
        print(f"{r['data_lunedi']} {r['fase']:5s} B {r['netto_B']:+.2%} F5 {r['netto_F5']:+.2%} diff {r['differenza_B_meno_F5']:+.2%} copertura {r['copertura_oi_peso_F5']:.1%}")
    print("dal 21 dicembre:", riga_conta if riga_conta else "nessuna settimana finita")
    try:                                          # l'altra misura del lunedi' (idea 320), a parte: un suo errore non tocca questa
        from research.miglioramenti.misure_f5 import ombra_fatti_gravi
        ombra_fatti_gravi.main()
    except Exception as exc:  # noqa: BLE001
        print(f"[ombra_fatti_gravi] non riuscita: {type(exc).__name__}: {exc}")
    try:                                          # e F5 con la tendenza su un lato o su due (prova 302, 26 dicembre)
        from research.miglioramenti.misure_f5 import f5_lati_avanti
        f5_lati_avanti.main()
    except Exception as exc:  # noqa: BLE001
        print(f"[f5_lati_avanti] non riuscita: {type(exc).__name__}: {exc}")
    try:                                          # e se qualcun altro fa la stessa cosa di F5 (idea 325, 27 dicembre)
        from research.miglioramenti.misure_f5 import affollamento
        affollamento.main()
    except Exception as exc:  # noqa: BLE001
        print(f"[affollamento] non riuscita: {type(exc).__name__}: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
