"""Rigenera 60, 61, 116 e controlla i dati (nessun rendimento della prova). python3 -W ignore -m stock.ricerca.prova_217.controllo"""
import requests


def _no(*a, **k):
    raise RuntimeError("rete vietata: la prova usa solo i file gia' scaricati")


requests.get = _no
requests.Session.request = _no

from stock.ricerca.prova_217 import dati  # noqa: E402

if __name__ == "__main__":
    scarti = dati.rigenera()
    print("riproduzione con i costi originali, scarto massimo:", {k: f"{v:.1e}" for k, v in scarti.items()})
    p = dati.carica()
    p["controllo"].to_csv(dati.QUI / "controllo_dati.csv", index=False)
    print(p["controllo"].drop(columns=["ultimo_giorno"]).to_string(index=False))
    print("ultimi giorni:", list(p["controllo"].ultimo_giorno.unique()), "| calendario", p["cal"][0].date(), p["cal"][-1].date())
