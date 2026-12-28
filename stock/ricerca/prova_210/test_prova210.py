"""Controlli della prova 210. Richiedono i dati in stock/ricerca/dati/p210/ (fuori da git): senza, si saltano."""
import csv
import glob
import re
from pathlib import Path

import pandas as pd
import pytest

from stock.ricerca.prova_210 import motore as M
from stock.ricerca.prova_210.prezzi import D

pytestmark = pytest.mark.skipif(not (D / "y_SPY.csv").exists(), reason="dati della prova 210 non presenti")


@pytest.fixture(scope="module")
def offerte():
    return {o["nome"]: o for o in M.offerte()}


def test_senza_offerte_il_conto_e_lo_spy():
    for periodo in (1, 2):
        r, fatte = M.simula([], periodo)
        s = M.spy_tot().pct_change().reindex(r.index)
        assert fatte == [] and (r - s).abs().max() < 1e-12


def test_giorni_di_entrata(offerte):
    assert str(M.entrata(offerte["HAL"], "V0")[0].date()) == "2007-03-19"
    # Danaher: il 25/6/2015 la scadenza passa dall'8 al 9 luglio, l'entrata slitta al 26
    assert str(M.entrata(offerte["DHR"], "V0")[0].date()) == "2015-06-26"
    assert str(M.entrata(offerte["MCD"], "V2")[0].date()) == "2006-09-11"
    cal = M.calendario()
    for o in offerte.values():
        d = M.entrata(o, "V0")[0]
        assert d > o["modulo"] and d < o["scad"][0][1]
        assert len(cal[(cal > d) & (cal < M.noto(o["scad"], d))]) == 7


def test_mcdonalds_rifatto_a_mano(offerte):
    """Conto indipendente dal motore: 99 azioni, 0,8879 classe B (classe A -5%), 100 $."""
    leggi = lambda s: pd.read_csv(D / f"y_{s}.csv", index_col=0, parse_dates=True)
    mcd, cmg = leggi("MCD"), leggi("CMG")
    p0 = float(mcd.Close.loc["2006-09-25"])
    p1 = float(cmg.Close.loc["2006-10-12"]) * 50          # frazionamento 50 a 1 del 2024
    r, fatte = M.simula([M.posizione(offerte["MCD"], "V0")], 1)
    x = M.per_offerta(fatte[0])
    assert x["azioni"] == 99 and x["uscita"] == "2006-10-12" and x["prezzo"] == pytest.approx(p0, abs=1e-3)
    incasso = 99 * 0.8879 * p1 * 0.95 * (1 - 0.0005 - 20.60e-6) - 100
    spese_spy = 99 * p0 * 1.0002 * (0.0002 + 20.60e-6) + incasso * 0.0002
    assert x["guadagno_netto"] == pytest.approx(incasso + x["dividendi"] - 99 * p0 * 1.0002 - spese_spy, abs=0.02)


def test_niente_dopo_il_2024():
    for f in glob.glob(str(D / "*_*.csv")):
        with open(f) as h:
            date = [r[0][:10] for r in csv.reader(h)][1:]
        assert not date or max(date) <= "2024-12-31", f


def test_le_frasi_di_eventi_sono_nei_documenti():
    n = 0
    with open(Path(__file__).with_name("eventi.csv")) as h:
        for r in csv.DictReader(h):
            for c in ("frase_1", "frase_2"):
                m = re.match(r"\[([^\]]+)\] (.*)", r[c], re.S)
                if not m or not (D / "sec" / m[1]).exists():
                    continue
                assert m[2] in re.sub(r"\s+", " ", (D / "sec" / m[1]).read_text())
                n += 1
            if r["primo_modulo"] < "2016":
                assert r["frase_1"] and r["frase_2"] and r["frase_1"].split("]")[0] != r["frase_2"].split("]")[0]
    assert n > 100
