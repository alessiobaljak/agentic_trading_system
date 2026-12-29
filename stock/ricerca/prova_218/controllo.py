"""Controllo dei dati (quello di prova_217/controllo.py, con l'uscita spostata) e tassa FINRA su 13 e 176.
    python3 -W ignore -m stock.ricerca.prova_218.controllo"""
import shutil

import requests


def _no(*a, **k):
    raise RuntimeError("rete vietata: la prova usa solo i file gia' scaricati")


requests.get = _no
requests.Session.request = _no

from stock.ricerca.prova_217 import dati  # noqa: E402

QUI = dati.RIC / "prova_218"
DATI = dati.RIC / "dati" / "p218"
TAF, COMMISSIONE = 0.000166, 0.0043

if __name__ == "__main__":
    vera = dati.USCITA
    dati.USCITA = DATI / "passaggio"
    scarti = dati.rigenera()
    for k in ("60", "61", "116"):
        a = dati.leggi(dati.USCITA / f"serie_{k}.csv", dati.SERIE[k][1])
        b = dati.leggi(vera / f"serie_{k}.csv", dati.SERIE[k][1])
        if not a.index.equals(b.index) or float((a - b).abs().max()) > 1e-9:
            raise SystemExit(f"{k}: la serie rifatta non coincide con dati/p217: mi fermo")
    shutil.rmtree(dati.USCITA)
    dati.USCITA = vera
    print("riproduzione con i costi originali, scarto massimo:", {k: f"{v:.1e}" for k, v in scarti.items()}, "| 60, 61, 116 uguali a dati/p217")

    for k, (f, col) in (("13", dati.SERIE_ORIGINE_13), ("176", dati.SERIE_ORIGINE_176)):
        senza, con = dati.leggi(dati.RIC / f, col), dati.leggi(vera / f"serie_{k}.csv", dati.SERIE[k][1])
        if not senza.index.equals(con.index):
            raise SystemExit(f"{k}: date diverse fra serie con e senza commissione: mi fermo")
        com = senza - con
        if com.min() < -1e-12:
            raise SystemExit(f"{k}: commissione negativa: mi fermo")
        finra = com * TAF / (2 * COMMISSIONE)
        (con - finra).rename(dati.SERIE[k][1]).to_csv(DATI / f"serie_{k}.csv", index_label="data")
        print(f"{k}: tassa FINRA aggiunta, {float(finra.mean()) * 252 * 100:.3f} punti l'anno")

    p = dati.carica()
    p["controllo"].to_csv(QUI / "controllo_dati.csv", index=False)
    c = p["controllo"]
    print(c[["strategia", "primo_giorno", "mancanti", "date_fuori_calendario", "rendimento_max_assoluto"]].to_string(index=False))
    print("ultimi giorni:", list(c.ultimo_giorno.unique()), "| calendario", p["cal"][0].date(), p["cal"][-1].date())
