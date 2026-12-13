"""Costruisce l'universo per valore di borsa e lo salva (rango T x N). Lancio: python3 -m stock.ricerca.prova_031.costruisci_universo"""
import numpy as np, pandas as pd
from pathlib import Path
from stock.ricerca.prova_018 import fabbrica as fb
from stock.ricerca.prova_031 import universo as un

RIS = Path(__file__).parent / "risultati"
if __name__ == "__main__":
    pann = fb.Pannello.da_dati()
    rango, valore, conti, info = un.universo(list(pann.simboli), pann.date)
    np.savez_compressed(RIS / "universo.npz", rango=rango, valore=valore, date=pann.date.to_numpy("datetime64[D]"), simboli=pann.simboli)
    conti.to_csv(RIS / "conti_universo.csv", index=False)
    import json; (RIS / "fatti_scartati.json").write_text(json.dumps(info, indent=1))
    print("fatti scartati per rapporto:", info["fatti_scartati_rapporto"], "| scartati per valore (mesi-simbolo):", int(conti.scartati_per_valore.sum()))
    print(conti.tail(3).to_string()); print("mesi con meno di 400:", int((conti.in_classifica < 400).sum()), "su", len(conti))
    print(conti[conti.in_classifica < 500][["mese", "in_classifica"]].to_string())
