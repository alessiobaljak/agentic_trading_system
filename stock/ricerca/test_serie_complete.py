"""Controlli veloci del legame fra serie e società (`serie_complete.py`), senza dati grandi: dove i file non ci sono (GitHub) si provano solo le funzioni."""
import pandas as pd, pytest
from stock.ricerca import serie_complete as S


def test_simboli_scritti_male():
    assert [S.pulito(x) for x in ("NYSE: SCS", "(MOG.A)", "BRK-B", "fb", "SCS, SCS.A")] == ["SCS", "MOGA", "BRKB", "FB", "SCS"]


def test_il_legame_vale_solo_nei_suoi_giorni():
    L = pd.DataFrame(dict(col=["A~1", "A~1"], cik=[1, 2], da=pd.to_datetime(["2016-01-04", "2018-01-02"]), a=pd.to_datetime(["2017-12-29", "2019-01-02"])))
    d = pd.DataFrame(dict(data=pd.to_datetime(["2020-01-02", "2017-05-02", "2018-05-02", "2018-05-02"]), col=["A~1", "A~1", "A~1", "B~2"]))
    c = S.attacca_serie(d, L).cik
    assert c.isna().tolist() == [True, False, False, True] and c.iloc[1] == 1 and c.iloc[2] == 2


@pytest.mark.skipif(not S.LEGAME.exists(), reason="dati non in git")
def test_societa_che_prima_mancavano():
    L = pd.read_parquet(S.LEGAME); g = pd.Timestamp("2017-06-01")
    x = L[(L.da <= g) & (L.a >= g)].groupby("simbolo").cik.apply(set)
    for s, c in dict(SCS=1050825, AXL=1062231, CTRA=858470, SQ=1512673, AET=1122304, MON=1110783, META=1326801).items():
        assert x[s] == {c}, (s, x[s])
    assert set(L[(L.simbolo == "AMC")].cik) == {1411579}            # un modulo di un'altra società col simbolo sbagliato non deve prendersi dei giorni (prova 280)
    y = L[(L.da <= "2024-06-03") & (L.a >= "2024-06-03")].groupby("simbolo").cik.apply(set)
    assert y["SE"] == {1703399} and y["AMTD"] == {1769731} and 1062231 in y["AXL"]          # simboli passati a un'altra società
    assert not L.duplicated(["col", "da"]).any() and L.a.max() <= pd.Timestamp("2024-12-31")
