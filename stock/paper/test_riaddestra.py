import joblib
import numpy as np, pandas as pd
import pytest
from stock.paper import notte_t5 as N, riaddestra as R
from stock.ricerca.prova_175 import prova as T


def test_l_ultima_notte_lascia_fuori_le_ultime_cinque():
    s = R.sedute(2027); assert s[-1] == pd.Timestamp("2026-12-31") and pd.Timestamp("2026-12-25") not in s
    assert R.ultima_notte(s, 2027) == pd.Timestamp("2026-12-23")


def righe(giorni, n=40, seme=1):
    r = np.random.default_rng(seme); d = pd.DataFrame([(g, f"S{i}") for g in giorni for i in range(n)], columns=["g", "sim"])
    for k in ["y", "nspy"] + T.F: d[k] = r.normal(0, .01, len(d))
    return d


def test_il_confronto_vede_righe_uguali_e_diverse():
    a = righe(pd.to_datetime(["2026-12-10", "2026-12-11"])); c = R.confronto(a, a); assert c["in comune"] == 1 and min(c.values()) > .999
    b = righe(pd.to_datetime(["2026-12-10", "2026-12-11"]), seme=2); assert R.confronto(a, b)["y"] < .5


def test_modelli_non_scrive_sopra_e_usa_i_semi_chiesti(tmp_path, monkeypatch):
    B = righe(pd.date_range("2026-01-01", periods=120), 45); B["gr"] = (B.index % 2); monkeypatch.setattr(R, "tutte", lambda a: B); monkeypatch.setattr(N, "QUI", tmp_path); (tmp_path / "modelli").mkdir()
    R.modelli(2027, 2); assert len(joblib.load(tmp_path / "modelli" / "v2_2027.joblib")) == 2 and len(joblib.load(tmp_path / "modelli" / "t5_2027.joblib")) == 2
    with pytest.raises(AssertionError): R.modelli(2027, 2)
