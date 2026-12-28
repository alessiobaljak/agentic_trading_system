"""Paper della notte con il modello T5: prove senza rete."""
import numpy as np, pandas as pd, joblib
from stock.paper import notte_t5 as N
from stock.ricerca import aste


def _finte(r_lungo, r_corto, linea="175-T5"):
    g = pd.Timestamp("2026-12-24"); d = pd.Timestamp("2026-12-28")
    return pd.DataFrame([dict(g=g, dopo=d, linea=linea, sim=f"A{i}", lato=l, r=r, y=l * r, nspy=0.001, P1=43.0) for l, r in ((1, r_lungo), (-1, r_corto)) for i in range(25)])


def test_riga_meta_del_conto_per_lato_e_unione():
    r = N.righe(pd.concat([_finte(.02, .01), _finte(.00, -.01, "176-T5-medie")])).set_index("linea").netto
    assert np.isclose(r["175-T5"], .015) and np.isclose(r["176-T5-medie"], -.005) and np.isclose(r["175-176-meta"], .005)


def test_niente_rendimenti_prima_dell_inizio():
    assert N.INIZIO >= pd.Timestamp("2026-12-24") and N.N == 25 and set(N.GRUPPI) == {"175-T5", "176-T5-medie"}


def test_modello_dell_anno_presente_e_con_i_25_dati():
    L = joblib.load(N.QUI / "modelli" / "t5_2026.joblib"); assert len(L) == 5 and all(m.n_features_in_ == len(N.T.F) == 25 for m in L)


def test_vigilia_di_natale_seduta_corta():
    assert pd.Timestamp("2026-12-24") in N.CORTE and pd.Timestamp("2026-12-23") not in N.CORTE


def test_fattore_non_usa_la_chiusura_di_oggi(monkeypatch):
    """Il difetto trovato dal revisore: se la barra di chiusura di oggi differisce dall'asta, la notte appena passata non deve cambiare."""
    cal = pd.date_range("2026-01-05", periods=4, freq="B"); C = pd.DataFrame({"X": [10., 10., 5., 5.]}, index=cal); raw = pd.DataFrame({"X": [20., 20., 5., 5.]}, index=cal)      # dal terzo giorno il fattore passa da 0,5 a 1
    ch = pd.DataFrame({"X": [20., 20., 5., 5.05]}, index=cal); ap = pd.DataFrame({"X": [20., 20., 10.2, 5.]}, index=cal); monkeypatch.setattr(aste, "leggi", lambda c: {"ap": ap, "ch": ch})
    A = aste.pannelli({"Open": C, "Close": C}, (), grezze=raw); assert np.isclose(A["k"]["X"].iloc[2], 2.0) and A["k"]["X"].iloc[3] == 1.0 and np.isclose(A["notte"]["X"].iloc[2], 10.2 * 2 / 20 - 1)
    ch2 = ch.copy(); ch2.iloc[3] = 9.0; monkeypatch.setattr(aste, "leggi", lambda c: {"ap": ap, "ch": ch2}); B = aste.pannelli({"Open": C, "Close": C}, (), grezze=raw); assert np.allclose(A["notte"], B["notte"], equal_nan=True)


def test_linea_principale_e_scarto_di_un_punto_base():
    r = N.righe(_finte(.02, .01, "176-notte")).set_index("linea").netto; assert np.isclose(r["176-notte"], .015) and np.isclose(r["176-notte-1pb"], .0148) and set(r.index) == {"176-notte", "176-notte-1pb", "176-notte-spese"}
    assert np.isclose(r["176-notte-spese"], .0148 - 2 * .0043 / 43)          # commissione per azione, andata e ritorno, su titoli da 43 $


def test_un_titolo_vietato_non_va_mai_allo_scoperto():
    g = pd.Timestamp("2026-12-24"); Z = pd.DataFrame({"g": g, "sim": [f"S{i}" for i in range(100)], "T": np.arange(100.0), "giu": 0.0}); Z.loc[Z.sim == "S0", "giu"] = -1.0
    f = N.Q.posizioni(Z, Z["T"], 25); c = set(f.sim[f.lato < 0]); assert "S0" not in c and len(c) == 25 and "S25" in c


def test_file_per_la_pagina():
    r = N.righe(_finte(.02, .01, "176-notte")); p = N.pagina(r); assert list(p.tipo) == ["partenza", "giorno"] and p.data.iloc[1] == "2026-12-28" and abs(float(p.valore.iloc[1]) - 101.5) < 1e-6 and list(N.pagina(pd.DataFrame(columns=["linea", "chiusura"])).tipo) == ["partenza"]


def test_dieci_per_lato_uguale_alla_ricerca():
    from stock.ricerca.prova_197 import prova as P
    r = np.random.default_rng(5); W = pd.DataFrame({"g": pd.Timestamp("2026-12-24"), "sim": [f"S{i}" for i in range(300)], "V2": r.normal(0, .001, 300), "P1": r.uniform(5, 400, 300), "giu": r.uniform(-.1, .1, 300)})
    for l, netta in N.DIECI.items(): a, b = N.dieci(W, netta), P.scegli(W, 10, netta); assert dict(zip(a.sim, a.lato)) == dict(zip(b.sim, b.lato)) and len(a) == 20


def test_spese_anche_sulle_linee_di_misura():
    f = pd.concat([_finte(.02, .01, "176-notte"), _finte(.03, .01, "197-dieci")]); r = N.righe(f).set_index("linea").netto; assert np.isclose(r["197-dieci-spese"], .02 - 2e-4 - 2 * .0043 / 43) and "197-dieci-netta-spese" not in r


def test_foto_dei_prestabili(monkeypatch, tmp_path):
    from datetime import datetime
    import requests
    monkeypatch.setattr(N, "F_SERA", tmp_path / "sera.csv"); monkeypatch.setattr(N, "F_UNI", tmp_path / "uni.csv"); pd.DataFrame({"mese": ["2026-12-01"] * 3, "simbolo": ["AAA", "BBB", "NA"]}).to_csv(tmp_path / "uni.csv", index=False)
    class R:
        raise_for_status = lambda s: None
        json = lambda s: [dict(symbol="AAA", easy_to_borrow=True, shortable=True), dict(symbol="BBB", easy_to_borrow=False, shortable=True)]
    monkeypatch.setattr(requests, "get", lambda *a, **k: R()); lun = datetime(2026, 12, 28, 14, 45)
    assert N.fotografa(lun) == 2 and N.fotografa(lun) == 2 and N.della_sera(pd.Timestamp("2026-12-28")) == {"BBB", "NA"} and N.della_sera(pd.Timestamp("2026-12-29")) is None
    assert N.fotografa(datetime(2026, 12, 26, 14, 45)) == 0 and N.fotografa(datetime(2026, 12, 28, 9, 0)) == 0          # sabato e mattina: niente


def test_linea_senza_commissioni_entra_alle_quotazioni():
    f = pd.DataFrame([dict(g=pd.Timestamp("2026-12-28"), dopo=pd.Timestamp("2026-12-29"), linea="197-dieci", sim=f"A{i}", lato=l, y=.01, ch=100.0, r=l * .01 - 1e-5, nspy=.001) for i, l in enumerate((1, -1))])
    r, d = N.gratis(f, lambda s, g: (99.9, 100.1)); r = r.iloc[0]; assert np.isclose(r.lunghi, 101 / 100.1 - 1 - 1e-5) and np.isclose(r.corti, -(101 / 99.9 - 1) - 1e-5) and r.senza_prezzo == 0          # chi compra paga la lettera, chi vende prende il denaro
    r, d = N.gratis(f, lambda s, g: (np.nan, np.nan)); assert r.senza_prezzo.iloc[0] == 2 and np.isclose(d.entrata.tolist(), [100.03, 99.97]).all()
    assert N.gratis(f.assign(linea="176-notte"))[0].empty


def test_linea_dei_soli_comprati_e_meta_del_conto():
    f = pd.DataFrame([dict(g=pd.Timestamp("2026-12-28"), dopo=pd.Timestamp("2026-12-29"), linea="197-dieci", sim=f"A{i}", lato=l, y=.01, ch=100.0, r=l * .01 - 1e-5, nspy=.001) for i, l in enumerate((1, -1))])
    r, _ = N.gratis(f, lambda s, g: (99.9, 100.1)); r = r.set_index("linea"); a, b = r.loc["197-dieci-gratis"], r.loc["208-soli-comprati"]
    assert len(r) == 2 and np.isclose(b.netto, .5 * a.lunghi) and b.lunghi == a.lunghi and b.titoli == 1 and pd.isna(b.corti)
