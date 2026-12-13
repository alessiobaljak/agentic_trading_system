"""Controlli della prova 32 su dati inventati (nessuna rete, nessun file di dati). Lancio: python3 -m pytest stock/ricerca/prova_032 -q"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_032 import griglia, motore as mo
from stock.ricerca.prova_032.lettore_ptr import parse_ptr_text


def pannello_finto(T=300, N=30, r_titolo=0.01, r_spy=0.0) -> mo.Pannello:
    date = pd.bdate_range("2016-01-04", periods=T)
    R = np.full((T, N), r_titolo)
    AJ = 100 * np.cumprod(1 + R, axis=0)
    spy = 100 * np.cumprod(np.full(T, 1 + r_spy))
    return mo.Pannello(date=date, simboli=np.array([f"T{i}" for i in range(N)]), AJ=AJ, RAW=AJ.copy(), DOLL=np.full((T, N), 5e6), R=R,
                       RANGO=np.full((T, N), 50.0), spy=spy, R_spy=np.full(T, r_spy), cal=np.r_[1, np.diff(date.values).astype("timedelta64[D]").astype(int)],
                       i0=0)


def eventi(P, righe):
    """righe: (ticker, depositato) -> DataFrame come quello di eventi.py."""
    return pd.DataFrame([{"membro": f"M{i}", "ticker": t, "tipo": "P", "depositato": pd.Timestamp(d), "doc_id": str(i), "importo": 1001.0,
                          "solo_membro": True, "data_operazione": pd.Timestamp(d) - pd.Timedelta(days=20), "ritardo_giorni": 20} for i, (t, d) in enumerate(righe)])


def test_griglia_18_varianti_5_famiglie():
    g = griglia.griglia()
    assert len(g) == 18 and len({x["famiglia"] for x in g}) == 5
    assert sum(x["famiglia"][0] == "D" for x in g) == 2


def test_il_segnale_e_dopo_il_deposito_e_l_ordine_un_giorno_dopo():
    P = pannello_finto()
    ev = eventi(P, [("T0", "2016-01-15"), ("T1", "2016-01-16")])      # venerdi' e sabato
    e, _ = mo.prepara_eventi(ev, P)
    assert P.date[e["f"].iloc[0]] == pd.Timestamp("2016-01-18") and P.date[e["e"].iloc[0]] == pd.Timestamp("2016-01-19")
    assert P.date[e["f"].iloc[1]] == pd.Timestamp("2016-01-18")      # sabato: il lunedi'
    e2, _ = mo.prepara_eventi(ev, P, stretto=False)
    assert P.date[e2["f"].iloc[0]] == pd.Timestamp("2016-01-15")
    e5, _ = mo.prepara_eventi(ev, P, ritardo=5)
    assert e5["e"].iloc[0] == e5["f"].iloc[0] + 5


def test_orologio_che_riparte_senza_raddoppiare_il_peso():
    P = pannello_finto()
    ev = eventi(P, [("T0", "2016-02-01"), ("T0", "2016-02-08")])
    e, _ = mo.prepara_eventi(ev, P)
    A = mo.attive(e, 21, P.R.shape)
    primo, secondo = e["e"].iloc[0], e["e"].iloc[1]
    assert A[primo:secondo + 21, 0].all() and not A[secondo + 21, 0] and A[:, 0].sum() == secondo + 21 - primo
    r = mo.simula(e, 21, 1, P)
    assert r["esposizione"].max() == pytest.approx(2 * mo.PESO)            # un 5% sul titolo e un 5% opposto in SPY, mai di piu'


def test_oltre_20_titoli_i_pesi_si_riducono():
    P = pannello_finto(N=30)
    ev = eventi(P, [(f"T{i}", "2016-02-01") for i in range(25)])
    e, _ = mo.prepara_eventi(ev, P)
    r = mo.simula(e, 21, 1, P)
    assert r["esposizione"].max() == pytest.approx(2.0, rel=1e-9)           # somma lunga 100% + copertura 100%


def test_guadagno_solo_dopo_l_ordine_e_per_H_giorni():
    P = pannello_finto(r_titolo=0.01, r_spy=0.0)
    ev = eventi(P, [("T0", "2016-02-01")])
    e, _ = mo.prepara_eventi(ev, P)
    r = mo.simula(e, 21, 1, P)
    guad = r["lordo"][r["lordo"] != 0]
    assert len(guad) == 21 and r["lordo"].index[r["lordo"] != 0][0] == P.date[e["e"].iloc[0] + 1]
    assert guad.sum() == pytest.approx(21 * 0.05 * 0.01)
    # il lato inverso (vendite) con il titolo che sale perde
    assert mo.simula(e, 21, -1, P)["lordo"].sum() == pytest.approx(-21 * 0.05 * 0.01)
    assert r["netta"].sum() < r["senza_costi"].sum()                        # i costi pesano


def test_posizioni_aperte_alla_fine_si_chiudono_il_31_dicembre():
    P = pannello_finto(T=60)
    ev = eventi(P, [("T0", "2016-03-01")])
    e, _ = mo.prepara_eventi(ev, P)
    assert mo.attive(e, 63, P.R.shape)[-1, 0]                               # grezzo: ancora aperta
    r = mo.simula(e, 63, 1, P)
    assert r["esposizione"].iloc[-1] == 0


def test_buon_passato_non_guarda_nel_futuro():
    P = pannello_finto(T=400)
    # 10 acquisti dello stesso membro: il loro rendimento a 63 sedute e' noto solo 63 sedute dopo l'ingresso
    righe = [{"membro": "A", "ticker": "T0", "tipo": "P", "depositato": P.date[10 + i], "doc_id": f"d{i}", "importo": 1001.0, "solo_membro": True,
              "data_operazione": P.date[5], "ritardo_giorni": 5} for i in range(10)]
    righe.append({**righe[0], "depositato": P.date[40], "doc_id": "x"})          # troppo presto: i 10 non hanno ancora il rendimento
    righe.append({**righe[0], "depositato": P.date[200], "doc_id": "y"})         # tardi: i rendimenti sono noti
    ev = pd.DataFrame(righe)
    P.R_spy[:] = -0.0005; P.spy[:] = 100 * np.cumprod(1 + P.R_spy)               # il titolo (+1%) batte lo SPY
    e, _ = mo.prepara_eventi(ev, P)
    e = e.assign(in_periodo=True)
    sel = mo.buon_passato(e[e["filtro_ok"]], e, P)
    assert set(sel["doc_id"]) >= {"y"} and "x" not in set(sel["doc_id"])


def test_gruppo_serve_un_altro_membro_entro_30_sedute():
    P = pannello_finto(T=300)
    ev = pd.DataFrame([
        {"membro": "A", "ticker": "T0", "tipo": "P", "depositato": P.date[10], "doc_id": "1", "importo": 1001.0, "solo_membro": True, "data_operazione": P.date[5], "ritardo_giorni": 5},
        {"membro": "A", "ticker": "T0", "tipo": "P", "depositato": P.date[20], "doc_id": "2", "importo": 1001.0, "solo_membro": True, "data_operazione": P.date[5], "ritardo_giorni": 5},
        {"membro": "B", "ticker": "T0", "tipo": "P", "depositato": P.date[30], "doc_id": "3", "importo": 1001.0, "solo_membro": True, "data_operazione": P.date[5], "ritardo_giorni": 5},
        {"membro": "C", "ticker": "T0", "tipo": "P", "depositato": P.date[200], "doc_id": "4", "importo": 1001.0, "solo_membro": True, "data_operazione": P.date[5], "ritardo_giorni": 5}])
    e, _ = mo.prepara_eventi(ev, P)
    e["in_periodo"] = True
    sel = mo.gruppo(e[e["filtro_ok"]], e)
    assert list(sel["doc_id"]) == ["3"]            # solo B entra (A da solo no, C dopo troppo tempo)


def test_il_periodo_chiuso_non_si_vede():
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(pd.Series(0, index=pd.to_datetime(["2024-12-31", "2025-01-02"])))


def test_lettore_di_un_rapporto():
    t = ("Name: Hon. Prova Esempio\nStatus: Member\nState/District: CA01\n"
         "ID Owner Asset Transaction Date Notification Amount\n"
         "SP Apple Inc. (AAPL) [ST] P 01/05/2020 01/20/2020 $1,001 - $15,000\n"
         "JT Alpha Fund (ZZZZ) [MF] S 01/06/2020 01/20/2020 $15,001 - $50,000\n"
         "   Tesla Inc. (TSLA) [ST] S (partial) 01/07/2020 01/20/2020 $50,001 - $100,000\n"
         "Digitally Signed: Hon. Prova Esempio , 01/25/2020\n")
    righe = parse_ptr_text(t)["rows"]
    st = [r for r in righe if r["asset_type"] == "ST"]
    assert len(righe) == 3 and len(st) == 2
    assert st[0]["ticker"] == "AAPL" and st[0]["owner"] == "SP" and st[0]["amount_low"] == 1001 and st[0]["type"] == "P"
    assert st[1]["type"] == "S (partial)" and st[1]["amount_low"] == 50001 and st[1]["owner"] == ""
