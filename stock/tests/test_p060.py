"""La prova 60 (le vendite allo scoperto di ogni giorno) senza rete: la lettura dei file giornalieri di FINRA (formato, riga finale, la
barra delle classi), il 403, i ritentativi e la ripresa dello scarico (solo i membri, fuori dal repository), la parte venduta sui 5
giorni di borsa fino alla decisione compresa (e i 20 da leggere), i membri senza righe o con volume zero fuori, la scelta dei 50 e 50
(parità alfabetica, meno di 100 niente), i contanti al tasso dei buoni nel conto, lo Sharpe dell'esame oltre i contanti, la fermata senza
FRED, e il programma intero su dati finti (niente rete, niente prezzi veri, niente dati di FINRA veri)."""
import math
import shutil
from datetime import date

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import finra_giorno
from stock.prove import p001, p060
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella

INTESTAZIONE = "Date|Symbol|ShortVolume|ShortExemptVolume|TotalVolume|Market"


def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


def file_di(g: date, righe, finale: bool = True) -> str:
    """Un file di FINRA finto (valori inventati), con gli «a capo» di Windows e la riga finale con il numero delle righe."""
    corpo = "".join(f"{g:%Y%m%d}|{s}|{c}|0|{t}|B,Q,N\r\n" for s, c, t in righe)
    return INTESTAZIONE + "\r\n" + corpo + (f"{len(righe)}\r\n" if finale else "")


# --- la lettura dei file e lo scarico ---------------------------------------------------------------------------------------------------
def test_la_lettura_di_un_file_di_finra():
    g = date(2019, 1, 2)
    testo = file_di(g, [("AAPL", 1000.5, 4000), ("BRK/B", 300, 1000.25), ("BACpD/CL", 5, 10)])
    df = finra_giorno.leggi(testo, g)
    assert list(df.columns) == ["giorno", "simbolo", "corto", "esente", "totale", "mercati"]
    assert list(df["simbolo"]) == ["AAPL", "BRK/B", "BACpD/CL"] and set(df["giorno"]) == {g}
    assert df["corto"].tolist() == [1000.5, 300.0, 5.0] and df["totale"].iloc[1] == 1000.25 and df["mercati"].iloc[0] == "B,Q,N"
    assert finra_giorno.simbolo_comune("BRK/B") == "BRK.B" and finra_giorno.simbolo_comune("BF/B") == "BF.B"
    assert finra_giorno.simbolo_comune(" AAPL ") == "AAPL" and finra_giorno.simbolo_comune("BRK.B") == "BRK.B"
    assert len(finra_giorno.leggi(file_di(g, [("AAPL", 1, 2)], finale=False), g)) == 1        # senza la riga finale va bene
    with pytest.raises(ValueError, match="troncato"):
        finra_giorno.leggi(file_di(g, [("AAPL", 1, 2), ("MSFT", 1, 2)])[:-3] + "3\r\n", g)   # la riga finale dice 3, le righe sono 2
    with pytest.raises(ValueError, match="intestazione"):
        finra_giorno.leggi("<?xml version='1.0'?><Error><Code>AccessDenied</Code></Error>", g)
    with pytest.raises(ValueError, match="altri giorni"):
        finra_giorno.leggi(file_di(date(2019, 1, 3), [("AAPL", 1, 2)]), g)
    with pytest.raises(ValueError, match="riga inattesa"):
        finra_giorno.leggi(INTESTAZIONE + "\n20190102|AAPL|1|0|2\n", g)


class Risposta:
    def __init__(self, codice: int, testo: str = ""):
        self.status_code, self.text = codice, testo


class Server:
    """Un server finto: per ogni giorno l'elenco delle risposte in ordine (l'ultima si ripete); conta le richieste."""
    def __init__(self, risposte: dict):
        self.risposte, self.chiamate = risposte, []

    def sessione(self):
        server = self

        class Sessione:
            def __init__(self):
                self.headers = {}

            def get(self, url, timeout):
                g = date(int(url[-12:-8]), int(url[-8:-6]), int(url[-6:-4]))
                server.chiamate.append(g)
                r = server.risposte[g]
                x = r.pop(0) if len(r) > 1 else r[0]
                if isinstance(x, Exception):
                    raise x
                return x
        return Sessione()


def test_lo_scarico_il_403_i_ritentativi_la_ripresa_e_solo_i_membri(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    g1, g2, g3, festa, prima = date(2019, 1, 2), date(2019, 1, 3), date(2019, 1, 4), date(2019, 1, 1), date(2018, 7, 31)
    server = Server({
        g1: [Risposta(200, file_di(g1, [("AAPL", 10, 40), ("BRK/B", 3, 10), ("XYZ", 1, 2), ("BRK/A", 1, 1)]))],
        g2: [Risposta(503), requests.ConnectionError("giù"), Risposta(200, file_di(g2, [("AAPL", 20, 40)]))],
        g3: [Risposta(403), Risposta(200, file_di(g3, [("BRK/B", 1, 4)]))],           # un 403 passeggero: si richiede
        festa: [Risposta(403)],                                                       # nessun file: 403 due volte
    })
    attese = []
    kw = {"sessione_nuova": server.sessione, "dormi": attese.append, "insieme": 2}
    membri = ["AAPL", "BRK.B", "MSFT"]
    info = finra_giorno.scarica([g1, g2, g3, festa, prima, g1], membri, **kw)
    assert info["chiesti"] == 5 and info["prima di FINRA"] == 1 and info["in archivio"] == 0
    assert info["scaricati"] == 3 and info["senza file"] == [festa] and info["falliti"] == []
    assert prima not in server.chiamate and server.chiamate.count(festa) == 2 and server.chiamate.count(g2) == 3
    assert server.chiamate.count(g3) == 2 and 2.0 in attese and 4.0 in attese                        # le attese raddoppiano
    base = finra_giorno.cartella(membri)
    assert base.parent == (tmp_path / "dati").resolve() / "finra_giorno"                                        # fuori dal repository
    assert (base / "2019" / "20190102.csv.gz").exists() and not list(base.rglob("*.parziale"))
    assert not (base / "2019" / "20190101.csv.gz").exists()                                         # il giorno senza file non si salva
    # la ripresa: i giorni già in archivio non si richiedono, quello senza file sì
    df, info2 = finra_giorno.carica([g1, g2, g3, festa], membri, **kw)
    assert info2["in archivio"] == 3 and info2["scaricati"] == 0 and info2["senza file"] == [festa]
    assert server.chiamate.count(g1) == 1 and server.chiamate.count(festa) == 4
    assert list(df.columns) == ["giorno", "simbolo", "corto", "esente", "totale"] and info2["doppioni"] == 0
    assert sorted(df.itertuples(index=False, name=None)) == [
        (g1, "AAPL", 10.0, 0.0, 40.0), (g1, "BRK.B", 3.0, 0.0, 10.0), (g2, "AAPL", 20.0, 0.0, 40.0), (g3, "BRK.B", 1.0, 0.0, 4.0)]
    # un elenco di simboli diverso va in un'altra cartella (un file non ha mai meno simboli di quelli chiesti)
    assert finra_giorno.cartella(membri + ["XYZ"]) != base and finra_giorno.cartella(["BRK/B", "AAPL", "MSFT"]) == base


def test_un_giorno_che_non_si_scarica_ferma_la_prova_e_i_file_restano(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    g1, g2, g3 = date(2019, 1, 2), date(2019, 1, 3), date(2019, 1, 4)
    server = Server({g1: [Risposta(200, file_di(g1, [("AAPL", 10, 40)]))], g2: [Risposta(500)],
                     g3: [Risposta(200, "<html>manutenzione</html>")]})
    attese = []
    with pytest.raises(SystemExit, match="2 giorni non scaricati"):
        finra_giorno.carica([g1, g2, g3], ["AAPL"], sessione_nuova=server.sessione, dormi=attese.append)
    assert server.chiamate.count(g2) == finra_giorno.TENTATIVI and server.chiamate.count(g3) == 1
    base = finra_giorno.cartella(["AAPL"])
    assert (base / "2019" / "20190102.csv.gz").exists() and not (base / "2019" / "20190103.csv.gz").exists()
    assert not (base / "2019" / "20190104.csv.gz").exists()


# --- il segnale e la scelta ----------------------------------------------------------------------------------------------------------
CAL = feriali("2019-01-02", "2019-03-29", senza=(date(2019, 1, 21), date(2019, 2, 18)))


def righe(*x) -> pd.DataFrame:
    return pd.DataFrame([(date.fromisoformat(g), s, float(c), float(t)) for g, s, c, t in x],
                        columns=["giorno", "simbolo", "corto", "totale"])


def test_la_parte_venduta_sui_5_giorni_fino_alla_decisione_compresa():
    g = date(2019, 1, 31)
    f5 = p060.finestra(CAL, g, 5)
    assert f5 == [date(2019, 1, 25), date(2019, 1, 28), date(2019, 1, 29), date(2019, 1, 30), date(2019, 1, 31)]
    f20 = p060.finestra(CAL, g, 20)
    assert len(f20) == 20 and f20[-1] == g and f20[0] == date(2019, 1, 3)          # 21 giorni di borsa a gennaio (il 21 chiuso)
    assert p060.finestra(CAL, date(2019, 2, 2), 5)[-1] == date(2019, 2, 1)          # un sabato: fino all'ultimo giorno di borsa
    x = righe(("2019-01-24", "A", 900, 1000),                                       # il giorno prima della finestra: fuori
              ("2019-01-25", "A", 100, 1000), ("2019-01-31", "A", 300, 1000),       # dentro, il giorno della decisione compreso
              ("2019-02-01", "A", 1000, 1000),                                      # il giorno dopo: futuro, fuori
              ("2019-01-28", "B", 50, 100), ("2019-01-03", "B", 100, 100),            # B: un giorno nei 5, uno nei 20
              ("2019-01-02", "B", 999, 1000))                                       # il 21° giorno prima: fuori anche dai 20
    corto, totale = p060.tabelle(x)
    v5, senza, zero = p060.parte_venduta(corto, totale, f5, {"A", "B"})
    assert v5 == {"A": pytest.approx(400 / 2000), "B": pytest.approx(0.5)} and senza == [] and zero == []
    v20, _, _ = p060.parte_venduta(corto, totale, f20, {"A", "B"})
    assert v20 == {"A": pytest.approx(1300 / 3000), "B": pytest.approx(150 / 200)}


def test_i_membri_senza_righe_o_con_volume_zero_restano_fuori():
    f5 = p060.finestra(CAL, date(2019, 1, 31), 5)
    x = righe(("2019-01-25", "A", 10, 100), ("2019-01-30", "A", 30, 100),   # due giorni su cinque: resta, con le somme di quei due
              ("2019-01-24", "C", 10, 100),                                 # righe solo fuori dalla finestra: senza righe
              ("2019-01-29", "Z", 0, 0), ("2019-01-31", "Z", 0, 0),        # volume totale zero
              ("2019-01-31", "N", 5, 10))                                   # non è un membro: non si guarda
    corto, totale = p060.tabelle(x)
    v, senza, zero = p060.parte_venduta(corto, totale, f5, {"A", "C", "Z", "M"})
    assert v == {"A": pytest.approx(0.2)} and senza == ["C", "M"] and zero == ["Z"]
    vuote = p060.tabelle(righe())
    assert p060.parte_venduta(*vuote, f5, {"A"}) == ({}, ["A"], [])          # nessuna riga (per esempio, nessun file)


def test_la_scelta_dei_50_e_50():
    valori = {f"S{i:03d}": i / 1000 for i in range(120)}
    comprati, venduti = p060.scelta(valori)
    assert comprati == [f"S{i:03d}" for i in range(50)] and venduti == [f"S{i:03d}" for i in range(70, 120)]   # comprati i più bassi
    # a parità, ordine alfabetico: quattro titoli con lo stesso valore a cavallo del cinquantesimo
    pari = dict(valori) | {"S048": 0.0485, "S049": 0.0485, "S050": 0.0485, "A99": 0.0485}
    comprati, _ = p060.scelta(pari)
    assert len(comprati) == 50 and "A99" in comprati and "S048" in comprati and "S049" not in comprati and "S050" not in comprati
    alti = dict(valori) | {"Z1": 0.9, "A1": 0.9}
    _, venduti = p060.scelta(alti)
    assert {"A1", "Z1", "S119"} <= set(venduti) and "S070" not in venduti and "S071" not in venduti and "S072" in venduti
    # meno di 100 membri con il segnale: niente; con 100 giusti tutti, 50 e 50
    assert p060.scelta({f"S{i:03d}": i / 1000 for i in range(99)}) == ([], [])
    c, v = p060.scelta({f"S{i:03d}": i / 1000 for i in range(100)})
    assert len(c) == len(v) == 50 and not set(c) & set(v) and len(set(c) | set(v)) == 100
    # i quinti (da leggere): n/5 per parte, senza tetto
    r = {s: (1.0 if x < 0.024 else -1.0 if x >= 0.096 else 0.0) for s, x in valori.items()}
    assert p060.quinti(valori, r) == pytest.approx(2.0) and p060.quinti({"A": 1.0}, {"A": 0.0}) is None


# --- l'esame oltre i contanti e la fermata senza FRED ---------------------------------------------------------------------------------
def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    cal = feriali("2018-09-04", "2024-12-31")
    tassi = pd.Series(2.0, index=feriali("2015-01-02", "2024-12-31"))
    cassa = contanti(cal, tassi)
    rng = np.random.default_rng(60)
    rumore = rng.normal(0, 1e-5, len(cassa))
    g = cassa + (rumore - rumore.mean())                     # i soli contanti, con un rumore piccolo e a media zero
    spy_r = cassa + 0.0008 + rng.normal(0, 0.01, len(cassa))
    miscela = pd.Series(rng.normal(3e-4, 0.005, len(cassa)), index=cassa.index)
    tutte = {"P025_miscela": miscela, "X": pd.Series(rng.normal(0, 0.01, len(cassa)), index=cassa.index), "P060_vendite_del_giorno": g}
    c = {"g": {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}, "spy": spy_r}
    e, mi, tutte_o = p060.esami(c, tutte, tassi)
    assert sr(g) > 10 > sr(spy_r)                            # sui rendimenti grezzi i contanti passerebbero
    assert not e["condizioni"][0] and not e["passa"]         # oltre i contanti no
    assert e["go"]["costi"].equals(oltre_i_contanti(g, tassi)) and e["spy_o"].equals(oltre_i_contanti(spy_r, tassi))
    assert set(tutte_o) == set(tutte) and all(tutte_o[k].equals(oltre_i_contanti(tutte[k], tassi)) for k in tutte)
    o = oltre_i_contanti(g, tassi)
    assert e["ast"]["t_sharpe"] == pytest.approx(asticella.sharpe(o) * math.sqrt(len(o)))
    assert mi["sr_parte"] == pytest.approx(sr(o)) and mi["sr_miscela"] == pytest.approx(sr(oltre_i_contanti(miscela, tassi)))
    assert mi["corr"] == pytest.approx(float(np.corrcoef(miscela, g)[0, 1])) and mi["entra"] == all(mi["condizioni"])


def test_senza_fred_ci_si_ferma_prima_dei_prezzi_e_di_finra(monkeypatch):
    def senza_rete():
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p060, "dtb3", senza_rete)
    monkeypatch.setattr(p060, "fonti_vere", lambda: pytest.fail("prima dei prezzi e di FINRA ci si ferma"))
    with pytest.raises(SystemExit, match="DTB3 di FRED"):
        p060.calcola()
    with pytest.raises(SystemExit, match="non si fa senza"):
        p060.main()
    monkeypatch.setattr(p060, "dtb3", lambda: pd.Series([2.0], index=[date(2019, 6, 3)]))      # non copre il 2015-2024
    with pytest.raises(SystemExit, match="non copre"):
        p060.tassi_dei_buoni()
    finti, fonte = p060.tassi_dei_buoni(finta=True)                                            # la prova locale: niente FRED
    assert (finti == 2.0).all() and "finto" in fonte


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
def _finto(monkeypatch, tmp_path, **kw):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)                  # carica_serie e salva_serie: nella cartella finta
    monkeypatch.setattr(p060, "RISULTATI", tmp_path / "P060_risultati.md")
    monkeypatch.setattr(p060, "fonti_vere", lambda: p060.fonti_finte(**kw))
    monkeypatch.setattr(p060, "dtb3", lambda: pd.Series([2.0, 2.0], index=[date(2015, 1, 2), date(2024, 12, 31)]))   # il 2% fisso
    tenuto = {}
    vera = p060.calcola
    monkeypatch.setattr(p060, "calcola", lambda finta=False: tenuto.setdefault("c", vera(finta)))
    return tenuto


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    tenuto = _finto(monkeypatch, tmp_path, seme=7, titoli=110, effetto=0.01)
    p060.main()
    c = tenuto["c"]
    assert c["decisioni"] == 76 and c["prima_decisione"] == date(2018, 8, 31) and c["ultima_decisione"] == date(2024, 11, 29)
    assert c["senza"] == ["MANCA (FileNotFoundError)"] and dict(c["senza_righe"]) == {"SENZA": 76}
    cont = pd.DataFrame(c["conteggi"], columns=["anno", "membri", "senza", "zero", "senza_prezzo", "con_segnale", "buchi"])
    assert set(cont["senza"]) == {1} and set(cont["zero"]) == {1} and set(cont["senza_prezzo"]) == {1}     # SENZA, ZERO e MANCA
    assert set(cont["con_segnale"]) <= {104, 105} and c["saltati"] == [] and c["tra_100_e_250"] == 76
    assert c["finra"]["senza file"] == [p060.SENZA_FILE_FINTO] and c["finestre_bucate"] == 1           # il 29 maggio 2019
    assert c["giorni_finra"][0] == date(2018, 8, 1) and c["giorni_finra"][-1] == date(2024, 11, 29)
    # la scelta di una decisione rifatta a mano dalle righe di FINRA dei 5 giorni
    f = p060.fonti_finte(seme=7, titoli=110, effetto=0.01)
    g = date(2021, 6, 30)
    giorni = p060.finestra(f.giorni(), g, 5)
    x, _ = f.finra(giorni, sorted(f.membri[g]))
    s = x.groupby("simbolo")[["corto", "totale"]].sum()
    s = s[(s["totale"] > 0) & s.index.isin(sorted(f.membri[g] - {"MANCA"}))]
    quota = (s["corto"] / s["totale"]).sort_values(kind="stable")
    assert c["elenchi"][g] == (sorted(quota.index[:50]), sorted(quota.index[-50:]))
    ls = np.array([v for _, v in c["mesi"]])
    assert len(ls) == 76 and ls.mean() > 0                    # l'effetto messo nei dati si vede, e con il segno giusto
    gc = c["g"]["costi"]
    assert gc.index.min() == date(2018, 9, 3)                 # il primo ordine: il giorno dopo la fine di agosto (calendario finto)
    # i contanti al tasso nel conto: comprati e venduti a metà, il conto resta quasi tutto in contanti
    cassa = pd.Series(c["out"]["costi"].cassa).reindex(gc.index)
    assert 0.9 < cassa.median() < 1.1
    for k in ("costi", "costi doppi", "senza costi"):
        d = c["g"][k] - c["zero"][k]
        assert 0.8 * 0.02 / 252 < d.mean() < 1.2 * 0.02 / 250
    # le serie salvate: i rendimenti con i costi e con i contanti al tasso (non oltre i contanti)
    salvata = pd.read_csv(tmp_path / "serie" / "P060_vendite_del_giorno.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy())
    assert (tmp_path / "serie" / "P060_miscela.csv").exists()
    testo = (tmp_path / "P060_risultati.md").read_text()
    assert "# Prova 60 — risultati" in testo and "**Esito da sola**" in testo and "Esito della miscela" in testo
    assert "ambiguità chiuse così" in testo and "I file di FINRA" in testo and "senza file 1 (2019-05-29)" in testo
    assert "SENZA (76)" in testo and "Lo stesso con i 20 giorni" in testo and "I quinti" in testo
    assert "nan" not in testo.split("## L'esame da sola")[1].split("## Da leggere")[0]


def test_nessun_mese_con_le_posizioni_si_scrive_lo_stesso(tmp_path, monkeypatch):
    tenuto = _finto(monkeypatch, tmp_path, titoli=100)          # 95 membri con il segnale ogni mese: meno di 100
    for f in (tmp_path / "serie").glob("P060_*.csv"):            # le serie vere della prova 60, copiate da `_finto`, si tolgono:
        f.unlink()                                              # qui si guarda che questo lancio non ne scriva
    p060.main()
    assert tenuto["c"]["g"] is None and len(tenuto["c"]["saltati"]) == 76
    testo = (tmp_path / "P060_risultati.md").read_text()
    assert "Nessun mese con almeno 100 membri con il segnale" in testo and "I membri fuori, per anno" in testo
    assert not (tmp_path / "serie" / "P060_vendite_del_giorno.csv").exists()


def test_troppi_giorni_senza_file_fermano_la_prova(tmp_path, monkeypatch):
    f = p060.fonti_finte(titoli=110)
    vera = f.finra

    def rifiuta(giorni, simboli):                               # il server risponde 403 a tutto dal 2020
        x, info = vera(giorni, simboli)
        tolti = sorted(g for g in giorni if g >= date(2020, 1, 1))
        return x[x["giorno"] < date(2020, 1, 1)], {**info, "senza file": tolti}
    f.finra = rifiuta
    _finto(monkeypatch, tmp_path)
    monkeypatch.setattr(p060, "fonti_vere", lambda: f)
    with pytest.raises(SystemExit, match="giorni di borsa senza il file di FINRA"):
        p060.main()
    assert not (tmp_path / "P060_risultati.md").exists()


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p060, "RISULTATI", tmp_path / "P060_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "scarica", "prepara_titolo", "comprare_e_tenere", "fonti_vere", "giorni_di_borsa"):
        monkeypatch.setattr(p060, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(finra_giorno, "scarica", lambda *a, **k: pytest.fail("nella prova finta niente FINRA"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    piccolo = p060.fonti_finte
    monkeypatch.setattr(p060, "fonti_finte", lambda: piccolo(titoli=110))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p060.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P060_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
