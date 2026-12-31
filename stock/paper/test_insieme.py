"""Prove del paper del conto insieme (stock/paper/insieme.py). Quelle che leggono i dati si saltano se la base non c'è."""
from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from stock.paper import insieme as I
from stock.paper import aggiorna as G
from stock.paper import ordine

_MODULI = [I.vault, I.P, I.K, I.A, I.CT, I.P.P34, I.P.P35, I.P.P56, I.P.P56.scarica, I.P.P60, I.P.P60.scarica, I.P.P61, I.P.P61.scarica,
           I.P.P88, I.P.P96, I.P.P116]
C_E_BASE = I.BASE.exists() or all(f.exists() for f in I.ORIGINI.values())
serve_base = pytest.mark.skipif(not C_E_BASE, reason="manca la base dei dati")


@pytest.fixture(autouse=True)
def rimetti():
    """Il programma cambia cartelle e data di fine nei moduli delle prove: dopo ogni prova si rimettono."""
    from stock.ricerca.prova_050 import prova as P50
    moduli = _MODULI + [P50, P50.sc]
    prima = [dict(vars(m)) for m in moduli]
    yield
    for m, v in zip(moduli, prima):
        for k, x in v.items():
            if not k.startswith("__") and vars(m).get(k) is not x:
                setattr(m, k, x)


@pytest.fixture(scope="module")
def base():
    return I.carica_base() if I.BASE.exists() else I.base_da_dati()


def calcola(files, L, cartella):
    futuri = I.specchio(files, L, cartella)
    D = I.punta(cartella, L, futuri)
    vuoti = pd.DataFrame(columns=I.COL_POS)
    return D, I.moltiplicatori(D, vuoti, L)


# ------------------------------------------------------------------ (a) ammissione
@serve_base
@pytest.mark.parametrize("quale", ["in uso", "compressa"])
def test_ridà_i_479_giorni_dell_apertura(base, tmp_path, quale):
    if quale == "compressa":
        if not I.BASE.exists():
            pytest.skip("manca la copia compressa")
        base = I.base_compressa()
    D, m = calcola(base, I.FINE_BASE, tmp_path)
    salvata = pd.read_csv(I.STOCK / "insieme" / "risultati_224" / "apertura" / "serie.csv.gz", index_col=0, parse_dates=True)
    fine, primo = pd.Timestamp("2026-11-30"), pd.Timestamp("2025-01-01")
    x = I.serie_conto(D, m, fine, primo, paga_ultima=False)
    for linea, col in (("224-insieme", "A"), ("224-parti-uguali", "U"), (I.SPY_LINEA, "SPY")):
        assert list(x[linea].index) == list(salvata.index) and len(salvata) == 479
        assert float((x[linea] - salvata[col]).abs().max()) <= 1e-6, linea
    pagata = I.serie_conto(D, m, fine, primo)                    # con l'ultimo ordine pagato cambia solo l'ultimo giorno
    assert float((pagata["224-insieme"] - x["224-insieme"]).abs().iloc[:-1].max()) == 0.0


# ------------------------------------------------------------------ (b) come se fosse quel giorno
DATE = ["2026-01-30", "2026-02-24", "2026-03-31", "2026-04-30", "2026-05-22", "2026-06-18", "2026-07-02", "2026-08-31", "2026-09-04",
        "2026-09-18", "2026-10-30", "2026-11-25", "2026-12-04"]      # vigilie di festa, fine mese, venerdì


@serve_base
def test_posizioni_come_se_fosse_quel_giorno(base, tmp_path):
    D0, m0 = calcola(base, I.FINE_BASE, tmp_path / "tutto")
    diverse = []
    for giorno in DATE:
        d = pd.Timestamp(giorno)
        files = dict(base)
        files[I.EPU] = base[I.EPU][base[I.EPU].index < d]         # la sera di d l'indice di d non è uscito
        D, m = calcola(files, d, tmp_path / "quel_giorno")
        i, i0 = D["cal"].get_loc(d), D0["cal"].get_loc(d)
        assert D["cal"][i + 1] == D0["cal"][i0 + 1]
        for passo in (0, 1):                                      # il giorno e il giorno dopo
            for k in I.K.UNDICI:
                for q, nome in ((0, "notte"), (1, "giorno")):
                    if np.abs(D["H"][k][q][i + passo] - D0["H"][k][q][i0 + passo]).max() > 1e-9:
                        diverse.append((giorno, k, nome, passo))
            for linea in I.LINEE:
                if abs(m[linea][i + passo] - m0[linea][i0 + passo]) > 1e-9:
                    diverse.append((giorno, linea, "moltiplicatore", passo))
    assert not diverse, diverse[:10]


# ------------------------------------------------------------------ dati finti dopo la base, solo per le prove
def coda_finta(base, fino, seme=1, scossa=0.0):
    """Base fino all'11/12/2026 e poi numeri inventati (ripetibili). scossa: ritocca i giorni nuovi, come una correzione dei dati."""
    g = np.random.default_rng(seme)
    giorni = pd.DatetimeIndex(G.pubblicati(I.FINE_BASE + pd.Timedelta(days=1), pd.Timestamp(fino) + pd.Timedelta(days=1)))
    coda = {}
    for n, s in I.SIMBOLO.items():
        if s in coda:
            continue
        o = base[n].loc["2026-11-02":]
        ultimo = float(o["Close"].iloc[-1])
        adj = next((c for c in o.columns if c.replace(" ", "") == "AdjClose"), None)
        ch = ultimo * np.cumprod(1 + g.normal(0, 0.008, 80))[:len(giorni)] * (1 + scossa)
        nuove = pd.DataFrame({"Open": ch * 0.999, "High": ch * 1.004, "Low": ch * 0.996, "Close": ch,
                              "AdjClose": ch * (float(o[adj].iloc[-1]) / ultimo if adj else 1.0)}, index=giorni)
        vecchie = pd.DataFrame({c: o[c] if c in o else o["Close"] for c in ["Open", "High", "Low", "Close"]})
        vecchie["AdjClose"] = o[adj] if adj else o["Close"]
        coda[s] = pd.concat([vecchie, nuove])
    calendario = pd.date_range(I.FINE_BASE + pd.Timedelta(days=1), fino)
    for n, k in I.TASSI.items():
        coda[k] = pd.Series(float(base[n].dropna().iloc[-1, 0]), index=calendario)
    coda["EPU"] = pd.Series(300.0 * (1 + scossa) + g.normal(0, 20, len(calendario)), index=calendario)
    coda["DIX"] = pd.DataFrame({"dix": 0.44 + g.normal(0, 0.02, 80)[:len(giorni)] + scossa,
                                "gex": 4e9 + g.normal(0, 2e9, 80)[:len(giorni)]}, index=giorni)
    return coda


def gira(base, tmp_path, fino, coda=None, **k):
    adesso = datetime(*pd.Timestamp(fino).timetuple()[:3], 18, 0, tzinfo=G.NY)
    return I.giro(base, coda or coda_finta(base, fino, **k), {}, tmp_path / "uscita", tmp_path / "specchio", adesso)


def righe(tmp_path, nome=I.RIGHE):
    return pd.read_csv(tmp_path / "uscita" / nome, dtype=str, keep_default_na=False)


# ------------------------------------------------------------------ (c) niente prima della partenza
@serve_base
def test_prima_della_partenza_non_scrive(base, tmp_path):
    info = gira(base, tmp_path, "2026-12-30")
    assert info["nuove"] == 0 and info["quota_entrata"] and not (tmp_path / "uscita").exists()


@serve_base
def test_righe_solo_dalla_partenza(base, tmp_path):
    gira(base, tmp_path, "2027-01-08")
    r = righe(tmp_path)
    assert set(r[r.tipo == "partenza"].data) == {"2026-12-31"} and r[r.tipo == "giorno"].data.min() == "2027-01-04"
    assert set(r.linea) == {"224-insieme", "224-parti-uguali", "SPY-insieme"} and (r[r.tipo == "partenza"].valore.astype(float) == 100).all()
    assert righe(tmp_path, I.POSIZIONI).data.min() == "2026-12-31"


def test_controllo_date_e_regola_di_pietra():
    for data, tipo in (("2026-12-31", "giorno"), ("2026-12-30", "partenza"), ("2027-01-04", "partenza")):
        with pytest.raises(I.vault.PeriodoChiuso):
            I.controlla_date([{"data": data, "tipo": tipo, "linea": "224-insieme"}])
    with pytest.raises(ordine.FuoriOrdine):
        ordine.controlla({"224-insieme"}, prova={})


# ------------------------------------------------------------------ (d) righe e posizioni congelate
@serve_base
def test_congelate_non_cambiano_con_dati_corretti(base, tmp_path):
    gira(base, tmp_path, "2027-01-15")
    prima = {n: (tmp_path / "uscita" / n).read_text() for n in (I.RIGHE, I.POSIZIONI)}
    info = gira(base, tmp_path, "2027-01-15", scossa=0.01)
    assert info["nuove"] == 0 and info["avvisi"]
    for n, testo in prima.items():
        assert (tmp_path / "uscita" / n).read_text() == testo
    gira(base, tmp_path, "2027-01-22", scossa=0.01)
    for n, testo in prima.items():
        dopo = (tmp_path / "uscita" / n).read_text()
        assert dopo.startswith(testo) and len(dopo) > len(testo)


# ------------------------------------------------------------------ (e) una fonte mancante
@serve_base
def test_fonte_mancante_ferma_la_riga(base, tmp_path):
    coda = coda_finta(base, "2027-01-22")
    coda["TLT"] = coda["TLT"].loc[:"2027-01-13"]
    info = gira(base, tmp_path, "2027-01-22", coda=coda)
    assert info["ultimo"] == pd.Timestamp("2027-01-13") and righe(tmp_path).data.max() == "2027-01-13"
    coda.pop("DIX")                                              # fonte non arrivata del tutto: si torna alla base, nessuna riga nuova
    info = gira(base, tmp_path, "2027-01-22", coda=coda)
    assert info["ultimo"] == I.FINE_BASE and info["nuove"] == 0
