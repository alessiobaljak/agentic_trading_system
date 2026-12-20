"""Paper 60-61 (e 35, 20, 50, 56, 13, 88, 96 nei dati finti): periodo chiuso (nessuna riga di rendimento prima del 16/12/2026) e idempotenza, su dati finti."""
import filecmp
import shutil
from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.ricerca import vault


def _dati(fine="2027-02-26", dff_fino=None, seme=3):
    giorni = [d for d in pd.bdate_range("2025-06-02", fine) if d.date() not in A.FESTIVI]
    idx = pd.DatetimeIndex(giorni)
    rng = np.random.default_rng(seme)
    out = {}
    for k, s in enumerate(A.SIMBOLI):
        r = rng.normal(0.0003, 0.01 + 0.002 * k, len(idx))
        c = 100 * np.cumprod(1 + r)
        o = c * (1 + rng.normal(0, 0.003, len(idx)))
        out[s] = pd.DataFrame({"Open": o, "Close": c * 1.01, "AdjClose": c}, index=idx)
    c = 300 * np.cumprod(1 + rng.normal(0.0004, 0.013, len(idx)))      # QQQ della prova 35: barre intere, IBS uniforme (segnali frequenti)
    lo, hi = c * (1 - np.abs(rng.normal(0, 0.008, len(idx)))), c * (1 + np.abs(rng.normal(0, 0.008, len(idx))))
    cl = lo + rng.uniform(0, 1, len(idx)) * (hi - lo)
    op = lo + rng.uniform(0, 1, len(idx)) * (hi - lo)
    out["QQQ"] = pd.DataFrame({"Open": op, "High": hi, "Low": lo, "Close": cl, "AdjClose": cl * 0.99}, index=idx)
    v = 18 * np.exp(np.cumsum(rng.normal(0, 0.05, len(idx))))           # VIX e VIX9D della prova 50 (Cboe): il segnale cambia spesso
    out["VIX"] = pd.Series(v, index=idx)
    out["VIX9D"] = pd.Series(v * np.exp(rng.normal(-0.03, 0.08, len(idx))), index=idx)
    gg = pd.date_range("2023-01-01", fine)                                # prova 56: indice dell'incertezza (calendario) e VIX di Yahoo (giorni di borsa)
    out["EPU"] = pd.Series(120 * np.exp(np.cumsum(rng.normal(0, 0.12, len(gg))) * 0.3 + rng.normal(0, 0.3, len(gg))), index=gg)
    gb = pd.DatetimeIndex([d for d in pd.bdate_range("2023-01-02", fine) if d.date() not in A.FESTIVI])
    out["VIX_Y"] = pd.DataFrame({"Close": 17 * np.exp(np.cumsum(rng.normal(0, 0.04, len(gb))) * 0.3)}, index=gb)
    cal = pd.date_range("2025-06-01", dff_fino or fine)
    out["DFF"] = pd.Series(4.0, index=cal)
    out["DTB3"] = pd.Series(3.8, index=cal)
    out["P13"] = _dati_13(idx, rng)
    c = 95 * np.cumprod(1 + rng.normal(0.0001, 0.004, len(idx)))          # prove 88 e 96 (in coda: le serie di sopra non cambiano)
    out["IEF"] = pd.DataFrame({"Open": c * (1 + rng.normal(0, 0.001, len(idx))), "Close": c * 1.02, "AdjClose": c}, index=idx)
    gl = pd.DatetimeIndex([d for d in pd.bdate_range("2022-01-03", fine) if d.date() not in A.FESTIVI])
    sd = np.where(np.sin(np.arange(len(gl)) / 40.0) > 0.3, 0.02, 0.007)     # periodi agitati e calmi: la soglia della 96 cambia stato
    c = 400 * np.cumprod(1 + rng.normal(0.0003, 1, len(gl)) * sd)
    out["SPY_96"] = pd.DataFrame({"Open": c * (1 + rng.normal(0, 0.003, len(gl))), "Close": c * 1.01, "AdjClose": c}, index=gl)
    gd = pd.DatetimeIndex([d for d in pd.bdate_range("2024-06-03", fine) if d.date() not in A.FESTIVI])   # prova 116 (in coda): DIX e GEX
    t = np.arange(len(gd))                                                # con onde corte: le tre quote (50%, 100%, 125%) si alternano
    out["DIX"] = pd.DataFrame({"price": 5000.0, "dix": 0.43 + 0.02 * np.sin(t / 7.0) + rng.normal(0, 0.01, len(gd)),
                               "gex": 4e9 + 3e9 * np.sin(t / 11.0) + rng.normal(0, 1e9, len(gd))}, index=gd)
    c = 600 * np.cumprod(1 + rng.normal(0.0004, 0.01, len(idx)))          # e lo SPY di Alpaca (Open e Close aggiustati)
    out["SPY_116"] = pd.DataFrame({"Open": np.r_[c[0], c[:-1]] * (1 + rng.normal(0, 0.003, len(idx))), "Close": c}, index=idx)
    return out


def _dati_13(idx, rng, n=130):
    """Prova 13: barre giornaliere di n azioni finte (formato di Alpaca dopo _scarica_13), universo di 120 a caso per mese dal 12/2026."""
    simboli = [f"S{k:03d}" for k in range(n)]
    righe = []
    for k, s in enumerate(simboli):
        mu = rng.normal(0, 0.0005)                                       # una notte media diversa per titolo: il segnale ha qualcosa da ordinare
        c = 40 * np.exp(np.cumsum(rng.normal(0, 0.015, len(idx))))
        o = np.r_[c[0], c[:-1]] * np.exp(mu + rng.normal(0, 0.005, len(idx)))
        righe.append(pd.DataFrame({"simbolo": s, "ora": idx, "Open": o, "Close": c, "Volume": rng.integers(10**5, 10**7, len(idx)).astype(float)}))
    mesi = pd.date_range("2026-12-01", idx[-1], freq="MS")
    u = pd.concat([pd.DataFrame({"mese": m, "simbolo": sorted(rng.choice(simboli, 120, replace=False))}) for m in mesi], ignore_index=True)
    return {"barre": pd.concat(righe, ignore_index=True), "spy": idx, "universo": u}


def _ora(g, h=17, m=0):
    return datetime(*map(int, g.split("-")), h, m, tzinfo=A.NY)


def test_guardia_rifiuta_partenza_prima_del_16_dicembre():
    d = A.prepara(_dati(), _ora("2027-02-26"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_60(d["SPY"], d["DFF"], d["DTB3"], A.P60.VARIANTI[1], pd.Timestamp("2026-11-13"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_61(d["SPY"], d["fondi"], d["DFF"], A.P61.VARIANTI[1], pd.Timestamp("2026-11-30"))
    with pytest.raises(vault.PeriodoChiuso):
        A.controlla_righe([{"data": "2026-12-15", "linea": "60-V1", "tipo": "giorno"}])


def test_nessuna_riga_prima_del_16_dicembre(tmp_path):
    A.aggiorna(_dati(), tmp_path, _ora("2027-01-29"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    assert len(f) and f["data"].min() == A.INIZIO
    g = f[f["tipo"] == "giorno"]
    assert (g["data"] >= A.INIZIO).all()
    assert g.loc[g["linea"].str.startswith("60"), "data"].min() == pd.Timestamp("2026-12-17")   # apertura-apertura: prima riga il giorno dopo
    assert g.loc[g["linea"].str.startswith("61"), "data"].min() == A.INIZIO
    assert set(f["linea"]) == set(A.LINEE)
    assert (f[f["tipo"] == "partenza"]["valore"] == 100).all()


def test_rendimenti_non_dipendono_dai_giorni_prima_della_partenza_se_non_per_i_segnali(tmp_path):
    """Il motore non usa rendimenti di strategia prima del 16/12/2026: con il segnale fisso, i prezzi prima del 15/12 non entrano nei conti."""
    d = A.prepara(_dati(), _ora("2027-01-29"))
    _, _, df = A.linea_60(d["SPY"], d["DFF"], d["DTB3"], A.P60.VARIANTI[1])
    assert df.index.min() == pd.Timestamp("2026-12-17")
    _, _, _, _, df61 = A.linea_61(d["SPY"], d["fondi"], d["DFF"], A.P61.VARIANTI[1])
    assert df61.index.min() == A.INIZIO


def test_idempotente_e_solo_in_coda(tmp_path):
    dati = _dati()
    A.aggiorna(dati, tmp_path, _ora("2026-12-15", 15, 0))          # la seduta del 15/12 non e' chiusa: solo l'intestazione
    assert len(pd.read_csv(tmp_path / A.NOME_CSV)) == 0
    A.aggiorna(dati, tmp_path, _ora("2026-12-15", 17, 0))          # chiusa: solo le quote di partenza
    f = pd.read_csv(tmp_path / A.NOME_CSV)
    assert len(f) == len(A.LINEE_60_61) and (f["tipo"] == "partenza").all()     # la 35 decide solo alla chiusura del 17/12
    A.aggiorna(dati, tmp_path, _ora("2026-12-22"))
    copia = tmp_path / "copia.csv"
    shutil.copy(tmp_path / A.NOME_CSV, copia)
    out = A.aggiorna(dati, tmp_path, _ora("2026-12-22"))           # stesso giorno: niente di nuovo
    assert out["nuove"] == 0 and not out["avvisi"] and filecmp.cmp(copia, tmp_path / A.NOME_CSV, shallow=False)
    A.aggiorna(dati, tmp_path, _ora("2027-01-15"))
    vecchio = copia.read_text(encoding="utf-8")
    nuovo = (tmp_path / A.NOME_CSV).read_text(encoding="utf-8")
    assert nuovo.startswith(vecchio) and len(nuovo) > len(vecchio)
    # una corsa sola fino al 15/01 da' lo stesso file
    altro = tmp_path / "altro"
    altro.mkdir()
    A.aggiorna(dati, altro, _ora("2027-01-15"))
    a = pd.read_csv(altro / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    b = pd.read_csv(tmp_path / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)
    # il valore e' la catena dei rendimenti netti
    for n, g in b.groupby("linea"):
        g = g.sort_values(["data", "tipo"], key=lambda s: s if s.name == "data" else (s != "partenza"))
        r = g["rendimento_netto"].fillna(0.0)
        assert np.isclose(g["valore"].iloc[-1], 100 * np.prod(1 + r), rtol=1e-6)


def test_attende_il_tasso(tmp_path):
    """Senza il DFF del giorno prima la riga non si scrive (si aspetta il giro dopo): cosi' una riga scritta non cambia piu'."""
    A.aggiorna(_dati(dff_fino="2026-12-18"), tmp_path, _ora("2026-12-23"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    g = f[f["linea"].isin(list(A.V60) + list(A.V61))]       # la 35, il QQQ, SPY e SPY-apertura non usano i tassi
    assert g["data"].max() == pd.Timestamp("2026-12-18")    # il 21/12 chiede il DFF del 20/12, che non c'e'
    assert f[f["linea"].isin(["SPY", "SPY-apertura"])]["data"].max() == pd.Timestamp("2026-12-23")   # dal 19/12/2026: solo lo SPY


def test_stato_al_massimo_30_righe(tmp_path):
    out = A.aggiorna(_dati(), tmp_path, _ora("2027-01-29"))
    assert len(out["stato"].splitlines()) <= 30
    assert "2026-12-15" not in (tmp_path / A.NOME_CSV).read_text(encoding="utf-8")
