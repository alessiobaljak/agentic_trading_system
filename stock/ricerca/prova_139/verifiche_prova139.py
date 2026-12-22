"""Verifiche della prova 139. Lancio: python3 /home/user/agentic_trading_system/stock/ricerca/prova_139/verifiche_prova139.py"""
from __future__ import annotations
import csv, json, sys
from pathlib import Path

import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca.prova_139 import controllo as C  # noqa: E402


def verifica_titoli():
    assert C.di_risultato("NRG Energy (NRG) Q2 Earnings Lag Estimates, Sales Beat")
    assert C.di_risultato("Acme Q4 EPS $1.02 vs. $0.98 Estimate")
    # limite noto del filtro fissato prima (non ritoccato): questa anteprima passa. Il tetto "almeno una entro un giorno" non ne dipende
    assert C.di_risultato("Skyworks Solutions (SWKS) Q3 Earnings: Is a Beat in Store?")
    assert not C.di_risultato("Acme earnings preview: what to expect from Q2 results")
    assert not C.di_risultato("Stocks That Hit 52-Week Highs On Friday")


def verifica_le_500():
    m = pd.DataFrame({"anno": 2016, "ent": range(600), "dollari": range(600)})
    t = C.le_500(m)
    assert len(t) == 500 and t["ent"].min() == 100


def verifica_esito():
    e = json.loads((RIS / "esito_controllo.json").read_text())
    d = pd.read_csv(RIS / "date_100_risultati.csv")
    c = pd.read_csv(RIS / "copertura_per_anno.csv")
    assert len(d) == 100 == e["estratti"] and not d.duplicated(["simbolo", "deposito"]).any()
    assert int(d["entro_un_giorno"].sum()) == e["prima_entro_un_giorno"]
    assert (d.loc[d["entro_un_giorno"], "distanza_giorni_di_borsa"].abs() <= 1).all()
    assert d["deposito"].max() <= "2023-12-31" and d["salto_volume"].max() <= "2023-12-31"
    assert list(c.loc[c["quota_coperta"] >= 0.60, "anno"]) == e["anni_buoni"]
    assert e["passa"] == (len(e["anni_buoni"]) >= 3 and e["prima_entro_un_giorno"] >= 90)
    a = json.loads((RIS / "accanto.json").read_text())
    # anche la lettura più larga (una notizia qualunque entro un giorno) resta sotto la soglia
    assert e["prima_entro_un_giorno"] <= e["almeno_una_entro_un_giorno"] <= a["almeno_una_notizia_qualunque_entro_un_giorno_su_100"] < 90


def verifica_archivio_letto_per_intero():
    for n in ("All_external", "nasdaq_exteral_data"):
        f = QUI / "dati" / f"{n}.json"
        if f.exists():
            j = json.loads(f.read_text())
            assert j["byte_letti"] == j["byte_totali"] and j["righe_storte"] == 0


def verifica_registro():
    r = list(csv.DictReader((QUI / "varianti.csv").open(encoding="utf-8")))
    assert [x["variante"] for x in r] == ["V1", "V2", "V3", "V4", "V5", "V6"]
    assert all(not x["annuo_conto"] and "non eseguita" in x["esito"] for x in r)


if __name__ == "__main__":
    prove = [v for k, v in list(globals().items()) if k.startswith("verifica_")]
    for p in prove:
        p()
        print("passa", p.__name__)
    print(f"{len(prove)} verifiche passate")
