import numpy as np, pandas as pd
from stock.ricerca.prova_194 import prova as P


def _tavola(n=100, seme=1):
    r = np.random.default_rng(seme); g = pd.Timestamp("2024-03-04")
    return pd.DataFrame({"g": g, "sim": [f"T{i}" for i in range(n)], "y": r.normal(0, .01, n), "giorni": 1.0, "giu": 0.0, "V2": r.normal(0, .001, n), "P1": r.uniform(5, 300, n)}).assign(ch=lambda d: d.P1)


def test_stesso_prezzo_stessa_scelta_della_176():
    z = _tavola(); z["P1"] = z["ch"] = 50.0; a, b = (P.scegli(z, v, 600).set_index("sim").lato.sort_index() for v in ("176", "V0")); assert a.equals(b)


def test_a_parita_di_punteggio_si_scelgono_i_titoli_cari():
    z = _tavola(); z["V2"] = 0.0; f = P.scegli(z, "V0", 600); assert f.P1.min() > z.P1.median() and (f.lato == 1).sum() == 25


def test_v1_lascia_vuoti_i_posti_che_non_rendono():
    z = _tavola(); z["V2"] = 1e-5; assert len(P.scegli(z, "V1", 600)) == 0


def test_commissione_a_mano():
    z = _tavola(); z["P1"] = z["ch"] = 50.0; z["y"] = 0.0; _, i = P.serie(z, "V0", per_azione=.0043); assert np.isclose(i["commissione $ l'anno"] / 252, 50 * np.floor(600 / 50.5) * 2 * .0043)
