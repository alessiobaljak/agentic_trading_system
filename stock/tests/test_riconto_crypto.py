"""Il riconto delle prove delle azioni con il conto delle crypto (`stock/prove/riconto_crypto.py`): serie finte, niente rete."""
from __future__ import annotations

import math
from datetime import date

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from stock.prove import banco, riconto_crypto
from stock.simulatore import asticella


def _giorni(n: int, dal: str = "2019-01-02") -> pd.Index:
    return pd.Index([d.date() for d in pd.bdate_range(dal, periods=n)], dtype=object)


def test_un_caso_fatto_a_mano():
    """Una serie sola di 4 giorni, 2% e 0% alterni: media 1%, scarti ±1%, Sharpe giornaliero √3/2. Un gruppo solo: la soglia è 0.
    Varianza semplice 1e-4; con 20 ritardi (3 usabili, pesi di Bartlett 20/21, 19/21, 18/21) la varianza lunga è
    1e-4 − 2·20/21·0,75e-4 + 2·19/21·0,5e-4 − 2·18/21·0,25e-4 = 1e-4/21: rapporto 21, giorni efficaci 84, t robusto √3/2·√84 = √63.
    Con la regola delle azioni (4·(4/100)^(2/9) → 1 ritardo): varianza lunga 1e-4 − 0,75e-4 = 0,25e-4, rapporto 4, t robusto 2√3.
    Asimmetria 0 e curtosi 1 (due valori): il denominatore è 1. Lo Sharpe corretto di prima è Φ(√3/2·√3) = Φ(1,5)."""
    x = pd.Series([0.02, 0.0, 0.02, 0.0], index=_giorni(4))
    d = riconto_crypto.riconta({"P099_finta": x})
    assert len(d) == 1
    r = d.iloc[0]
    sh = math.sqrt(3) / 2
    assert r.prova == "99" and r.giorni == 4 and r.gruppi == 1
    assert r.soglia_giornaliera == 0.0
    assert r.rapporto_20 == pytest.approx(21.0)
    assert r.efficaci_20 == 84
    assert r.t_robusto_20 == pytest.approx(math.sqrt(63))
    assert r.prob_20 == pytest.approx(stats.norm.cdf(sh * math.sqrt(83)))
    assert r.ritardi_azioni == 1
    assert r.prob_azioni == pytest.approx(stats.norm.cdf(sh * math.sqrt(15)))
    assert r.prob_prima == pytest.approx(stats.norm.cdf(1.5))
    assert r.sharpe_annuo == pytest.approx(sh * math.sqrt(252))
    assert r.t_semplice == pytest.approx(sh * 2)


def test_ogni_riga_e_il_conto_del_banco_sullo_stesso_insieme_e_l_ordine():
    rng = np.random.default_rng(7)
    idx = _giorni(1200)
    tutte = {f"P0{10 + i}_rumore": pd.Series(rng.normal(0, 0.01, 1200), index=idx) for i in range(7)}
    tutte["P020_vince"] = pd.Series(rng.normal(0.003, 0.01, 1200), index=idx)            # t sopra +3: fuori dalla varianza
    tutte["P021_perde"] = pd.Series(rng.normal(-0.003, 0.01, 1200), index=idx)           # t sotto −3: fuori dalla varianza
    tutte["BANCO_I5_miscela"] = 0.5 * tutte["P020_vince"] + pd.Series(rng.normal(0, 0.01, 1200), index=idx)
    d = riconto_crypto.riconta(tutte)
    assert len(d) == len(tutte) and set(d.serie) == set(tutte)
    assert list(d.prob_20) == sorted(d.prob_20, reverse=True)
    assert d.iloc[0].serie == "P020_vince"
    for _, r in d.iterrows():
        cr = banco.come_le_crypto(tutte[r.serie], tutte)
        assert r.prob_20 == pytest.approx(cr["conti"]["20 giorni"]["probabilita"])
        assert r.t_robusto_20 == pytest.approx(cr["conti"]["20 giorni"]["t"])
        assert r.prob_azioni == pytest.approx(cr["conti"]["regola delle azioni"]["probabilita"])
        assert r.prob_prima == pytest.approx(asticella.sharpe_corretto(tutte[r.serie], tutte)["sharpe_corretto"])
    assert d.fuori_vincenti.iloc[0] >= 1 and d.fuori_perdenti.iloc[0] >= 1
    assert d.loc[d.serie == "BANCO_I5_miscela", "prova"].item() == "banco I5"


def test_i_giorni_dal_2_gennaio_2025_si_tagliano_appena_letti():
    prima = pd.Series([0.01, -0.01, 0.02], index=[date(2024, 12, 27), date(2024, 12, 30), date(2024, 12, 31)])
    misto = pd.concat([prima, pd.Series([0.5, 0.5], index=[date(2025, 1, 2), date(2025, 6, 2)])])
    chiuso = pd.Series([0.1, 0.2], index=[date(2025, 1, 2), date(2026, 9, 30)])
    tagliate, vuote, tolti = riconto_crypto.serie_tagliate({"P001_a": misto, "P002_a_chiuso": chiuso, "P003_b": prima})
    assert set(tagliate) == {"P001_a", "P003_b"} and vuote == ["P002_a_chiuso"] and tolti == 4
    assert max(tagliate["P001_a"].index) == date(2024, 12, 31) and len(tagliate["P001_a"]) == 3


def test_nomi_e_file_delle_prove():
    assert riconto_crypto.prova_di("P061_M_SPY_miscela") == "61"
    assert riconto_crypto.prova_di("P067b_sconto_coperto") == "67b"
    assert riconto_crypto.prova_di("BANCO_I118_miscela") == "banco I118"
    assert riconto_crypto.file_dei_risultati("P067b_miscela") == "stock/prove/P067b_risultati.md"
    assert riconto_crypto.file_dei_risultati("BANCO_I13") == "stock/prove/banco/I13_risultati.md"


def test_il_dtb3_dalla_cache_tagliato_e_senza_fred_ci_si_ferma(tmp_path, monkeypatch):
    f = tmp_path / riconto_crypto.FILE_CACHE
    f.parent.mkdir(parents=True)
    f.write_text("observation_date,DTB3\n2015-01-02,0.02\n2024-12-31,4.3\n2025-06-02,9.0\n")
    t, fonte = riconto_crypto.tassi(tmp_path)
    assert t.index.max() == date(2024, 12, 31) and "cache" in fonte
    import requests

    def senza_rete(*a, **k):
        raise requests.ConnectionError("FRED non risponde")
    monkeypatch.setattr(requests, "get", senza_rete)
    with pytest.raises(SystemExit, match="DTB3"):
        riconto_crypto.tassi(tmp_path / "vuota")


def test_il_testo_dice_quante_sopra_0_80():
    x = pd.Series([0.02, 0.0, 0.02, 0.0], index=_giorni(4))
    d = riconto_crypto.riconta({"P099_finta": x})
    testo = "\n".join(riconto_crypto.testo(d, 2, ["P098_chiuso"], 7, "DTB3 finto"))
    assert "Sopra 0,80 con il conto nuovo (20 giorni): 1**" in testo and "`P099_finta`" in testo
    assert "da guardare a mano" in testo and "`P098_chiuso`" in testo
