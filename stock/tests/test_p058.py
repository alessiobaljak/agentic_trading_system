"""Le parti nuove della prova 58 (chi è in ritardo con i conti): la data attesa e il ritardo (364 giorni, la finestra dei 304, solo date
passate, il deposito del giorno stesso), la scelta dei 20 con la precedenza, l'uscita (il giorno dopo il deposito, i 30 giorni, l'uscita
dall'indice), il programma giorno per giorno (posti, attese, nessun rientro), l'esecuzione coperta nel simulatore, le letture accanto, e
il programma intero su dati finti piccoli (senza le chiavi di Alpaca e senza prezzi veri)."""
import shutil
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from stock.prove import p001, p058
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import simula_conto

D = timedelta


def giorni_feriali(a: str, b: str) -> list[date]:
    return [x.date() for x in pd.bdate_range(a, b)]


# --- la data attesa e il ritardo --------------------------------------------------------------------------------------------------------
def test_la_data_attesa_e_364_giorni_dopo_e_conta_solo_dal_giorno_dopo():
    dep = [date(2017, 2, 1)]                                       # mercoledì: la data attesa è mercoledì 31 gennaio 2018
    assert dep[0] + D(364) == date(2018, 1, 31)
    assert p058.data_attesa(dep, date(2018, 1, 31)) is None          # il giorno stesso non è ancora passata
    assert p058.data_attesa(dep, date(2018, 2, 1)) == date(2018, 1, 31)
    assert p058.data_attesa([], date(2018, 2, 1)) is None


def test_il_comunicato_del_trimestre_prima_non_conta_quello_dopo_304_giorni_si():
    d0 = date(2017, 2, 1)
    trimestri = [d0, d0 + D(91), d0 + D(182), d0 + D(273)]          # 273 < 304: il trimestre prima non chiude il ritardo
    assert p058.data_attesa(trimestri, date(2018, 2, 2)) == date(2018, 1, 31)
    assert p058.data_attesa(trimestri + [d0 + D(304)], date(2018, 2, 2)) is None       # 304 giorni dopo: chiude (bordo compreso)
    assert p058.data_attesa([d0, d0 + D(303)], date(2018, 2, 2)) == date(2018, 1, 31)    # 303: è ancora il trimestre prima


def test_solo_date_passate_e_il_deposito_del_giorno():
    d0 = date(2017, 2, 1)
    dep = [d0, d0 + D(366)]                                          # il comunicato arriva venerdì 2 febbraio 2018
    assert p058.data_attesa(dep, date(2018, 2, 1)) == date(2018, 1, 31)    # il deposito futuro non si guarda
    assert p058.data_attesa(dep, date(2018, 2, 2)) is None           # il deposito con la data di oggi si conosce alla chiusura
    assert p058.data_attesa(dep, date(2018, 2, 5)) is None


def test_con_due_date_attese_vale_la_piu_lontana():
    dep = [date(2017, 2, 1), date(2017, 2, 6)]                       # due depositi vicini (per esempio un anticipo e i conti)
    assert p058.data_attesa(dep, date(2018, 2, 2)) == date(2018, 1, 31)
    assert p058.data_attesa(dep, date(2018, 2, 9)) == date(2018, 1, 31)       # la seconda è passata ma vale la prima
    assert p058.data_attesa(dep + [date(2018, 2, 7)], date(2018, 2, 9)) is None


def test_un_ritardo_lungo_resta_e_uno_nuovo_riparte_solo_dopo_il_deposito():
    dep = [date(2017, 2, 1)]                                         # mai più un comunicato: in ritardo per sempre
    assert p058.data_attesa(dep, date(2019, 6, 3)) == date(2018, 1, 31)
    dep = [date(2017, 2, 1), date(2018, 3, 1)]                       # 28 giorni di ritardo, poi la data attesa è il 28 febbraio 2019
    assert p058.data_attesa(dep, date(2018, 3, 2)) is None
    assert p058.data_attesa(dep, date(2019, 2, 28)) is None and p058.data_attesa(dep, date(2019, 3, 1)) == date(2019, 2, 28)


def test_in_ritardo_solo_i_membri():
    dep = {"A": [date(2017, 2, 1)], "B": [date(2017, 2, 1), date(2018, 1, 30)], "C": [date(2017, 1, 20)], "FUORI": [date(2017, 1, 3)]}
    assert p058.in_ritardo(dep, {"A", "B", "C", "SENZA"}, date(2018, 2, 1)) == {"A": date(2018, 1, 31), "C": date(2018, 1, 19)}


# --- la scelta --------------------------------------------------------------------------------------------------------------------------
def test_la_precedenza_data_attesa_piu_lontana_poi_alfabetico():
    c = {"Z": date(2018, 1, 10), "B": date(2018, 1, 12), "A": date(2018, 1, 12), "M": date(2018, 1, 11)}
    assert p058.scegli_ingressi(c, 3) == ["Z", "M", "A"]
    assert p058.scegli_ingressi(c, 10) == ["Z", "M", "A", "B"]
    assert p058.scegli_ingressi(c, 0) == [] and p058.scegli_ingressi(c, -2) == []


# --- l'uscita ---------------------------------------------------------------------------------------------------------------------------
G18 = [g for g in giorni_feriali("2018-01-02", "2018-06-29") if g not in {date(2018, 2, 19), date(2018, 3, 30)}]   # due feste


def sempre(_g):
    return True


def test_l_uscita_il_giorno_di_borsa_dopo_il_deposito():
    attesa, ingresso = date(2018, 1, 31), date(2018, 2, 1)
    assert p058.uscita(G18, [date(2017, 2, 1), date(2018, 2, 7)], attesa, ingresso, sempre) == \
        (date(2018, 2, 8), "comunicato", date(2018, 2, 7))
    # un deposito di venerdì: si esce il lunedì; un deposito il venerdì santo (borsa chiusa): il primo giorno di borsa dopo
    assert p058.uscita(G18, [date(2018, 2, 9)], attesa, ingresso, sempre)[0] == date(2018, 2, 12)
    assert p058.uscita(G18, [date(2018, 3, 30)], date(2018, 3, 20), date(2018, 3, 21), sempre)[0] == date(2018, 4, 2)
    # il giorno dopo il deposito è una festa (lunedì 19 febbraio): martedì
    assert p058.uscita(G18, [date(2018, 2, 16)], attesa, ingresso, sempre)[0] == date(2018, 2, 20)


def test_i_30_giorni_se_il_comunicato_non_arriva():
    attesa, ingresso = date(2018, 1, 31), date(2018, 2, 1)           # 30 giorni: venerdì 2 marzo 2018
    assert p058.uscita(G18, [date(2017, 2, 1)], attesa, ingresso, sempre) == (date(2018, 3, 2), "30 giorni", None)
    assert p058.uscita(G18, [date(2018, 3, 5)], attesa, ingresso, sempre)[:2] == (date(2018, 3, 2), "30 giorni")   # arriva dopo
    # il deposito proprio il trentesimo giorno: il comunicato è arrivato, si esce il giorno di borsa dopo
    assert p058.uscita(G18, [date(2018, 3, 2)], attesa, ingresso, sempre) == (date(2018, 3, 5), "comunicato", date(2018, 3, 2))
    # i 30 giorni cadono di sabato (data attesa giovedì 1 febbraio): il primo giorno di borsa dopo, lunedì 5 marzo
    assert p058.uscita(G18, [], date(2018, 2, 1), date(2018, 2, 2), sempre)[0] == date(2018, 3, 5)


def test_l_uscita_dall_indice_e_la_prima_che_arriva():
    attesa, ingresso = date(2018, 1, 31), date(2018, 2, 1)

    def fino_a_febbraio(g):
        return g < date(2018, 2, 6)
    assert p058.uscita(G18, [date(2018, 2, 20)], attesa, ingresso, fino_a_febbraio) == (date(2018, 2, 6), "indice", None)
    # a pari giorno vale il motivo che viene prima nelle regole
    assert p058.uscita(G18, [date(2018, 2, 5)], attesa, ingresso, fino_a_febbraio) == (date(2018, 2, 6), "comunicato", date(2018, 2, 5))
    # il giorno dell'ingresso non conta (si guarda dal giorno di borsa dopo)
    assert p058.uscita(G18, [date(2018, 2, 5)], attesa, ingresso, lambda g: g != ingresso)[1] == "comunicato"


def test_l_uscita_dopo_la_fine_del_calendario():
    corto = [g for g in G18 if g <= date(2018, 2, 20)]
    assert p058.uscita(corto, [], date(2018, 1, 31), date(2018, 2, 1), sempre) == (None, "30 giorni", None)
    assert p058.uscita(corto, [date(2018, 2, 20)], date(2018, 1, 31), date(2018, 2, 1), sempre)[0] is None


# --- il programma giorno per giorno -----------------------------------------------------------------------------------------------------
def test_il_tetto_dei_20_la_precedenza_e_chi_aspetta():
    giorni = giorni_feriali("2018-01-02", "2018-04-30")
    membri = {f"T{i:02d}" for i in range(25)}
    # 25 titoli candidati lo stesso giorno (mercoledì 31 gennaio): 24 con la data attesa di martedì 30 gennaio, T24 con quella di lunedì
    # 29 (la più lontana) ma membro solo dal 31 gennaio
    dep = {s: [date(2017, 1, 31)] for s in membri}
    dep["T24"] = [date(2017, 1, 30)]
    for i in range(5):                                               # T00-T04 depositano il 6 febbraio: escono il 7, liberano 5 posti
        dep[f"T{i:02d}"] = dep[f"T{i:02d}"] + [date(2018, 2, 6)]
    ops, info = p058.programma(giorni, dep, lambda g: membri if g >= date(2018, 1, 31) else membri - {"T24"}, dal=date(2018, 1, 2))
    primo = [op.simbolo for op in ops if op.ingresso == date(2018, 1, 31)]
    assert primo == ["T24"] + [f"T{i:02d}" for i in range(19)]       # il 31 gennaio: T24 (29 gennaio), poi in ordine alfabetico
    dopo = [op for op in ops if op.ingresso > date(2018, 1, 31)]
    assert [(op.simbolo, op.ingresso) for op in dopo] == [(f"T{i:02d}", date(2018, 2, 7)) for i in range(19, 24)]
    assert all(op.motivo == "comunicato" and op.uscita == date(2018, 2, 7) for op in ops if op.simbolo < "T05")
    assert all(op.motivo == "30 giorni" for op in ops if "T05" <= op.simbolo)
    assert len(ops) == 25 and len({(op.simbolo, op.attesa) for op in ops}) == 25       # nessuno entra due volte
    cont = {g: x for g, *x in info["conteggi"]}
    assert cont[date(2018, 1, 31)] == [25, 25, 20, 20, 20] and cont[date(2018, 2, 6)] == [20, 5, 0, 0, 20]
    assert cont[date(2018, 2, 7)][2:] == [5, 5, 20]                  # i 5 che escono alla stessa chiusura lasciano il posto
    assert set(info["visti"]) == {(s, dep[s][0] + D(364)) for s in membri}


def test_chi_aspetta_oltre_i_30_giorni_non_entra_e_senza_barra_aspetta():
    giorni = giorni_feriali("2018-01-02", "2018-05-31")
    membri = {"A", "B"}
    dep = {"A": [date(2017, 1, 31)], "B": [date(2017, 1, 31)]}
    ops, _ = p058.programma(giorni, dep, lambda g: membri, dal=date(2018, 1, 2), massimo=1)
    assert [(op.simbolo, op.ingresso, op.uscita) for op in ops] == [("A", date(2018, 1, 31), date(2018, 3, 1))]   # B: posto mai libero
    # senza la barra il 31 gennaio, A aspetta il giorno dopo; B prende il posto il 31
    ops, info = p058.programma(giorni, dep, lambda g: membri, dal=date(2018, 1, 2), massimo=2,
                               vendibile=lambda s, g: not (s == "A" and g == date(2018, 1, 31)))
    assert [(op.simbolo, op.ingresso) for op in ops] == [("B", date(2018, 1, 31)), ("A", date(2018, 2, 1))]
    assert info["senza_barra"] == {("A", date(2018, 1, 30))}


def test_niente_ingressi_prima_dell_inizio_l_ultimo_giorno_e_fuori_dall_indice():
    giorni = giorni_feriali("2018-01-02", "2018-02-28")
    dep = {"A": [date(2017, 1, 31)], "B": [date(2017, 2, 14)], "C": [date(2017, 2, 14)]}
    ops, info = p058.programma(giorni, dep, lambda g: {"A", "B"}, dal=date(2018, 2, 1))
    assert [op.simbolo for op in ops] == ["A", "B"]                  # C non è membro
    a, b = ops
    assert a.ingresso == date(2018, 2, 1) and b.ingresso == date(2018, 2, 14)
    assert a.uscita is None and a.motivo == "aperta alla fine"       # i 30 giorni (1 marzo) cadono dopo il calendario
    assert b.uscita is None
    assert info["decisioni"][0] == date(2018, 2, 1) and info["decisioni"][-1] == date(2018, 2, 27)   # l'ultimo giorno non decide
    # l'uscita decisa l'ultimo giorno di borsa non si può eseguire: resta aperta
    ops, _ = p058.programma(giorni, {"A": [date(2017, 1, 31), date(2018, 2, 27)]}, lambda g: {"A"}, dal=date(2018, 2, 1))
    assert ops[0].uscita is None


def test_i_giorni_in_contanti():
    giorni = giorni_feriali("2018-01-01", "2018-01-12")              # 10 giorni
    op = p058.Operazione("A", date(2018, 1, 2), giorni[1], giorni[4], "comunicato", giorni[3])
    assert p058.giorni_in_contanti([op], giorni, giorni[0]) == 7      # in mano alla chiusura del 3°, 4° e 5° giorno
    aperta = p058.Operazione("B", date(2018, 1, 2), giorni[7], None, "aperta alla fine", None)
    assert p058.giorni_in_contanti([op, aperta], giorni, giorni[0]) == 5


# --- l'esecuzione nel simulatore --------------------------------------------------------------------------------------------------------
def _barre(giorni, prezzi, manca=()):
    t = pd.DatetimeIndex([pd.Timestamp(g) + pd.Timedelta(hours=5) for g in giorni if g not in manca]).tz_localize("UTC")
    p = np.array([prezzi(g) for g in giorni if g not in manca], dtype=float)
    return pd.DataFrame({"open": p, "high": p, "low": p, "close": p, "dividendo": 0.0, "frazionamento": 1.0}, index=t)


def test_il_5_per_cento_venduto_e_lo_spy_comprato_e_la_copertura_tolta():
    giorni = giorni_feriali("2020-01-02", "2020-01-31")
    k = 3
    barre = {"A": _barre(giorni, lambda g: 50.0), "B": _barre(giorni, lambda g: 20.0, manca={giorni[k + 1]}),
             "SPY": _barre(giorni, lambda g: 200.0)}
    ops = [p058.Operazione("A", giorni[0], giorni[k], giorni[k + 5], "comunicato", giorni[k + 4]),
           p058.Operazione("B", giorni[0], giorni[k], giorni[k + 5], "comunicato", giorni[k + 4])]
    reg = {}
    r = simula_conto(barre, p058.strategia(ops, reg), Costi(), capitale=100_000, leva_massima=p058.LEVA)
    e = r.esecuzioni
    primo = e[e["giorno"] == giorni[k + 1]].set_index("simbolo")["quantita"].to_dict()
    assert primo == {"A": -100, "SPY": 50}                           # 5% di 100'000 a 50 dollari; lo SPY: 25 + 25 (B non parte)
    assert r.senza_barra == 1 and reg["coperture tolte"] == 1
    assert e[e["giorno"] == giorni[k + 2]].set_index("simbolo")["quantita"].to_dict() == {"SPY": -25}   # lo SPY di B
    fine = e[e["giorno"] == giorni[k + 6]].set_index("simbolo")["quantita"].to_dict()
    assert fine == {"A": 100, "SPY": -25}
    assert r.rifiutati == 0 and abs(r.valore.iloc[-1] - 100_000) < 1e-6


def test_venti_posizioni_coperte_non_sono_rifiutate():
    giorni = giorni_feriali("2020-01-02", "2020-02-28")
    nomi = [f"T{i:02d}" for i in range(20)]
    barre = {s: _barre(giorni, lambda g, i=i: 10.0 + i * (1 + 0.01 * giorni.index(g))) for i, s in enumerate(nomi)}
    barre["SPY"] = _barre(giorni, lambda g: 300.0 - giorni.index(g))
    ops = [p058.Operazione(s, giorni[0], giorni[2], giorni[30], "30 giorni", None) for s in nomi]
    r = simula_conto(barre, p058.strategia(ops), Costi(per_azione=0.005, minima=1.0, prestito_annuo=0.005), capitale=100_000,
                     leva_massima=p058.LEVA)
    assert r.rifiutati == 0 and len(r.esecuzioni) == 2 * 21
    e = r.esecuzioni[r.esecuzioni["giorno"] == giorni[3]].set_index("simbolo")["quantita"]
    assert (e.drop("SPY") < 0).all() and len(e) == 21 and e["SPY"] > 0


# --- le letture accanto -----------------------------------------------------------------------------------------------------------------
def test_il_titolo_meno_lo_spy():
    giorni = giorni_feriali("2020-01-06", "2020-01-17")
    prezzo = {g: 100.0 * (1.1 if g >= giorni[5] else 1.0) for g in giorni}       # il titolo sale del 10% il 6° giorno
    a = _barre(giorni, lambda g: prezzo[g])
    s = _barre(giorni, lambda g: 100.0 + giorni.index(g))
    prezzi = {"A": p058.prezzi_rettificati(a, pd.Series(prezzo)),
              "SPY": p058.prezzi_rettificati(s, pd.Series({g: 100.0 + i for i, g in enumerate(giorni)}))}
    op = p058.Operazione("A", giorni[0], giorni[1], giorni[6], "comunicato", giorni[5])
    lt = p058.letture([op, p058.Operazione("A", giorni[0], giorni[1], None, "aperta alla fine", None)], giorni, prezzi)
    # dall'apertura del 3° all'apertura dell'8° giorno: +10% contro 107/102 − 1
    assert np.isclose(lt["tutta"][0][1], 0.1 - (107 / 102 - 1))
    # i giorni del comunicato: dalla chiusura del 5° alla chiusura del 7°
    assert np.isclose(lt["comunicato"][0][1], 0.1 - (106 / 104 - 1))
    assert lt["ritardo"] == [(giorni[5] - giorni[0]).days] and lt["fuori"]["aperte alla fine"] == 1
    assert lt["attesa_ingresso"] == [1, 1]


def test_i_contanti_al_tasso_dei_buoni_del_tesoro():
    giorni = [date(2020, 1, 2), date(2020, 1, 3), date(2020, 1, 6)]
    g = pd.Series([0.0, 0.001, -0.002], index=giorni)
    tassi = pd.Series([3.6, 7.2], index=[date(2019, 12, 31), date(2020, 1, 3)])
    cassa = {date(2020, 1, 2): 1.0, date(2020, 1, 3): 0.5, date(2020, 1, 6): 0.9}
    x = p058.con_i_contanti(g, cassa, tassi)
    # il 3 gennaio: tutto in contanti al 3,6% /360 per 1 giorno; il 6: metà in contanti al 7,2% (il DTB3 del 3) /360 per 3 giorni
    assert np.allclose(x.to_numpy(), [0.0, 0.001 + 0.0001, -0.002 + 0.5 * 0.0006])
    # con la chiusura prima nel simulatore (31 dicembre), anche il primo giorno della serie rende: 2 giorni al 3,6%
    x = p058.con_i_contanti(g, {date(2019, 12, 31): 1.0, **cassa}, tassi)
    assert np.isclose(x.iloc[0], 0.036 / 360 * 2)


def test_senza_fred_ci_si_ferma(monkeypatch):
    def senza_rete():
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p058, "dtb3", senza_rete)
    with pytest.raises(SystemExit, match="non si fa con i contanti a zero"):
        p058.tassi_dei_buoni()
    zero, fonte = p058.tassi_dei_buoni(finta=True)                   # solo la prova locale va avanti, e lo dice
    assert (zero == 0).all() and "senza FRED" in fonte
    monkeypatch.setattr(p058, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))   # non copre il 2016-2024
    with pytest.raises(SystemExit, match="non copre"):
        p058.tassi_dei_buoni()


def test_le_date_finte_sono_quelle_di_un_altra_azienda():
    vere, finte = p058.carica_depositi(), p058.carica_depositi(finta=True)
    assert set(vere) == set(finte) and sorted(map(tuple, vere.values())) == sorted(map(tuple, finte.values()))
    assert sum(vere[s] != finte[s] for s in vere) > 0.9 * len(vere)
    assert finte == p058.carica_depositi(finta=True)                 # sempre le stesse
    assert all(x == sorted(set(x)) for x in vere.values())


# --- il programma intero su dati finti --------------------------------------------------------------------------------------------------
GIORNI = [g for g in giorni_feriali("2015-12-01", "2024-12-31")
          if (g.month, g.day) not in {(1, 1), (12, 25)} and g != date(2017, 1, 2)]
FINI = sorted({max(d for d in GIORNI if (d.year, d.month) == (y, m)) for y in range(2016, 2025) for m in range(1, 13)})
N = 40


def _mondo():
    """40 titoli con un comunicato a trimestre (ogni anno nello stesso giorno del calendario più un ritardo a caso: spesso in ritardo
    sulla data dell'anno prima); ogni titolo perde il 5% il giorno dopo un comunicato in ritardo. MANCA è membro senza prezzi; ESCE
    deposita i conti del secondo trimestre 2018 il 14 maggio, smette di depositare dal 1° aprile 2019 (in ritardo dal 14 maggio 2019) e
    lascia l'indice a fine maggio 2019, prima dei 30 giorni."""
    rng = np.random.default_rng(58)
    nomi = [f"T{i:02d}" for i in range(N)]
    pos = {g: i for i, g in enumerate(GIORNI)}
    dep = {}
    for i, s in enumerate(nomi + ["MANCA", "ESCE"]):
        x = []
        for y in range(2016, 2025):
            for q in range(4):
                d = date(y, 1, 20) + D(int(i % 15) + 91 * q + int(rng.choice([0, 0, 2, 9])))
                while d not in pos:
                    d += D(1)
                x.append(d)
        if s == "ESCE":
            x = [d for d in x if d < date(2019, 4, 1) and not date(2018, 4, 1) <= d < date(2018, 7, 1)] + [date(2018, 5, 14)]
        dep[s] = sorted(set(x))
    t = pd.DatetimeIndex([pd.Timestamp(g) + pd.Timedelta(hours=5) for g in GIORNI]).tz_localize("UTC")
    barre, rett = {}, {}

    def titolo(r, livello):
        close = livello * np.cumprod(1 + r)
        apertura = np.concatenate([[livello], close[:-1]]) * (1 + r * 0.5)
        df = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.002, "low": np.minimum(apertura, close) * 0.998,
                           "close": close, "dividendo": 0.0, "frazionamento": 1.0}, index=t)
        return df, pd.Series(close, index=pd.Index(GIORNI))
    for s in nomi + ["ESCE"]:
        r = rng.normal(0.0003, 0.01, len(GIORNI))
        for d in dep[s]:
            k = pos[d]
            if p058.data_attesa(dep[s], GIORNI[k - 1]) is not None and k + 1 < len(GIORNI):
                r[k + 1] -= 0.05
        barre[s], rett[s] = titolo(r, 20 + 60 * rng.random())
    barre["SPY"], rett["SPY"] = titolo(rng.normal(0.0004, 0.01, len(GIORNI)), 200.0)
    membri = {g: set(nomi) | {"MANCA"} | ({"ESCE"} if g < date(2019, 5, 31) else set()) for g in FINI}
    return membri, dep, barre, rett


def _finto(monkeypatch, tmp_path):
    membri, dep, barre, rett = _mondo()
    spy = rett["SPY"]

    def prepara(s, fino, tipo_raw, tipo_az):
        if s not in barre:
            raise FileNotFoundError(s)
        keep = [g <= fino for g in GIORNI]
        return barre[s][keep], rett[s][keep], []

    monkeypatch.setattr(p058, "fine_mese", lambda: (FINI, membri))
    monkeypatch.setattr(p058, "carica_depositi", lambda finta=False: dep)
    monkeypatch.setattr(p058, "scarica", lambda *a, **k: [])
    monkeypatch.setattr(p058, "prepara_titolo", prepara)
    monkeypatch.setattr(p058, "comprare_e_tenere", lambda simbolo, dal, al: spy[(spy.index >= dal) & (spy.index <= al)].pct_change().dropna())
    monkeypatch.setattr(p058, "RISULTATI", tmp_path / "P058_risultati.md")
    monkeypatch.setattr(p058, "dtb3", lambda: pd.Series([2.0, 2.0], index=[date(2015, 1, 2), date(2024, 12, 31)]))   # il 2% fisso
    tenuto = {}
    vera = p058.calcola
    monkeypatch.setattr(p058, "calcola", lambda finta=False: tenuto.setdefault("c", vera(finta)))
    return tenuto


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)                  # carica_serie e salva_serie: nella cartella finta
    tenuto = _finto(monkeypatch, tmp_path)
    p058.main()

    c = tenuto["c"]
    ops = c["ops"]
    assert c["info"]["decisioni"][0] == date(2017, 1, 3) and c["info"]["decisioni"][-1] == date(2024, 12, 30)
    assert c["senza"] == ["MANCA (FileNotFoundError)"] and all(op.simbolo != "MANCA" for op in ops)
    assert len(ops) > 200 and {op.motivo for op in ops} <= {"comunicato", "30 giorni", "indice", "aperta alla fine"}
    esce = [op for op in ops if op.simbolo == "ESCE"]
    assert [(op.ingresso, op.motivo, op.uscita) for op in esce if op.attesa == date(2019, 5, 13)] == \
        [(date(2019, 5, 14), "indice", date(2019, 5, 31))]
    assert all(op.ingresso < date(2019, 5, 31) for op in esce)
    assert all(op.ingresso >= date(2017, 1, 3) and (op.uscita is None or op.uscita > op.ingresso) for op in ops)
    # mai più di 20 titoli venduti insieme, e lo SPY sempre comprato
    r = c["out"]["costi"]
    e = r.esecuzioni
    tenute = e.pivot_table(index="giorno", columns="simbolo", values="quantita", aggfunc="sum").fillna(0).cumsum()
    assert (tenute.drop(columns="SPY") < 0).sum(axis=1).max() <= 20 and (tenute["SPY"] >= 0).all()
    assert r.rifiutati == 0 and c["registro"]["senza prezzo"] == 0
    # il segno: i titoli scendono dopo il comunicato in ritardo, la lettura nei giorni del comunicato è negativa e la strategia guadagna
    lt = c["letture"]
    assert np.mean([x for _, x in lt["comunicato"]]) < -0.03 and np.mean([x for _, x in lt["tutta"]]) < -0.02
    assert c["g"]["senza costi"].add(1).prod() > 1.1
    testo = (tmp_path / "P058_risultati.md").read_text()
    assert "# Prova 58 — risultati" in testo and "**Esito da sola**" in testo and "Esito: " in testo
    assert "ambiguità chiuse così" in testo and "nan" not in testo.split("| | La strategia")[1]
    assert "I ritardi" in testo and "Le uscite" in testo and "giorni del comunicato" in testo
    assert "I contanti al tasso dei buoni del Tesoro** (DTB3 di FRED dal 2015-01-02" in testo
    assert "Sharpe con i contanti a zero (come le prove 55-57, da leggere)" in testo
    cassa = pd.Series(c["registro"]["cassa"]).reindex(c["g"]["costi"].index)
    assert 0.95 < cassa.median() < 1.05                         # la vendita allo scoperto paga lo SPY: il conto resta in contanti
    # l'esame e la serie salvata sono con i contanti al 2%: circa 0,0056% al giorno di borsa in più dei contanti a zero
    for k in ("costi", "costi doppi", "senza costi"):
        d = c["g"][k] - c["zero"][k]
        assert (d >= 0).all() and 0.95 * 0.02 / 252 < d.mean() < 1.1 * 0.02 / 250
    assert (tmp_path / "serie" / "P058_conti_in_ritardo.csv").exists() and (tmp_path / "serie" / "P058_miscela.csv").exists()
    salvata = pd.read_csv(tmp_path / "serie" / "P058_conti_in_ritardo.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), c["g"]["costi"].to_numpy())


def test_senza_fred_il_programma_si_ferma_prima_dei_prezzi(tmp_path, monkeypatch):
    _finto(monkeypatch, tmp_path)

    def senza_rete():
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p058, "dtb3", senza_rete)
    monkeypatch.setattr(p058, "prepara_titolo", lambda *a, **k: pytest.fail("i prezzi non si guardano"))
    with pytest.raises(SystemExit, match="ConnectionError: FRED non risponde"):
        p058.main()
    assert not (tmp_path / "P058_risultati.md").exists()


def test_nessuna_operazione_si_scrive_lo_stesso(tmp_path, monkeypatch):
    tenuto = _finto(monkeypatch, tmp_path)
    monkeypatch.setattr(p058, "carica_depositi", lambda finta=False: {})
    p058.main()
    assert tenuto["c"]["g"] is None and tenuto["c"]["ops"] == []
    testo = (tmp_path / "P058_risultati.md").read_text()
    assert "Nessuna operazione" in testo and "I ritardi" in testo
