"""La misura 75 (i giorni nuovi dal 1° ottobre 2026 e il demo contro le sue regole), senza rete: il percentile delle finestre, il beta,
la segnalazione con le due condizioni, le tolleranze del confronto con il demo (uguali / 0,02 / 2 punti), la partenza del 1° ottobre, il
controllo che blocca i rendimenti prima del 1° ottobre, la lettura del diario archiviato (le righe vere del repository) e il conto intero
con prezzi finti, senza scrivere nel repository."""
from datetime import date

import numpy as np
import pandas as pd
import pytest

from stock.prove import m075
from stock.simulatore.costi import Costi
from stock.strategie.tendenza import strategia_calma

NY = "America/New_York"
FESTE = {date(2026, 9, 7), date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1), date(2027, 1, 18)}


def _cal(dal="2025-11-03", al="2027-01-29", feste=FESTE):
    return [x.date() for x in pd.date_range(dal, al, freq="B") if x.date() not in feste]


CAL = _cal()


# --- il percentile, il beta, le finestre, la segnalazione --------------------------------------------------------------------------
def test_il_percentile_conta_le_finestre_piu_basse_e_meta_dei_pari():
    assert m075.percentile(3.0, [1, 2, 3, 4]) == pytest.approx(62.5)
    assert m075.percentile(0.0, [1, 2]) == 0.0
    assert m075.percentile(5.0, [1, 2]) == 100.0
    assert m075.percentile(2.0, [1, np.nan, 3]) == pytest.approx(50.0)      # i buchi non contano
    assert np.isnan(m075.percentile(float("nan"), [1, 2]))
    assert np.isnan(m075.percentile(1.0, []))


def test_il_beta_e_la_pendenza_sullo_spy():
    x = np.array([0.01, -0.02, 0.03, 0.0, -0.01])
    assert m075.beta(2 * x + 0.001, x) == pytest.approx(2.0)
    assert m075.beta(np.zeros(5), x) == 0.0                                   # tutta in contanti: beta zero
    assert np.isnan(m075.beta(x, np.full(5, 0.01)))                           # lo SPY fermo: niente beta
    fermo = np.full(3, 0.1)                                                   # valori uguali: varianza minuscola ma non zero
    assert ((fermo - fermo.mean()) ** 2).sum() > 0
    assert np.isnan(m075.beta([0.01, -0.02, 0.03], fermo))
    assert np.isnan(m075.beta(x[:3], x))
    y = np.array([0.02, 0.0, 0.01, -0.01, 0.0])
    assert m075.beta(y, x) == pytest.approx(np.cov(x, y)[0, 1] / np.var(x, ddof=1))


def test_le_finestre_di_n_sedute_una_per_giorno_di_partenza_sui_giorni_in_comune():
    giorni = [date(2020, 1, k) for k in (2, 3, 6, 7, 8, 9)]
    r = pd.Series([0.05, 0.01, 0.02, -0.01, 0.0, 0.03], index=giorni)
    spy = pd.Series([0.0, 0.01, 0.01, -0.01, 0.02], index=giorni[1:])       # il primo giorno senza lo SPY resta fuori
    f = m075.finestre(r, spy, 3)
    assert list(f.index) == giorni[1:4]
    assert f["guadagno"].iloc[0] == pytest.approx(1.01 * 1.02 * 0.99 - 1)
    assert f["spy"].iloc[0] == pytest.approx(1.0 * 1.01 * 1.01 - 1)
    assert f["differenza"].iloc[0] == pytest.approx(f["guadagno"].iloc[0] - f["spy"].iloc[0])
    # il beta di ogni finestra lascia fuori il suo primo giorno, come sui giorni nuovi: la finestra dal 7 al 9 gennaio usa l'8 e il 9
    assert f["beta"].iloc[2] == pytest.approx(m075.beta([0.0, 0.03], [-0.01, 0.02]))
    assert np.isnan(f["beta"].iloc[0])                                        # il 6 e il 7 gennaio lo SPY è fermo (0,01 e 0,01)
    with pytest.raises(ValueError):
        m075.finestre(r, spy, 6)
    with pytest.raises(ValueError):
        m075.finestre(r, spy, 2)                                              # il beta vuole almeno due giorni dopo il primo
    piatto = pd.Series([0.1] * 5, index=giorni[1:])                           # lo SPY fermo: niente beta, anche con l'arrotondamento
    assert m075.finestre(r, piatto, 3)["beta"].isna().all()
    assert m075.guadagni_finestre(r, 6)[0] == pytest.approx(np.prod(1 + r.to_numpy()) - 1)


def _passato():
    return pd.DataFrame({"differenza": np.linspace(-0.10, 0.10, 101), "beta": np.linspace(0.2, 0.6, 101)})


def test_la_segnalazione_con_le_due_condizioni():
    fin = _passato()
    p5, b5, b95 = np.quantile(fin["differenza"], 0.05), np.quantile(fin["beta"], 0.05), np.quantile(fin["beta"], 0.95)
    s = m075.segnalazione(0.0, 0.4, fin)
    assert not s["da_guardare"] and s["motivi"] == []
    assert s["p5_differenza"] == pytest.approx(p5) and (s["beta_5"], s["beta_95"]) == pytest.approx((b5, b95))
    assert m075.segnalazione(p5 - 1e-6, 0.4, fin)["motivi"] == ["differenza sotto il 5° percentile"]       # condizione 1
    assert not m075.segnalazione(p5, 0.4, fin)["da_guardare"]                                             # «sotto»: stretto
    assert m075.segnalazione(0.0, b95 + 1e-6, fin)["motivi"] == ["beta fuori dal 5°-95°"]                 # condizione 2, sopra
    assert m075.segnalazione(0.0, b5 - 1e-6, fin)["da_guardare"]                                          # condizione 2, sotto
    assert not m075.segnalazione(0.0, b5, fin)["da_guardare"]
    assert len(m075.segnalazione(-0.5, 5.0, fin)["motivi"]) == 2                                          # basta una: qui tutte e due
    s = m075.segnalazione(0.0, float("nan"), fin)                                                       # non calcolabile: avviso
    assert not s["da_guardare"] and s["motivi"] == [] and s["avvisi"] == ["beta non calcolabile"]
    s = m075.segnalazione(-0.5, float("nan"), fin)                                                      # la condizione 1 vale lo stesso
    assert s["da_guardare"] and s["motivi"] == ["differenza sotto il 5° percentile"]


def test_il_beta_dei_giorni_nuovi_lascia_fuori_il_giorno_d_ingresso():
    giorni = [date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 5), date(2026, 10, 6)]
    spy = pd.Series([0.03, 0.01, -0.02, 0.01], index=giorni)
    g = pd.Series([-0.05, 0.02, -0.04, 0.02], index=giorni)                   # il 1° ottobre dall'apertura: va contro lo SPY
    x = m075.numeri(g, spy, pd.Series(1.0, index=giorni), pd.Series(True, index=giorni), 1)
    assert x["beta"] == pytest.approx(2.0) and x["beta_dal"] == date(2026, 10, 2)
    assert x["guadagno"] == pytest.approx(np.prod(1 + g.to_numpy()) - 1)    # guadagno e differenza dal 1° ottobre
    assert x["differenza"] == pytest.approx(x["guadagno"] - (np.prod(1 + spy.to_numpy()) - 1))


# --- le tolleranze del confronto con il demo ---------------------------------------------------------------------------------------
def test_la_calma_della_prima_sera_entro_0_02():
    assert m075.esito_calma(None, 0.7239, 0.7239 + 0.0199, False, True)[0] == "uguale"
    assert m075.esito_calma(None, 0.7239, 0.7239 - 0.0201, False, True)[0] == "oltre"
    assert m075.esito_calma(None, 0.7239, float("nan"), False, True)[0] == "non confrontabile"


def test_la_calma_cambiata_dal_demo_entro_0_02_e_oltre_la_soglia():
    assert m075.esito_calma(0.7239, 0.5065, 0.5065 + 0.019, True, False)[0] == "uguale"
    assert m075.esito_calma(0.7239, 0.5065, 0.5065 + 0.021, True, False)[0] == "oltre"
    # cambiata sotto la soglia del 10% (|0,72 − 0,65| × 0,98 < 0,10): la regola non la cambia
    assert m075.esito_calma(0.72, 0.65, 0.65, True, False)[0] == "oltre"


def test_la_calma_tenuta_dal_demo_va_bene_se_la_ricerca_resta_dentro_la_soglia_con_la_tolleranza():
    limite = 0.4474 + 0.10 / 0.98 + 0.02
    assert m075.esito_calma(0.4474, 0.4474, limite - 1e-6, True, False)[0] == "uguale"
    assert m075.esito_calma(0.4474, 0.4474, limite + 1e-3, True, False)[0] == "oltre"
    assert m075.esito_calma(0.4474, 0.4474, 0.4474 - 0.10 / 0.98 - 0.02 + 1e-6, True, False)[0] == "uguale"
    assert m075.esito_calma(0.4474, 0.4474, float("nan"), True, False)[0] == "non confrontabile"


def test_il_margine_dell_arrotondamento_a_4_decimali_della_calma():
    # un cambio appena sotto la soglia con la quota del diario, ma dentro con l'arrotondamento: non è «oltre»
    h = round(0.5 + 0.10 / 0.98 - 0.00002, 4)
    assert abs(h - 0.5) * 0.98 <= 0.10 < (abs(h - 0.5) + 0.00005) * 0.98
    assert m075.esito_calma(0.5, h, h, True, False)[0] == "uguale"
    assert m075.esito_calma(0.5, 0.5 + 0.09, 0.59, True, False)[0] == "oltre"                    # sotto la soglia anche col margine
    # nelle sere senza cambio il margine si toglie dalla distanza dalla soglia
    q = 0.4474 + 0.10 / 0.98 + 0.02 + 0.00004
    assert m075.esito_calma(0.4474, 0.4474, q, True, False)[0] == "uguale"


def test_la_calma_non_cambia_nelle_sere_senza_decisione():
    assert m075.esito_calma(0.7239, 0.7239, float("nan"), False, False)[0] == "uguale"
    assert m075.esito_calma(0.7239, 0.70, float("nan"), False, False)[0] == "oltre"


def test_l_ampiezza_quota_uguale_e_membri_entro_2_punti():
    assert m075.esito_ampiezza(None, 0.98, 0.665, 66.5, False, True)[0] == "uguale"
    assert m075.esito_ampiezza(0.98, 0.98, 0.587, 60.6, True, False)[0] == "uguale"          # 1,9 punti
    assert m075.esito_ampiezza(0.98, 0.98, 0.585, 60.6, True, False)[0] == "oltre"           # 2,1 punti
    assert m075.esito_ampiezza(0.98, 0.49, 0.62, float("nan"), True, False)[0] == "oltre"    # la quota deve essere uguale
    assert m075.esito_ampiezza(0.98, 0.49, 0.499, 50.0, True, False)[0] == "uguale"          # 49,9%: sotto il 50%, 0,49
    assert m075.esito_ampiezza(0.98, 0.98, 0.499, 50.0, True, False)[0] == "oltre"           # a un decimo dal 50%, ma quota diversa
    assert m075.esito_ampiezza(0.98, 0.98, float("nan"), float("nan"), False, False)[0] == "uguale"
    assert m075.esito_ampiezza(0.98, 0.49, float("nan"), float("nan"), False, False)[0] == "oltre"
    assert m075.esito_ampiezza(0.98, 0.98, float("nan"), 60.6, True, False)[0] == "non confrontabile"


def test_l_ampiezza_sotto_il_90_per_cento_dei_membri_non_si_confronta():
    e = m075.esito_ampiezza(0.98, 0.98, 0.606, 60.6, True, False, (452, 503))                 # 89,9%
    assert e[0] == "non confrontabile" and "452" in e[1]
    e = m075.esito_ampiezza(0.98, 0.98, 0.606, 60.6, True, False, (453, 503))                 # 90,1%
    assert e[0] == "uguale" and "453 titoli validi su 503" in e[1]


def test_le_sere_di_decisione_della_ricerca():
    assert m075.decisioni_ricerca(date(2026, 11, 25), CAL) == {"calma": False, "ampiezza": False}   # il 26 è festa, il 27 si lavora
    assert m075.decisioni_ricerca(date(2026, 11, 27), CAL) == {"calma": True, "ampiezza": False}
    assert m075.decisioni_ricerca(date(2026, 11, 30), CAL) == {"calma": False, "ampiezza": True}    # lunedì, ultimo di novembre
    assert m075.decisioni_ricerca(date(2026, 12, 31), CAL) == {"calma": True, "ampiezza": True}     # il 1° gennaio è festa
    assert m075.fine_mese_fra(CAL, date(2026, 10, 1), date(2026, 12, 4)) == [date(2026, 10, 30), date(2026, 11, 30)]


def test_la_banca_centrale_della_ricerca_alla_sera():
    com = [date(2026, 10, 28)]
    assert m075.fed_ricerca(date(2026, 10, 27), CAL, com) == 1.0
    assert m075.fed_ricerca(date(2026, 10, 28), CAL, com) == 0.0
    assert m075.fed_ricerca(date(2026, 10, 26), CAL, com) == 0.0


# --- la partenza del 1° ottobre -------------------------------------------------------------------------------------------------------
def test_la_partenza_del_primo_ottobre():
    assert m075.giorno_partenza(CAL) == date(2026, 9, 30)                       # la sera degli ordini della partenza
    assert m075.giorno_calma_partenza(CAL) == date(2026, 9, 25)                 # l'ultimo giorno di borsa della settimana prima
    assert m075.giorno_ampiezza_partenza(CAL) == date(2026, 9, 30)              # l'ultimo giorno di borsa di settembre
    assert m075.giorno_calma_partenza(_cal(feste=FESTE | {date(2026, 9, 25)})) == date(2026, 9, 24)
    assert m075.giorno_ampiezza_partenza(_cal(feste=FESTE | {date(2026, 9, 30)})) == date(2026, 9, 29)
    assert m075.fed_alla_partenza(CAL, m075.COMUNICATI) == "fuori"               # comunicati del 16 settembre e del 28 ottobre
    with pytest.raises(ValueError, match="vigilia"):
        m075.fed_alla_partenza(CAL, [date(2026, 10, 2)])                          # il 1° ottobre sarebbe la vigilia
    with pytest.raises(ValueError, match="vigilia"):
        m075.fed_alla_partenza(CAL, [date(2026, 10, 1)])                          # o il giorno del comunicato


def _barre(dal, al, seme=1):
    giorni = [d for d in CAL if date.fromisoformat(dal) <= d <= date.fromisoformat(al)]
    rng = np.random.default_rng(seme)
    chiusa = 400 * np.cumprod(1 + rng.normal(0, 0.012, len(giorni)))
    aperta = chiusa * (1 + rng.normal(0, 0.003, len(giorni)))
    idx = pd.DatetimeIndex([pd.Timestamp(d.isoformat(), tz=NY) for d in giorni]).tz_convert("UTC")
    df = pd.DataFrame({"open": aperta, "high": np.maximum(aperta, chiusa) * 1.002, "low": np.minimum(aperta, chiusa) * 0.998,
                       "close": chiusa, "dividendo": 0.0, "frazionamento": 1.0}, index=idx)
    return df, pd.Series(chiusa, index=giorni)


def test_la_calma_entra_all_apertura_del_primo_ottobre_con_la_quota_della_settimana_prima():
    df, rett = _barre("2026-08-03", "2026-10-09")
    partenza, g_calma = m075.giorno_partenza(CAL), m075.giorno_calma_partenza(CAL)
    q0 = m075.quota_calma(rett, g_calma)
    strat = m075.con_partenza(strategia_calma("SPY", CAL, rett), "SPY", partenza, q0 * m075.QUOTA)
    out = m075.simula_giornaliera("P015_SPY", "SPY", df, strat, Costi(), 1.5, partenza)
    g = out["g"]
    assert g.index[0] == date(2026, 10, 1) and min(g.index) >= m075.PRIMO
    azioni = int(np.floor(q0 * 0.98 * m075.CAPITALE / rett[partenza]))
    k = list(rett.index).index(date(2026, 10, 1))
    ap, ch = df["open"].iloc[k], df["close"].iloc[k]
    assert g.iloc[0] == pytest.approx(azioni * (ch - ap) / m075.CAPITALE)    # dall'apertura del 1° ottobre, senza costi qui
    assert out["investito"].iloc[0] and out["espo"].iloc[0] == pytest.approx(azioni * ch / (m075.CAPITALE + azioni * (ch - ap)))
    assert out["ordini"] >= 1


def test_l_ampiezza_entra_con_la_decisione_di_fine_settembre():
    df, rett = _barre("2026-08-03", "2026-10-09", seme=2)
    partenza = m075.giorno_partenza(CAL)
    serie = pd.Series({date(2026, 9, 30): 0.45})
    from stock.strategie import ampiezza as amp
    strat = m075.con_partenza(amp.strategia("SPY", CAL, serie), "SPY", partenza, m075.quota_ampiezza(0.45))
    out = m075.simula_giornaliera("P016_SPY", "SPY", df, strat, Costi(), 1.0, partenza)
    azioni = int(np.floor(0.49 * m075.CAPITALE / rett[partenza]))
    k = list(rett.index).index(date(2026, 10, 1))
    assert out["g"].iloc[0] == pytest.approx(azioni * (df["close"].iloc[k] - df["open"].iloc[k]) / m075.CAPITALE)
    assert out["ordini"] == 1


# --- il periodo chiuso resta chiuso ---------------------------------------------------------------------------------------------------
def test_nessun_rendimento_prima_del_primo_ottobre():
    with pytest.raises(m075.PeriodoChiuso):
        m075.solo_giorni_nuovi(pd.Series([0.01, 0.02], index=[date(2026, 9, 30), date(2026, 10, 1)]), "x")
    assert len(m075.solo_giorni_nuovi(pd.Series([0.01], index=[date(2026, 10, 1)]), "x")) == 1
    with pytest.raises(m075.PeriodoChiuso):
        m075.solo_passato_di_ricerca(pd.Series([0.01], index=[date(2025, 1, 2)]), "x")
    assert len(m075.solo_passato_di_ricerca(pd.Series([0.01], index=[date(2024, 12, 31)]), "x")) == 1
    valore = pd.Series([m075.CAPITALE, 100_500.0], index=[date(2026, 9, 30), date(2026, 10, 1)])
    m075.controlla_partenza("x", valore, [date(2026, 10, 1)])
    with pytest.raises(m075.PeriodoChiuso, match="non è il capitale"):
        m075.controlla_partenza("x", pd.Series([99_000.0, 100_500.0], index=valore.index), [date(2026, 10, 1)])
    with pytest.raises(m075.PeriodoChiuso, match="ordini eseguiti"):
        m075.controlla_partenza("x", valore, [date(2026, 9, 30)])


def test_la_partenza_non_compra_prima_della_sera_del_30_settembre():
    df, rett = _barre("2026-08-03", "2026-10-09", seme=3)
    sempre = lambda giorno, storia, stato: [("SPY", m075.Ordine(10, "mercato"))]  # noqa: E731  (comprerebbe ogni sera)
    strat = m075.con_partenza(sempre, "SPY", date(2026, 9, 30), 0.5)
    assert strat(date(2026, 9, 25), None, None) == []
    # una simulazione che parte prima della sera della partenza si ferma
    with pytest.raises(RuntimeError, match="manca la barra"):
        m075.simula_giornaliera("x", "SPY", df[df.index > pd.Timestamp("2026-10-01", tz="UTC")], strat, Costi(), 1.0,
                                date(2026, 9, 30))


def test_la_prova_7_non_parte_con_barre_prima_del_primo_ottobre():
    t = pd.date_range("2026-09-30 13:30", periods=3, freq="min", tz="UTC")
    seduta = pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "dividendo": 0.0}, index=t)
    with pytest.raises(m075.PeriodoChiuso):
        m075.simula_p007("SPY", seduta, set(), pd.DataFrame(), [])


def test_i_tipi_d_archivio_sono_nuovi():
    assert {m075.TIPO_GIORNO, m075.TIPO_AZIONI, m075.TIPO_MINUTI}.isdisjoint(m075.TIPI_VIETATI)
    assert m075.TIPO_AZIONI.startswith("azioni")                                  # `archivio.carica` legge la colonna delle date


# --- la calma, le posizioni ---------------------------------------------------------------------------------------------------------
def test_la_quota_della_calma_e_quella_del_demo():
    from stock.avanti import miscela
    _, rett = _barre("2026-08-03", "2026-10-30", seme=4)
    for g in (date(2026, 9, 25), date(2026, 10, 16), date(2026, 10, 30)):
        assert m075.quota_calma(rett, g) == pytest.approx(miscela.quota_calma(rett.loc[:g]))
    assert np.isnan(m075.quota_calma(rett, date(2026, 10, 31)))                   # sabato: niente chiusura quel giorno
    assert np.isnan(m075.quota_calma(rett, date(2026, 8, 20)))                    # meno di 22 chiusure
    assert m075.quota_ampiezza(0.5) == 0.98 and m075.quota_ampiezza(0.4999) == 0.49


def test_le_posizioni_di_ogni_giorno_e_i_giorni_investiti():
    giorni = [date(2026, 9, 30), date(2026, 10, 1), date(2026, 10, 2), date(2026, 10, 5)]
    es = pd.DataFrame({"giorno": [date(2026, 10, 1), date(2026, 10, 5)], "quantita": [10.0, -10.0]})
    pos = m075.posizioni_giornaliere(es, giorni, pd.Series({date(2026, 10, 2): 2.0}))
    assert list(pos) == [0.0, 10.0, 20.0, 10.0]                                  # il frazionamento raddoppia le azioni
    chiusure = pd.Series([1.0, 2.0, 1.0, 1.0], index=giorni)
    valore = pd.Series([100.0, 100.0, 100.0, 100.0], index=giorni)
    espo, inv = m075.esposizione_e_investiti(pd.Series([0.0, 10.0, 10.0, 0.0], index=giorni), chiusure, valore)
    assert list(espo) == pytest.approx([0.0, 0.2, 0.1, 0.0])
    assert list(inv) == [False, True, True, True]                                # venduto all'apertura: investito quel giorno


# --- il diario archiviato e il confronto ------------------------------------------------------------------------------------------
def test_la_lettura_del_diario_archiviato():
    d = m075.leggi_diario(m075.DIARIO_ARCHIVIO)
    assert len(d) == 18 and set(d["comando"]) == {"sera"}
    assert d["giorno"].iloc[0] == date(2026, 11, 11) and d["giorno"].iloc[-1] == date(2026, 12, 4)
    assert dict(zip(d.loc[d["ampiezza_decisa"], "giorno"], d.loc[d["ampiezza_decisa"], "ampiezza_pct"])) == {
        date(2026, 11, 11): 66.5, date(2026, 11, 30): 60.6}
    assert set(d.loc[d["calma_decisa"], "giorno"]) == {date(2026, 11, 11), date(2026, 11, 13), date(2026, 11, 20), date(2026, 11, 27),
                                                      date(2026, 12, 4)}
    assert not d["calma_in_ritardo"].any() and not d["ampiezza_in_ritardo"].any()
    assert (d.loc[d["giorno"] == date(2026, 11, 27), ["calma_SPY", "calma_QQQ"]].to_numpy() == [[0.5065, 0.3342]]).all()


def _uguali(d):
    """Le quote della ricerca uguali a quelle tenute dal demo in ogni sera."""
    calma = {(g, s): float(r[f"calma_{s}"]) for _, r in d.iterrows() for g in [r["giorno"]] for s in m075.INDICI}
    return calma, {date(2026, 11, 11): 0.665, date(2026, 11, 30): 0.606}


def test_il_demo_uguale_alle_regole_ha_solo_le_differenze_della_partenza():
    d = m075.leggi_diario(m075.DIARIO_ARCHIVIO)
    calma, amp_ = _uguali(d)
    c = m075.confronta_diario(d, calma, amp_, CAL, m075.COMUNICATI)
    assert c["sere"] == 18 and len(c["righe"]) == 18 and c["non_confrontabili"] == [] and c["mancanti"] == []
    assert c["differenze"] == []                                     # la partenza dell'11 novembre sta in una sezione sua
    assert {(x["voce"], x["esito"]) for x in c["partenza"] if x["esito"] == "oltre"} == {("decisione (calma)", "oltre"),
                                                                                       ("decisione (ampiezza)", "oltre")}
    assert all(x["giorno"] == date(2026, 11, 11) for x in c["partenza"])


def test_il_demo_che_sbaglia_una_quota_si_vede_in_una_sera():
    d = m075.leggi_diario(m075.DIARIO_ARCHIVIO)
    calma, amp_ = _uguali(d)
    calma[(date(2026, 11, 27), "SPY")] = 0.55             # cambiata a 0,5065 ma la regola dice 0,55: oltre 0,02
    calma[(date(2026, 11, 20), "QQQ")] = 0.60             # tenuta 0,4474 ma la regola l'avrebbe cambiata
    amp_[date(2026, 11, 30)] = 0.49                       # la regola dice 0,49 (e 49% contro 60,6%)
    c = m075.confronta_diario(d, calma, amp_, CAL, m075.COMUNICATI)
    oltre = {(x["giorno"], x["voce"]): x for x in c["differenze"]}
    assert set(oltre) == {(date(2026, 11, 27), "calma SPY"), (date(2026, 11, 20), "calma QQQ"), (date(2026, 11, 30), "ampiezza")}
    assert "l'avrebbe cambiata" in oltre[(date(2026, 11, 20), "calma QQQ")]["spiega"]
    assert "meno di 2 punti dal 50%" in oltre[(date(2026, 11, 30), "ampiezza")]["causa"]
    assert oltre[(date(2026, 11, 27), "calma SPY")]["causa"] == m075.NON_TROVATA


def test_le_sere_mancanti():
    d = m075.leggi_diario(m075.DIARIO_ARCHIVIO)
    calma, amp_ = _uguali(d)
    senza = d[~d["giorno"].isin([date(2026, 11, 18), date(2026, 11, 20)])].reset_index(drop=True)
    c = m075.confronta_diario(senza, calma, amp_, CAL, m075.COMUNICATI)
    assert c["mancanti"] == [date(2026, 11, 18), date(2026, 11, 20)]
    # il 18 non è una sera di decisione: si scrive e basta; il 20 (venerdì) sì: conta come differenza
    assert [(x["giorno"], x["voce"], x["causa"]) for x in c["differenze"]] == [
        (date(2026, 11, 20), "decisione (calma)", m075.NON_TROVATA)]


def test_la_sera_mancante_ripresa_in_ritardo_non_conta_ma_la_decisione_in_ritardo_si():
    d = m075.leggi_diario(m075.DIARIO_ARCHIVIO)
    calma, amp_ = _uguali(d)
    d = d[d["giorno"] != date(2026, 11, 27)].copy()                 # il venerdì 27 manca: il demo riprende la calma lunedì 30
    k = d.index[d["giorno"] == date(2026, 11, 30)][0]
    d.loc[k, "note"] = "calma decisa in ritardo: la sera di fine settimana era saltata; calma {'SPY': 0.5065}; ampiezza 60.6%"
    d.loc[k, ["calma_decisa", "calma_in_ritardo"]] = True
    calma[(date(2026, 11, 30), "SPY")], calma[(date(2026, 11, 30), "QQQ")] = 0.5065, 0.3342
    c = m075.confronta_diario(d.reset_index(drop=True), calma, amp_, CAL, m075.COMUNICATI)
    assert c["mancanti"] == [date(2026, 11, 27)]
    assert [(x["giorno"], x["voce"]) for x in c["differenze"]] == [(date(2026, 11, 30), "decisione (calma)")]
    assert c["differenze"][0]["causa"].startswith("calma decisa in ritardo")
    mancante = next(r for r in c["righe"] if r["giorno"] == date(2026, 11, 27))
    assert mancante["mancante"] and mancante["esiti"][0][1] == "ripresa"


def test_la_causa_dell_elenco_dei_membri_letto_dopo_quella_sera():
    d = m075.leggi_diario(m075.DIARIO_ARCHIVIO)
    calma, amp_ = _uguali(d)
    amp_[date(2026, 11, 30)] = 0.57                                  # 57% contro 60,6%: oltre 2 punti, la quota resta 0,98
    info = m075.info_elenchi([date(2026, 11, 11), date(2026, 11, 30)], None, "2026-12-01", (7, 6))
    c = m075.confronta_diario(d, calma, amp_, CAL, m075.COMUNICATI, elenchi=info)
    assert [x["causa"] for x in c["differenze"]] == [
        "elenco dei membri letto dopo quella sera (il 2026-12-01; all'ultima lettura entrati 7, usciti 6 titoli)"]
    info = m075.info_elenchi([date(2026, 11, 30)], None, "2026-11-27", (7, 6))  # letto prima: non spiega niente
    c = m075.confronta_diario(d, calma, amp_, CAL, m075.COMUNICATI, elenchi=info)
    assert [x["causa"] for x in c["differenze"]] == [m075.NON_TROVATA]
    ricerca = m075.info_elenchi([date(2026, 11, 30)], (lambda g: [], date(2026, 12, 31)), "2026-12-01", (7, 6))
    assert ricerca[date(2026, 11, 30)]["fonte"] == "ricerca"


def test_la_banca_centrale_della_vigilia_si_confronta():
    d = m075.leggi_diario(m075.DIARIO_ARCHIVIO)
    calma, amp_ = _uguali(d)
    c = m075.confronta_diario(d, calma, amp_, CAL, [date(2026, 11, 17)])      # il 16 sarebbe la vigilia: il demo dice fuori
    assert [(x["giorno"], x["voce"]) for x in c["differenze"] if x["voce"] == "banca centrale"] == [(date(2026, 11, 16), "banca centrale")]


def test_il_valore_del_demo_contro_la_miscela_a_tavolino():
    d = pd.DataFrame({"giorno": [date(2026, 11, 11), date(2026, 11, 12), date(2026, 11, 12), date(2026, 11, 16)],
                      "comando": "sera", "valore": [100.0, 100.0, 101.0, 99.99]})
    m = pd.Series([0.01, 0.02, -0.01, 0.005], index=[date(2026, 11, 11), date(2026, 11, 12), date(2026, 11, 13), date(2026, 11, 16)])
    v = m075.valori_a_confronto(d, m)
    assert [x["giorno"] for x in v] == [date(2026, 11, 12), date(2026, 11, 16)]
    assert v[0]["demo"] == pytest.approx(0.01) and v[0]["tavolino"] == pytest.approx(0.02)     # l'ultima riga del 12
    assert v[1]["giorni_tavolino"] == 2 and v[1]["tavolino"] == pytest.approx(0.99 * 1.005 - 1)
    assert v[1]["tavolino_dall_inizio"] == pytest.approx(1.02 * 0.99 * 1.005 - 1)
    assert v[1]["demo_dall_inizio"] == pytest.approx(-0.0001)


# --- i titoli dell'ampiezza, i dividendi, la fine dei dati -------------------------------------------------------------------------
def test_i_titoli_che_contano_nell_ampiezza():
    giorni = _cal("2026-01-02", "2026-12-31")
    rett = {"A": pd.Series(np.arange(len(giorni)) + 1.0, index=giorni),
            "B": pd.Series(np.arange(len(giorni)) + 1.0, index=giorni),
            "C": pd.Series(np.arange(150) + 1.0, index=giorni[-150:])}        # solo 150 chiusure: non conta
    g = giorni[-1]
    assert m075.conteggi_ampiezza(rett, lambda x: ["A", "B", "C", "D"], [g]) == {g: (2, 4)}   # D senza prezzi
    assert m075.conteggi_ampiezza({}, lambda x: ["A"], [g]) == {g: (0, 1)}


def test_gli_avvisi_sui_dividendi_staccati_e_non_pagati():
    az = pd.DataFrame({"data": [date(2026, 9, 19), date(2026, 12, 18), date(2026, 12, 21)], "tipo": "dividendo",
                       "rapporto": 1.0, "importo": 1.8})
    pagati = pd.DataFrame({"simbolo": ["SPY", "SPY"], "stacco": [date(2026, 9, 19), date(2026, 12, 18)],
                           "pagamento": [date(2026, 10, 31), date(2027, 1, 30)], "importo": 1.8})
    a = m075.avvisi_dividendi({"SPY": az, "QQQ": None}, pagati, date(2026, 12, 21), date(2026, 12, 22))
    assert len(a) == 2                                                        # il 19 settembre è prima della finestra
    assert "staccato il 2026-12-18 e pagato il 2027-01-30" in a[0]
    assert "2026-12-21 senza data di pagamento" in a[1]
    assert m075.avvisi_dividendi({"SPY": az}, pagati, date(2026, 12, 4), date(2026, 12, 6)) == []
    assert "non letta" in m075.avvisi_dividendi({"SPY": az}, None, date(2026, 12, 21), date(2026, 12, 22))[0]


def test_i_dati_devono_arrivare_all_ultima_seduta():
    _, rett = _barre("2026-11-02", "2026-12-04")
    t = pd.date_range("2026-12-04 14:30", periods=3, freq="min", tz="UTC")
    seduta = pd.DataFrame({"close": 1.0}, index=t)
    indici = {s: (None, rett) for s in m075.INDICI}
    minuti = {s: (seduta, set()) for s in m075.INDICI}
    m075.controlla_fine_dei_dati(indici, minuti, date(2026, 12, 4))
    with pytest.raises(RuntimeError, match="barre al giorno di SPY arrivano al 2026-12-04"):
        m075.controlla_fine_dei_dati(indici, minuti, date(2026, 12, 7))
    corto = {s: (None, rett.loc[:date(2026, 12, 3)]) for s in m075.INDICI}
    with pytest.raises(RuntimeError, match="barre al giorno"):
        m075.controlla_fine_dei_dati(corto, minuti, date(2026, 12, 4))
    ieri = {s: (seduta.set_axis(t - pd.Timedelta(days=1)), set()) for s in m075.INDICI}
    with pytest.raises(RuntimeError, match="barre al minuto della seduta di SPY arrivano al 2026-12-03"):
        m075.controlla_fine_dei_dati(indici, ieri, date(2026, 12, 4))


# --- i membri, l'ultima seduta, il file dei risultati -------------------------------------------------------------------------------
def test_l_elenco_della_ricerca_se_copre_il_giorno_altrimenti_quello_del_demo():
    ricerca = (lambda g: ["AAA", "BBB"], date(2026, 10, 15))
    demo = (["CCC"], "2026-11-27")
    e = m075.elenchi_dei_membri([date(2026, 9, 30), date(2026, 10, 15), date(2026, 10, 30)], ricerca, demo)
    assert e[date(2026, 9, 30)][0] == ["AAA", "BBB"] and e[date(2026, 10, 15)][0] == ["AAA", "BBB"]
    assert e[date(2026, 10, 30)][0] == ["CCC"] and "letto il 2026-11-27" in e[date(2026, 10, 30)][1]
    assert m075.elenchi_dei_membri([date(2026, 9, 30)], None, demo)[date(2026, 9, 30)][0] == ["CCC"]


def test_l_ultima_seduta_chiusa_vuole_16_minuti_dopo_il_dopo_borsa():
    cal = pd.DataFrame({"chiusura": [pd.Timestamp("2026-12-03 16:00", tz=NY), pd.Timestamp("2026-12-04 16:00", tz=NY)]},
                       index=[date(2026, 12, 3), date(2026, 12, 4)])
    assert m075.ultima_seduta_chiusa(cal, pd.Timestamp("2026-12-04 16:16", tz=NY)) == date(2026, 12, 3)
    assert m075.ultima_seduta_chiusa(cal, pd.Timestamp("2026-12-04 20:15", tz=NY)) == date(2026, 12, 3)
    assert m075.ultima_seduta_chiusa(cal, pd.Timestamp("2026-12-04 20:16", tz=NY)) == date(2026, 12, 4)
    assert m075.ultima_seduta_chiusa(cal, pd.Timestamp("2026-12-07 14:00", tz="UTC")) == date(2026, 12, 4)


def test_le_rifatte_si_aggiungono_in_cima():
    prima = m075.in_cima(["## Rifatta del 2026-12-07 10:00 UTC: x", "", "Serie da guardare: P015_SPY, P016_QQQ.", ""], None)
    assert prima.startswith(m075.TITOLO) and prima.count(m075.TITOLO) == 1
    dopo = m075.in_cima(["## Rifatta del 2026-12-14 10:00 UTC: y", "", "Serie da guardare: nessuna.", ""], prima)
    assert dopo.count(m075.TITOLO) == 1
    assert dopo.index("2026-12-14") < dopo.index("2026-12-07")
    assert m075.segnalate_prima(prima) == ("2026-12-07 10:00", ["P015_SPY", "P016_QQQ"])
    assert m075.segnalate_prima(dopo) == ("2026-12-14 10:00", [])
    assert m075.segnalate_prima(None) is None
    assert m075.in_cima(["## Rifatta"], "testo vecchio").endswith("testo vecchio")


# --- il conto intero con prezzi finti -------------------------------------------------------------------------------------------
def test_il_conto_intero_con_prezzi_finti(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(m075, "DIARIO_NUOVO", tmp_path / "nessuno.csv")
    c = m075.calcola(m075.FonteFinta(adesso=pd.Timestamp("2026-12-07 14:00", tz="UTC"), membri=25))
    giorni = [d for d in m075.FonteFinta().calendario(date(2026, 10, 1), date(2026, 12, 4)).index]
    assert c["al"] == date(2026, 12, 4) and c["dal"] == date(2026, 10, 1) and c["n"] == len(giorni)
    for k in m075.PARTI:
        assert min(c["parti"][k]["g"].index) == m075.PRIMO and len(c["parti"][k]["g"]) == c["n"]
    assert c["parti"]["P007_SPY"]["ordini"] == 2                                  # il comunicato del 28 ottobre: entra ed esce
    assert set(c["confronto"]) == set(m075.SERIE) and all(c["confronto"][k]["n"] == c["n"] for k in m075.SERIE)
    assert c["demo"][0]["sere"] == 18 and c["demo"][0]["breve"] == "archivio" and c["demo"][0]["mancanti"] == []
    assert all(x["giorno"] == date(2026, 11, 11) for x in c["demo"][0]["partenza"])
    assert set(c["conteggi_tavolino"]) == {date(2026, 9, 30), date(2026, 10, 30), date(2026, 11, 30)}
    assert c["conteggi_tavolino"][date(2026, 9, 30)] == (25, 25) and c["avvisi_dividendi"] == []
    assert c["nuovi"]["P015_SPY"]["beta_dal"] == date(2026, 10, 2)
    assert (tmp_path / "dati" / "SPY" / f"{m075.TIPO_GIORNO}.csv.gz").exists()
    assert not (tmp_path / "dati" / "SPY" / "1Day_raw.csv.gz").exists()
    righe = m075.testo(c)
    assert righe[0].startswith("## Rifatta del") and any(r.startswith("Serie da guardare:") for r in righe)
    assert len(m075.schermo(c)) <= 19
