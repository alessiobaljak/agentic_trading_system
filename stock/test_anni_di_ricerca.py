"""Chi cerca nei dati non vede mai gli anni di giudizio (`REGOLE_COMUNI.md` sezione 4, «Trovare, non indovinare», 2 gennaio 2027)."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca import anni_di_ricerca as ar
from stock.ricerca import dati_di_giudizio as dg

CI_SONO = (ar.DATI / "barre_tutte.parquet").exists()          # su GitHub i dati non ci sono
con_dati = pytest.mark.skipif(not CI_SONO, reason="i dati di mercato non sono nel repository")
FINE = pd.Timestamp("2020-12-31 23:59:59")


def test_le_fini_sono_quelle_delle_regole():
    assert ar.FINE == "2020-12-31" and dg.FINE == "2024-12-31"
    testo = (ar.QUI.parents[1] / "REGOLE_COMUNI.md").read_text(encoding="utf-8")
    assert "azioni e forex ricerca 2016-2020 e giudizio 2021-2024" in testo


def test_il_periodo_chiuso_non_si_apre():
    with pytest.raises(ar.FuoriDagliAnni):
        ar.Dati("2025-01-01")


def test_un_giorno_dopo_la_fine_viene_rifiutato():
    for f in (ar.minuti, ar.fine_seduta):
        with pytest.raises(ar.FuoriDagliAnni):
            f("2021-01-04")


def test_il_giudizio_non_si_apre_senza_ricette_salvate(tmp_path, monkeypatch):
    monkeypatch.setattr(dg, "QUI", tmp_path)
    (tmp_path / "prova_999").mkdir()
    with pytest.raises(dg.RicetteNonSalvate):
        dg.apri(999)
    for n in ("RICETTE.md", "ricette.py"):
        (tmp_path / "prova_999" / n).write_text("x")
    with pytest.raises(dg.RicetteNonSalvate):                 # ci sono, ma non sono in git
        dg.apri(999)
    assert not (tmp_path / "prova_999" / "GIUDIZIO.json").exists()
    monkeypatch.setattr(dg, "salvato", lambda f: True)
    assert dg.apri(999).fine == pd.Timestamp("2024-12-31") and (tmp_path / "prova_999" / "GIUDIZIO.json").exists()


@con_dati
def test_niente_dopo_il_2020_nelle_tabelle():
    for d, c in ((ar.barre(), "data"), (ar.alti_bassi(), "data"), (ar.numero_scambi(), "data"), (ar.aste(), "g"), (ar.legame(), "a"), (ar.depositi(), "utc"), (ar.annunci(), "utc"),
                 (ar.dirigenti(), "deposito"), (ar.azioni_in_circolazione(), "depositato"), (ar.trimestre("2020q4"), "accettato")):
        t = pd.to_datetime(d[c])
        t = t.dt.tz_localize(None) if t.dt.tz is not None else t
        assert len(d) and t.max() <= FINE, c
    assert max(ar.giorni_con_minuti()) <= "2020-12-31"


@con_dati
def test_fondi_e_serie_tagliati():
    for n in ar.elenco_fondi():
        try:
            assert ar.fondo(n).index.max() <= FINE, n
        except ar.FuoriDagliAnni:                                                        # i file che cominciano dopo il 2020: niente prezzi, ed è giusto
            pass
    for n in ar.elenco_serie():
        d = ar.serie(n)
        assert pd.to_datetime(d[d.columns[0]]).max() <= FINE, n


@con_dati
def test_i_prezzi_non_portano_dentro_il_futuro():
    d = ar.barre(["col", "simbolo", "data", "c_a", "c_r"])
    u = d.groupby("col", observed=True)[["c_a", "c_r"]].last()
    assert np.allclose(u.c_a, u.c_r)                                                     # all'ultimo giorno visibile il prezzo corretto è quello vero
    nv = d[d.simbolo == "NVDA"].set_index("data")
    assert 500 < nv.c_a.iloc[-1] < 540                                                   # non 13: il frazionamento del 2021 e quello del 2024 non si vedono
    assert not set(d.simbolo.unique()) & {"CBX", "IGZ", "ZBZX"}
    assert "UTX" in set(d.simbolo) or "RTX" in set(d.simbolo)
