import pandas as pd

from stock.ricerca.prova_047 import p47_comune as pc


def test_pesi_non_cambiano_cancellando_il_2016_in_poi():
    for nome in pc.VERSIONI.values():
        R = pc.carica(nome)
        a = pc.scegli(R, "x")
        b = pc.scegli(R[R.index < "2016-01-01"], "x")
        pd.testing.assert_frame_equal(a.reset_index(drop=True), b.reset_index(drop=True))


def test_pesi_csv_uguale_a_ricalcolo_sul_solo_passato():
    d = pd.read_csv(pc.QUI / "pesi.csv")
    for ver, nome in pc.VERSIONI.items():
        R = pc.carica(nome)
        r = pc.scegli(R[R.index < "2016-01-01"], ver)
        x = d[d.versione == ver].reset_index(drop=True)
        pd.testing.assert_frame_equal(x[r.columns], r.reset_index(drop=True), check_exact=False)


def test_taglia_2025():
    for nome in pc.VERSIONI.values():
        assert pc.carica(nome).index.max() <= pd.Timestamp("2024-12-31")


def test_somma_pesi_uno():
    d = pd.read_csv(pc.QUI / "pesi.csv")
    s = d.groupby(["versione", "miscela"]).peso.sum()
    assert ((s - 1).abs() < 1e-9).all()
