"""Le parti nuove della prova 56 (le aziende legate dalle notizie): i collegamenti dalle notizie dei 12 mesi prima (al massimo 5 simboli,
solo i membri del giorno, peso = notizie in comune, niente notizie future), il segnale (almeno 3 collegati, il titolo stesso escluso), la
scelta dei 50 e 50, e il programma intero su dati finti piccoli (senza le chiavi di Alpaca, senza prezzi e senza notizie vere)."""
import shutil
from datetime import UTC, date, datetime, timedelta
from itertools import combinations

import numpy as np
import pandas as pd
import pytest

from stock.prove import p001, p056

GIORNI = [d.date() for d in pd.bdate_range("2015-11-02", "2024-12-31")]
FINI = sorted({max(d for d in GIORNI if (d.year, d.month) == (y, m)) for y in range(2016, 2025) for m in range(1, 13)})
K = FINI.index(date(2017, 1, 31))                        # la decisione di fine gennaio 2017: la finestra parte dal 29 gennaio 2016


def notizie(*righe) -> pd.DataFrame:
    """Notizie finte: (istante, simboli)."""
    return pd.DataFrame({"creata": pd.to_datetime([t for t, _ in righe], utc=True), "simboli": [list(s) for _, s in righe]})


def legami(righe, membri, k=K, universo=None):
    coppie, _ = p056.coppie_per_tratto(notizie(*righe), p056.confini_di(FINI), universo)
    return p056.collegamenti(coppie, k, membri)


def a_meta_mese(y, m):
    return datetime(y, m, 10, 15, tzinfo=UTC)


def test_i_confini_sono_le_chiusure_di_new_york():
    c = p056.confini_di(FINI)
    assert len(c) == len(FINI) + 1 and c[0] == p056.INIZIO
    assert c[K + 1].astimezone(UTC) == datetime(2017, 1, 31, 21, tzinfo=UTC)     # d'inverno le 16:00 sono le 21:00 UTC
    assert c[FINI.index(date(2017, 6, 30)) + 1].astimezone(UTC) == datetime(2017, 6, 30, 20, tzinfo=UTC)    # d'estate le 20:00


def test_notizie_con_1_5_e_6_simboli():
    membri = {"A", "B", "C", "D", "E", "F"}
    t = a_meta_mese(2016, 6)
    assert legami([(t, ["A"])], membri) == {}                                        # un solo simbolo: nessun legame
    cinque = legami([(t, ["A", "B", "C", "D", "E"])], membri)
    assert cinque["A"] == {"B": 1, "C": 1, "D": 1, "E": 1} and sum(len(v) for v in cinque.values()) == 20   # 10 coppie, nei due versi
    assert legami([(t, ["A", "B", "C", "D", "E", "F"])], membri) == {}               # 6 simboli: un elenco
    assert legami([(t, ["A", "B", "X1", "X2", "X3", "X4"])], membri) == {}           # 6 simboli anche se solo 2 sono membri
    assert legami([(t, ["A", "A", "B", "C", "D", "E"])], membri)["A"]["B"] == 1      # i simboli ripetuti contano una volta


def test_solo_i_membri_del_giorno_della_decisione():
    t = a_meta_mese(2016, 6)
    x = legami([(t, ["A", "X"]), (t, ["A", "B", "Z"])], {"A", "B"})                    # X e Z non sono membri alla decisione
    assert x == {"A": {"B": 1}, "B": {"A": 1}}
    assert "Z" in legami([(t, ["A", "B", "Z"])], {"A", "B", "Z"})["A"]               # Z lo era: allora collega
    # l'universo serve solo a fare meno coppie: con o senza, il risultato è lo stesso
    assert legami([(t, ["A", "B", "Z"])], {"A", "B"}, universo={"A", "B", "Z", "Q"}) == x


def test_i_pesi_sono_le_notizie_in_comune():
    righe = [(a_meta_mese(2016, 3), ["A", "B"]), (a_meta_mese(2016, 9), ["B", "A", "C"]), (a_meta_mese(2016, 12), ["A", "C", "D"])]
    x = legami(righe, {"A", "B", "C", "D"})
    assert x["A"] == {"B": 2, "C": 2, "D": 1} and x["B"] == {"A": 2, "C": 1} and x["D"] == {"A": 1, "C": 1}
    assert all(x[a][b] == x[b][a] for a in x for b in x[a])                          # simmetrici
    assert all(a not in x[a] for a in x)                                             # mai sé stesso


def test_niente_notizie_future_e_i_bordi_della_finestra():
    m = {"A", "B"}
    chiusura = datetime(2017, 1, 31, 21, tzinfo=UTC)                                 # la decisione
    inizio = datetime(2016, 1, 29, 21, tzinfo=UTC)                                   # la chiusura di 12 fine mese prima
    assert legami([(chiusura, ["A", "B"])], m) != {}                                 # alla chiusura: si sa
    assert legami([(chiusura + timedelta(seconds=1), ["A", "B"])], m) == {}          # un secondo dopo: futuro
    assert legami([(datetime(2017, 2, 15, 15, tzinfo=UTC), ["A", "B"])], m) == {}    # il mese dopo: futuro
    assert legami([(inizio, ["A", "B"])], m) == {}                                   # la chiusura di inizio è esclusa
    assert legami([(inizio + timedelta(seconds=1), ["A", "B"])], m) != {}
    assert legami([(datetime(2016, 1, 4, 15, tzinfo=UTC), ["A", "B"])], m) == {}     # 13 mesi prima: fuori
    # la prima decisione (fine dicembre 2016) parte dalla chiusura del 31 dicembre 2015
    k0 = FINI.index(date(2016, 12, 30))
    assert legami([(datetime(2016, 1, 4, 15, tzinfo=UTC), ["A", "B"])], m, k=k0) != {}
    assert legami([(datetime(2015, 12, 31, 21, 0, 1, tzinfo=UTC), ["A", "B"])], m, k=k0) != {}  # un secondo dopo quella chiusura
    assert legami([(datetime(2015, 12, 31, 21, tzinfo=UTC), ["A", "B"])], m, k=k0) == {}        # la chiusura stessa: esclusa
    assert legami([(datetime(2015, 12, 31, 20, 59, tzinfo=UTC), ["A", "B"])], m, k=k0) == {}    # prima: fuori da ogni tratto


def test_le_coppie_per_mese_danno_lo_stesso_del_conto_diretto():
    rng = np.random.default_rng(3)
    nomi = [f"S{i:02d}" for i in range(30)]
    t0 = datetime(2016, 1, 1, tzinfo=UTC).timestamp()
    righe = [(datetime.fromtimestamp(t0 + rng.random() * 3 * 365 * 86400, tz=UTC),
              [str(x) for x in rng.choice(nomi + ["X", "Y"], size=int(rng.integers(1, 8)))]) for _ in range(3000)]
    n = notizie(*righe)
    coppie, conta = p056.coppie_per_tratto(n, p056.confini_di(FINI), nomi)
    assert conta["nei tratti"] == 3000 and sum(v for k, v in conta.items() if k.startswith("con ") and "universo" not in k) == 3000
    for k in (FINI.index(date(2016, 12, 30)), FINI.index(date(2017, 7, 31)), FINI.index(date(2018, 11, 30))):
        membri = set(nomi[k % 7:])
        da, a = p056.confini_di(FINI)[k - 11], p056.confini_di(FINI)[k + 1]
        atteso: dict[str, dict[str, int]] = {}
        for t, s in righe:
            s = sorted(set(s))
            if not (da < t <= a) or len(s) > 5:
                continue
            for x, y in combinations([v for v in s if v in membri], 2):
                atteso.setdefault(x, {}).setdefault(y, 0)
                atteso[x][y] += 1
                atteso.setdefault(y, {}).setdefault(x, 0)
                atteso[y][x] += 1
        assert p056.collegamenti(coppie, k, membri) == atteso


def test_il_segnale():
    legati = {"A": {"B": 2, "C": 1, "D": 1}, "E": {"B": 1, "C": 1}, "F": {"F": 9, "B": 1, "C": 1}, "G": {"B": 1, "C": 1, "Z": 1}}
    r = {"A": 0.5, "B": 0.10, "C": 0.04, "D": -0.02, "E": 9.0, "F": 0.0, "G": 0.0}
    v, quanti = p056.segnale(legati, r, ["A", "E", "F", "G", "H"])
    assert set(v) == {"A"} and abs(v["A"] - (2 * 0.10 + 0.04 - 0.02) / 4) < 1e-12    # media pesata; il rendimento di A non entra
    assert quanti == {"A": 3, "E": 2, "F": 2, "G": 2, "H": 0}                        # E: 2 soli; F: sé stesso non conta; G: Z senza rendimento
    senza_d = {k: x for k, x in r.items() if k != "D"}
    assert p056.segnale(legati, senza_d, ["A"])[0] == {}                             # un collegato senza rendimento: restano 2
    assert p056.segnale(legati, r, ["B"])[0] == {}                                   # B non ha collegati propri nell'elenco
    assert "E" not in p056.segnale(legati, r, ["A"])[1]                              # solo i titoli chiesti


def test_la_scelta_dei_50_e_50():
    nomi = [f"T{i:03d}" for i in range(300)]
    assert p056.scelta({s: float(i) for i, s in enumerate(nomi[:99])}) == ([], [])    # meno di 100: niente
    alti, bassi = p056.scelta({s: float(i) for i, s in enumerate(nomi[:100])})
    assert alti == nomi[80:100] and bassi == nomi[:20]                                # il 20%
    alti, bassi = p056.scelta({s: float(i) for i, s in enumerate(nomi[:249])})
    assert len(alti) == len(bassi) == 49                                              # il 20% per difetto, sotto i 50
    alti, bassi = p056.scelta({s: float(i) for i, s in enumerate(nomi)})
    assert alti == nomi[250:] and bassi == nomi[:50]                                  # al massimo 50
    v = {s: float(i) for i, s in enumerate(nomi[:100])}
    v.update({"T050": 79.5, "T099": 79.5, "T005": 19.5, "T030": 19.5})               # due parità proprio sul bordo
    alti, bassi = p056.scelta(v)
    assert alti == sorted(nomi[80:99] + ["T050"]) and "T099" not in alti            # a pari valore in ordine alfabetico
    assert bassi == nomi[:20] and "T030" not in bassi


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
GRUPPI = 26


def _mondo():
    """130 titoli in 26 gruppi di 5: il rendimento di un mese di ogni titolo è il fattore del suo gruppo di quel mese più metà di quello
    del mese prima (i collegati prevedono il mese dopo). Notizie: ogni mese una con i 5 del gruppo e due con 2 simboli del gruppo; ogni
    mese 5 notizie con 6 simboli di gruppi diversi (da non contare), notizie con un simbolo, con un non membro (FUORI) e con un membro
    senza prezzi (MANCA). I gruppi dal 14 in poi hanno notizie solo da giugno 2017: prima, meno di 100 titoli con il segnale."""
    rng = np.random.default_rng(56)
    nomi = [[f"G{c:02d}{x}" for x in "ABCDE"] for c in range(GRUPPI)]
    tutti = [s for g in nomi for s in g]
    mesi = sorted({(d.year, d.month) for d in GIORNI})
    f = rng.normal(0, 0.06, (GRUPPI, len(mesi)))
    mese_di = np.array([mesi.index((d.year, d.month)) for d in GIORNI])
    giorni_nel_mese = np.bincount(mese_di)
    barre, rett = {}, {}
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in GIORNI]).tz_localize("UTC")
    for c, gruppo in enumerate(nomi):
        for s in gruppo:
            R = f[c] + 0.5 * np.concatenate([[0.0], f[c][:-1]]) + rng.normal(0, 0.02, len(mesi))
            giornaliero = np.log1p(R)[mese_di] / giorni_nel_mese[mese_di] + rng.normal(0, 0.001, len(GIORNI))
            close = 20 + 30 * rng.random() + np.zeros(len(GIORNI))
            close = close * np.exp(np.cumsum(giornaliero))
            apertura = np.concatenate([[close[0]], close[:-1]]) * (1 + rng.normal(0, 0.001, len(GIORNI)))
            barre[s] = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.002,
                                     "low": np.minimum(apertura, close) * 0.998, "close": close, "dividendo": 0.0,
                                     "frazionamento": 1.0}, index=t)
            rett[s] = pd.Series(close, index=pd.Index(GIORNI))
    membri = {g: set(tutti) | {"MANCA"} for g in FINI}
    righe = []
    for y, m in mesi:
        if (y, m) < (2016, 1):
            continue
        for c, gruppo in enumerate(nomi):
            if c >= 14 and (y, m) < (2017, 6):
                continue
            righe.append((datetime(y, m, 5, 15, tzinfo=UTC), gruppo))
            for _ in range(2):
                righe.append((datetime(y, m, int(rng.integers(6, 25)), 15, tzinfo=UTC), [str(x) for x in rng.choice(gruppo, 2, False)]))
        for _ in range(5):
            righe.append((datetime(y, m, 20, 15, tzinfo=UTC), [nomi[c][0] for c in rng.choice(GRUPPI, 6, False)]))
        righe.append((datetime(y, m, 21, 15, tzinfo=UTC), [nomi[0][0]]))
        righe.append((datetime(y, m, 22, 15, tzinfo=UTC), ["FUORI", nomi[1][0], nomi[1][1]]))
        righe.append((datetime(y, m, 23, 15, tzinfo=UTC), ["MANCA", nomi[0][1]]))
    spy = pd.Series(300 * np.exp(np.cumsum(rng.normal(0.0004, 0.01, len(GIORNI)))), index=pd.Index(GIORNI))
    return membri, barre, rett, notizie(*righe), spy


def _prepara(barre, rett):
    def prepara(s, fino, tipo_raw, tipo_az):
        if s not in barre:
            raise FileNotFoundError(s)
        return barre[s], rett[s], []
    return prepara


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    membri, barre, rett, n, spy = _mondo()
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")

    def spy_tra(simbolo, dal, al):
        x = spy[(spy.index >= dal) & (spy.index <= al)]
        return x.pct_change().dropna()

    monkeypatch.setattr(p056, "fine_mese", lambda: (FINI, membri))
    monkeypatch.setattr(p056, "scarica", lambda *a, **k: [])
    monkeypatch.setattr(p056, "prepara_titolo", _prepara(barre, rett))
    monkeypatch.setattr(p056, "carica_notizie", lambda finta=False, fini=None, membri=None: n)
    monkeypatch.setattr(p056, "comprare_e_tenere", spy_tra)
    monkeypatch.setattr(p056, "RISULTATI", tmp_path / "P056_risultati.md")
    monkeypatch.setattr(p001, "QUI", tmp_path)                  # carica_serie e salva_serie: nella cartella finta
    tenuto = {}
    vera = p056.calcola
    monkeypatch.setattr(p056, "calcola", lambda finta=False: tenuto.setdefault("c", vera(finta)))
    p056.main()

    c = tenuto["c"]
    assert c["decisioni"] == 96 and c["senza"] == ["MANCA (FileNotFoundError)"] and c["senza_prezzo"] == 96
    # fino a fine maggio 2017 solo 14 gruppi hanno notizie (70 titoli con il segnale): i mesi tenuti da gennaio a giugno 2017 saltano
    assert c["saltati"] == FINI[12:18]
    cont = pd.DataFrame(c["conteggi"], columns=["anno", "con_prezzo", "con_segnale", "coll_tutti", "coll_segnale", "uno"])
    assert set(cont["con_prezzo"]) == {130} and list(cont["con_segnale"][:6]) == [70] * 6 and set(cont["con_segnale"][6:]) == {130}
    assert set(cont["coll_segnale"]) == {4.0}                  # i 4 dello stesso gruppo: né le notizie con 6 simboli né MANCA né FUORI
    assert c["notizie"]["con più di 5 simboli"] == 5 * 108 and c["notizie"]["con 0 o 1 simbolo"] == 108
    ls = np.array([x for _, x in c["mesi"]])
    assert len(ls) == 90 and ls.mean() > 0.02                  # il legame messo nei dati si vede, e con il segno giusto
    assert len(c["mesi_propri"]) == 90
    assert c["g"]["costi"].index.min() == date(2017, 7, 3)     # il primo giorno con le posizioni: luglio 2017 (calendario finto)
    testo = (tmp_path / "P056_risultati.md").read_text()
    assert "# Prova 56 — risultati" in testo and "**Esito da sola**" in testo and "Esito: " in testo
    assert "ambiguità chiuse così" in testo and "nan" not in testo.split("| | La strategia")[1]
    assert (tmp_path / "serie" / "P056_aziende_legate.csv").exists() and (tmp_path / "serie" / "P056_miscela.csv").exists()


def test_nessun_mese_con_le_posizioni_si_scrive_lo_stesso(tmp_path, monkeypatch):
    membri, barre, rett, n, _ = _mondo()
    poche = n[n["simboli"].map(lambda s: s[0][:3] in {f"G{c:02d}" for c in range(5)})].reset_index(drop=True)   # 25 titoli soli
    monkeypatch.setattr(p056, "fine_mese", lambda: (FINI, membri))
    monkeypatch.setattr(p056, "scarica", lambda *a, **k: [])
    monkeypatch.setattr(p056, "prepara_titolo", _prepara(barre, rett))
    monkeypatch.setattr(p056, "carica_notizie", lambda finta=False, fini=None, membri=None: poche)
    monkeypatch.setattr(p056, "RISULTATI", tmp_path / "P056_risultati.md")
    p056.main()
    testo = (tmp_path / "P056_risultati.md").read_text()
    assert "Nessun mese con almeno 100 titoli con il segnale" in testo and "Quanti membri hanno almeno 3 collegati" in testo


def test_il_caricatore_delle_notizie(tmp_path, monkeypatch):
    from stock.dati import notizie as archivio_notizie
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    with pytest.raises(SystemExit):
        p056.carica_notizie()                                                         # senza l'archivio: si ferma e lo dice
    finte = p056.carica_notizie(finta=True, fini=FINI[:2], membri={g: {"A", "B", "C", "D", "E", "F", "G"} for g in FINI[:2]})
    assert len(finte) == 800 and set(finte.columns) == {"creata", "simboli"}
    for a, m in archivio_notizie.mesi(2016, 2024):
        f = archivio_notizie._file(a, m)
        f.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame({"id": [f"{a}{m}1", f"{a}{m}2"], "creata": [f"{a}-{m:02d}-03T14:00:00Z", f"{a}-{m:02d}-04T15:30:12.5Z"],
                      "simboli": ["AAPL MSFT", ""], "titolo": ["x", "y"], "riassunto": ["", "z"]}).to_csv(f, index=False, compression="gzip")
    n = p056.carica_notizie()
    assert len(n) == 216 and list(n.columns) == ["creata", "simboli"]
    assert n["simboli"].iloc[0] == ["AAPL", "MSFT"] and n["simboli"].iloc[1] == []
    assert str(n["creata"].dt.tz) == "UTC" and n["creata"].iloc[1] == pd.Timestamp("2016-01-04 15:30:12.5", tz="UTC")
    coppie, conta = p056.coppie_per_tratto(n, p056.confini_di(FINI))
    assert conta["con 2-5 simboli"] == 108 and set(coppie["n"]) == {1} and len(coppie) == 108
