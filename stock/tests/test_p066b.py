"""Test della prova 66b (il periodo chiuso della prova 66), su dati finti: nessun prezzo vero."""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import pytest

from stock.prove import p066, p066b
from stock.prove.p035 import tot

TASSI = pd.Series(4.0, index=[d.date() for d in pd.bdate_range("2024-11-01", "2026-10-31")])


def finti(effetto: float = 0.001, seme: int = 1) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range("2024-12-02", "2026-09-30") if (d.month, d.day) not in {(12, 25), (1, 1), (7, 4)}]
    pos = {d: k for k, d in enumerate(cal)}
    nei = np.zeros(len(cal))
    for e, u in p066.finestre_del_mese(cal):
        nei[pos[e] + 1:pos[u] + 1] = 1.0
    out = {}
    for k, s in enumerate(p066.FONDI):
        r = rng.normal(0.0001, 0.004 if s != "SPY" else 0.01, len(cal)) + (effetto * nei if s != "SPY" else 0.0)
        r[0] = 0.0
        x = (90.0 + 10 * k) * np.exp(np.cumsum(r))
        out[s] = pd.DataFrame({"scambiata": x, "rettificata": x}, index=pd.Index(cal))
    return out


def test_le_finestre_e_le_quattro_condizioni_con_l_effetto():
    p = p066b.prepara(finti())
    assert p["cal"][0] == date(2024, 12, 31) and p["cal"][1] == date(2025, 1, 2) and p["cal"][-1] == date(2026, 9, 30)
    assert len(p["finestre"]) == 21 and p["finestre"][0][1] == date(2025, 1, 31) and p["finestre"][-1][1] == date(2026, 9, 30)
    e = p066b.esame(p, TASSI)
    assert e["condizioni"][0] and e["condizioni"][1]
    testo = "\n".join(p066b.testo(p, e, "DTB3 finto"))
    for pezzo in ("## L'esame", "1. **Il segnale", "4. **Serve accanto", "Esito della prova 66b", "Aprile 2025", "159 in tutto"):
        assert pezzo in testo
    assert "nan" not in testo.split("## Da leggere")[0]


def test_la_finestra_migliore_tolta_e_il_conto_per_finestra():
    p = p066b.prepara(finti())
    e = p066b.esame(p, TASSI)
    o, fin = e["go"]["costi"], p["finestre"]
    pf = p066b.per_finestra(o, fin)
    e0, u0 = fin[0]
    giorni = o[(o.index >= e0) & (o.index <= u0)]
    assert len(giorni) == 4 and pf[u0] == pytest.approx(float((1 + giorni).prod() - 1))
    em = next(a for a, u in fin if u == e["migliore"])
    assert pf[e["migliore"]] == pf.max()
    assert len(e["senza"]) == len(o) - 4 and not e["senza"].index.isin(pd.date_range(em, e["migliore"]).date).any()
    assert e["condizioni"][2] == (tot(e["senza"]) > 0)


def test_senza_effetto_e_con_i_costi_non_passa_il_guadagno():
    piatti = {s: x.assign(rettificata=100.0, scambiata=100.0) for s, x in finti(0.0).items()}
    e = p066b.esame(p066b.prepara(piatti), TASSI)
    assert not e["condizioni"][1] and not e["passa"]


def test_dati_monchi_fermano():
    f = finti()
    with pytest.raises(SystemExit, match="non copre"):
        p066b.prepara({**f, "IEF": f["IEF"][f["IEF"].index <= date(2026, 9, 29)]})
    with pytest.raises(SystemExit, match="ultimi 4 giorni"):
        p066b.prepara({**f, "IEF": f["IEF"].drop(date(2025, 6, 30))})
    with pytest.raises(SystemExit, match="vuoti o non positivi"):
        p066b.prepara({**f, "TLT": f["TLT"].assign(rettificata=f["TLT"]["rettificata"].where(
            f["TLT"].index != date(2025, 3, 3), np.nan))})


# --- dalla revisione del programma (5 dicembre 2026) --------------------------------------------------------------------------------
def test_oltre_i_contanti_anche_il_primo_giorno_e_le_condizioni_2_e_4_a_mano():
    from stock.prove.p035 import sr
    from stock.prove.p054 import contanti
    p = p066b.prepara(finti())
    e = p066b.esame(p, TASSI)
    cassa = contanti(p["cal"], TASSI)
    g = e["g"]["costi"]
    assert e["go"]["costi"].iloc[0] == pytest.approx(g.iloc[0] - cassa.loc[date(2025, 1, 2)])
    a_mano = float((1 + (g - cassa.reindex(g.index))).prod() - 1)
    assert tot(e["go"]["costi"]) == pytest.approx(a_mano)
    spy = p["spy"]
    assert e["corr"] == pytest.approx(float(np.corrcoef(g, spy.loc[g.index])[0, 1]))
    ins = 0.75 * spy + 0.25 * g - cassa.reindex(g.index)
    assert e["sr_insieme"] == pytest.approx(sr(ins)) and e["sr_spy"] == pytest.approx(sr(spy - cassa.reindex(g.index)))
    assert e["condizioni"][3] == (e["corr"] < 0.3 and e["sr_insieme"] > e["sr_spy"])


def test_un_solo_mese_buono_non_passa_la_condizione_3():
    f = finti(0.0)
    for s in ("IEF", "TLT"):
        x = f[s].assign(rettificata=100.0, scambiata=100.0)
        x.loc[x.index >= date(2025, 5, 28), ["rettificata", "scambiata"]] = 110.0       # tutto il guadagno nella finestra di maggio 2025
        f[s] = x
    p = p066b.prepara(f)
    e = p066b.esame(p, TASSI)
    assert e["migliore"] == date(2025, 5, 30)
    assert e["condizioni"][1] and not e["condizioni"][2] and not e["passa"]
    assert "Non passa: per le regole la prova 66 è bocciata definitivamente" in "\n".join(p066b.testo(p, e, "finto"))


def test_buchi_e_giorni_dello_spy_contati():
    f = finti()
    with pytest.raises(SystemExit, match="buco di più di 10 giorni"):
        p066b.prepara({**f, "TLT": f["TLT"][(f["TLT"].index < date(2025, 3, 3)) | (f["TLT"].index > date(2025, 3, 18))]})
    p = p066b.prepara({**f, "IEF": f["IEF"].drop(date(2025, 3, 12))})
    assert p["spy_senza_ief"] == [date(2025, 3, 12)]


def test_il_programma_intero_scrive_solo_i_risultati_e_senza_fred_si_ferma(tmp_path, monkeypatch):
    f = finti()
    monkeypatch.setattr(p066b, "RISULTATI", tmp_path / "P066b_risultati.md")
    monkeypatch.setattr(p066b, "carica", f.__getitem__)
    monkeypatch.setattr(p066b, "dtb3", lambda: TASSI)
    p066b.main()
    assert [x.name for x in tmp_path.iterdir()] == ["P066b_risultati.md"]
    testo = (tmp_path / "P066b_risultati.md").read_text()
    assert "Esito della prova 66b" in testo and "Lo SPY nei 3 giorni" in testo and "Aprile 2025** (i dazi): la finestra" in testo
    monkeypatch.setattr(p066b, "dtb3", lambda: TASSI[TASSI.index <= date(2026, 6, 30)])
    with pytest.raises(SystemExit, match="DTB3"):
        p066b.main()
