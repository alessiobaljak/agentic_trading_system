"""Sentinella delle offerte: prove senza rete."""
import pandas as pd
from stock.paper import offerte as O


class R:
    status_code = 200
    def __init__(self, j=None, t=""): self.j, self.text = j, t
    def json(self): return self.j
    def raise_for_status(self): pass


def test_tipo():
    assert O.tipo("<p>The Exchange Offer ... for each share of Parent ... odd-lot</p>") == "scambio"
    assert O.tipo("purchase for cash ... odd lots") == "contanti" and O.tipo("exchange offer, exchange ratio") == "senza precedenza"


def test_solo_moduli_nuovi_e_primi(monkeypatch, tmp_path):
    monkeypatch.setattr(O.time, "sleep", lambda s: None)
    h = lambda n, f="SC TO-I": {"_id": n + ":a.htm", "_source": dict(adsh=n, form=f, ciks=["0000000123"], file_date="2026-12-29", display_names=["MADRE SPA  (M)  (CIK 0000000123)"])}
    prendi = lambda u, **k: R({"hits": {"hits": [h("1-26-1"), h("1-26-2", "SC TO-I/A")]}}) if "efts" in u else R(t="exchange offer odd-lot upper limit")
    f = tmp_path / "o.csv"; n = O.main(prendi, f); assert len(n) == 1 and n.tipo.iloc[0] == "scambio" and n.indirizzo.iloc[0].endswith("/data/123/1261/a.htm")
    assert O.main(prendi, f).empty and len(pd.read_csv(f)) == 1


def test_mai_prima_dell_inizio(): assert O.INIZIO >= "2026-12-12"
