"""Test del caricatore dei fatti della SEC (`stock/dati/fatti_sec.py`) e delle tabelle delle città (`stock/dati/sedi.py`), senza rete: dati
finti nel formato `companyfacts` della SEC. Il primo valore depositato e non quelli corretti dopo, le forme e le date tenute, l'ordine degli
elementi di una voce, il giorno da cui un valore si usa, i trimestri (il quarto = l'anno meno i primi tre), la cache, il contatto."""
from __future__ import annotations

import gzip
import json
from datetime import date, timedelta

import pandas as pd
import pytest

from stock.dati import fatti_sec as fs
from stock.dati import sedi
from stock.prove import banco


def riga(start, end, val, form, filed, accn="0000000001-18-000001"):
    r = {"end": end, "val": val, "accn": accn, "fy": 2018, "fp": "FY", "form": form, "filed": filed}
    if start is not None:
        r["start"] = start
    return r


def fatti_di(elementi: dict[str, list[dict]], unita: dict[str, str] | None = None) -> dict:
    """Un `companyfacts` finto: elemento us-gaap → le sue righe (in dollari, se `unita` non dice altro)."""
    return {"cik": 7, "facts": {"us-gaap": {e: {"units": {(unita or {}).get(e, "USD"): r}} for e, r in elementi.items()},
                                "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [riga(None, "2018-01-31", 5, "10-K",
                                                                                                         "2018-02-20")]}}}}}


# --- le righe tenute ---------------------------------------------------------------------------------------------------------------------
def test_le_forme_le_date_e_i_periodi_tenuti():
    j = fatti_di({"Revenues": [
        riga("2017-01-01", "2017-12-31", 1000, "10-K", "2018-02-20"),
        riga("2017-01-01", "2017-12-31", 1, "S-4", "2018-01-05"),               # non è un bilancio: non conta, anche se prima
        riga("2017-01-01", "2017-12-31", 2, "8-K", "2018-01-06"),
        riga("2018-01-01", "2018-06-30", 450, "10-Q", "2018-08-01"),             # da inizio anno, 6 mesi: tolto
        riga("2018-04-01", "2018-06-30", 230, "10-Q", "2018-08-01"),
        riga("2024-01-01", "2024-12-31", 9, "10-K", "2025-02-20"),               # depositato nel 2025: tolto
    ], "Assets": [riga(None, "2017-12-31", 5000, "10-K", "2018-02-20")]})
    r = fs.righe(j, 7, ["ricavi", "beni"])
    assert sorted(r["valore"]) == [230, 1000, 5000]
    assert set(r["forma"]) == {"10-K", "10-Q"} and r["deposito"].max() <= pd.Timestamp(fs.FINO)
    beni = r[r["voce"] == "beni"].iloc[0]
    assert pd.isna(beni["inizio"]) and beni["giorni"] == 0
    assert set(r.loc[r["voce"] == "ricavi", "giorni"]) == {364, 90}
    assert fs.righe(None, 7).empty and fs.tabella_di({"facts": {}}, 7).empty


def test_il_primo_valore_depositato_e_non_quelli_corretti_dopo():
    j = fatti_di({"NetIncomeLoss": [
        riga("2018-01-01", "2018-03-31", 105, "10-Q", "2019-05-01", "a-19-2"),    # il confronto dell'anno dopo, corretto
        riga("2018-01-01", "2018-03-31", 99, "10-Q/A", "2018-05-01", "a-18-9"),   # la correzione dello stesso giorno: dopo l'originale
        riga("2018-01-01", "2018-03-31", 100, "10-Q", "2018-05-01", "a-18-5"),    # l'originale
        riga("2018-01-01", "2018-12-31", 400, "10-K", "2019-02-20"),
        riga("2018-01-01", "2018-12-31", 350, "10-K/A", "2019-06-01"),            # il bilancio annuo corretto dopo: non entra mai
    ], "Assets": [riga(None, "2018-12-31", 900, "10-K", "2019-02-20"), riga(None, "2018-12-31", 800, "10-K", "2020-02-20")]})
    t = fs.tabella_di(j, 7, ["utile_netto", "utile_complessivo", "beni"])
    un = t[t["voce"] == "utile_netto"].set_index("fine")
    q, a = pd.Timestamp("2018-03-31"), pd.Timestamp("2018-12-31")
    assert un.loc[q, "valore"] == 100 and un.loc[q, "forma"] == "10-Q" and un.loc[q, "deposito"] == pd.Timestamp("2018-05-01")
    assert un.loc[a, "valore"] == 400 and un.loc[a, "giorni"] == 364
    assert t.loc[t["voce"] == "beni", "valore"].tolist() == [900]
    # lo stesso elemento in due voci (utile netto e utile complessivo): ognuna ha i suoi valori
    assert sorted(t.loc[t["voce"] == "utile_complessivo", "valore"]) == [100, 400]


def test_l_ordine_degli_elementi_di_una_voce():
    j = fatti_di({
        "SalesRevenueNet": [riga("2017-01-01", "2017-12-31", 1000, "10-K", "2018-02-20"),
                            riga("2018-01-01", "2018-12-31", 1100, "10-K", "2019-02-20")],
        # il 2017 rifatto con le regole del 2018, depositato dopo: non sostituisce il valore di allora
        "RevenueFromContractWithCustomerExcludingAssessedTax": [riga("2017-01-01", "2017-12-31", 1010, "10-K", "2019-02-20"),
                                                                riga("2018-01-01", "2018-12-31", 1111, "10-K", "2019-02-20")],
    })
    t = fs.tabella_di(j, 7, ["ricavi"]).set_index("fine")
    assert t.loc[pd.Timestamp("2017-12-31"), "valore"] == 1000 and t.loc[pd.Timestamp("2017-12-31"), "elemento"] == "SalesRevenueNet"
    # a pari giorno vale il primo elemento dell'ordine della prova 31 (RevenueFromContract... prima di SalesRevenueNet)
    assert t.loc[pd.Timestamp("2018-12-31"), "valore"] == 1111
    assert fs.VOCI["ricavi"][:3] == ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet")


def test_le_unita_dell_utile_per_azione_e_delle_azioni():
    j = fatti_di({"EarningsPerShareDiluted": [riga("2018-01-01", "2018-12-31", 2.5, "10-K", "2019-02-20")],
                  "CommonStockSharesOutstanding": [riga(None, "2018-12-31", 1e6, "10-K", "2019-02-20")]},
                 {"EarningsPerShareDiluted": "USD/shares", "CommonStockSharesOutstanding": "shares"})
    t = fs.tabella_di(j, 7, ["utile_per_azione_diluito", "azioni_fine"])
    assert dict(zip(t["voce"], t["valore"])) == {"utile_per_azione_diluito": 2.5, "azioni_fine": 1e6}


# --- il giorno da cui si usa -----------------------------------------------------------------------------------------------------------
def test_un_valore_depositato_il_giorno_d_entra_dal_giorno_dopo():
    j = fatti_di({"Assets": [riga(None, "2018-03-31", 1, "10-Q", "2018-05-02"), riga(None, "2018-06-30", 2, "10-Q", "2018-08-01")]})
    t = fs.tabella_di(j, 7, ["beni"])
    for c in ("inizio", "fine", "deposito"):
        t[c] = pd.to_datetime(t[c])
    x = fs.con_la_data(t)
    assert list(x.index) == [pd.Timestamp("2018-05-03"), pd.Timestamp("2018-08-02")]
    cal = [d.date() for d in pd.bdate_range("2018-04-30", "2018-08-06")]
    d = banco.Dati(cal, {}, {}, {"fatti": x})
    assert d.vista(date(2018, 5, 2)).extra("fatti").empty                              # depositato il 2 maggio: non lo vede
    assert d.vista(date(2018, 5, 3)).extra("fatti")["valore"].tolist() == [1]
    assert d.vista(date(2018, 8, 2)).extra("fatti")["valore"].tolist() == [1, 2]
    v = fs.per_azienda(d.vista(date(2018, 8, 2)).extra("fatti"))[7]["beni"]
    assert v == [fs.Valore(None, date(2018, 3, 31), date(2018, 5, 2), 1.0, "10-Q", "Assets"),
                 fs.Valore(None, date(2018, 6, 30), date(2018, 8, 1), 2.0, "10-Q", "Assets")]
    # il banco toglie il periodo chiuso: un deposito del 31 dicembre 2024 si userebbe dal 2025
    y = fs.con_la_data(pd.DataFrame({"cik": [7], "voce": ["beni"], "elemento": ["Assets"], "inizio": [pd.NaT],
                                     "fine": [pd.Timestamp("2024-09-30")], "giorni": [0], "deposito": [pd.Timestamp("2024-12-31")],
                                     "forma": ["10-Q"], "numero": ["x"], "valore": [1.0]}))
    tagliati, tolte = banco.taglia_extra({"fatti": y})
    assert tolte == 1 and tagliati["fatti"].empty


# --- i periodi ----------------------------------------------------------------------------------------------------------------------
def V(inizio, fine, deposito, valore, forma="10-Q"):
    return fs.Valore(None if inizio is None else date.fromisoformat(inizio), date.fromisoformat(fine), date.fromisoformat(deposito),
                     float(valore), forma)


def test_i_trimestri_il_quarto_e_l_anno_meno_i_primi_tre():
    valori = [V("2018-01-01", "2018-12-31", "2019-02-20", 1000, "10-K"),
              V("2018-01-01", "2018-03-31", "2018-05-01", 200), V("2018-04-01", "2018-06-30", "2018-08-01", 250),
              V("2018-07-01", "2018-09-30", "2018-11-01", 300),
              V("2018-10-01", "2018-12-31", "2019-02-20", 999, "10-K"),         # i tre mesi del quarto nel 10-K: non si usano
              V("2018-01-01", "2018-06-30", "2018-08-01", 450),                 # da inizio anno: non è un trimestre
              V("2019-01-01", "2019-03-31", "2019-05-01", 220)]                 # il primo del 2019, senza l'anno ancora
    t = fs.trimestri(valori)
    assert [(x.numero, x.fine, x.valore, x.deposito) for x in t] == [
        (1, date(2018, 3, 31), 200, date(2018, 5, 1)), (2, date(2018, 6, 30), 250, date(2018, 8, 1)),
        (3, date(2018, 9, 30), 300, date(2018, 11, 1)), (4, date(2018, 12, 31), 250, date(2019, 2, 20)),
        (1, date(2019, 3, 31), 220, date(2019, 5, 1))]
    assert t[3].inizio == date(2018, 10, 1) and t[4].esercizio == date(2019, 1, 1) and fs.consecutivi(t)
    # il fattore (per l'utile per azione) si applica a ogni valore prima del conto del quarto
    t2 = fs.trimestri(valori, lambda d: 0.5 if d < date(2018, 12, 1) else 1.0)
    assert [x.valore for x in t2[:4]] == [100, 125, 150, 1000 - 375]
    # senza il secondo trimestre la fila dell'anno si ferma al primo
    t3 = fs.trimestri([v for v in valori if v.valore != 250])
    assert [(x.esercizio.year, x.numero) for x in t3] == [(2018, 1), (2019, 1)] and not fs.consecutivi(t3)


def test_il_quarto_trimestre_solo_con_lo_stesso_elemento_dell_anno_e_dei_primi_tre():
    # il 10-K con Revenues (con gli altri ricavi) e i 10-Q solo con SalesRevenueNet: 320 − (100 + 0) non è il quarto (precisazione del 7
    # dicembre 2026): niente quarto, e l'anno va in `persi`
    def W(inizio, fine, dep, val, forma, el):
        return V(inizio, fine, dep, val, forma)._replace(elemento=el)
    tre = [W("2018-01-01", "2018-03-31", "2018-05-01", 40, "10-Q", "SalesRevenueNet"),
           W("2018-04-01", "2018-06-30", "2018-08-01", 30, "10-Q", "SalesRevenueNet"),
           W("2018-07-01", "2018-09-30", "2018-11-01", 30, "10-Q", "SalesRevenueNet")]
    diverso = W("2018-01-01", "2018-12-31", "2019-02-20", 320, "10-K", "Revenues")
    persi: list = []
    t = fs.trimestri([*tre, diverso], persi=persi)
    assert [x.numero for x in t] == [1, 2, 3] and persi == [diverso]
    assert [x.numero for x in fs.trimestri([*tre, diverso])] == [1, 2, 3]            # senza `persi`: lo stesso, senza contare
    uguale = diverso._replace(elemento="SalesRevenueNet", valore=220.0)
    persi = []
    t = fs.trimestri([*tre, uguale], persi=persi)
    assert [(x.numero, x.valore) for x in t] == [(1, 40), (2, 30), (3, 30), (4, 120)] and persi == []
    # anche un trimestre diverso dagli altri due basta a non fare il quarto
    misto = [tre[0]._replace(elemento="Revenues"), *tre[1:], uguale]
    assert [x.numero for x in fs.trimestri(misto)] == [1, 2, 3]
    # dai fatti: l'elemento di ogni valore passa da `per_azienda`
    j = fatti_di({"SalesRevenueNet": [riga("2018-01-01", "2018-03-31", 40, "10-Q", "2018-05-01", "a1"),
                                      riga("2018-04-01", "2018-06-30", 30, "10-Q", "2018-08-01", "a2"),
                                      riga("2018-07-01", "2018-09-30", 30, "10-Q", "2018-11-01", "a3")],
                  "Revenues": [riga("2018-01-01", "2018-12-31", 320, "10-K", "2019-02-20", "a4")]})
    t = fs.tabella_di(j, 7, ["ricavi"])
    for c in ("inizio", "fine", "deposito"):
        t[c] = pd.to_datetime(t[c])
    ricavi = fs.per_azienda(fs.con_la_data(t))[7]["ricavi"]
    assert {v.elemento for v in ricavi} == {"SalesRevenueNet", "Revenues"}
    persi = []
    assert [x.numero for x in fs.trimestri(ricavi, persi=persi)] == [1, 2, 3] and [a.valore for a in persi] == [320]


def test_l_utile_lordo_della_redditivita():
    assert fs.VOCI["utile_lordo"] == ("GrossProfit",) and "GrossProfit" in fs.elementi()
    t = fs.tabella_di(fs.fatti_finti(1000003), 1000003, ["utile_lordo"])        # 1000003 % 3 == 1: l'utile lordo scritto nei 10-K
    assert len(t) and set(t["forma"]) == {"10-K"} and (t["giorni"] > 300).all()
    assert fs.tabella_di(fs.fatti_finti(1000002), 1000002, ["utile_lordo"]).empty


def test_i_trimestri_di_52_e_53_settimane():
    # esercizio di 53 settimane (dal 2 ottobre 2016 al 30 settembre 2017) e trimestri di 13 e 14 settimane
    valori = [V("2016-10-02", "2017-09-30", "2017-11-03", 100, "10-K"), V("2016-10-02", "2016-12-31", "2017-02-01", 30),
              V("2017-01-01", "2017-04-01", "2017-05-03", 20), V("2017-04-02", "2017-07-01", "2017-08-02", 22)]
    t = fs.trimestri(valori)
    assert [(x.numero, x.valore) for x in t] == [(1, 30), (2, 20), (3, 22), (4, 28)] and t[3].inizio == date(2017, 7, 2)
    assert fs.durata(valori[0]) == 363 and fs.annui(valori) == {date(2017, 9, 30): valori[0]}


def test_annui_e_valori_a_una_data():
    a = V("2018-01-01", "2018-12-31", "2019-02-20", 1, "10-K")
    b = V("2018-01-01", "2018-12-31", "2019-03-01", 2, "10-K/A")
    assert fs.annui([b, a]) == {date(2018, 12, 31): a}
    ist = [V(None, "2018-12-29", "2019-02-20", 5), V(None, "2019-01-02", "2019-02-20", 6)]
    assert fs.a_data(ist, date(2018, 12, 31)).valore == 5                       # a due giorni da tutti e due: il giorno prima
    assert fs.a_data(ist, date(2018, 12, 29)).valore == 5 and fs.a_data(ist, date(2018, 12, 25)) is None
    assert fs.a_data(ist, date(2018, 12, 30), 0) is None


# --- la cache, la rete e il contatto ---------------------------------------------------------------------------------------------------
class Risposta:
    def __init__(self, stato: int, j: dict | None = None):
        self.status_code, self._j = stato, j
        self.text = json.dumps(j) if j is not None else ""

    def json(self):
        return self._j


def test_senza_sec_contatto_ci_si_ferma_con_un_messaggio_chiaro(monkeypatch):
    monkeypatch.delenv("SEC_CONTATTO", raising=False)
    with pytest.raises(SystemExit, match="SEC_CONTATTO"):
        fs.contatto()
    with pytest.raises(SystemExit, match="SEC_CONTATTO"):
        fs.tabella([7], ["beni"])
    monkeypatch.setenv("SEC_CONTATTO", "prova prova@example.org")
    assert fs.contatto() == {"User-Agent": "prova prova@example.org"}


def test_la_cache_fuori_dal_repository_ridotta_e_riscaricata_se_serve(monkeypatch, tmp_path):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path))
    chieste = []
    j = fatti_di({"Assets": [riga(None, "2018-12-31", 900, "10-K", "2019-02-20")], "Goodwill": [riga(None, "2018-12-31", 1, "10-K",
                                                                                                       "2019-02-20")]})

    def finta(url, intestazione):
        chieste.append(url)
        return Risposta(404) if "0000000008" in url else Risposta(200, j)
    monkeypatch.setattr(fs, "_chiedi", finta)
    h = {"User-Agent": "prova prova@example.org"}
    x = fs.fatti(7, h, ["Assets"])
    assert chieste == [fs.URL_FATTI.format(cik=7)] and set(x["facts"]["us-gaap"]) == {"Assets"}       # ridotto: niente Goodwill
    p = tmp_path / "sec" / "fatti_completi" / "CIK0000000007.json.gz"
    assert json.loads(gzip.decompress(p.read_bytes()))["elementi"] == ["Assets"]
    assert fs.fatti(7, h, ["Assets"]) == x and len(chieste) == 1                                         # dalla cache
    fs.fatti(7, h, ["Assets", "Goodwill"])                                                               # serve un elemento in più
    assert len(chieste) == 2
    assert fs.fatti(8, h, ["Assets"]) is None and fs.fatti(8, h, ["Assets"]) is None and len(chieste) == 3   # 404: segnato una volta
    t = fs.tabella([7], ["beni"], intestazione=h)
    assert t["valore"].tolist() == [900] and t.index[0] == pd.Timestamp("2019-02-21")


def test_gli_elenchi_dei_depositi_settore_sede_e_10q(monkeypatch, tmp_path):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path))
    recente = {"form": ["10-Q", "10-Q/A", "8-K", "10-K"], "filingDate": ["2019-05-01", "2019-05-10", "2019-04-25", "2019-02-20"],
               "reportDate": ["2019-03-31", "2019-03-31", "", "2018-12-31"]}
    vecchia = {"form": ["10-Q"], "filingDate": ["2014-11-01"], "reportDate": ["2014-09-30"]}
    media = {"form": ["10-Q"], "filingDate": ["2016-05-01"], "reportDate": ["2016-03-31"]}
    elenco = {"cik": "7", "sic": "3571", "addresses": {"business": {"zipCode": "10017-1234", "isForeignLocation": 0}},
              "filings": {"recent": recente, "files": [{"name": "CIK0000000007-submissions-001.json", "filingTo": "2016-12-31"},
                                                       {"name": "CIK0000000007-submissions-002.json", "filingTo": "2014-12-31"}]}}
    pagine = {"CIK0000000007.json": elenco, "CIK0000000007-submissions-001.json": media, "CIK0000000007-submissions-002.json": vecchia}
    chieste = []

    def finta(url, intestazione):
        chieste.append(url)
        return Risposta(200, pagine[url.rsplit("/", 1)[1]])
    monkeypatch.setattr(fs, "_chiedi", finta)
    h = {"User-Agent": "prova prova@example.org"}
    j = fs.elenco(7, h, dal=date(2015, 1, 1))
    assert len(chieste) == 2                                         # la pagina che finisce nel 2014 non si chiede
    assert fs.settore(j) == 3571 and fs.sede(j) == "10017"
    d = fs.depositi(j)
    assert d[d["forma"] == "10-Q"][["deposito", "fine_periodo"]].values.tolist() == [[date(2016, 5, 1), date(2016, 3, 31)],
                                                                                     [date(2019, 5, 1), date(2019, 3, 31)]]
    assert d.loc[d["forma"] == "8-K", "fine_periodo"].iloc[0] is None
    assert fs.sede({"addresses": {"business": {"zipCode": "D02 X576", "isForeignLocation": 1}}}) is None
    assert fs.settore({"sic": ""}) is None and fs.elenco(7, h) == elenco and len(chieste) == 2


# --- i fatti finti (la prova locale) --------------------------------------------------------------------------------------------------
def test_i_fatti_finti_passano_dallo_stesso_lettore():
    j = fs.fatti_finti(1000004)                                      # esercizio a fine dicembre, ricavi con l'elemento nuovo dal 2018
    t = fs.tabella_di(j, 1000004)
    assert t["deposito"].max() <= pd.Timestamp(fs.FINO) and set(t["forma"]) <= fs.FORME
    r = t[(t["voce"] == "ricavi") & (t["fine"] == pd.Timestamp("2017-12-31")) & (t["giorni"] > 300)]
    assert r["elemento"].tolist() == ["SalesRevenueNet"]             # il valore di allora, non quello rifatto nel 2019
    pa = fs.per_azienda(fs.con_la_data(t))[1000004]
    tr = fs.trimestri(pa["ricavi"])
    assert len(tr) >= 60 and fs.consecutivi(tr[-40:]) and all(x.numero in (1, 2, 3, 4) for x in tr)
    assert {fs.durata(v) for v in pa["ricavi"]} - set(range(70, 111)) - set(range(340, 391)) == set()


# --- le città (I153) ----------------------------------------------------------------------------------------------------------------
def test_le_tabelle_delle_citta_e_dei_settori():
    zcta = ("ZCTA5,STATE,COUNTY,GEOID,POPPT,HUPT\n10017,36,061,36061,1000,1\n07030,34,017,34017,500,1\n07030,34,013,34013,800,1\n"
            "99999,02,001,02001,5,1\n")
    assert sedi.contee(zcta) == {"10017": "36061", "07030": "34013", "99999": "02001"}
    cbsa = ("CBSA,MDIV,STCOU,NAME,LSAD,CENSUS2010POP\n35620,,,New York,Metropolitan Statistical Area,18897109\n"
            "35620,35614,36061,New York County,County or equivalent,1585873\n35620,35614,34013,Essex County,County or equivalent,783969\n"
            "10180,,,Abilene,Metropolitan Statistical Area,165252\n10180,,48059,Callahan County,County or equivalent,13544\n"
            "10100,,,Aberdeen,Micropolitan Statistical Area,40602\n")
    contea, grandi = sedi.aree(cbsa, prime=1)
    assert grandi == ["35620"] and contea == {"36061": "35620", "34013": "35620", "48059": "10180"}
    codici = sedi.contee(zcta)
    assert [sedi.area_di(z, codici, contea, grandi) for z in ("10017", "07030", "99999", None, "12345")] == ["35620", "35620", None, None, None]
    testo = (" 1 NoDur  Consumer Nondurables\r\n          0100-0999\r\n          2000-2399\r\n\r\n 6 BusEq  Business Equipment\r\n"
             "          3570-3579\r\n          7370-7379\r\n\r\n11 Money  Finance\r\n          6000-6999\r\n\r\n12 Other  Other\r\n")
    iv = sedi.intervalli_12(testo)
    assert iv == [(100, 999, 1), (2000, 2399, 1), (3570, 3579, 6), (7370, 7379, 6), (6000, 6999, 11)]
    assert [sedi.settore_12(s, iv) for s in (2000, 3571, 6021, 4911, None)] == [1, 6, 11, 12, None]


def test_le_contee_con_lo_zero_davanti_la_california():
    # un file del Census con i codici di contea senza lo zero davanti (Los Angeles «6037», non «06037") e il codice postale senza lo zero
    # del New Jersey («7030»): tutti e due a 5 cifre, come la contea delle aree; prima la California restava senza città
    zcta = "ZCTA5,STATE,COUNTY,GEOID,POPPT,HUPT\n90012,6,37,6037,30000,1\n7030,34,17,34017,500,1\n"
    codici = sedi.contee(zcta)
    assert codici == {"90012": "06037", "07030": "34017"}
    cbsa = ("CBSA,MDIV,STCOU,NAME,LSAD,CENSUS2010POP\n31080,,,Los Angeles,Metropolitan Statistical Area,12828837\n"
            "31080,31084,6037,Los Angeles County,County or equivalent,9818605\n"
            "35620,,,New York,Metropolitan Statistical Area,18897109\n35620,35614,34017,Hudson County,County or equivalent,634266\n")
    contea, grandi = sedi.aree(cbsa, prime=2)
    assert contea == {"06037": "31080", "34017": "35620"} and grandi == ["35620", "31080"]
    assert [sedi.area_di(z, codici, contea, grandi) for z in ("90012", "07030")] == ["31080", "35620"]
    # con lo zero già scritto non cambia niente
    assert sedi.contee(zcta.replace(",6037,", ",06037,")) == codici


def test_le_date_dei_fatti_finti_non_vanno_oltre_il_2024():
    t = fs.tabella([1000001, 1000002], ["beni", "ricavi"], finta=True)
    assert t["deposito"].max() <= pd.Timestamp(fs.FINO) and (t.index == t["deposito"] + timedelta(days=1)).all()
