"""Test della prova 78: ordine all'apertura dopo A, riacquisto alla chiusura prima di E, beta senza giorni dopo A, eventi senza data esclusi,
classi per motivo e per migrazione, prestito, massimo 20 gambe, simboli riusati, controllo spostato di 60 giorni senza dati dopo A."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_067 import prova as P67
from stock.ricerca.prova_078 import eventi as V, prova as P, tabella as T, scarica

N = 200


def _arr(prezzo=100.0, n=N):
    return {"O": np.full(n, prezzo), "C": np.full(n, prezzo)}


def _tit(n=N, prezzo=100.0):
    return {"simbolo": "XXX", "O": np.full(n, prezzo), "C": np.full(n, prezzo), "barra": np.ones(n, bool), "L": 0, "U": n - 1}


def _pos(tin=5, X=9, modo="chiusura", tu=None, hedge=None, beta=1.0, E="2018-02-01", nome="a", prest=0.03):
    return {"E": pd.Timestamp(E), "A": pd.Timestamp("2018-01-05"), "indice": "600", "classe": "pura", "arrivo": "", "esce": nome, "tu": tu or _tit(), "hedge": hedge or _arr(),
            "etf": "IJR", "iA": tin - 1, "tin": tin, "X": X, "modo": modo, "beta": beta, "gambe": 1, "prestito": prest, "n": 5, "nome": nome}


def _cal(n=N):
    return pd.bdate_range("2018-01-01", periods=n)


# ------------------------------------------------------------------ tempi
def test_ordine_all_apertura_del_primo_giorno_dopo_a():
    assert P.finestre(1, iA=10, iE=20, dopo5=25, n_cal=100) == (11, 19, "chiusura")
    assert P.finestre(5, iA=10, iE=20, dopo5=25, n_cal=100)[0] == 12          # un giorno piu' tardi
    # nel conto l'ingresso e' al prezzo di apertura del giorno tin: titolo che apre a 100 e chiude a 90 il giorno tin -> il corto guadagna da 100 a 90
    tu = _tit(); tu["C"][5:] = 90.0; tu["O"][6:] = 90.0
    cal = _cal()
    df, m = P.simula([_pos(tin=5, X=9, tu=tu)], cal, np.zeros(len(cal)))
    assert abs(m["lordo_per_evento"] - 0.05 * 0.10)< 1e-5                    # +10% su un corto del 5%: 0,5% del capitale (ETF fermo)


def test_riacquisto_alla_chiusura_prima_di_e_e_variante_2_all_apertura_del_quinto_giorno_dopo():
    assert P.finestre(1, 10, 20, 25, 100)[1:] == (19, "chiusura")             # chiusura del giorno di borsa prima di E
    assert P.finestre(2, 10, 20, 25, 100) == (11, 25, "apertura")
    assert P.finestre(2, 10, 20, 150, 100) == (11, 99, "chiusura")            # oltre i dati: ultima chiusura
    # variante 2: al giorno X il titolo e' ripreso all'apertura (i prezzi dell'intera giornata X non contano)
    tu = _tit(); tu["O"][9] = 95.0; tu["C"][9] = 50.0
    cal = _cal()
    df, m = P.simula([_pos(tin=5, X=9, modo="apertura", tu=tu)], cal, np.zeros(len(cal)))
    assert abs(m["lordo_per_evento"] - 0.05 * 0.05)< 1e-5                    # da 100 a 95 (chiusura del giorno 8 = 100, apertura del 9 = 95)


def test_il_titolo_non_e_tenuto_dopo_x():
    cal = _cal()
    df, m = P.simula([_pos(tin=5, X=9)], cal, np.zeros(len(cal)))
    assert df["posizioni"].iloc[:4].tolist() == [1, 1, 1, 1] and (df["posizioni"].iloc[4:] == 0).all()


# ------------------------------------------------------------------ beta
def test_beta_senza_giorni_dopo_a():
    rng = np.random.default_rng(1)
    h = 100 * np.cumprod(1 + rng.normal(0, .01, N)); t = h * np.cumprod(1 + rng.normal(0, .005, N))
    b0 = P67.beta_di(t, h, 150)
    t2 = t.copy(); t2[151:] *= 3.0; h2 = h.copy(); h2[151:] *= .2                # cambiano solo i giorni dopo A
    assert P67.beta_di(t2, h2, 150) == b0
    assert P.beta_fine(1, 150) == 150 and P.beta_fine(6, 150) == 150 - 60       # il controllo usa il suo A spostato


# ------------------------------------------------------------------ eventi e classi
def test_eventi_senza_data_esclusi_e_n_fra_2_e_15():
    d = V.costruisci()
    assert d.loc[d["esito_evento"].str.contains("senza data"), "A"].isna().all()
    ok = d[d["esito_evento"] == "tenuto"]
    assert ok["n"].between(2, 15).all() and ok["A"].notna().all() and (ok["motivo_titolo"] == "").all()
    assert (ok["A"] < ok["E"]).all()
    fuori = d.loc[d["esito_evento"].str.contains("E-A"), "n"]
    assert ((fuori < 1) | (fuori > 15)).all()
    anni = V.anni_esclusi(V.tabelle())
    assert ("400", 2016) in anni and ("400", 2017) in anni and ("600", 2022) not in anni
    assert not ok[ok["indice"].eq("400") & ok["E"].dt.year.isin([2016, 2017])].shape[0]


def test_tabella_400_e_600_rowspan_e_riferimenti():
    t = T.leggi(scarica.pagina("400"))
    assert (t["n_celle"] == 6).all() and len(t) > 600
    r = t[(t["entra"] == "GPK") & (t["E"] == pd.Timestamp("2023-06-19").date())]
    assert len(r) == 1 and r.iloc[0]["esce"] == "VSCO"                           # «VSCO (now VSXY)» -> VSCO
    assert T.annuncio(r.iloc[0]["riferimenti"])[0] == pd.Timestamp("2023-06-02").date()
    # data dall'indirizzo quando manca date=
    rif = [{"url": "https://www.spglobal.com/spdji/en/documents/indexnews/announcements/20230525-1464153/x.pdf", "date": "", "testo": ""}]
    assert str(T.annuncio(rif)[0]) == "2023-05-25"
    assert T.annuncio([{"url": "https://www.sec.gov/x", "date": "May 1, 2023", "testo": ""}])[0] is None


def _tutte(righe):
    return pd.DataFrame(righe, columns=["indice", "E", "entra", "esce", "motivo"]).assign(E=lambda d: pd.to_datetime(d["E"]))


def test_classi_per_motivo_e_per_migrazione():
    tut = _tutte([("400", "2022-03-21", "AAA", "BBB", "Market capitalization change."),
                  ("500", "2022-03-21", "BBB", "CCC", "Market capitalization change."),      # BBB sale al 500: migrazione verso l'alto
                  ("600", "2022-03-21", "DDD", "EEE", "EEE was no longer representative of the small-cap market space."),
                  ("500", "2022-06-20", "FFF", "GGG", "Market capitalization change."),
                  ("400", "2022-06-21", "GGG", "HHH", "S&P 500 constituent X acquired HHH."),      # GGG scende dal 500 al 400 (data +1 giorno): basso
                  ("600", "2022-06-20", "III", "JJJ", "Market capitalization change."),
                  ("400", "2022-06-20", "KKK", "LLL", "LLL was acquired by Y."),
                  ("400", "2022-09-19", "MMM", "NNN", "NNN was removed after the spin-off of OOO."),
                  ("600", "2022-09-19", "PPP", "QQQ", "Qualcosa di strano.")])
    cl = lambda i: V.classe(tut.iloc[i], tut)[0]
    assert cl(0) == "migrazione_alto"                      # BBB torna come aggiunto nel 500 lo stesso giorno
    assert cl(2) == "pura"                                 # no longer representative, nessun arrivo
    assert V.classe(tut.iloc[3], tut) == ("migrazione_basso", "400")      # 500 -> 400 con +1 giorno
    assert cl(5) == "pura"                                 # Market capitalization, GG... JJJ non compare altrove
    assert cl(6).startswith("esclusa") and "acquir" in cl(6)
    assert cl(7).startswith("esclusa") and "spin" in cl(7)
    assert cl(8).startswith("esclusa") and "non riconosciuto" in cl(8)
    # la classe non dipende dal fatto che il titolo continui a negoziare: solo dal motivo e dalle righe
    assert V.motivo_pura("X was moved to the S&P 600") and not V.motivo_pura("X was removed from the index")


# ------------------------------------------------------------------ prestito, posti, simboli, controllo
def test_prestito_per_indice_e_costo():
    r = lambda ind, cl="pura", arr="": pd.Series({"indice": ind, "classe": cl, "indice_arrivo": arr})
    assert P.prestito_di(r("400")) == 0.03 and P.prestito_di(r("500")) == 0.03 and P.prestito_di(r("600")) == 0.05
    assert P.prestito_di(r("400", "migrazione_basso", "600")) == 0.05 and P.prestito_di(r("500", "migrazione_basso", "400")) == 0.03
    cal = _cal()
    d1, m1 = P.simula([_pos(tin=5, X=14)], cal, np.zeros(len(cal)), prestito=0.01)
    d10, m10 = P.simula([_pos(tin=5, X=14)], cal, np.zeros(len(cal)), prestito=0.10)
    giorni = (cal[14] - cal[5]).days
    assert abs((m10["prestito_per_evento"] - m1["prestito_per_evento"]) - 0.05 * 0.09 * giorni / 365) < 1e-4


def test_massimo_20_gambe_si_saltano_i_piu_recenti():
    cal = _cal()
    ev = pd.DataFrame([{"esito_evento": "tenuto", "classe_v": "pura400_600", "tit": _tit(), "E": pd.Timestamp("2018-03-01") + pd.Timedelta(days=i), "A": pd.Timestamp("2018-01-05"),
                        "indice": "600", "classe": "pura", "indice_arrivo": "", "esce": f"S{i:02d}", "iA": 50 + i // 5, "iE": 70, "dopo5": 75, "n": 20} for i in range(25)])
    ten, info = P.piano(1, ev, N, {"IJR": _arr(), "IJH": _arr(), "SPY": _arr()}, 0)
    assert len(ten) == 20 and info["saltati_posti_pieni"] == 5
    assert [q["esce"] for q in ten] == [f"S{i:02d}" for i in range(20)]       # restano i primi per ingresso, saltati i piu' recenti
    assert P67.max_gambe_insieme(ten, N) == 20


def test_simboli_riusati_non_sono_tenuti():
    d = V.costruisci()
    sc = d[d["esito_evento"].str.startswith("scartato: simbolo riusato")]
    assert len(sc) >= 3 and not (d[d["esito_evento"] == "tenuto"]["motivo_titolo"] != "").any()
    pv = d[d["esito_evento"].str.startswith("scartato: chiusura") | d["esito_evento"].str.startswith("scartato: volume")]
    assert len(pv) > 0


def test_controllo_spostato_di_60_giorni_senza_dati_dopo_a():
    tin, X, modo = P.finestre(6, iA=150, iE=161, dopo5=166, n_cal=N)
    assert (tin, X, modo) == (151 - 60, 160 - 60, "chiusura")
    assert X < 150                                          # tutto prima di A: nessun dato dopo A, nessun annuncio
    assert X - tin == P.finestre(1, 150, 161, 166, N)[1] - P.finestre(1, 150, 161, 166, N)[0]   # stessi giorni di tenuta
    # un evento con ordine spostato prima di i_inizio e' saltato e contato
    ev = pd.DataFrame([{"esito_evento": "tenuto", "classe_v": "pura400_600", "tit": _tit(), "E": pd.Timestamp("2018-03-01"), "A": pd.Timestamp("2018-01-05"), "indice": "600",
                        "classe": "pura", "indice_arrivo": "", "esce": "S", "iA": 30, "iE": 41, "dopo5": 46, "n": 11}])
    ten, info = P.piano(6, ev, N, {"IJR": _arr(), "IJH": _arr(), "SPY": _arr()}, 10)
    assert ten == [] and info["prima_del_periodo"] == 1


def test_copertura_etf_dell_indice_e_di_arrivo():
    r = lambda ind, cl, arr="": pd.Series({"indice": ind, "classe": cl, "indice_arrivo": arr})
    assert P.etf_di(1, r("400", "pura")) == "IJH" and P.etf_di(1, r("600", "pura")) == "IJR"
    assert P.etf_di(3, r("500", "migrazione_basso", "400")) == "IJH" and P.etf_di(3, r("400", "migrazione_basso", "600")) == "IJR"
    assert P.etf_di(4, r("600", "pura")) == "SPY"
