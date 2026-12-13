"""Prova 32: controllo del dato PRIMA di ogni rendimento. Scrive risultati/controllo_dati.md (nessun prezzo di guadagno, nessuna serie).
Lancio: python3 -m stock.ricerca.prova_032.controllo   (dopo scarica_rapporti e leggi_rapporti; scarica i prezzi dei simboli che mancano)"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from stock.ricerca.prova_032 import eventi as evm, motore as mo

QUI = Path(__file__).parent
RIS = QUI / "risultati"


def main() -> None:
    RIS.mkdir(exist_ok=True)
    ev, conti = evm.costruisci_eventi()
    simboli = sorted(ev["ticker"].unique())
    mo.scarica_simboli(simboli)
    P = mo.pannello(simboli)
    e, esclusi = mo.prepara_eventi(ev, P)
    idx = evm.indice_completo()
    st = evm.stati_rapporti().merge(idx, on="doc_id")
    st["anno"] = st["depositato"].dt.year
    membri = st.groupby("anno").agg(membri_con_rapporti_p=("membro", "nunique"))
    membri["membri_con_almeno_un_rapporto_con_testo"] = st[st["stato"] == "testo"].groupby("anno")["membro"].nunique().reindex(membri.index).fillna(0).astype(int)
    conti = conti.join(membri)
    conti["quota_scansionati"] = conti["scansionati"] / conti["rapporti_p"]
    conti["membri_che_mancano"] = 1 - conti["membri_con_almeno_un_rapporto_con_testo"] / conti["membri_con_rapporti_p"]
    nb = mo.senza_barre()
    e["anno"] = e["depositato"].dt.year
    conti["eventi_simbolo_senza_barre"] = e[e["ticker"].isin(nb)].groupby("anno").size().reindex(conti.index).fillna(0).astype(int)
    conti["simboli_distinti"] = e.groupby("anno")["ticker"].nunique().reindex(conti.index).fillna(0).astype(int)
    conti["simboli_distinti_senza_barre"] = e[e["ticker"].isin(nb)].groupby("anno")["ticker"].nunique().reindex(conti.index).fillna(0).astype(int)
    conti["eventi_filtro_ok"] = e[e["filtro_ok"]].groupby("anno").size().reindex(conti.index).fillna(0).astype(int)
    conti["eventi_con_codice_ST"] = e[e["codice"] == "ST"].groupby("anno").size().reindex(conti.index).fillna(0).astype(int)
    conti["ritardo_mediano_giorni"] = e.groupby("anno")["ritardo_giorni"].median()
    conti.to_csv(RIS / "controllo_dati.csv")
    alte = [int(a) for a, r in conti.iterrows() if r["quota_scansionati"] > 0.6]
    t = ["# Prova 32: controllo del dato (scritto prima di ogni rendimento)", "",
         "Anno = anno del deposito (indice della Camera). Rapporti P depositati fino al 31/12/2024. «Scansionato» = PDF senza testo (immagine); non c'è OCR.", ""]
    if alte:
        t += [f"**Anni con più del 60% dei rapporti scansionati: {', '.join(map(str, alte))}.** Restano nel calcolo; della parte dei membri che manca vedi la colonna "
              "«membri che mancano» (membri che non hanno nessun rapporto con testo in quell'anno).", ""]
    cols = ["rapporti_p", "con_testo", "scansionati", "mancanti", "con_testo_senza_righe", "quota_scansionati", "membri_con_rapporti_p",
            "membri_che_mancano", "righe_st_lette", "righe_st_tipo_pse", "righe_senza_simbolo_valido", "eventi_dopo_doppioni_rapporto",
            "ripubblicazioni_tolte", "eventi", "simboli_distinti", "simboli_distinti_senza_barre", "eventi_simbolo_senza_barre", "eventi_filtro_ok",
            "righe_senza_codice", "righe_senza_codice_non_in_elenco", "righe_fondo_tolte", "eventi_con_codice_ST", "ritardo_mediano_giorni"]
    t += ["| anno | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for a, r in conti.iterrows():
        t.append(f"| {a} | " + " | ".join((f"{r[c]:.2f}" if c in ("quota_scansionati", "membri_che_mancano", "ritardo_mediano_giorni") else str(int(r[c]))) for c in cols) + " |")
    t += ["", f"Totale rapporti P: {int(conti['rapporti_p'].sum())}; con testo {int(conti['con_testo'].sum())}; scansionati {int(conti['scansionati'].sum())}; "
          f"mancanti (nessuna risposta del sito) {int(conti['mancanti'].sum())}.",
          "", "Eventi del periodo (depositati dal 2/1/2016) esclusi per motivo (tutti i tipi, prima delle varianti): " + ", ".join(f"{k} {v}" for k, v in esclusi.items()),
          "", f"Simboli distinti letti: {len(simboli)}; senza barre su Alpaca: {len(set(simboli) & nb)} (elenco in dati/p32_simboli_senza_barre.txt).", ""]
    (RIS / "controllo_dati.md").write_text("\n".join(t), encoding="utf-8")
    print("\n".join(t[:12]))


if __name__ == "__main__":
    main()
