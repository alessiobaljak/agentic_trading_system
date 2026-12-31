"""Prove su dati inventati del programma delle prove 341 e 342. Uso: python3 -m pytest research/programma7/trecentoquarantunesima_prove.py -q"""
import numpy as np
import pytest

from research.programma7 import trecentoquarantunesima as p

n = 200
T = 10                      # minuto del riempimento


def griglia(prezzo=100.0):
    g = {k: np.full(n, prezzo) for k in "ohlc"}
    g["q"] = np.full(n, 10_000.0)
    g["n"] = np.full(n, 5)
    return g


def coppia(taglia=None, f_prezzo=100.0, base="XRP"):
    c = p.Coppia("XRPBUSD", base, "BUSD", griglia(f_prezzo), griglia(f_prezzo), {}, {}, taglia)
    c.R[:] = f_prezzo
    c.ammessa[:] = True
    return c


def scambi(*righe):
    """righe = (minuto, prezzo, quantità)"""
    a = np.array(righe, float).reshape(-1, 3)
    return p.Scambi(a[:, 0].astype(int), a[:, 1], a[:, 2])


def buco(c, t=T, basso=98.0):
    c.g["l"][t] = basso
    return c


def test_ordine_rifiutato_se_il_minuto_apre_oltre():
    c = buco(coppia())
    s = scambi((T, 98.0, 100))
    c.g["o"][T] = 98.5                              # apre proprio al livello (100 x (1 - 1,5%))
    assert p.operazione(c, s, T, 1, 0.015) is None
    assert (T, 1) not in c.candidati(0.015)
    c.g["o"][T] = 99.0
    assert p.operazione(c, s, T, 1, 0.015) is not None
    assert (T, 1) in c.candidati(0.015)


def test_riempimento_con_il_volume():
    c = buco(coppia())
    # ordine: 100/98,5 = 1,0152 monete; 5 volte = 500 dollari oltre il livello, non al livello
    assert p.operazione(c, scambi((T, 98.0, 5.0)), T, 1, 0.015) is None          # 490 dollari
    assert p.operazione(c, scambi((T, 98.0, 5.2)), T, 1, 0.015)["pin"] == pytest.approx(98.5)
    assert p.operazione(c, scambi((T, 98.5, 1000)), T, 1, 0.015) is None          # al livello non conta
    assert p.operazione(c, scambi((T, 98.0, 5.2)), T, 1, 0.015, volte=20) is None


def test_copertura_alla_chiusura_del_minuto_e_in_ritardo():
    c = buco(coppia())
    c.f["c"][T], c.f["c"][T + 1] = 99.5, 99.0
    c.fc[T], c.fc[T + 1] = 99.5, 99.0
    s = scambi((T, 98.0, 100))
    assert p.operazione(c, s, T, 1, 0.015)["f_in"] == 99.5
    assert p.operazione(c, s, T, 1, 0.015, ritardo=1)["f_in"] == 99.0
    op = p.operazione(c, s, T, 1, 0.015)
    assert op["q"] == op["qf"] and op["q"] * op["pin"] == pytest.approx(100)


def test_uscita_a_limite():
    c = buco(coppia())
    c.g["o"][T + 1:] = 99.0
    c.g["h"][T + 1:] = 99.0
    c.g["h"][T + 3] = 100.5
    s = scambi((T, 98.0, 100), (T + 3, 100.2, 0.5))                              # 50 dollari: non basta
    assert p.operazione(c, s, T, 1, 0.015)["tipo"] == "scadenza"
    op = p.operazione(c, scambi((T, 98.0, 100), (T + 3, 100.2, 2)), T, 1, 0.015)
    assert (op["tipo"], op["x"], op["pout"], op["f_out"]) == ("limite", T + 3, 100.0, 100.0)


def test_uscita_a_mercato_se_apre_oltre():
    c = buco(coppia())
    c.g["o"][T + 1] = 100.4
    c.f["o"][T + 1] = 100.1
    s = scambi((T, 98.0, 100))
    op = p.operazione(c, s, T, 1, 0.015)
    assert (op["tipo"], op["x"], op["pout"], op["f_out"]) == ("apertura", T + 1, 100.4, 100.1)
    op = p.operazione(c, s, T, 1, 0.015, al_livello=True)
    assert (op["tipo"], op["pout"]) == ("limite", 100.0)


def test_sessanta_minuti():
    c = buco(coppia())
    for k in "ohlc":
        c.g[k][T + 1:] = 99.0
    c.g["o"][T + 61] = 98.8
    op = p.operazione(c, scambi((T, 98.0, 100)), T, 1, 0.015)
    assert (op["tipo"], op["x"], op["pout"]) == ("scadenza", T + 61, 98.8)


def test_gemello_senza_piu_dati():
    c = buco(coppia())
    for k in "ohlc":
        c.g[k][T + 1:] = 99.0
    c.ultimo = T + 5
    op = p.operazione(c, scambi((T, 98.0, 100)), T, 1, 0.015)
    assert (op["tipo"], op["x"], op["pout"]) == ("fine_dati", T + 5, 99.0)


def test_vendita_speculare():
    c = coppia()
    c.g["h"][T] = 102.0
    for k in "ohlc":
        c.g[k][T + 1:] = 101.0
    c.g["l"][T + 2] = 99.0
    op = p.operazione(c, scambi((T, 102.0, 100), (T + 2, 99.5, 5)), T, -1, 0.015)
    assert (op["tipo"], op["x"]) == ("limite", T + 2) and op["pin"] == pytest.approx(101.5)


def test_spese():
    c = coppia()
    vuoto = (np.array([], np.int64), np.array([]))
    op = {"t": T, "x": T + 3, "lato": 1, "q": 1.0, "qf": 1.0, "contratti": None, "pin": 98.5, "f_in": 100.0, "tipo": "limite", "pout": 100.0, "f_out": 100.0}
    r = p.conto(c, op, vuoto, vuoto)
    assert r["lordo"] == pytest.approx(1.5)
    assert r["spese"] == pytest.approx(98.5 * .0002 + 100 * .0002 + 200 * (.0005 + .0002))
    r = p.conto(c, op | {"tipo": "scadenza"}, vuoto, vuoto)
    assert r["spese"] == pytest.approx(98.5 * .0002 + 100 * .0025 + 200 * .0007)
    r = p.conto(c, op | {"tipo": "apertura"}, vuoto, vuoto)
    assert r["spese"] == pytest.approx(98.5 * .0002 + 100 * .0007 + 200 * .0007)


def test_funding_delle_due_gambe():
    c = coppia()
    T0 = np.array([p.G0 + T + 2])
    op = {"t": T, "x": T + 3, "lato": 1, "q": 1.0, "qf": 1.0, "contratti": None, "pin": 98.5, "f_in": 100.0, "tipo": "limite", "pout": 100.0, "f_out": 100.0}
    r = p.conto(c, op, (T0, np.array([0.001])), (T0, np.array([0.0004])))
    assert r["funding"] == pytest.approx(-0.1 + 0.04)                             # il rialzista paga, il ribassista incassa
    r = p.conto(c, op | {"x": T + 1}, (T0, np.array([0.001])), (T0, np.array([0.0004])))
    assert r["funding"] == 0


def test_contratto_in_moneta_quantita_e_funding_mancante():
    c = coppia(taglia=10.0)
    c.filtro_f = {"passo_a_mercato": 0.1, "valore_minimo": 5.0}
    assert p.quantita(c, 98.5) == (pytest.approx(100 / 98.5), pytest.approx(1.0), 10)
    buco(c)
    assert p.operazione(c, scambi((T, 98.0, 49)), T, 1, 0.015) is None            # servono 50 contratti
    assert p.operazione(c, scambi((T, 98.0, 50)), T, 1, 0.015) is not None
    ora = (p.G0 // 480 + 1) * 480 - p.G0                                          # primo regolamento dopo l'inizio della griglia
    vuoto = (np.array([], np.int64), np.array([]))
    op = {"t": ora - 2, "x": ora + 2, "lato": 1, "q": 1.0, "qf": 1.0, "contratti": 10, "pin": 98.5, "f_in": 100.0, "tipo": "limite", "pout": 100.0, "f_out": 100.0}
    lunga = coppia(taglia=10.0)
    lunga.fc = np.full(1000, 100.0)
    lunga.g = {k: np.full(1000, 100.0) for k in "ohlcqn"}
    r = p.conto(lunga, op, vuoto, vuoto)
    assert r["funding"] == pytest.approx(-0.05 - 0.05) and r["funding_presunti"] == 2     # mancano tutti e due i lati
    assert p.conto(lunga, op, vuoto, vuoto, 0.0015)["funding"] == pytest.approx(-0.15 - 0.05)


def test_tetto_di_coppie_e_una_per_moneta():
    ops = [{"t": 5, "x": 20, "lato": 1, "coppia": f"c{i:02d}", "moneta": f"m{i}"} for i in range(12)]
    assert len(p.seleziona(ops)) == 12                                            # stesso minuto: valgono tutti
    dopo = {"t": 6, "x": 9, "lato": 1, "coppia": "z", "moneta": "z"}
    assert len(p.seleziona(ops + [dopo])) == 12                                   # 12 aperte: nessun ordine nuovo
    a = {"t": 5, "x": 20, "lato": 1, "coppia": "a", "moneta": "a"}
    assert len(p.seleziona([a, a | {"t": 20}, a | {"t": 21, "x": 30}])) == 2


def test_settimane():
    import pandas as pd
    s = p.settimane(pd.Series({p.minuto("2021-01-04") // 1440: 10.0, p.minuto("2024-12-30") // 1440: 99.0}))
    assert len(s) == 208 and s.iloc[0] == pytest.approx(0.01) and s.sum() == pytest.approx(0.01)


def test_conto_ai_prezzi_peggiori_e_riassunto():
    import pandas as pd
    c = buco(coppia(), basso=90.0)
    vuoto = (np.array([], np.int64), np.array([]))
    op = {"t": T, "x": T + 3, "lato": 1, "q": 1.0, "qf": 1.0, "contratti": None, "pin": 98.5, "f_in": 100.0, "tipo": "limite", "pout": 100.0,
          "f_out": 100.0, "etichetta": "BUSD", "insieme": False, "moneta": "XRP"}
    r = p.conto(c, op, vuoto, vuoto)
    assert r["peggio"] == pytest.approx(-8.5)
    d = pd.DataFrame([r])
    giorni = pd.Series({(p.G0 + T + 3) // 1440: r["netto"]})
    out = p.riassunto(d, giorni, p.settimane(giorni))
    assert out["entrate"] == 1 and out["anni"]["2020"]["entrate"] == 1 and out["lordo_massimo"] == 200


def test_guadagno_di_tutte_le_gambe_e_venduto():
    c = coppia()
    vuoto = (np.array([], np.int64), np.array([]))
    op = {"t": T, "x": T + 3, "lato": -1, "q": 2.0, "qf": 2.0, "contratti": None, "pin": 101.5, "f_in": 100.0, "tipo": "limite", "pout": 100.0, "f_out": 101.0}
    r = p.conto(c, op, vuoto, vuoto)
    assert r["lordo"] == pytest.approx(3.0 + 2.0)                                # venduto 2 a 101,5 e ricomprato a 100; fratello da 100 a 101
    assert r["netto"] == pytest.approx(r["lordo"] - r["spese"] + r["funding"])


def test_copertura_al_passo_piu_vicino_e_garanzia():
    c = coppia(taglia=100.0, base="BTC")
    c.filtro_f = {"passo_a_mercato": 0.001, "valore_minimo": 50.0}
    assert p.quantita(c, 60_000.0)[1] == pytest.approx(0.002)                     # 0,00167 al più vicino
    assert p.quantita(c, 16_000.0)[1] == pytest.approx(0.006)
    assert p.quantita(c, 250_000.0) is None                                       # al passo più vicino fa zero
    assert p.quantita_garanzia(c, 29_000.0) == pytest.approx(0.002)               # 50 dollari, per eccesso
    c.filtro_f = {"passo_a_mercato": 1.0, "valore_minimo": 5.0}
    assert p.quantita_garanzia(c, 3.0) == pytest.approx(4.0)                      # 10 dollari


def test_venti_giorni_e_tabella():
    import pandas as pd
    giorni = [1] * 3 + list(range(2, 30))
    d = pd.DataFrame({"t": [g * 1440 for g in giorni]})
    assert len(p.venti_giorni(d)) == 31 - 3 - 19
    d = pd.DataFrame([{"t": 5, "x": 9, "lato": -1, "coppia": "a", "moneta": "a"}, {"t": 5, "x": 7, "lato": 1, "coppia": "a", "moneta": "a"}])
    assert p.seleziona_tabella(d)["lato"].tolist() == [1]                         # stesso minuto: vale l'acquisto


def test_esame_sulla_serie_settimanale():
    import pandas as pd
    from research.programma6 import asticella
    giorni = pd.Series({g: (3.0 if g % 3 else -1.0) for g in range(p.minuto("2021-01-04") // 1440, p.minuto("2024-12-30") // 1440)})
    w = p.settimane(giorni)
    altra = w * np.random.default_rng(0).normal(size=len(w))          # il raggruppamento vuole almeno due serie
    e = asticella.esame(None, ["x"], base=({"x": w, "y": altra}, []))["candidate"]["x"]["in_vigore"]
    assert set(e["per_anno"]) == {2021, 2022, 2023, 2024} and e["ogni_anno_positivo"] and e["t"] > 3 and e["probabilita"] > 0.8


def test_lettura_delle_colonne_del_funding(tmp_path, monkeypatch):
    (tmp_path / "f" / "um").mkdir(parents=True)
    (tmp_path / "f" / "um" / "XRPUSDT.csv").write_text("ms,ore,tasso\n1609459200008,8,0.0001\n1609488000000,8,-0.0002\n")
    monkeypatch.setattr(p, "DATI", tmp_path)
    m, r = p.funding_di("um", "XRPUSDT")
    assert m.tolist() == [p.minuto("2021-01-01"), p.minuto("2021-01-01") + 480] and r.tolist() == [0.0001, -0.0002]
    (tmp_path / "f" / "um" / "XRPUSDT.csv").write_text("ms,ore,tasso\n1609459200008,0.0001,8\n")
    with pytest.raises(AssertionError):
        p.funding_di("um", "XRPUSDT")
