"""La prova 66 (IEF negli ultimi giorni del mese) senza rete: le finestre (T−3, T) dal solo calendario, il conto fatto a mano (il 98% alla
chiusura di T−3, la parte che segue la rettificata, la vendita alla chiusura di T, i contanti al tasso), nessuno sguardo nel futuro, i
costi (scarto, slittamento, commissioni sulle azioni come scambiate per eccesso, niente prestito) e i costi doppi, le letture dei 3 giorni
e degli altri giorni, lo Sharpe dell'esame oltre i contanti, i campioni e le loro finestre, TLT con la stessa regola, le fermate senza dati,
e il programma intero su dati finti (niente rete, niente prezzi veri)."""
import math
import shutil
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest
import requests

from stock.prove import p001, p063, p066
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

TASSI = pd.Series(3.6, index=[d.date() for d in pd.bdate_range("1990-01-02", "2025-01-31")])
CAL = [date(2020, 1, 24), date(2020, 1, 27), date(2020, 1, 28), date(2020, 1, 29), date(2020, 1, 30), date(2020, 1, 31),
       date(2020, 2, 3)]
RETT = dict(zip(CAL, (100.0, 100.0, 100.0, 101.0, 102.01, 100.99, 100.99)))
SCAMBIATE = dict(zip(CAL, (50.0,) * 7))          # la chiusura come scambiata (con le cedole): conta solo per le azioni


def ib(n: int, prezzo: float, volte: float = 1.0) -> float:
    """Interactive Brokers «fisso» fatto a mano: 0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore."""
    return volte * min(max(1.0, 0.005 * n), 0.01 * n * prezzo)


def conto_a_mano(rett=RETT, costi=p066.COSTI, cassa=None):
    return p066.conto(CAL, rett, SCAMBIATE, contanti(CAL, TASSI) if cassa is None else cassa, costi, p066.finestre_del_mese(CAL))


# --- le finestre dal calendario ---------------------------------------------------------------------------------------------------------
def test_le_finestre_t_meno_3_e_t_dal_solo_calendario():
    cal = [d.date() for d in pd.bdate_range("2020-01-02", "2020-03-03")]
    assert p066.finestre_del_mese(cal) == [(date(2020, 1, 28), date(2020, 1, 31)), (date(2020, 2, 25), date(2020, 2, 28))]
    # marzo non è finito nei dati: niente finestra; un giorno di festa conta all'indietro sul calendario (T−3 il 27 gennaio)
    senza = [d for d in cal if d != date(2020, 1, 30)]
    assert p066.finestre_del_mese(senza)[0] == (date(2020, 1, 27), date(2020, 1, 31))
    # il dicembre 2024 vero: il 25 chiuso, il 24 a orario ridotto; T−3 è il quarto giorno contando all'indietro, T compreso
    dic = [date(2024, 12, d) for d in (19, 20, 23, 24, 26, 27, 30, 31)]
    assert p066.finestre_del_mese(dic) == [(date(2024, 12, 26), date(2024, 12, 31))]
    # il primo mese dei dati con meno di 4 giorni (IEF dal 30 luglio 2002) non ha finestra
    assert p066.finestre_del_mese([date(2002, 7, 30), date(2002, 7, 31), date(2002, 8, 1)]) == []
    assert p066.finestre_del_mese([]) == []


# --- il conto fatto a mano --------------------------------------------------------------------------------------------------------------
def test_il_conto_fatto_a_mano_acquisto_a_t_meno_3_e_vendita_a_t():
    o = conto_a_mano()
    r, pos, reg = o["rendimenti"], o["posizioni"], o["registro"]
    assert list(r.index) == CAL[1:]
    # fino alla chiusura del 28 gennaio tutto in contanti al tasso (DTB3 del giorno prima /360 per giorno di calendario)
    c1 = 100_000 * (1 + 0.036 / 360 * 3)
    assert r[CAL[1]] == pytest.approx(c1 / 100_000 - 1)
    v = c1 * (1 + 0.036 / 360)
    # alla chiusura del 28 (T−3) il 98% del conto in IEF; le azioni dalla chiusura come scambiata (50, non 100), per eccesso
    parte = 0.98 * v
    spesa = ib(math.ceil(parte / 50.0), 50.0) + parte * 3e-4
    c = v - parte - spesa
    assert r[CAL[2]] == pytest.approx((v - spesa) / c1 - 1)               # il costo d'acquisto sta nel giorno T−3
    assert pos.loc[CAL[2], "fondo"] == pytest.approx(parte) and pos.loc[CAL[1], "fondo"] == 0.0
    base = v - spesa
    # 29, 30 e 31 gennaio: la parte segue la rettificata, i contanti (il 2% meno i costi) rendono il tasso
    for g, p, q in ((CAL[3], 100.0, 101.0), (CAL[4], 101.0, 102.01), (CAL[5], 102.01, 100.99)):
        c *= 1 + 0.036 / 360
        parte *= q / p
        if g == CAL[5]:                                                    # alla chiusura di T si vende tutto
            comm_uscita = ib(math.ceil(parte / 50.0), 50.0)
            c, parte = c + parte - comm_uscita - parte * 3e-4, 0.0
        assert r[g] == pytest.approx((c + parte) / base - 1)
        base = c + parte
    assert pos.loc[CAL[5], "fondo"] == 0.0 and pos.loc[CAL[5], "contanti"] == pytest.approx(base)
    assert r[CAL[6]] == pytest.approx(0.036 / 360 * 3)                     # di nuovo tutto in contanti
    assert reg["acquisti"] == 1 and reg["vendite"] == 1 and reg["giorni_dentro"] == 3
    assert reg["commissioni"] == pytest.approx(ib(math.ceil(0.98 * v / 50.0), 50.0) + comm_uscita)
    assert ib(math.ceil(0.98 * v / 50.0), 50.0) == pytest.approx(0.005 * 1961)          # 1961 azioni a 50 dollari


def test_i_costi_doppi_sono_il_doppio_senza_costi_niente_e_niente_prestito():
    v = {nome: 100_000 * (1 + conto_a_mano(costi=c)["rendimenti"]).cumprod() for nome, c in p066.VARIANTI}
    t3 = CAL[2]
    perso, perso2 = v["senza costi"][t3] - v["costi"][t3], v["senza costi"][t3] - v["costi doppi"][t3]
    assert perso > 0 and perso2 == pytest.approx(2 * perso)
    assert v["senza costi"][CAL[1]] == v["costi"][CAL[1]]                  # fuori dalle finestre nessun costo
    assert p066.COSTI.mezzo_scarto == pytest.approx(1e-4) and p066.COSTI.slittamento == pytest.approx(2e-4)
    assert p066.COSTI.prestito_annuo == 0.0 and p066.COSTI.raddoppiati().prestito_annuo == 0.0
    assert p066.COSTI.per_azione == 0.005 and p066.COSTI.minima == 1.0 and p066.COSTI.massima_percentuale == 0.01


def test_nessuno_sguardo_nel_futuro():
    """Le finestre vengono dal solo calendario; cambiare i prezzi dopo un giorno non cambia niente fino a quel giorno, nemmeno l'acquisto
    di T−3 (che non sa come andranno T−2, T−1 e T)."""
    cal = [d.date() for d in pd.bdate_range("2019-12-02", "2020-04-30")]
    rng = np.random.default_rng(66)
    a = dict(zip(cal, 100 * np.exp(np.cumsum(rng.normal(0, 0.005, len(cal))))))
    fin = p066.finestre_del_mese(cal)
    cassa = contanti(cal, TASSI)
    oa = p066.conto(cal, a, a, cassa, p066.COSTI, fin)
    for taglio in (fin[1][0], fin[2][0] + timedelta(days=1)):              # la chiusura di un T−3 e il giorno dopo un altro
        b = {d: (x * (1.3 if d > taglio else 1.0)) for d, x in a.items()}
        assert p066.finestre_del_mese(sorted(b)) == fin
        ob = p066.conto(cal, b, b, cassa, p066.COSTI, fin)
        prima = [d for d in cal[1:] if d <= taglio]
        assert np.allclose(oa["rendimenti"].loc[prima], ob["rendimenti"].loc[prima])
        assert np.allclose(oa["posizioni"].loc[prima].to_numpy(), ob["posizioni"].loc[prima].to_numpy())
        assert not np.allclose(oa["rendimenti"].to_numpy(), ob["rendimenti"].to_numpy())


def test_con_i_prezzi_fermi_senza_costi_rendono_solo_i_contanti():
    cal = [d.date() for d in pd.bdate_range("2020-01-31", "2020-06-30")]
    fermi = dict.fromkeys(cal, 50.0)
    cassa = contanti(cal, TASSI)
    fin = p066.finestre_del_mese(cal)
    o = p066.conto(cal, fermi, fermi, cassa, Costi(), fin)
    dentro = {d for e, u in fin for d in cal if e < d <= u}
    assert len(dentro) == 3 * len(fin) == 15
    r = o["rendimenti"]
    for d in cal[1:]:                                    # nei 3 giorni solo i contanti, circa il 2% del conto, rendono il tasso
        assert r[d] == pytest.approx(cassa[d] * (0.02 if d in dentro else 1.0), rel=1e-3)
    assert (oltre_i_contanti(r, TASSI).iloc[1:] <= 1e-15).all()


# --- le letture dei 3 giorni e degli altri giorni ----------------------------------------------------------------------------------------
def test_le_letture_dei_tre_giorni_e_degli_altri_giorni():
    cal = [d.date() for d in pd.bdate_range("2019-12-31", "2020-03-31")]
    fin = p066.finestre_del_mese(cal)
    dentro = {d for e, u in fin for d in cal if e < d <= u}
    prezzi, x = {}, 100.0
    for d in cal:
        x *= 1.01 if d in dentro else 1.0                                 # +1% in ognuno dei 3 giorni, fermo negli altri
        prezzi[d] = x
    zero = pd.Series(0.0, index=cal[1:])
    lt = p066.lettura_mesi(prezzi, cal, zero, fin)
    assert list(lt["mesi"].index) == [u for _, u in fin] == [date(2020, 1, 31), date(2020, 2, 28), date(2020, 3, 31)]
    assert np.allclose(lt["mesi"]["dentro"], 1.01 ** 3 - 1) and np.allclose(lt["mesi"]["fuori"], 0.0)
    assert lt["mesi"]["giorni_fuori"].tolist() == [cal.index(fin[0][0]), 17, 19]
    assert int(lt["nei_tre"].sum()) == 9 and np.allclose(lt["giorni"][lt["nei_tre"]], 0.01)
    # con i contanti al tasso: oltre i contanti degli stessi giorni, composti
    cassa = contanti(cal, TASSI)
    lt = p066.lettura_mesi(prezzi, cal, cassa, fin)
    e, u = fin[0]
    k_e, k_u = cal.index(e), cal.index(u)
    ci = np.prod(1 + cassa.loc[cal[k_e + 1:k_u + 1]].to_numpy())
    assert lt["mesi"].loc[u, "dentro"] == pytest.approx(1.01 ** 3 - ci)
    assert lt["mesi"].loc[u, "fuori"] == pytest.approx(1 - np.prod(1 + cassa.loc[cal[1:k_e + 1]].to_numpy()))
    a = p066.riassunto(pd.Series([0.01, 0.02, -0.01, 0.03]))
    assert a["media"] == pytest.approx(0.0125) and a["quota"] == 0.75 and a["n"] == 4
    assert a["t"] == pytest.approx(0.0125 / (np.std([0.01, 0.02, -0.01, 0.03], ddof=1) / 2))


# --- lo Sharpe dell'esame oltre i contanti ----------------------------------------------------------------------------------------------
def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    rng = np.random.default_rng(66)
    camp = {}
    for nome, (dal, al) in p066.CAMPIONI.items():
        cal = [d.date() for d in pd.bdate_range(dal - timedelta(days=5), al)]
        cassa = contanti(cal, TASSI)
        rumore = rng.normal(0, 1e-5, len(cassa))
        g = cassa + (rumore - rumore.mean())                           # i soli contanti, con un rumore piccolo e a media zero
        g = g[g.index >= dal]
        spy_r = g * 0 + cassa.mean() + 0.0008 + rng.normal(0, 0.01, len(g))
        tlt = {k: g + rng.normal(0, 1e-3, len(g)) for k in ("costi", "costi doppi", "senza costi")}
        camp[nome] = {"g": {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}, "spy": spy_r, "tlt": {"g": tlt},
                      "ief_sempre": spy_r * 0.3}
    g = camp["ricerca"]["g"]["costi"]
    miscela = pd.Series(rng.normal(3e-4, 0.005, len(g)), index=g.index)
    miscela = miscela[miscela.index >= date(2016, 11, 1)]
    tutte = {"P025_miscela": miscela, "X": pd.Series(rng.normal(0, 0.01, len(g)), index=g.index), p066.SERIE: g}
    c = {"campioni": camp}
    viste = []
    vera = asticella.sharpe_corretto
    try:
        asticella.sharpe_corretto = lambda x, t, **k: viste.append(x) or vera(x, t, **k)
        tutte_o = p066.esami(c, tutte, TASSI)
    finally:
        asticella.sharpe_corretto = vera
    e, mi = camp["ricerca"]["e"], c["mi"]
    assert sr(g) > 10 > sr(camp["ricerca"]["spy"])                     # sui rendimenti grezzi i contanti passerebbero
    assert not e["condizioni"][0] and not e["passa"]                   # oltre i contanti no
    assert e["go"]["costi"].equals(oltre_i_contanti(g, TASSI)) and e["spy_o"].equals(oltre_i_contanti(camp["ricerca"]["spy"], TASSI))
    assert set(tutte_o) == set(tutte) and all(tutte_o[k].equals(oltre_i_contanti(tutte[k].dropna(), TASSI)) for k in tutte)
    o = oltre_i_contanti(g, TASSI)
    assert e["ast"]["t_sharpe"] == pytest.approx(asticella.sharpe(o) * math.sqrt(len(o)))
    assert e["q"] and len(camp["studio"]["e"]["q"]) == 49                # i trimestri da agosto 2003 a ottobre 2015
    assert mi["sr_miscela"] == pytest.approx(sr(oltre_i_contanti(miscela, TASSI)))
    assert mi["corr"] == pytest.approx(float(np.corrcoef(miscela, g.loc[miscela.index])[0, 1])) and mi["entra"] == all(mi["condizioni"])
    # TLT si legge oltre i contanti, senza asticella: due asticelle sole (i due campioni della strategia)
    assert len(viste) == 2
    te = camp["ricerca"]["tlt"]["e"]
    assert te["go"]["costi"].equals(oltre_i_contanti(camp["ricerca"]["tlt"]["g"]["costi"], TASSI))
    assert te["t"] == pytest.approx(asticella.sharpe(te["go"]["costi"]) * math.sqrt(len(te["go"]["costi"])))


# --- i campioni sui dati finti -----------------------------------------------------------------------------------------------------------
def test_i_campioni_le_finestre_e_tlt_con_la_stessa_regola():
    finti = p066.fondi_finti()
    dati, tolti = p066.carica_fondi(finti.__getitem__)
    c = p066.calcola_con(dati, tolti, TASSI)
    ric, stu, p = c["campioni"]["ricerca"], c["campioni"]["studio"], c["dati"]
    assert tolti == {"IEF": 1, "TLT": 0, "SPY": 0}
    assert p["tlt_riempiti"] == {p066.SENZA_TLT_FINTO} and p066.SENZA_PREZZO_FINTO not in p["cal"]
    assert p["cal"][0] == p066.INIZIO_FONDI_FINTO
    for camp, ingresso, primo, ultimo, mesi in ((ric, date(2015, 12, 31), date(2016, 1, 4), date(2024, 12, 31), 108),
                                                (stu, date(2002, 7, 31), date(2002, 8, 1), date(2015, 12, 31), 161)):
        gc = camp["g"]["costi"]
        assert camp["ingresso"] == ingresso and gc.index.min() == primo and gc.index.max() == ultimo
        fin = camp["finestre"]
        assert len(fin) == mesi and len({(u.year, u.month) for _, u in fin}) == mesi and fin[-1][1] == ultimo
        assert all((e.year, e.month) == (u.year, u.month) for e, u in fin)
        cal = camp["cal"]
        k = {d: i for i, d in enumerate(cal)}
        assert all(k[u] - k[e] == 3 for e, u in fin)
        pos = camp["posizioni"]["costi"]
        tenuti = set(pos.index[pos["fondo"] > 0])                          # alla chiusura: da T−3 a T−1
        assert tenuti == {cal[k[e] + j] for e, _ in fin for j in range(3)}
        quota = pos.loc[[e for e, _ in fin], "fondo"] / pos.loc[[e for e, _ in fin], "valore"]
        assert ((quota > 0.98) & (quota < 0.9805)).all()                   # il 98% prima dei costi, che escono dai contanti
        tp = camp["tlt"]["posizioni"]["costi"]
        assert set(tp.index[tp["fondo"] > 0]) == tenuti                     # TLT: le stesse finestre
        assert camp["spy"].index.equals(gc.index)
        # i rendimenti dalla rettificata (le chiusure come scambiate hanno le cedole: servono solo alle azioni)
        e = fin[3][0]
        d1 = cal[k[e] + 1]
        r = p["rett"]["IEF"]
        atteso = 0.98 * (r[d1] / r[e] - 1) + 0.02 * TASSI.iloc[0] / 100 / 360 * (d1 - e).days
        assert camp["g"]["senza costi"][d1] == pytest.approx(atteso)
        r1 = {nome: x.loc[e] for nome, x in camp["g"].items()}
        assert r1["senza costi"] - r1["costi"] > 0.98 * 3e-4 and r1["senza costi"] - r1["costi doppi"] > 0.98 * 6e-4
    assert stu["tlt_riempiti"] == [p066.SENZA_TLT_FINTO]
    assert len(ric["letture"]["mesi"]) == 108 and len(stu["tlt"]["letture"]["mesi"]) == 161


def test_senza_la_chiusura_d_inizio_nel_mese_prima_ci_si_ferma():
    cal = [date(2015, 11, 30), date(2016, 1, 4), date(2016, 1, 5)]
    p = {"cal": cal, "finestre": [], "rett": {"IEF": dict.fromkeys(cal, 1.0), "TLT": dict.fromkeys(cal, 1.0)}}
    with pytest.raises(SystemExit, match="manca la chiusura d'inizio"):
        p066.campione(p, TASSI, *p066.RICERCA)


# --- le fermate ------------------------------------------------------------------------------------------------------------------------
def test_i_prezzi_si_chiedono_con_fondo_yahoo_della_prova_63_e_si_tagliano_al_luglio_2002():
    assert p066.fondo_yahoo is p063.fondo_yahoo
    finti = p066.fondi_finti()
    vecchi = pd.DataFrame({"scambiata": [10.0, 10.0], "rettificata": [10.0, 10.0]}, index=pd.Index([date(2001, 3, 1),
                                                                                                    date(2025, 1, 2)]))
    dati, _ = p066.carica_fondi(lambda s: pd.concat([vecchi, finti[s]]).sort_index())
    for x in dati.values():
        assert x.index.min() >= date(2002, 7, 1) and x.index.max() <= date(2024, 12, 31)


def test_senza_fred_o_yahoo_o_con_dati_monchi_ci_si_ferma(tmp_path, monkeypatch):
    monkeypatch.setattr(p066, "RISULTATI", tmp_path / "P066_risultati.md")
    monkeypatch.setattr(p001, "QUI", tmp_path)

    def rotta(chi):
        def f(*a, **k):
            raise ConnectionError(f"{chi} non risponde")
        return f
    monkeypatch.setattr(p066, "dtb3", rotta("FRED"))
    monkeypatch.setattr(p066, "fondo_yahoo", lambda *a: pytest.fail("prima di Yahoo ci si ferma"))
    with pytest.raises(SystemExit, match="prova 66 fermata.*DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p066.main()
    monkeypatch.setattr(p066, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))          # non copre il 2002-2024
    with pytest.raises(SystemExit, match="DTB3 di FRED.*non copre"):
        p066.main()
    monkeypatch.setattr(p066, "dtb3", lambda: TASSI)
    finti = p066.fondi_finti()

    def con(simbolo, cambia):
        return lambda s: cambia(finti[s].copy()) if s == simbolo else finti[s]
    monkeypatch.setattr(p066, "fondo_yahoo", rotta("Yahoo"))
    with pytest.raises(SystemExit, match="IEF di Yahoo.*Yahoo non risponde"):
        p066.main()
    casi = [("TLT", lambda x: x[x.index >= date(2002, 8, 1)], "TLT di Yahoo.*non copre"),          # il luglio 2002 manca
            ("SPY", lambda x: x[x.index <= date(2020, 1, 1)], "SPY di Yahoo.*non copre"),
            ("IEF", lambda x: x.assign(scambiata=x["scambiata"].where(x.index != date(2010, 6, 1), 0.0)), "IEF di Yahoo.*non positivi"),
            ("TLT", lambda x: pd.concat([x, x.iloc[[100]]]), "TLT di Yahoo.*giorni doppi"),
            ("IEF", lambda x: x[(x.index < date(2012, 3, 1)) | (x.index > date(2012, 3, 20))], "giorni di IEF.*buchi di più di 10"),
            ("TLT", lambda x: x[(x.index < date(2019, 3, 1)) | (x.index > date(2019, 3, 20))], "giorni di TLT.*buchi di più di 10")]
    for simbolo, cambia, messaggio in casi:
        monkeypatch.setattr(p066, "fondo_yahoo", con(simbolo, cambia))
        with pytest.raises(SystemExit, match=messaggio):
            p066.main()
    assert not (tmp_path / "P066_risultati.md").exists() and not (tmp_path / "serie").exists()
    tassi, fonte = p066.tassi_dei_buoni(finta=True)                                                 # la prova locale: niente FRED
    assert (tassi == 2.0).all() and "finto" in fonte


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P066_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)                         # carica_serie e salva_serie: nella cartella finta
    monkeypatch.setattr(p066, "RISULTATI", tmp_path / "P066_risultati.md")
    finti = p066.fondi_finti()
    monkeypatch.setattr(p066, "fondo_yahoo", finti.__getitem__)
    monkeypatch.setattr(p066, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p066.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p066, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p066.main()

    c = tenuto["c"]
    gc = c["campioni"]["ricerca"]["g"]["costi"]
    misc = p001.carica_serie()["P025_miscela"]
    salvata = pd.read_csv(tmp_path / "serie" / f"{p066.SERIE}.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy()) and len(salvata) == len(gc)          # con i costi e i contanti al tasso
    comuni = misc.index.intersection(gc.index)
    m = pd.read_csv(tmp_path / "serie" / f"{p066.SERIE_MISCELA}.csv", index_col=0)["rendimento"]
    assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    # l'asticella: 2 esami (2016-2024 e agosto 2002-2015), sempre lo stesso conto: le serie di prima più le 2 della prova; TLT no
    assert len(viste) == 2
    for cand, tutte in viste:
        assert set(tutte) == prima | {p066.SERIE, p066.SERIE_MISCELA}
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(gc, TASSI).to_numpy())
    assert np.allclose(viste[0][1]["P025_miscela"].to_numpy(), oltre_i_contanti(misc, TASSI).to_numpy())
    testo = (tmp_path / "P066_risultati.md").read_text()
    for pezzo in ("# Prova 66 — risultati", "ambiguità chiuse così", "nessuno sguardo nel futuro", "## I dati", "**Esito da sola**",
                  "Esito della miscela", "L'alfa contro lo SPY", "Sharpe contro quello dello SPY come differenza", "Senza il mese migliore",
                  "Correlazione con lo SPY", "nei 3 giorni", "negli altri giorni del mese", "2016-2018 (dentro il campione dello studio)",
                  "2019-2024 (dopo lo studio)", "prima dell'ora dell'indice alle 16:00", "14 gennaio 2021 – 2024", "Anno per anno",
                  "**Il 2022 a parte**", "* **2022 (il crollo", "TLT con la stessa regola, 2016-2024", "TLT con la stessa regola, agosto 2002",
                  "agosto 2002-2015", "## Esito", "Nel conto: 2 prove", "I costi pagati",
                  "giorni di IEF senza TLT (presi con la chiusura prima): 1 (2010-03-15)", "IEF 1, TLT 0, SPY 0"):
        assert pezzo in testo, pezzo
    esame = testo.split("## L'esame da sola")[1].split("## Esito")[0]
    assert "nan" not in esame


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p066, "RISULTATI", tmp_path / "P066_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "fondo_yahoo", "salva_serie"):
        monkeypatch.setattr(p066, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete e niente file"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p066.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P066_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima


# --- dalla revisione del 5 dicembre 2026 ------------------------------------------------------------------------------------------------
def test_un_giorno_dello_spy_che_manca_a_ief_a_fine_mese_ferma_il_programma():
    finti = p066.fondi_finti()
    # il 28 febbraio 2019 (T) manca a IEF: T e T−3 si sposterebbero senza dirlo
    senza = {**finti, "IEF": finti["IEF"].drop(date(2019, 2, 28))}
    dati, tolti = p066.carica_fondi(senza.__getitem__)
    with pytest.raises(SystemExit, match="IEF non ha 1 giorni di borsa dello SPY negli ultimi 4 giorni di un mese.*2019-02-28"):
        p066.prepara(dati, tolti)
    # anche T−3 (il 25 febbraio 2019)
    senza = {**finti, "IEF": finti["IEF"].drop(date(2019, 2, 25))}
    with pytest.raises(SystemExit, match="2019-02-25"):
        p066.prepara(*p066.carica_fondi(senza.__getitem__))
    # a metà mese si conta e basta
    senza = {**finti, "IEF": finti["IEF"].drop(date(2019, 2, 12))}
    p = p066.prepara(*p066.carica_fondi(senza.__getitem__))
    assert p["spy_senza_ief"] == [p066.SENZA_PREZZO_FINTO, date(2019, 2, 12)]
    assert (date(2019, 2, 25), date(2019, 2, 28)) in p["finestre"]
    # i dati finti di sempre: nessun giorno dello SPY manca a IEF (la rettificata vuota del 5 maggio 2005 si conta)
    p = p066.prepara(*p066.carica_fondi(finti.__getitem__))
    assert p["spy_senza_ief"] == [p066.SENZA_PREZZO_FINTO]


def test_l_ultimo_giorno_dei_dati_deve_essere_il_31_dicembre_2024():
    finti = p066.fondi_finti()
    for s in ("IEF", "TLT", "SPY"):
        corti = {**finti, s: finti[s][finti[s].index <= date(2024, 12, 27)]}
        with pytest.raises(SystemExit, match=f"{s} di Yahoo.*non copre"):
            p066.carica_fondi(corti.__getitem__)


def test_la_vendita_a_t_con_i_costi_doppi():
    oc, o2 = conto_a_mano(costi=p066.COSTI), conto_a_mano(costi=p066.COSTI.raddoppiati())
    t = CAL[5]
    parte_c = oc["posizioni"].loc[CAL[4], "fondo"] * RETT[t] / RETT[CAL[4]]
    parte_2 = o2["posizioni"].loc[CAL[4], "fondo"] * RETT[t] / RETT[CAL[4]]
    vendita_c = oc["posizioni"].loc[CAL[4], "contanti"] * (1 + 0.036 / 360) + parte_c
    vendita_2 = o2["posizioni"].loc[CAL[4], "contanti"] * (1 + 0.036 / 360) + parte_2
    spesa_c = vendita_c - oc["posizioni"].loc[t, "valore"]
    spesa_2 = vendita_2 - o2["posizioni"].loc[t, "valore"]
    n = math.ceil(parte_c / 50.0)
    assert spesa_c == pytest.approx(ib(n, 50.0) + parte_c * 3e-4)
    assert spesa_2 == pytest.approx(ib(math.ceil(parte_2 / 50.0), 50.0, 2.0) + parte_2 * 6e-4)
    assert o2["registro"]["vendite"] == 1 and o2["posizioni"].loc[t, "fondo"] == 0.0


def test_un_giorno_senza_tlt_su_t_meno_3_o_su_t_prende_la_chiusura_prima():
    finti = p066.fondi_finti()
    e, u = date(2019, 2, 25), date(2019, 2, 28)
    senza = {**finti, "TLT": finti["TLT"].drop([e, u])}
    p = p066.prepara(*p066.carica_fondi(senza.__getitem__))
    assert {e, u} <= p["tlt_riempiti"] and (e, u) in p["finestre"]
    prima_e, prima_u = date(2019, 2, 22), date(2019, 2, 27)
    assert p["rett"]["TLT"][e] == finti["TLT"].loc[prima_e, "rettificata"]
    assert p["rett"]["TLT"][u] == finti["TLT"].loc[prima_u, "rettificata"]
    camp = p066.campione(p, TASSI, *p066.RICERCA)
    assert {e, u} <= set(camp["tlt_riempiti"])
    pos = camp["tlt"]["posizioni"]["costi"]
    assert pos.loc[e, "fondo"] > 0 and pos.loc[u, "fondo"] == 0.0


def test_l_uragano_sandy_compra_il_24_ottobre_2012():
    finti = p066.fondi_finti()
    chiusi = [date(2012, 10, 29), date(2012, 10, 30)]
    senza = {s: x.drop([d for d in chiusi if d in x.index]) for s, x in finti.items()}
    p = p066.prepara(*p066.carica_fondi(senza.__getitem__))
    assert (date(2012, 10, 24), date(2012, 10, 31)) in p["finestre"]
    assert p["spy_senza_ief"] == [p066.SENZA_PREZZO_FINTO]           # chiusi per tutti e due: il confronto non scatta


def test_ief_tenuto_sempre_si_legge_accanto():
    finti = p066.fondi_finti()
    c = p066.calcola_con(*p066.carica_fondi(finti.__getitem__), TASSI)
    tutte = {"P025_miscela": c["campioni"]["ricerca"]["g"]["costi"] * 0.5}
    p066.esami(c, {**tutte, p066.SERIE: c["campioni"]["ricerca"]["g"]["costi"]}, TASSI)
    for camp in c["campioni"].values():
        x = camp["ief_sempre"]
        r = finti["IEF"]["rettificata"]
        d = x.index[10]
        k = list(r.index).index(d)
        assert x[d] == pytest.approx(r.iloc[k] / r.iloc[k - 1] - 1)
        assert np.allclose(camp["ief_sempre_o"].to_numpy(), oltre_i_contanti(x, TASSI).to_numpy())
    righe = p066.righe_ief_sempre(c)
    assert len(righe) == 2 and all("IEF tenuto sempre" in r for r in righe)
